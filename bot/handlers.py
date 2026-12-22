import io
import time
import re
import asyncio
import logging
import urllib.parse
from hydrogram import Client, filters
from hydrogram.errors import FloodWait
from hydrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, WebAppInfo
from server.security import generate_stream_token
from server.parser import parse_filename, build_golden_filename
from server.stream_server import format_bytes
from bot.storage import (
    record_indexed_file,
    get_tracked_files,
    remove_tracked_files,
    get_nameless_records,
    is_nameless_record,
    find_library_duplicate,
    replace_tracked_file,
    deduplicate_entire_library,
    find_existing_series_match,
)
import config

logger = logging.getLogger("filmhouse.bot")
_active_batch_progress: dict[int, dict] = {}

async def safe_copy_message(raw_msg: Message, target_channel_id, status_msg: Message = None, ep_info: str = "", max_retries: int = 5) -> Message:
    """Copies a message to the target channel with automatic FloodWait retry protection."""
    for attempt in range(max_retries):
        try:
            return await raw_msg.copy(target_channel_id)
        except FloodWait as fw:
            wait_time = int(fw.value) + 1
            logger.warning(f"[FloodWait] Telegram rate limit hit. Sleeping {wait_time}s before retry (attempt {attempt+1}/{max_retries})")
            if status_msg:
                try:
                    info_label = f" ({ep_info})" if ep_info else ""
                    await status_msg.edit_text(
                        f"⏳ *Telegram channel speed limit reached.*\n\n"
                        f"🛡️ *Safely pausing for {wait_time}s to avoid bot ban...*\n"
                        f"Will automatically resume{info_label} in {wait_time} seconds!"
                    )
                except Exception:
                    pass
            await asyncio.sleep(wait_time)
        except Exception as err:
            if attempt == max_retries - 1:
                raise err
            logger.warning(f"[CopyRetry] Attempt {attempt+1}/{max_retries} failed ({err}), retrying in 1.5s...")
            await asyncio.sleep(1.5)
    raise RuntimeError("Failed to copy message after maximum retries.")

async def safe_update_status(client: Client, chat_id: int, current_status_msg: Message, text: str, reply_markup=None) -> Message:
    """
    Edits status message safely with automatic FloodWait recovery.
    If editing is rate-limited (FloodWait), it automatically abandons editing the frozen message
    and spawns a fresh message so progress and stream links are never lost or frozen!
    """
    if not current_status_msg:
        try:
            return await client.send_message(chat_id, text, reply_markup=reply_markup, disable_web_page_preview=True)
        except Exception:
            return None

    try:
        await current_status_msg.edit_text(text, reply_markup=reply_markup, disable_web_page_preview=True)
        return current_status_msg
    except FloodWait as fw:
        logger.warning(f"[FloodWait] Telegram rate limit hit on edit_text ({fw.value}s). Spawning fresh status message.")
        try:
            new_msg = await client.send_message(chat_id, text, reply_markup=reply_markup, disable_web_page_preview=True)
            return new_msg
        except Exception as e:
            logger.debug(f"Could not send fresh status message on FloodWait: {e}")
            return current_status_msg
    except Exception as e:
        try:
            new_msg = await client.send_message(chat_id, text, reply_markup=reply_markup, disable_web_page_preview=True)
            return new_msg
        except Exception:
            return current_status_msg

# In-memory batch buffers: user_id -> {"items": [...], "task": asyncio.Task, "status_msg": Message}
_batch_buffers: dict[int, dict] = {}
_batch_locks: dict[int, asyncio.Lock] = {}
_processing_locks: dict[int, asyncio.Lock] = {}
# For Option B: user_id -> {"items": [...], "status_msg": Message} waiting for title text from admin
_pending_title_batches: dict[int, dict] = {}
# Active cancellation flags so /cancel or [Cancel Batch] stops running loops cleanly
_cancelled_users: set[int] = set()


def get_user_lock(user_id: int) -> asyncio.Lock:
    if user_id not in _batch_locks:
        _batch_locks[user_id] = asyncio.Lock()
    return _batch_locks[user_id]


def get_processing_lock(user_id: int) -> asyncio.Lock:
    if user_id not in _processing_locks:
        _processing_locks[user_id] = asyncio.Lock()
    return _processing_locks[user_id]


def is_authorized(user_id: int) -> bool:
    """Verifies whether the user is an authorized FilmHouse administrator."""
    if not config.ADMIN_IDS:
        logger.error(f"SECURITY CRITICAL: ADMIN_IDS is empty! Rejecting access for user {user_id}")
        return False
    return user_id in config.ADMIN_IDS


def build_blogspot_url(stream_url: str, title: str) -> str:
    """Builds the direct Web Player URL."""
    encoded_stream = urllib.parse.quote(stream_url, safe="")
    encoded_title = urllib.parse.quote(title, safe="")
    base = config.BLOGGER_URL.rstrip("/")
    sep = "&" if "?" in base else "?"
    if base.endswith(".html"):
        return f"{base}{sep}watch={encoded_stream}&title={encoded_title}"
    return f"{base}/{sep}watch={encoded_stream}&title={encoded_title}"


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Constructs the interactive main dashboard buttons."""
    library_url = f"{config.SERVER_URL}/library?admin_key={config.ADMIN_SECRET}"
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📱 Open Media Library (WebApp)", web_app=WebAppInfo(url=library_url))],
        [InlineKeyboardButton("🍿 FilmHouse Web Player", url=config.BLOGGER_URL)],
        [
            InlineKeyboardButton("⚙️ Server Status", callback_data="status_check"),
            InlineKeyboardButton("ℹ️ How to Use", callback_data="help_menu"),
        ],
        [InlineKeyboardButton("🧹 Manage Bin Storage (Delete)", callback_data="bin_manage")],
    ])


def is_generic_media_filename(fn: str) -> bool:
    """Returns True if Telegram media filename is missing or generic junk (e.g. video_1234.mp4, IMG_4821.MP4, Mixdrop.Ts.mp4)."""
    if not fn:
        return True
    stem = re.sub(r"\.[a-zA-Z0-9]{2,4}$", "", fn.strip())
    if not stem:
        return True
    low = stem.lower().strip()
    if re.match(
        r"^(?:video|vid|img|mov|mp4|mkv|file|clip|document|media|telegram|whatsapp[\s_\-]*video|mixdrop[\s\.\-_]*ts|dood|streamtape|download|watch|movie|episode|ep)[\s\.\-_0-9a-f]*$",
        low,
    ):
        # Allow pure episode tags like "Ep 01" or "01" ONLY to fall back to caption if caption has the actual series name;
        # if there is no caption, parse_filename("Ep 01.mp4") will still extract episode=1 with needs_title=True!
        return True
    if re.match(r"^[0-9a-f]{12,}$", low) or re.match(r"^\d{6,}$", low):
        return True
    return False


def extract_title_from_caption(caption: str) -> str:
    """Extracts a clean filename-equivalent title line from a Telegram media caption, ignoring channel ads/links."""
    if not caption:
        return ""
    skip_re = re.compile(
        r"(?:https?://|t\.me/|telegram\.me/|join\s+(?:our|us|channel)|subscribe|follow\s+us|downloaded\s+from|uploaded\s+by|click\s+here|🔗|👉|📢)",
        re.IGNORECASE,
    )
    best_lines = []
    for raw_line in caption.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        # Remove inline URLs and trailing @handles
        line = re.sub(r"https?://\S+|t\.me/\S+", "", line).strip()
        if not line or skip_re.search(line):
            continue
        # Strip leading bullet / emoji labels like "🎬 Title:" or "📺 Movie:" or "File Name :"
        line = re.sub(r"^[^\w\d@\[\(]+", "", line).strip()
        line = re.sub(r"^(?:title|movie(?:\s*name)?|series(?:\s*name)?|show|file(?:\s*name)?|name)\s*[:\-–]+\s*", "", line, flags=re.IGNORECASE).strip()
        # Skip pure metadata lines like "Quality: 720p" or "Size: 400MB" or "Language: English" unless we want quality/season later
        if re.match(r"^(?:size|file\s*size|duration|runtime|genre|language|audio|subtitles?|cast|director|rating|imdb)\s*[:\-–]", line, re.IGNORECASE):
            continue
        if len(line) >= 2:
            best_lines.append(line)

    if not best_lines:
        return ""

    primary = best_lines[0]
    # Also check remaining caption lines for Season/Episode or Quality or Year if missing from line 1!
    full_cap = " ".join(best_lines[:4])
    if not re.search(r"\b(?:s\d{1,2}\s*e\d{1,3}|season\s*\d+|episode\s*\d+|ep\s*\d+)\b", primary, re.IGNORECASE):
        se_m = re.search(r"\b(s\d{1,2}\s*e\d{1,3}|season\s*\d{1,2}\s*(?:episode|ep)\s*\d{1,3}|(?:episode|ep)\s*\d{1,3})\b", full_cap, re.IGNORECASE)
        if se_m:
            primary = f"{primary} {se_m.group(1)}"
    if not re.search(r"\b(2160p|4k|1080p|720p|480p|360p)\b", primary, re.IGNORECASE):
        q_m = re.search(r"\b(2160p|4k|1080p|720p|480p|360p)\b", full_cap, re.IGNORECASE)
        if q_m:
            primary = f"{primary} {q_m.group(1)}"
    return primary.strip()


async def flush_batch(client: Client, user_id: int):
    """
    Called after debounce delay to sort episodes numerically, forward them in order
    into the Bin Channel, record them, and output a clean, verifiable list with episode titles.
    """
    lock = get_user_lock(user_id)
    async with lock:
        buffer_data = _batch_buffers.pop(user_id, None)
        if not buffer_data:
            return

        items = buffer_data["items"]
        status_msg: Message = buffer_data["status_msg"]

    if not items:
        return

    # Media Album (media_group_id) Caption Inheritance:
    # When Telegram sends an album of up to 10 media videos, ONLY Video #1 carries the caption!
    album_groups: dict[str, list] = {}
    for it in items:
        mg_id = getattr(it.get("msg"), "media_group_id", None)
        if mg_id:
            album_groups.setdefault(str(mg_id), []).append(it)
    for mg_id, mg_items in album_groups.items():
        if len(mg_items) > 1:
            # Sort strictly by Telegram message.id order inside the album
            mg_items.sort(key=lambda x: x["msg"].id)
            titled_leader = next((x for x in mg_items if not x["parsed"].get("needs_title")), None)
            if titled_leader and any(x["parsed"].get("needs_title") for x in mg_items):
                base_title = titled_leader["parsed"]["title"]
                base_season = titled_leader["parsed"].get("season") or 1
                start_ep = titled_leader["parsed"].get("episode") or 1
                base_qual = titled_leader["parsed"].get("quality")
                base_cat = titled_leader["parsed"].get("category") or "series"
                for idx_in_album, x in enumerate(mg_items):
                    ep_num = x["parsed"].get("episode") if (not x["parsed"].get("needs_title") and x["parsed"].get("episode")) else (start_ep + idx_in_album)
                    x["parsed"]["is_series"] = True
                    x["parsed"]["needs_title"] = False
                    x["parsed"]["title"] = base_title
                    x["parsed"]["season"] = base_season
                    x["parsed"]["episode"] = ep_num
                    if base_qual and not x["parsed"].get("quality"):
                        x["parsed"]["quality"] = base_qual
                    x["parsed"]["category"] = base_cat
                    x["parsed"]["clean_name"] = f"{base_title} S{base_season:02d}E{ep_num:02d}"
                    ext_m = re.search(r"(\.[a-zA-Z0-9]{2,4})$", x["file_name"])
                    ext_s = ext_m.group(1) if ext_m else ".mp4"
                    q_part = f".{x['parsed']['quality']}" if x["parsed"].get("quality") else ""
                    x["file_name"] = f"{'.'.join(base_title.split())}.S{base_season:02d}E{ep_num:02d}{q_part}{ext_s}"

    # Check for Option B: Did the user forward nameless media/episodes (single or batch)?
    # (e.g. uncaptioned Media video, 01.mp4, Episode 02, Mixdrop.Ts.mp4, etc.)
    all_need_title = all(item["parsed"].get("needs_title") for item in items)
    if all_need_title:
        _pending_title_batches[user_id] = {
            "items": items,
            "status_msg": status_msg,
        }
        sample_names = ", ".join([f"`{it['file_name']}`" for it in items[:3]])
        if len(items) > 3:
            sample_names += f" and {len(items) - 3} more..."

        if len(items) == 1:
            prompt_text = (
                f"❓ **Movie / Series Title Needed!**\n\n"
                f"Received media file ({sample_names}) with **no filename or caption title**.\n\n"
                f"💬 **Reply with the Movie or Series name to index it cleanly:**\n"
                f"• *Movie example:* `Inception 2010` or `Spider-Man 3 2007`\n"
                f"• *Series example:* `Squid Game S2E01` or `The Rookie S06E04`\n\n"
                f"*(Or tap Cancel below to abort)*"
            )
        else:
            prompt_text = (
                f"❓ **Series Title Needed!**\n\n"
                f"Received **{len(items)} media files** ({sample_names}), but they don't have a title.\n\n"
                f"💬 **Please reply with the Series & Season name:**\n"
                f"*(Example: `Teach You A Lesson S1` or `Squid Game Season 2`)*\n\n"
                f"*(Or tap Cancel below to abort)*"
            )
        cancel_kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("❌ Cancel Batch", callback_data="batch_cancel_now")]
        ])
        try:
            await status_msg.edit_text(prompt_text, reply_markup=cancel_kb)
        except Exception:
            await client.send_message(user_id, prompt_text, reply_markup=cancel_kb)
        return

    # Ensure only one batch processes at a time per user to prevent concurrent channel spam & Telegram FloodWaits
    proc_lock = get_processing_lock(user_id)
    async with proc_lock:
        _cancelled_users.discard(user_id)
        # Case 1: Single file forwarded (Movie or 1 Episode)
        if len(items) == 1:
            item = items[0]
            msg: Message = item["msg"]
            parsed = item["parsed"]
            file_name = item["file_name"]
            file_size_str = item["file_size_str"]

            # Auto-detect TV Series via TMDB ONLY if file has no release year and no movie-rip tags,
            # and ONLY when TMDB TV title strictly matches the parsed title (prevents e.g. "Elf 2003" -> "Otaku Elf")
            has_movie_tags = bool(re.search(r"\b(bluray|blu-ray|bdrip|brrip|webrip|web-dl|webdl|hdrip|dvdrip|remastered|imax|unrated|extended)\b", file_name, re.IGNORECASE))
            if not parsed.get("is_series") and not parsed.get("year") and not has_movie_tags:
                existing_series = find_existing_series_match(parsed, allow_movie_promote=True)
                if existing_series:
                    parsed["is_series"] = True
                    parsed["title"] = existing_series["title"]
                    parsed["category"] = existing_series["category"]
                    parsed["season"] = parsed.get("season") or 1
                    parsed["episode"] = parsed.get("episode") or 1
                    logger.info(f"Auto-promoted single file '{file_name}' to existing Series '{parsed['title']}'")
                elif getattr(config, "TMDB_API_KEY", ""):
                    try:
                        from server.tmdb_auditor import search_tmdb_tv
                        import aiohttp
                        async with aiohttp.ClientSession() as s:
                            parsed_title = (parsed.get("title") or file_name).strip()
                            tv_match = await search_tmdb_tv(s, parsed_title)
                            if tv_match and (tv_match.get("vote_count", 0) >= 3 or tv_match.get("popularity", 0) >= 1.0):
                                norm_in = re.sub(r"[^a-z0-9]", "", parsed_title.lower())
                                norm_tv = re.sub(r"[^a-z0-9]", "", (tv_match.get("name") or "").lower())
                                if norm_in and norm_in == norm_tv:
                                    parsed["is_series"] = True
                                    parsed["title"] = tv_match.get("name") or parsed["title"]
                                    parsed["season"] = parsed.get("season") or 1
                                    parsed["episode"] = parsed.get("episode") or 1
                                    genres = tv_match.get("genre_ids") or []
                                    origins = tv_match.get("origin_country") or []
                                    if 16 in genres and "JP" in origins:
                                        parsed["category"] = "anime"
                                    elif "KR" in origins and parsed.get("category") in (None, "movies", "series"):
                                        parsed["category"] = "kdrama"
                                    logger.info(f"Auto-promoted '{file_name}' to TV Series via TMDB ('{parsed['title']}')")
                    except Exception as tmdb_err:
                        logger.debug(f"TMDB single-file check notice: {tmdb_err}")

            # Snap incoming series episode to existing library folder if one already exists
            matched_existing_folder = None
            if parsed.get("is_series"):
                existing_match = find_existing_series_match(parsed)
                if existing_match:
                    parsed["title"] = existing_match["title"]
                    parsed["category"] = existing_match["category"]
                    if existing_match.get("tmdb_id") and not parsed.get("tmdb_id"):
                        parsed["tmdb_id"] = existing_match["tmdb_id"]
                    parsed["golden_name"] = build_golden_filename(parsed, file_name)
                    matched_existing_folder = existing_match["title"]

            # Proactive Library Deduplication Check
            new_size_bytes = (msg.video.file_size if msg.video else (msg.document.file_size if msg.document else 0))
            dup_info = find_library_duplicate(parsed, file_name, new_size_bytes)
            is_upgraded_version = False

            if dup_info and not dup_info.get("is_upgrade"):
                old_mid = dup_info["old_message_id"]
                token = generate_stream_token(old_mid)
                stream_url = f"{config.SERVER_URL}/watch/{token}"
                dup_text = (
                    f"⚠️ **Duplicate Detected!**\n\n"
                    f"📁 `{file_name}` is **already in your library** ({dup_info.get('old_size_str') or 'Stored'}).\n\n"
                    f"🔗 **Existing Stream Link:**\n`{stream_url}`\n\n"
                    f"*(Skipped uploading to bin channel to prevent duplicate storage)*"
                )
                buttons = [
                    [InlineKeyboardButton("▶️ Watch Existing", url=stream_url)],
                    [InlineKeyboardButton("📱 View Library (Admin WebApp)", web_app=WebAppInfo(url=f"{config.SERVER_URL}/library?admin_key={config.ADMIN_SECRET}"))],
                ]
                await status_msg.edit_text(dup_text, reply_markup=InlineKeyboardMarkup(buttons), disable_web_page_preview=True)
                return

            try:
                if dup_info and dup_info.get("is_upgrade"):
                    old_mid = dup_info["old_message_id"]
                    try:
                        await client.delete_messages(config.BIN_CHANNEL_ID, old_mid)
                    except Exception as del_err:
                        logger.warning(f"Could not delete old duplicate message {old_mid}: {del_err}")
                    forwarded = await safe_copy_message(msg, config.BIN_CHANNEL_ID, status_msg=status_msg, ep_info=file_name)
                    replace_tracked_file(old_mid, forwarded.id, file_name, parsed=parsed, file_size_str=file_size_str)
                    is_upgraded_version = True
                else:
                    # Post copy to bin channel without "Forwarded from" header
                    forwarded = await safe_copy_message(msg, config.BIN_CHANNEL_ID, status_msg=status_msg, ep_info=file_name)
                    record_indexed_file(forwarded.id, file_name, parsed=parsed, file_size_str=file_size_str)

                token = generate_stream_token(forwarded.id)
                stream_url = f"{config.SERVER_URL}/watch/{token}"

                if parsed["is_series"]:
                    title = parsed["title"]
                    season = parsed["season"] or 1
                    episode = parsed["episode"] or 1
                    ep_sub = f" — {parsed['episode_title']}" if parsed['episode_title'] else ""
                    quality_badge = f" • {parsed['quality']}" if parsed['quality'] else ""

                    text = (
                        f"📺 **{title} — Season {season}**\n\n"
                        f"• **Episode {episode}{ep_sub}**{quality_badge}\n"
                        f"📁 `{file_name}` ({file_size_str})\n\n"
                        f"🔗 **Stream Link (Player):**\n`{stream_url}`\n\n"
                        f"🔑 **Token:**\n`{token}`"
                    )
                    if matched_existing_folder:
                        text += f"\n\n📂 **Matched Existing Folder:** `{matched_existing_folder}`"
                    try:
                        from server.tmdb_auditor import recheck_single_series_audit
                        audit_res = recheck_single_series_audit(title)
                        if audit_res.get("removed"):
                            text += "\n✅ **All missing episodes filled — removed from Incomplete Series!**"
                    except Exception:
                        pass
                else:
                    title = parsed["title"]
                    year_str = f" ({parsed['year']})" if parsed['year'] else ""
                    qual_str = f" [{parsed['quality']}]" if parsed['quality'] else ""

                    text = (
                        f"🎬 **{title}{year_str}{qual_str}**\n\n"
                        f"📁 `{file_name}` ({file_size_str})\n\n"
                        f"🔗 **Stream Link (Player):**\n`{stream_url}`\n\n"
                        f"🔑 **Token:**\n`{token}`"
                    )

                if is_upgraded_version:
                    text = f"✨ **Higher Quality Upgrade (Replaced Old Version)!**\n\n" + text

                buttons = [
                    [InlineKeyboardButton("▶️ Test Stream (Player)", url=stream_url)],
                    [InlineKeyboardButton("📱 View in Library (Admin WebApp)", web_app=WebAppInfo(url=f"{config.SERVER_URL}/library?admin_key={config.ADMIN_SECRET}"))],
                ]
                await status_msg.edit_text(text, reply_markup=InlineKeyboardMarkup(buttons), disable_web_page_preview=True)
            except Exception as e:
                logger.error(f"Error indexing single file: {e}")
                await status_msg.edit_text(f"❌ Error indexing file: `{str(e)}`")
            return

        # Case 2: Multi-file Batch (Smart Universal Series vs Movie detection)
        all_movies = all(not item["parsed"].get("is_series") for item in items)
        if all_movies and len(items) > 1:
            # Check if this multi-file batch is actually an episodic series
            titles = [it["parsed"].get("title") or it["file_name"] for it in items]
            clean_titles = [re.sub(r"[\s\.\-_0-9]+$", "", t).strip().lower() for t in titles]
            same_title = len(set(clean_titles)) == 1

            # Check for movie qualities (e.g. 720p, 1080p, 480p)
            qualities = [it["parsed"].get("quality") for it in items if it["parsed"].get("quality")]
            has_qual_diff = len(set(qualities)) > 1 and len(qualities) == len(items)
            has_year = any(it["parsed"].get("year") for it in items)

            # Extract distinct episode numbers per item (excluding year, quality, audio/codec tags, and file sizes)
            item_ep_nums = []
            for it in items:
                clean_fn = re.sub(r"[\[\]\(\)_\.]", " ", it["file_name"])
                clean_fn = re.sub(r"\b(19\d{2}|20\d{2})\b", "", clean_fn)
                clean_fn = re.sub(r"\b(2160p|1440p|1080p|720p|576p|540p|480p|360p|4k)\b", "", clean_fn, flags=re.IGNORECASE)
                clean_fn = re.sub(r"\b(ddp?5[\.\s]?1|dd2[\.\s]?0|5\.1|2\.0|10bit|8bit|6ch|2ch|x264|x265|h264|h265)\b", "", clean_fn, flags=re.IGNORECASE)
                clean_fn = re.sub(r"\b\d+(?:\.\d+)?\s*(?:mb|gb)\b", "", clean_fn, flags=re.IGNORECASE)
                m = re.search(r"\b(?:ep|episode|e)\s*0?(\d{1,4})\b", clean_fn, re.IGNORECASE)
                if not m:
                    for num_m in re.finditer(r"\b0?(\d{1,4})\b", clean_fn):
                        val = int(num_m.group(1))
                        if not (1920 <= val <= 2035):
                            m = num_m
                            break
                item_ep_nums.append(int(m.group(1)) if m else None)
            distinct_ep_nums = {n for n in item_ep_nums if n is not None}

            # Multi-quality movie ONLY if <= 4 files, distinct qualities, and NOT a sequence of episode numbers!
            if same_title and len(items) <= 4 and has_qual_diff and len(distinct_ep_nums) <= 1:
                all_movies = True
            elif same_title and has_year and len(distinct_ep_nums) <= 1:
                all_movies = True
            elif same_title and ((len(distinct_ep_nums) >= 2 and len(distinct_ep_nums) >= len(items) - 1) or (len(items) >= 5 and not has_year)):
                # Genuine TV / Anime series with distinct episode sequence OR >=5 same-title files without a release year!
                logger.info(f"Auto-Promoting multi-file batch ({len(items)} files) to Series Batch (Distinct episodic numbers: {sorted(distinct_ep_nums)})")
                for idx_ep, (it, ep_num) in enumerate(zip(items, item_ep_nums), 1):
                    it["parsed"]["is_series"] = True
                    it["parsed"]["season"] = it["parsed"].get("season") or 1
                    it["parsed"]["episode"] = ep_num if (len(distinct_ep_nums) > 1 and ep_num is not None) else idx_ep
                all_movies = False
            elif same_title and not has_year and getattr(config, "TMDB_API_KEY", ""):
                # Smart TMDB TV / existing-folder check for smaller batches (2-4 files) without a release year
                existing_s = find_existing_series_match(items[0]["parsed"], allow_movie_promote=True)
                tmdb_cat = None
                tmdb_title = None
                if existing_s:
                    tmdb_title = existing_s["title"]
                    tmdb_cat = existing_s["category"]
                else:
                    try:
                        from server.tmdb_auditor import search_tmdb_tv
                        import aiohttp
                        async with aiohttp.ClientSession() as s:
                            tv_m = await search_tmdb_tv(s, items[0]["parsed"].get("title") or "")
                            if tv_m and (tv_m.get("vote_count", 0) >= 3 or tv_m.get("popularity", 0) >= 1.0):
                                tmdb_title = tv_m.get("name")
                                genres = tv_m.get("genre_ids") or []
                                origins = tv_m.get("origin_country") or []
                                if 16 in genres and "JP" in origins:
                                    tmdb_cat = "anime"
                                elif "KR" in origins:
                                    tmdb_cat = "kdrama"
                    except Exception:
                        pass
                if tmdb_title:
                    for idx_ep, (it, ep_num) in enumerate(zip(items, item_ep_nums), 1):
                        it["parsed"]["is_series"] = True
                        it["parsed"]["title"] = tmdb_title
                        if tmdb_cat:
                            it["parsed"]["category"] = tmdb_cat
                        it["parsed"]["season"] = it["parsed"].get("season") or 1
                        it["parsed"]["episode"] = ep_num if (len(distinct_ep_nums) > 1 and ep_num is not None) else idx_ep
                    all_movies = False

        # Split mixed batches cleanly so movies never get sent through series formatting
        movie_items = [it for it in items if not it["parsed"].get("is_series")]
        series_items = [it for it in items if it["parsed"].get("is_series")]

        _active_batch_progress[user_id] = {"total": len(items), "done": 0}
        try:
            if movie_items and series_items:
                await process_movies_batch(client, user_id, movie_items, status_msg)
                await process_series_batch(client, user_id, series_items, None)
            elif movie_items:
                await process_movies_batch(client, user_id, movie_items, status_msg)
            else:
                await process_series_batch(client, user_id, series_items, status_msg)

            await client.send_message(
                user_id,
                f"✅ **Batch Complete: {len(items)} / {len(items)} files processed!**\n"
                f"• Movies: `{len(movie_items)}` | Series: `{len(series_items)}`\n"
                f"• Total in Library: `{len(get_tracked_files())}` files",
                disable_web_page_preview=True,
            )
        finally:
            _active_batch_progress.pop(user_id, None)


async def process_movies_batch(client: Client, user_id: int, items: list, status_msg: Message):
    """
    Handles batches where all items are non-series Movies.
    Groups identical movies into Multi-Quality packages (e.g. 1080p + 720p).
    """
    movie_groups: dict[tuple, list] = {}
    for item in items:
        p = item["parsed"]
        key = (p["title"], p.get("year"))
        if key not in movie_groups:
            movie_groups[key] = []
        movie_groups[key].append(item)

    total_files = len(items)
    last_status_edit = 0.0

    refresh_btn = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔄 Refresh / Check Status", callback_data="batch_refresh_now")],
        [InlineKeyboardButton("❌ Cancel Batch", callback_data="batch_cancel_now")]
    ])

    status_msg = await safe_update_status(
        client, user_id, status_msg,
        f"⏳ **Processing & Storing {total_files} Movie File(s)...**\n\n"
        f"📊 Progress: **0 / {total_files}**\n"
        f"`[░░░░░░░░░░] 0%`",
        reply_markup=refresh_btn
    )

    quality_ranks = {"4k": 4, "2160p": 4, "1080p": 3, "720p": 2, "480p": 1, "360p": 0}
    all_processed_movies = []
    processed_count = 0
    batch_created_mids: set[int] = set()

    for (movie_title, year), m_items in movie_groups.items():
        # Sort highest quality first (4K -> 1080p -> 720p)
        m_items.sort(
            key=lambda x: quality_ranks.get((x["parsed"].get("quality") or "").lower(), 0),
            reverse=True
        )

        processed_versions = []
        skipped_duplicates = 0
        upgraded_count = 0

        for it in m_items:
            if user_id in _cancelled_users:
                _cancelled_users.discard(user_id)
                await safe_update_status(client, user_id, status_msg, "🛑 **Movie batch cancelled.**")
                return
            raw_msg: Message = it["msg"]
            processed_count += 1
            new_size_bytes = (raw_msg.video.file_size if raw_msg.video else (raw_msg.document.file_size if raw_msg.document else 0))
            dup_info = find_library_duplicate(it["parsed"], it["file_name"], new_size_bytes)
            # Never overwrite or skip a file created during this exact batch
            if dup_info and dup_info.get("old_message_id") in batch_created_mids:
                dup_info = None

            try:
                if dup_info and not dup_info.get("is_upgrade"):
                    old_mid = dup_info["old_message_id"]
                    token = generate_stream_token(old_mid)
                    stream_url = f"{config.SERVER_URL}/watch/{token}"
                    processed_versions.append({
                        "quality": (it["parsed"].get("quality") or "HD"),
                        "file_name": it["file_name"],
                        "file_size_str": it["file_size_str"],
                        "stream_url": stream_url,
                        "token": token,
                        "is_duplicate": True,
                    })
                    skipped_duplicates += 1
                    continue
                elif dup_info and dup_info.get("is_upgrade"):
                    old_mid = dup_info["old_message_id"]
                    try:
                        await client.delete_messages(config.BIN_CHANNEL_ID, old_mid)
                    except Exception as del_err:
                        logger.warning(f"Could not delete old duplicate movie message {old_mid}: {del_err}")
                    forwarded = await safe_copy_message(
                        raw_msg,
                        config.BIN_CHANNEL_ID,
                        status_msg=status_msg,
                        ep_info=f"movie {it['file_name']}"
                    )
                    batch_created_mids.add(forwarded.id)
                    replace_tracked_file(
                        old_mid,
                        forwarded.id,
                        it["file_name"],
                        parsed=it["parsed"],
                        file_size_str=it["file_size_str"]
                    )
                    upgraded_count += 1
                else:
                    forwarded = await safe_copy_message(
                        raw_msg,
                        config.BIN_CHANNEL_ID,
                        status_msg=status_msg,
                        ep_info=f"movie {it['file_name']}"
                    )
                    batch_created_mids.add(forwarded.id)
                    record_indexed_file(
                        forwarded.id,
                        it["file_name"],
                        parsed=it["parsed"],
                        file_size_str=it["file_size_str"]
                    )

                token = generate_stream_token(forwarded.id)
                stream_url = f"{config.SERVER_URL}/watch/{token}"
                processed_versions.append({
                    "quality": it["parsed"].get("quality") or "HD",
                    "file_name": it["file_name"],
                    "file_size_str": it["file_size_str"],
                    "stream_url": stream_url,
                    "token": token,
                })

                # Throttled live progress update (at most every 3.5s or final file)
                now = time.time()
                if (now - last_status_edit >= 3.5) or processed_count == total_files:
                    percent = int((processed_count / total_files) * 100)
                    bar_filled = percent // 10
                    bar = "█" * bar_filled + "░" * (10 - bar_filled)
                    remaining = total_files - processed_count
                    status_msg = await safe_update_status(
                        client, user_id, status_msg,
                        f"⏳ **Storing & Indexing Movies**\n\n"
                        f"📊 Progress: **{processed_count} / {total_files}** ({remaining} remaining)\n"
                        f"`[{bar}] {percent}%`\n\n"
                        f"📁 Current: `{it['file_name']}`",
                        reply_markup=refresh_btn
                    )
                    last_status_edit = now

                await asyncio.sleep(0.4)
            except Exception as e:
                logger.error(f"Error forwarding movie {it['file_name']}: {e}")

        if processed_versions:
            all_processed_movies.append({
                "title": movie_title,
                "year": year,
                "versions": processed_versions
            })

    if not all_processed_movies:
        await safe_update_status(client, user_id, status_msg, "⚠️ No movies were successfully indexed from this batch.")
        return

    # Render final result
    if len(all_processed_movies) == 1:
        entry = all_processed_movies[0]
        year_str = f" ({entry['year']})" if entry['year'] else ""
        top_version = entry["versions"][0]
        buttons = [
            [InlineKeyboardButton("▶️ Test Stream (Player)", url=top_version["stream_url"])],
            [InlineKeyboardButton("📱 View Library (Admin WebApp)", web_app=WebAppInfo(url=f"{config.SERVER_URL}/library?admin_key={config.ADMIN_SECRET}"))],
        ]
        if len(entry["versions"]) > 1:
            qual_tags = " • ".join([v["quality"] for v in entry["versions"]])
            text = (
                f"🎬 **{entry['title']}{year_str}**\n"
                f"✨ **{len(entry['versions'])} Qualities Available ({qual_tags})**\n\n"
                f"📋 **Tap Code Box Below to Copy All Links (1-Tap Copy):**\n"
            )
            code_lines = [f"{v['quality']} ({v['file_size_str']}): {v['stream_url']}" for v in entry["versions"]]
            text += "```\n" + "\n".join(code_lines) + "\n```"
        else:
            v = entry["versions"][0]
            text = (
                f"🎬 **{entry['title']}{year_str} [{v['quality']}]**\n\n"
                f"📁 `{v['file_name']}` ({v['file_size_str']})\n\n"
                f"🔗 **Stream Link (Player):**\n`{v['stream_url']}`\n\n"
                f"🔑 **Token:**\n`{v['token']}`"
            )
        await safe_update_status(client, user_id, status_msg, text, reply_markup=InlineKeyboardMarkup(buttons))
    else:
        # Multi-movie batch: Render unified 1-tap copy card listing all movies
        buttons = [
            [InlineKeyboardButton("📱 View Library (Admin WebApp)", web_app=WebAppInfo(url=f"{config.SERVER_URL}/library?admin_key={config.ADMIN_SECRET}"))],
        ]
        header = (
            f"🎬 **Batch Movie Processing Complete!**\n"
            f"⚡ **{len(all_processed_movies)} Movie(s) Indexed & Stored Successfully!**\n\n"
            f"📋 **Tap Code Box Below to Copy All Links (1-Tap Copy):**\n"
        )
        code_lines = []
        for entry in all_processed_movies:
            year_str = f" ({entry['year']})" if entry['year'] else ""
            for v in entry["versions"]:
                code_lines.append(f"{entry['title']}{year_str} [{v['quality']}]: {v['stream_url']}")

        text = f"{header}```\n{chr(10).join(code_lines)}\n```"
        await safe_update_status(client, user_id, status_msg, text, reply_markup=InlineKeyboardMarkup(buttons))


def harmonize_batch_missing_episodes(items: list):
    """
    Analyzes series episodes in a forwarded batch. If a show has a clear dominant season
    (e.g. Season 8 with 22 episodes), any anomalous items (e.g. S0.part1, S0.part2, or part files)
    are automatically inherited into that dominant season to fill in missing episode gaps (e.g. Ep 23 & 24).
    """
    from server.parser import build_golden_filename

    # Group items by normalized show title
    shows: dict[str, list] = {}
    for item in items:
        p = item.get("parsed") or {}
        fn = (item.get("file_name") or "").lower()
        if not p.get("is_series") and not any(k in fn for k in ("part", "s0")):
            continue
        title = (p.get("title") or "Unknown").strip().lower()
        if title not in shows:
            shows[title] = []
        shows[title].append(item)

    for title, show_items in shows.items():
        if len(show_items) < 2:
            continue

        # Count frequencies of positive seasons
        season_counts: dict[int, int] = {}
        for it in show_items:
            s = it["parsed"].get("season")
            if s and s > 0:
                season_counts[s] = season_counts.get(s, 0) + 1

        if not season_counts:
            continue

        # Find dominant season (the season with the most episodes in this batch)
        dominant_season = max(season_counts, key=season_counts.get)
        dominant_count = season_counts[dominant_season]

        if dominant_count < 2:
            continue

        # Existing episodes in the dominant season
        existing_eps = set()
        for it in show_items:
            if it["parsed"].get("season") == dominant_season and it["parsed"].get("episode"):
                existing_eps.add(it["parsed"]["episode"])

        # Detect ambiguous / anomalous items:
        # Files that already have a clear SxxExx or 1x01 tag and positive season are NEVER ambiguous!
        ambiguous_items = []
        for it in show_items:
            fn = (it.get("file_name") or "").lower()
            s = it["parsed"].get("season")
            has_real_tag = bool(re.search(r"\b[sS]\d{1,2}[eE]\d{1,4}\b", fn) or re.search(r"\b\d{1,2}[xX]\d{1,4}\b", fn))
            if has_real_tag and s and s > 0:
                continue
            is_explicit_s0 = bool(re.search(r"\bs0+(?:[^\d]|$)", fn))
            if s == 0 or s is None:
                ambiguous_items.append(it)
            elif is_explicit_s0 or ("part" in fn and not has_real_tag):
                ambiguous_items.append(it)

        if not ambiguous_items:
            continue

        # Sort ambiguous items by their initial episode or filename order
        ambiguous_items.sort(key=lambda x: (x["parsed"].get("episode") or 0, x.get("file_name") or ""))

        # Assign each ambiguous item to the dominant season and the next missing episode
        next_ep = 1
        for amb in ambiguous_items:
            while next_ep in existing_eps:
                next_ep += 1

            p = amb["parsed"]
            p["is_series"] = True
            p["season"] = dominant_season
            p["episode"] = next_ep
            p["category"] = p.get("category") or "series"

            # Update golden filename
            orig_fn = amb.get("file_name") or ""
            golden = build_golden_filename(p, orig_fn)
            p["golden_name"] = golden

            existing_eps.add(next_ep)
            logger.info(f"[Batch Harmonizer] Snapped '{orig_fn}' into {p.get('title')} Season {dominant_season} Episode {next_ep} ({golden})")


async def process_series_batch(client: Client, user_id: int, items: list, status_msg: Message):
    """Processes, sorts, forwards to bin, and outputs a formatted list for a batch of episodes."""
    # Harmonize anomalous part / S0 files into dominant season filling in missing episode slots
    harmonize_batch_missing_episodes(items)

    # Snap incoming series batch to existing library folder (or resolve Romaji/Korean title via TMDB)
    resolved_tmdb_titles: dict[str, str] = {}
    for item in items:
        p = item["parsed"]
        if p.get("is_series"):
            existing_match = find_existing_series_match(p)
            if existing_match:
                p["title"] = existing_match["title"]
                p["category"] = existing_match["category"]
                if existing_match.get("tmdb_id") and not p.get("tmdb_id"):
                    p["tmdb_id"] = existing_match["tmdb_id"]
                p["golden_name"] = build_golden_filename(p, item.get("file_name") or "")
            elif p.get("category") in ("anime", "kdrama") and p.get("title"):
                raw_t = p["title"]
                if raw_t not in resolved_tmdb_titles:
                    try:
                        from server.tmdb_auditor import resolve_english_title_via_tmdb
                        eng_t = await resolve_english_title_via_tmdb(raw_t, p.get("category") or "")
                        resolved_tmdb_titles[raw_t] = eng_t or raw_t
                    except Exception:
                        resolved_tmdb_titles[raw_t] = raw_t
                if resolved_tmdb_titles[raw_t] != raw_t:
                    p["title"] = resolved_tmdb_titles[raw_t]
                    p["golden_name"] = build_golden_filename(p, item.get("file_name") or "")

    groups: dict[tuple, list] = {}
    for item in items:
        p = item["parsed"]
        key = (p["title"], p["season"] or 1)
        if key not in groups:
            groups[key] = []
        groups[key].append(item)

    for group_idx, ((show_title, season), ep_items) in enumerate(groups.items()):
        if user_id in _cancelled_users:
            _cancelled_users.discard(user_id)
            await safe_update_status(client, user_id, status_msg, "🛑 **Series batch cancelled.**")
            return

        # For subsequent show/season groups in the same batch, send a fresh message so previous copy links aren't overwritten
        group_status_msg = status_msg if group_idx == 0 else None

        # Deduplicate identical episodes in the batch (keeping the largest file size)
        deduped_eps: dict[int, dict] = {}
        for it in ep_items:
            e_num = it["parsed"].get("episode") or 1
            if e_num not in deduped_eps:
                deduped_eps[e_num] = it
            else:
                if it.get("file_size", 0) > deduped_eps[e_num].get("file_size", 0):
                    deduped_eps[e_num] = it
        ep_items = list(deduped_eps.values())

        # 1. SORT STRICTLY BY EPISODE NUMBER (Ep 1 -> Ep 100+)
        ep_items.sort(key=lambda x: (x["parsed"]["episode"] or 0, x["file_name"]))
        total_eps = len(ep_items)

        refresh_btn = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔄 Refresh / Check Status", callback_data="batch_refresh_now")],
            [InlineKeyboardButton("❌ Cancel Batch", callback_data="batch_cancel_now")]
        ])

        group_status_msg = await safe_update_status(
            client, user_id, group_status_msg,
            f"⏳ **Batch Processing Started ({show_title} S{season:02d}):**\n📦 Sorting {total_eps} episodes in strict numerical order...",
            reply_markup=refresh_btn
        )

        processed_links = []
        skipped_duplicates = 0
        upgraded_count = 0
        last_status_edit = 0.0
        for idx, ep_item in enumerate(ep_items, start=1):
            if user_id in _cancelled_users:
                _cancelled_users.discard(user_id)
                await safe_update_status(client, user_id, group_status_msg, f"🛑 **Batch cancelled** after {len(processed_links)} episode(s).")
                return
            raw_msg: Message = ep_item["msg"]
            new_size_bytes = (raw_msg.video.file_size if raw_msg.video else (raw_msg.document.file_size if raw_msg.document else 0))
            dup_info = find_library_duplicate(ep_item["parsed"], ep_item["file_name"], new_size_bytes)

            try:
                if dup_info and not dup_info.get("is_upgrade"):
                    old_mid = dup_info["old_message_id"]
                    token = generate_stream_token(old_mid)
                    stream_url = f"{config.SERVER_URL}/watch/{token}"
                    ep_num = ep_item["parsed"]["episode"] or idx
                    end_ep_num = ep_item["parsed"].get("end_episode")
                    ep_title = ep_item["parsed"]["episode_title"]
                    title_label = f" — {ep_title}" if ep_title else ""
                    processed_links.append({
                        "ep_num": ep_num,
                        "end_ep_num": end_ep_num,
                        "title_label": title_label,
                        "stream_url": stream_url,
                        "file_name": ep_item["file_name"],
                    })
                    skipped_duplicates += 1
                    continue
                elif dup_info and dup_info.get("is_upgrade"):
                    old_mid = dup_info["old_message_id"]
                    try:
                        await client.delete_messages(config.BIN_CHANNEL_ID, old_mid)
                    except Exception as del_err:
                        logger.warning(f"Could not delete old duplicate episode message {old_mid}: {del_err}")
                    forwarded = await safe_copy_message(
                        raw_msg,
                        config.BIN_CHANNEL_ID,
                        status_msg=group_status_msg,
                        ep_info=f"at episode {idx}/{total_eps}"
                    )
                    replace_tracked_file(
                        old_mid,
                        forwarded.id,
                        ep_item["file_name"],
                        parsed=ep_item["parsed"],
                        file_size_str=ep_item["file_size_str"]
                    )
                    upgraded_count += 1
                else:
                    # Post copy to bin channel without "Forwarded from" header (with auto-FloodWait retry)
                    forwarded = await safe_copy_message(
                        raw_msg,
                        config.BIN_CHANNEL_ID,
                        status_msg=group_status_msg,
                        ep_info=f"at episode {idx}/{total_eps}"
                    )
                    record_indexed_file(
                        forwarded.id,
                        ep_item["file_name"],
                        parsed=ep_item["parsed"],
                        file_size_str=ep_item["file_size_str"]
                    )

                token = generate_stream_token(forwarded.id)
                stream_url = f"{config.SERVER_URL}/watch/{token}"

                ep_num = ep_item["parsed"]["episode"] or idx
                end_ep_num = ep_item["parsed"].get("end_episode")
                ep_title = ep_item["parsed"]["episode_title"]
                title_label = f" — {ep_title}" if ep_title else ""

                processed_links.append({
                    "ep_num": ep_num,
                    "end_ep_num": end_ep_num,
                    "title_label": title_label,
                    "stream_url": stream_url,
                    "file_name": ep_item["file_name"],
                })

                # Throttled live progress update (at most every 3.5s or final episode)
                now = time.time()
                if (now - last_status_edit >= 3.5) or idx == total_eps:
                    percent = int((idx / total_eps) * 100)
                    bar_filled = percent // 10
                    bar = "█" * bar_filled + "░" * (10 - bar_filled)
                    remaining = total_eps - idx
                    group_status_msg = await safe_update_status(
                        client, user_id, group_status_msg,
                        f"⏳ **Storing & Indexing Episodes**\n\n"
                        f"📊 Progress: **{idx} / {total_eps}** ({remaining} remaining)\n"
                        f"`[{bar}] {percent}%`\n\n"
                        f"📁 Current: `{ep_item['file_name']}`",
                        reply_markup=refresh_btn
                    )
                    last_status_edit = now

                # Pause to guarantee Telegram timestamp order in channel and respect rate limits
                await asyncio.sleep(0.4)
            except Exception as e:
                logger.error(f"Error forwarding episode {idx}: {e}")

        if not processed_links:
            await safe_update_status(
                client, user_id, group_status_msg,
                f"⚠️ **No episodes were successfully indexed for {show_title} — Season {season}.**\nPlease try forwarding them again."
            )
            continue

        # Quick TMDB Audit for this Show & Season
        audit_note = ""
        try:
            from server.tmdb_auditor import search_tmdb_tv, get_tmdb_tv_details, format_episode_ranges
            import aiohttp
            async with aiohttp.ClientSession() as s:
                tv_match = await search_tmdb_tv(s, show_title)
                if tv_match and tv_match.get("id"):
                    details = await get_tmdb_tv_details(s, tv_match["id"])
                    if details and "seasons" in details:
                        s_match = next((x for x in details["seasons"] if x.get("season_number") == season), None)
                        if s_match:
                            expected_count = s_match.get("episode_count", 0)
                            if expected_count > 0:
                                if len(processed_links) >= expected_count:
                                    audit_note = f"✅ **TMDB Check: Complete Season ({len(processed_links)}/{expected_count} Episodes)**\n"
                                else:
                                    up_nums = set([p["ep_num"] for p in processed_links])
                                    missing = [n for n in range(1, expected_count + 1) if n not in up_nums]
                                    m_str = format_episode_ranges(missing)
                                    audit_note = f"⚠️ **TMDB Check: Incomplete ({len(processed_links)}/{expected_count} Episodes • Missing: {m_str})**\n"
        except Exception:
            pass

        # 3. BUILD CLEAN 1-TAP COPY OUTPUT (50 links per message)
        first_stream = processed_links[0]["stream_url"] if processed_links else ""
        buttons = [
            [InlineKeyboardButton("▶️ Test Stream (Player)", url=first_stream)],
            [InlineKeyboardButton("📱 View Library (Admin WebApp)", web_app=WebAppInfo(url=f"{config.SERVER_URL}/library?admin_key={config.ADMIN_SECRET}"))],
        ]

        chunk_size = 35
        total_chunks = (len(processed_links) + chunk_size - 1) // chunk_size

        for c_idx in range(total_chunks):
            start_i = c_idx * chunk_size
            end_i = min(start_i + chunk_size, len(processed_links))
            chunk_eps = processed_links[start_i:end_i]

            start_ep_num = chunk_eps[0]["ep_num"]
            end_ep_num = chunk_eps[-1].get("end_ep_num") or chunk_eps[-1]["ep_num"]
            ep_range = f"Ep {start_ep_num:02d} – {end_ep_num:02d}"

            part_label = f" (Part {c_idx + 1}/{total_chunks} • {ep_range})" if total_chunks > 1 else ""
            dup_note = f"⏭️ **Skipped {skipped_duplicates} duplicate episode(s) already in library.**\n" if skipped_duplicates else ""
            upgrade_note = f"✨ **Upgraded {upgraded_count} episode(s) to higher quality!**\n" if upgraded_count else ""
            header = (
                f"📺 **{show_title} — Season {season}**{part_label}\n"
                f"⚡ **{len(processed_links)} Episodes Indexed & Sorted!**\n"
                f"{dup_note}{upgrade_note}{audit_note}"
                f"📋 **Tap Code Box Below to Copy All Links (1-Tap Copy):**\n"
            )

            lines = []
            for ep in chunk_eps:
                if ep.get("end_ep_num"):
                    ep_tag = f"E{ep['ep_num']:02d}-E{ep['end_ep_num']:02d}"
                else:
                    ep_tag = f"E{ep['ep_num']:02d}"
                title_part = f" ({ep['title_label'].lstrip(' — ')})" if ep['title_label'] else ""
                lines.append(f"{ep_tag}{title_part}: {ep['stream_url']}")

            code_block = "\n".join(lines)
            body_text = f"{header}```\n{code_block}\n```"

            reply_markup = InlineKeyboardMarkup(buttons) if c_idx == 0 else None
            target_msg = group_status_msg if c_idx == 0 else None
            group_status_msg = await safe_update_status(client, user_id, target_msg, body_text, reply_markup=reply_markup)

        try:
            from server.tmdb_auditor import recheck_single_series_audit
            recheck_single_series_audit(show_title)
        except Exception:
            pass


def register_handlers(app: Client):
    """Registers all Telegram bot command and message handlers."""

    # Start background queue heartbeat watchdog so batches never stall or freeze
    async def batch_watchdog():
        while True:
            try:
                await asyncio.sleep(8.0)
                now = time.time()
                for uid, buf in list(_batch_buffers.items()):
                    last_rcv = buf.get("last_received_time", 0.0)
                    items = buf.get("items", [])
                    if items and (now - last_rcv >= 15.0):
                        proc_lock = get_processing_lock(uid)
                        if not proc_lock.locked():
                            logger.info(f"[Watchdog] Auto-flushing idle batch for user {uid} ({len(items)} items)")
                            asyncio.create_task(flush_batch(app, uid))
            except asyncio.CancelledError:
                break
            except Exception as w_err:
                logger.debug(f"Watchdog notice: {w_err}")

    try:
        asyncio.create_task(batch_watchdog())
    except Exception:
        pass

    @app.on_message(filters.command(["start", "menu"]) & filters.private)
    async def start_handler(client: Client, message: Message):
        if not is_authorized(message.from_user.id):
            logger.warning(f"SECURITY: Unauthorized /start by user {message.from_user.id} (@{message.from_user.username or 'none'})")
            await message.reply_text("⛔ **Access Denied.**\nThis streaming bot is strictly restricted to FilmHouse Administrators.")
            return

        welcome_text = (
            "🎬 **FilmHouse Stream Engine Dashboard**\n\n"
            "Forward any **Movie** or **TV Series batch** here to instantly generate:\n"
            "• ⚡ High-Speed HTTP 206 Direct Stream URLs\n"
            "• 📁 Ordered Backup in your Private Bin Channel\n"
            "• 📺 Smart Episode Title Extraction & Numerical Sorting\n\n"
            "Select an option below or forward video files directly:"
        )
        await message.reply_text(welcome_text, reply_markup=get_main_menu_keyboard())

    @app.on_message(filters.command("help") & filters.private)
    async def help_command_handler(client: Client, message: Message):
        if not is_authorized(message.from_user.id):
            return
        help_text = (
            "🌟 **FilmHouse Stream Bot Master Guide:**\n\n"
            "🎬 **1. Movies:**\n"
            "• Forward single movie file → receive instant stream & Blogger links.\n"
            "• Forward 2 qualities (1080p and 720p) → automatically groups as a **Multi-Quality Movie Card**.\n\n"
            "📺 **2. TV Series:**\n"
            "• Select up to 60 episodes and forward all together.\n"
            "• Bot buffers, numerically sorts strictly Ep 1 → Ep 60.\n"
            "• Delivers a clean continuous Option A message with all links ready to copy.\n\n"
            "🌟 **3. Golden Naming Format:**\n"
            "• Movies: `Movie.Title.Year.1080p.mkv`\n"
            "• Series: `Series.Title.S01E01.720p.mkv`\n\n"
            "❌ **4. Cancelling:**\n"
            "• Send `/cancel` or tap `[❌ Cancel Batch]` anytime to abort a batch.\n\n"
            "🔍 **5. Library & Series Audit:**\n"
            "• Send `/library` or `/app` to open the WebApp library.\n"
            "• Send `/audit` or `/checkepisodes` to list all series with only 1 episode uploaded.\n\n"
            "📡 **6. Auto Catalog Matching:**\n"
            "• Run `/scanlibrary` in your Admin Bot to automatically link all stored files to your website!"
        )
        await message.reply_text(help_text, reply_markup=get_main_menu_keyboard())

    @app.on_message(filters.command("status") & filters.private)
    async def status_command_handler(client: Client, message: Message):
        if not is_authorized(message.from_user.id):
            return
        tracked = get_tracked_files()
        status_text = (
            "⚙️ **System & Stream Health:**\n\n"
            f"• **Streaming Server:** 🟢 Online (Port {config.PORT})\n"
            f"• **Public URL:** `{config.SERVER_URL}`\n"
            f"• **Bin Channel:** `{config.BIN_CHANNEL_ID}`\n"
            f"• **Tracked Video Files:** {len(tracked)} items\n"
            f"• **MTProto Crypto:** ⚡ High-Speed C-Accelerated (`tgcrypto`)"
        )
        await message.reply_text(status_text, reply_markup=get_main_menu_keyboard())

    @app.on_message(filters.command(["clear_bin", "manage", "dedupe", "deduplicate"]) & filters.private)
    async def clear_bin_command_handler(client: Client, message: Message):
        """Triggers the interactive Bin Storage Manager."""
        if not is_authorized(message.from_user.id):
            return
        await send_bin_manager_menu(message)

    @app.on_message(filters.command(["purge_nameless", "deletenameless"]) & filters.private)
    async def purge_nameless_command(client: Client, message: Message):
        """Interactive command to find and purge all nameless/dot-prefixed files."""
        if not is_authorized(message.from_user.id):
            return
        nameless = get_nameless_records()
        if not nameless:
            await message.reply_text("✅ **No nameless or corrupted files found!**\nAll tracked files in your storage ledger have valid titles.")
            return

        preview_lines = []
        for r in nameless[:10]:
            fn = r.get("original_filename") or r.get("file_name") or f"ID {r.get('message_id')}"
            preview_lines.append(f"• `{fn}`")
        preview_text = "\n".join(preview_lines)
        more_text = f"\n_...and {len(nameless) - 10} more files_" if len(nameless) > 10 else ""

        text = (
            f"⚠️ **Found {len(nameless)} Nameless / Dot-Prefixed Files:**\n\n"
            f"{preview_text}{more_text}\n\n"
            "These files have no show title (e.g. `.S01E11.mkv`, `Episode.15.S01E15`).\n"
            "Permanently delete them from your Storage Channel and database so you can re-forward them properly named?"
        )
        buttons = [
            [InlineKeyboardButton(f"🔴 Delete All {len(nameless)} Nameless Files", callback_data="bin_del_nameless_exec")],
            [InlineKeyboardButton("🟢 Cancel", callback_data="bin_manage")],
        ]
        await message.reply_text(text, reply_markup=InlineKeyboardMarkup(buttons))

    @app.on_message(filters.command(["library", "app"]) & filters.private)
    async def library_command_handler(client: Client, message: Message):
        """Opens the FilmHouse Media Library Mini App."""
        if not is_authorized(message.from_user.id):
            return
        web_app_url = f"{config.SERVER_URL}/library?admin_key={config.ADMIN_SECRET}"
        browser_url = f"{config.SERVER_URL}/library?admin_key={config.ADMIN_SECRET}"
        buttons = [
            [InlineKeyboardButton("📱 Open Media Library (WebApp)", web_app=WebAppInfo(url=web_app_url))],
            [InlineKeyboardButton("🌐 Open in Web Browser", url=browser_url)],
        ]
        await message.reply_text(
            "📚 **FilmHouse Media Library**\n\n"
            "Browse, search, stream, and manage all your indexed movies and series directly inside Telegram:",
            reply_markup=InlineKeyboardMarkup(buttons)
        )

    @app.on_message(filters.command("cancel") & filters.private)
    async def cancel_command_handler(client: Client, message: Message):
        """Cancels any ongoing batch buffer or pending title request immediately."""
        user_id = message.from_user.id
        if not is_authorized(user_id):
            return

        lock = get_user_lock(user_id)
        async with lock:
            _cancelled_users.add(user_id)
            buf = _batch_buffers.pop(user_id, None)
            if buf and buf.get("task"):
                buf["task"].cancel()
            _pending_title_batches.pop(user_id, None)

        await message.reply_text("🛑 **Current batch cancelled.**\nYou can start fresh whenever you're ready.")

    @app.on_message(filters.command(["audit", "checkepisodes", "single_episodes", "synctmdb"]) & filters.private)
    async def audit_episodes_command_handler(client: Client, message: Message):
        """Audits all series in the library to identify incomplete series, gaps, and single-episode titles using TMDB."""
        if not is_authorized(message.from_user.id):
            return

        is_sync = "synctmdb" in (message.text or "")
        status_msg = await message.reply_text("🔍 **Auditing Library with TMDB...**\nCross-checking episode completeness and detecting missing episodes.")

        try:
            from server.tmdb_auditor import run_series_completeness_audit, load_cached_audit
            if is_sync:
                audit_data = await run_series_completeness_audit(force_tmdb=True)
            else:
                audit_data = load_cached_audit()
                if not audit_data or audit_data.get("total_series", 0) == 0:
                    audit_data = await run_series_completeness_audit(force_tmdb=True)

            incomplete = audit_data.get("incomplete_series", [])
        except Exception as e:
            logger.error(f"Audit error: {e}", exc_info=True)
            await status_msg.edit_text(f"❌ Failed to run audit: {e}")
            return

        if not incomplete:
            await status_msg.edit_text("🎉 **Audit Complete!**\n\nAll TV series in your library have complete seasons and no missing episodes detected!")
            return

        total_count = len(incomplete)
        header = (
            f"⚠️ **Series Completeness Audit ({total_count} Incomplete Titles)**\n"
            f"Cross-checked with TMDB & local gap analysis. Use this checklist to locate and upload missing episodes:\n\n"
        )

        lines = []
        for i, s in enumerate(incomplete, 1):
            cat_icon = "🎬" if s["category"] == "kdrama" else ("🎨" if s["category"] == "anime" else "📺")
            reasons_str = "; ".join(s.get("reasons", []))
            lines.append(f"**{i}. {cat_icon} {s['title']}**\n   └ ⚠️ {reasons_str}")

        # Send in chunks under 3800 characters to adhere to Telegram limits safely
        messages_to_send = []
        current_chunk = header

        for line in lines:
            if len(current_chunk) + len(line) + 2 > 3800:
                messages_to_send.append(current_chunk)
                current_chunk = line + "\n\n"
            else:
                current_chunk += line + "\n\n"
        if current_chunk.strip():
            messages_to_send.append(current_chunk)

        # Edit status message with first chunk
        await status_msg.edit_text(messages_to_send[0])
        # Send subsequent chunks if any
        for chunk in messages_to_send[1:]:
            await message.reply_text(chunk)

    # ==========================================
    # Interactive Callback Handlers
    # ==========================================

    @app.on_callback_query(filters.regex("status_check"))
    async def status_callback(client: Client, query: CallbackQuery):
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return
        tracked = get_tracked_files()
        prog = _active_batch_progress.get(query.from_user.id)
        if prog:
            await query.answer(f"⏳ Active Batch: {prog['done']}/{prog['total']} | Library: {len(tracked)} files", show_alert=True)
        else:
            await query.answer(f"✅ Idle (0 pending) | Library: {len(tracked)} files indexed.", show_alert=True)

    @app.on_callback_query(filters.regex("menu_main"))
    async def menu_main_callback(client: Client, query: CallbackQuery):
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return
        welcome_text = (
            "🎬 **FilmHouse Stream Engine Dashboard**\n\n"
            "Forward any **Movie** or **TV Series batch** here to instantly generate:\n"
            "• ⚡ High-Speed HTTP 206 Direct Stream URLs\n"
            "• 📁 Ordered Backup in your Private Bin Channel\n"
            "• 📺 Smart Episode Title Extraction & Numerical Sorting"
        )
        await query.message.edit_text(welcome_text, reply_markup=get_main_menu_keyboard())

    @app.on_callback_query(filters.regex("help_menu"))
    async def help_menu_callback(client: Client, query: CallbackQuery):
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return
        help_text = (
            "🌟 **FilmHouse Stream Bot Master Guide:**\n\n"
            "🎬 **1. Movies:**\n"
            "• Forward single movie file → receive instant stream & Blogger links.\n"
            "• Forward 2 qualities (1080p and 720p) → automatically groups as a **Multi-Quality Movie Card**.\n\n"
            "📺 **2. TV Series:**\n"
            "• Select up to 60 episodes and forward all together.\n"
            "• Bot buffers, numerically sorts strictly Ep 1 → Ep 60.\n"
            "• Delivers a clean continuous Option A message with all links ready to copy.\n\n"
            "🌟 **3. Golden Naming Format:**\n"
            "• Movies: `Movie.Title.Year.1080p.mkv`\n"
            "• Series: `Series.Title.S01E01.720p.mkv`\n\n"
            "❌ **4. Cancelling:**\n"
            "• Send `/cancel` or tap `[❌ Cancel Batch]` anytime to abort a batch.\n\n"
            "🔍 **5. Library & Series Audit:**\n"
            "• Send `/library` or `/app` to open the WebApp library.\n"
            "• Send `/audit` or `/checkepisodes` to list all series with only 1 episode uploaded.\n\n"
            "📡 **6. Auto Catalog Matching:**\n"
            "• Run `/scanlibrary` in your Admin Bot to automatically link all stored files to your website!"
        )
        buttons = [[InlineKeyboardButton("🔙 Back to Main Menu", callback_data="menu_main")]]
        await query.message.edit_text(help_text, reply_markup=InlineKeyboardMarkup(buttons))

    @app.on_callback_query(filters.regex("bin_manage"))
    async def bin_manage_callback(client: Client, query: CallbackQuery):
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return
        await send_bin_manager_menu(query.message, edit=True)

    @app.on_callback_query(filters.regex("bin_del_recent"))
    async def bin_del_recent_callback(client: Client, query: CallbackQuery):
        """Deletes the last 25 test uploads."""
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return
        tracked = get_tracked_files(limit=25)
        if not tracked:
            await query.answer("No tracked files found to delete.", show_alert=True)
            return

        ids = [item["message_id"] for item in tracked]
        try:
            await client.delete_messages(config.BIN_CHANNEL_ID, ids)
            remove_tracked_files(ids)
            await query.answer(f"✅ Deleted {len(ids)} recent test files from storage!", show_alert=True)
            await send_bin_manager_menu(query.message, edit=True)
        except Exception as e:
            await query.answer(f"Error: {e}", show_alert=True)

    @app.on_callback_query(filters.regex("bin_del_all_confirm"))
    async def bin_del_all_confirm_callback(client: Client, query: CallbackQuery):
        """Shows danger confirmation before deleting all files."""
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return
        tracked = get_tracked_files()
        confirm_text = (
            "🚨 **CRITICAL WARNING — PERMANENT DELETION** 🚨\n\n"
            f"You are about to delete **ALL {len(tracked)} files** from your Bin Channel!\n\n"
            "⚠️ **CONSEQUENCE:** Any movie or series episode in FilmHouse that relies on these files will **STOP STREAMING PERMANENTLY**.\n\n"
            "Are you completely sure you want to proceed?"
        )
        buttons = [
            [InlineKeyboardButton("🔴 Yes, Delete Everything", callback_data="bin_del_all_exec")],
            [InlineKeyboardButton("🟢 Cancel & Keep Safe", callback_data="bin_manage")],
        ]
        await query.message.edit_text(confirm_text, reply_markup=InlineKeyboardMarkup(buttons))

    @app.on_callback_query(filters.regex("bin_del_all_exec"))
    async def bin_del_all_exec_callback(client: Client, query: CallbackQuery):
        """Executes deletion of all tracked files in batches."""
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return
        tracked = get_tracked_files()
        if not tracked:
            await query.answer("Storage is already empty.", show_alert=True)
            await send_bin_manager_menu(query.message, edit=True)
            return

        ids = [item["message_id"] for item in tracked]
        deleted_count = 0

        # Delete in chunks of 50 (Telegram limit per delete_messages call)
        for i in range(0, len(ids), 50):
            chunk = ids[i:i + 50]
            try:
                await client.delete_messages(config.BIN_CHANNEL_ID, chunk)
                deleted_count += len(chunk)
                await asyncio.sleep(0.3)
            except Exception as e:
                logger.error(f"Error deleting batch: {e}")

        remove_tracked_files(ids)
        await query.answer(f"🧹 Cleaned {deleted_count} files from storage channel!", show_alert=True)
        await send_bin_manager_menu(query.message, edit=True)

    @app.on_callback_query(filters.regex("bin_del_nameless_confirm"))
    async def bin_del_nameless_confirm_callback(client: Client, query: CallbackQuery):
        """Shows confirmation for deleting nameless / dot-prefixed files."""
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return
        nameless = get_nameless_records()
        if not nameless:
            await query.answer("✅ No nameless files found!", show_alert=True)
            return
        preview_lines = []
        for r in nameless[:10]:
            fn = r.get("original_filename") or r.get("file_name") or f"ID {r.get('message_id')}"
            preview_lines.append(f"• `{fn}`")
        preview_text = "\n".join(preview_lines)
        more_text = f"\n_...and {len(nameless) - 10} more files_" if len(nameless) > 10 else ""

        text = (
            f"⚠️ **Found {len(nameless)} Nameless / Dot-Prefixed Files:**\n\n"
            f"{preview_text}{more_text}\n\n"
            "Permanently delete these files from your Telegram storage channel and database?"
        )
        buttons = [
            [InlineKeyboardButton(f"🔴 Delete All {len(nameless)} Nameless Files", callback_data="bin_del_nameless_exec")],
            [InlineKeyboardButton("🟢 Cancel", callback_data="bin_manage")],
        ]
        await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(buttons))

    @app.on_callback_query(filters.regex("bin_del_nameless_exec"))
    async def bin_del_nameless_exec_callback(client: Client, query: CallbackQuery):
        """Executes deletion of nameless files."""
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return
        nameless = get_nameless_records()
        if not nameless:
            await query.answer("No nameless files found.", show_alert=True)
            await send_bin_manager_menu(query.message, edit=True)
            return

        ids = [item["message_id"] for item in nameless if item.get("message_id")]
        deleted_count = 0
        for i in range(0, len(ids), 50):
            chunk = ids[i:i + 50]
            try:
                await client.delete_messages(config.BIN_CHANNEL_ID, chunk)
                deleted_count += len(chunk)
                await asyncio.sleep(0.3)
            except Exception as e:
                logger.error(f"Error deleting nameless batch: {e}")

        remove_tracked_files(ids)
        try:
            from server.stream_server import invalidate_media_cache
            invalidate_media_cache()
        except Exception:
            pass

        await query.answer(f"✅ Deleted {deleted_count} nameless files!", show_alert=True)
        await query.message.edit_text(
            f"🎉 **Deleted {deleted_count} nameless files successfully!**\n\n"
            "Your database and storage channel are clean. You can now re-forward those episodes with their proper show titles.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back to Bin Manager", callback_data="bin_manage")]])
        )

    @app.on_callback_query(filters.regex("bin_clean_dupes_confirm"))
    async def bin_clean_dupes_confirm_callback(client: Client, query: CallbackQuery):
        """Shows confirmation for library deduplication."""
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return

        text = (
            "🧹 **Auto-Deduplicate Entire Library**\n\n"
            "This will scan your library and identify any duplicate episodes or movie copies.\n\n"
            "✨ **Quality Protection:** For every duplicate found, it **keeps the highest quality / largest file** "
            "and automatically cleans the redundant lower-quality copies from your database and channel.\n\n"
            "Proceed with deduplication?"
        )
        buttons = [
            [InlineKeyboardButton("🚀 Clean All Existing Duplicates", callback_data="bin_clean_dupes_exec")],
            [InlineKeyboardButton("🟢 Cancel", callback_data="bin_manage")],
        ]
        await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(buttons))

    @app.on_callback_query(filters.regex("bin_clean_dupes_exec"))
    async def bin_clean_dupes_exec_callback(client: Client, query: CallbackQuery):
        """Executes deduplication across the library."""
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return

        await query.answer("🧹 Scanning and deduplicating...", show_alert=False)
        removed_count, removed_mids = deduplicate_entire_library()

        if removed_count == 0:
            await query.message.edit_text(
                "🎉 **Your library is already 100% clean!**\n\nNo duplicate episodes or movies were found.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back to Bin Manager", callback_data="bin_manage")]])
            )
            return

        # Delete removed duplicate message IDs from Telegram channel in batches of 50
        deleted_count = 0
        for i in range(0, len(removed_mids), 50):
            chunk = removed_mids[i:i + 50]
            try:
                await client.delete_messages(config.BIN_CHANNEL_ID, chunk)
                deleted_count += len(chunk)
                await asyncio.sleep(0.3)
            except Exception as e:
                logger.error(f"Error deleting duplicate messages from channel: {e}")

        try:
            from server.stream_server import invalidate_media_cache
            invalidate_media_cache()
        except Exception:
            pass

        await query.message.edit_text(
            f"🎉 **Deduplication Complete!**\n\n"
            f"• **Duplicates Removed:** `{removed_count} redundant copies`\n"
            f"• **Channel Messages Cleaned:** `{deleted_count} messages`\n"
            f"• **Quality:** Highest-quality / largest versions preserved.\n\n"
            "Your database and streaming library are now completely deduplicated!",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back to Bin Manager", callback_data="bin_manage")]])
        )

    @app.on_callback_query(filters.regex("bin_manual_help"))
    async def bin_manual_help_callback(client: Client, query: CallbackQuery):
        """Explains how to manually clear files in Telegram channel."""
        if not is_authorized(query.from_user.id):
            await query.answer("⛔ Access Denied: Admin authorization required.", show_alert=True)
            return
        info_text = (
            "📱 **How to Clear Directly in Telegram Channel:**\n\n"
            "If you want to clear older test files that were uploaded before the bot started tracking:\n\n"
            "1. Open your **Private Bin Channel** in Telegram.\n"
            "2. Long-press any message → tap **Select**.\n"
            "3. Select all the test messages you want to remove.\n"
            "4. Tap the **Trash Can icon** (Delete) → choose **Delete for Everyone**.\n\n"
            "Telegram will erase them instantly without needing any bot command!"
        )
        buttons = [[InlineKeyboardButton("🔙 Back to Bin Manager", callback_data="bin_manage")]]
        await query.message.edit_text(info_text, reply_markup=InlineKeyboardMarkup(buttons))

    @app.on_callback_query(filters.regex("batch_flush_now"))
    async def batch_flush_now_callback(client: Client, query: CallbackQuery):
        """Immediately processes the accumulated batch without waiting for the 25s timer."""
        user_id = query.from_user.id
        if not is_authorized(user_id):
            await query.answer("⛔ Access Denied.", show_alert=True)
            return

        lock = get_user_lock(user_id)
        async with lock:
            if user_id in _batch_buffers and _batch_buffers[user_id].get("task"):
                _batch_buffers[user_id]["task"].cancel()

        await query.answer("⚡ Processing all collected items now!")
        await flush_batch(client, user_id)

    @app.on_callback_query(filters.regex("batch_refresh_now"))
    async def batch_refresh_now_callback(client: Client, query: CallbackQuery):
        """Forces an instant refresh, check, or resume of the batch queue."""
        user_id = query.from_user.id
        if not is_authorized(user_id):
            await query.answer("⛔ Access Denied.", show_alert=True)
            return

        lock = get_user_lock(user_id)
        async with lock:
            if user_id in _batch_buffers:
                buf = _batch_buffers[user_id]
                items_count = len(buf.get("items", []))
                if buf.get("task"):
                    buf["task"].cancel()
                await query.answer(f"🔄 Resuming batch ({items_count} files pending)...", show_alert=False)
                asyncio.create_task(flush_batch(client, user_id))
                return

        proc_lock = get_processing_lock(user_id)
        if proc_lock.locked():
            await query.answer("⏳ Worker is actively processing your files. Progress will update shortly!", show_alert=True)
            return

        await query.answer("✅ Queue is currently clear. Forward files to start a new batch!", show_alert=True)

    @app.on_callback_query(filters.regex("batch_cancel_now"))
    async def batch_cancel_now_callback(client: Client, query: CallbackQuery):
        """Immediately cancels and discards the accumulated batch."""
        user_id = query.from_user.id
        if not is_authorized(user_id):
            await query.answer("⛔ Access Denied.", show_alert=True)
            return

        lock = get_user_lock(user_id)
        async with lock:
            _cancelled_users.add(user_id)
            buf = _batch_buffers.pop(user_id, None)
            if buf and buf.get("task"):
                buf["task"].cancel()
            _pending_title_batches.pop(user_id, None)

        await query.answer("❌ Batch cancelled.")
        try:
            await query.message.edit_text("🛑 **Batch upload cancelled.**\nForward video files whenever you want to start a new batch.")
        except Exception:
            pass

    # ==========================================
    # Option B: Title Reply Listener for Nameless Batches
    # ==========================================

    @app.on_message(filters.text & filters.private & ~filters.command(["start", "menu", "help", "status", "clear_bin", "manage", "dedupe", "deduplicate", "purge_nameless", "deletenameless", "library", "app", "cancel", "audit", "checkepisodes", "single_episodes", "synctmdb"]))
    async def title_reply_handler(client: Client, message: Message):
        user_id = message.from_user.id
        if not is_authorized(user_id):
            return

        if user_id not in _pending_title_batches:
            return

        pending = _pending_title_batches.pop(user_id)
        items = pending["items"]
        status_msg: Message = pending["status_msg"]

        custom_text = message.text.strip()

        # Single nameless file: allow either a Movie reply ("Inception 2010") or a Series reply ("Squid Game S2E04")!
        if len(items) == 1:
            single_parsed = parse_filename(f"{custom_text}.mp4")
            it = items[0]
            ext_m = re.search(r"(\.[a-zA-Z0-9]{2,4})$", it["file_name"])
            ext_s = ext_m.group(1) if ext_m else ".mp4"
            if single_parsed.get("is_series"):
                s_num = single_parsed.get("season") or 1
                e_num = single_parsed.get("episode") or it["parsed"].get("episode") or 1
                it["parsed"].update(single_parsed)
                it["parsed"]["needs_title"] = False
                it["parsed"]["is_series"] = True
                it["parsed"]["season"] = s_num
                it["parsed"]["episode"] = e_num
                it["parsed"]["clean_name"] = f"{single_parsed['title']} S{s_num:02d}E{e_num:02d}"
                it["file_name"] = f"{'.'.join(single_parsed['title'].split())}.S{s_num:02d}E{e_num:02d}{ext_s}"
                await message.reply_text(f"✅ Set Episode: **{single_parsed['title']} — S{s_num:02d}E{e_num:02d}**!\nIndexing now...")
                await process_series_batch(client, user_id, items, status_msg)
            else:
                qual_keep = it["parsed"].get("quality") or single_parsed.get("quality")
                it["parsed"].update(single_parsed)
                it["parsed"]["needs_title"] = False
                it["parsed"]["is_series"] = False
                if qual_keep:
                    it["parsed"]["quality"] = qual_keep
                y_part = f".{single_parsed['year']}" if single_parsed.get("year") else ""
                q_part = f".{qual_keep}" if qual_keep else ""
                it["file_name"] = f"{'.'.join(single_parsed['title'].split())}{y_part}{q_part}{ext_s}"
                yr_label = f" ({single_parsed['year']})" if single_parsed.get("year") else ""
                await message.reply_text(f"✅ Set Movie: **{single_parsed['title']}{yr_label}**!\nIndexing now...")
                await process_movies_batch(client, user_id, items, status_msg)
            return

        # Multi-file batch: Parse season from the user's reply if provided (e.g., "Teach You A Lesson S2" or "Squid Game Season 1")
        custom_parsed = parse_filename(f"{custom_text}.S01E01.mkv")
        series_title = custom_parsed["title"]
        season_num = custom_parsed["season"] or 1

        # Check if user explicitly wrote "S2" or "Season 2"
        s_match = re.search(r"\b(?:[sS]|season[\s\-_]*)(\d{1,2})\b", custom_text, re.IGNORECASE)
        if s_match:
            season_num = int(s_match.group(1))

        # Update parsed metadata for all items in the batch (auto-number 1..N if generic media videos had no episode numbers!)
        has_distinct_eps = len({it["parsed"].get("episode") for it in items if it["parsed"].get("episode")}) == len(items)
        for idx_i, item in enumerate(items, 1):
            item["parsed"]["title"] = series_title
            item["parsed"]["season"] = season_num
            item["parsed"]["is_series"] = True
            item["parsed"]["needs_title"] = False
            ep_num = (item["parsed"].get("episode") if has_distinct_eps else None) or idx_i
            item["parsed"]["episode"] = ep_num
            item["parsed"]["clean_name"] = f"{series_title} S{season_num:02d}E{ep_num:02d}"
            ext_m = re.search(r"(\.[a-zA-Z0-9]{2,4})$", item["file_name"])
            ext_s = ext_m.group(1) if ext_m else ".mp4"
            item["file_name"] = f"{'.'.join(series_title.split())}.S{season_num:02d}E{ep_num:02d}{ext_s}"

        await message.reply_text(f"✅ Set Series: **{series_title} — Season {season_num}** ({len(items)} episodes)!\nForwarding to bin channel now...")
        await process_series_batch(client, user_id, items, status_msg)

    # ==========================================
    # Media Batch Listener
    # ==========================================

    @app.on_message((filters.video | filters.document) & filters.private)
    async def media_handler(client: Client, message: Message):
        user_id = message.from_user.id
        if not is_authorized(user_id):
            logger.warning(f"SECURITY: Unauthorized media upload attempt from user_id {user_id} (@{message.from_user.username or 'none'})")
            await message.reply_text("⛔ **Access Denied.**\nThis streaming bot is strictly restricted to FilmHouse Administrators.")
            return

        media = message.video or message.document
        if not media:
            return

        lock = get_user_lock(user_id)
        async with lock:
            # Initialize or retrieve user's batch buffer
            if user_id not in _batch_buffers:
                status_msg = await message.reply_text("⏳ *Receiving and preparing files...*", quote=True)
                _batch_buffers[user_id] = {
                    "items": [],
                    "task": None,
                    "status_msg": status_msg,
                    "last_received_time": time.time(),
                }
            else:
                status_msg = _batch_buffers[user_id]["status_msg"]

            try:
                raw_fn = getattr(media, "file_name", None) or ""
                ext_m = re.search(r"(\.[a-zA-Z0-9]{2,4})$", raw_fn)
                ext = ext_m.group(1) if ext_m else ".mp4"

                # 3-Layer Smart Filename & Caption Resolution:
                # 1. Real filename if present & non-generic
                # 2. Message caption fallback when media filename is missing or generic (e.g. video_1234.mp4, IMG_4821.MP4, Mixdrop.Ts)
                # 3. Prompt user for title (needs_title=True) instead of ever saving junk like "Video 14039"
                caption_title = extract_title_from_caption(message.caption or "")
                if raw_fn and not is_generic_media_filename(raw_fn):
                    file_name = raw_fn
                    parsed = parse_filename(file_name)
                elif caption_title:
                    cap_with_ext = caption_title if re.search(r"\.[a-zA-Z0-9]{2,4}$", caption_title) else f"{caption_title}{ext}"
                    parsed = parse_filename(cap_with_ext)
                    file_name = parsed.get("golden_name") or cap_with_ext
                elif raw_fn:
                    file_name = raw_fn
                    parsed = parse_filename(file_name)
                    # Force needs_title on generic junk like Mixdrop.Ts.mp4 or IMG_4821.MP4 or Video.14039.mp4
                    parsed["needs_title"] = True
                else:
                    file_name = f"media_{message.id}{ext}"
                    parsed = parse_filename(file_name)
                    parsed["needs_title"] = True
                    parsed["episode"] = None  # Never treat Telegram message.id as an episode number!

                # Infer video resolution (1080p / 720p / 480p / 4K) directly from Telegram Video stream dimensions when missing!
                if not parsed.get("quality") and getattr(message, "video", None):
                    vh = getattr(message.video, "height", 0) or 0
                    vw = getattr(message.video, "width", 0) or 0
                    max_dim = max(vw, vh)
                    min_dim = min(vw, vh)
                    if max_dim >= 3800 or min_dim >= 2000:
                        parsed["quality"] = "4K"
                    elif max_dim >= 1880 or min_dim >= 1000:
                        parsed["quality"] = "1080p"
                    elif max_dim >= 1200 or min_dim >= 680:
                        parsed["quality"] = "720p"
                    elif max_dim >= 800 or min_dim >= 460:
                        parsed["quality"] = "480p"

                file_size = getattr(media, "file_size", 0)
                file_size_str = format_bytes(file_size)

                item_data = {
                    "msg": message,
                    "file_name": file_name,
                    "file_size": file_size,
                    "file_size_str": file_size_str,
                    "parsed": parsed,
                }

                _batch_buffers[user_id]["items"].append(item_data)
                _batch_buffers[user_id]["last_received_time"] = time.time()
                count = len(_batch_buffers[user_id]["items"])

                btn = InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton(f"⚡ Process All ({count}) Now", callback_data="batch_flush_now"),
                        InlineKeyboardButton("🔄 Refresh Queue", callback_data="batch_refresh_now"),
                    ],
                    [InlineKeyboardButton("❌ Cancel Batch", callback_data="batch_cancel_now")],
                ])

                now = time.time()
                last_edit = _batch_buffers[user_id].get("last_status_edit", 0.0)
                # Throttled status updates (at most every 3.5s or on key milestones to prevent Telegram edit limits)
                if count == 1 or (now - last_edit >= 3.5) or (count % 5 == 0):
                    _batch_buffers[user_id]["last_status_edit"] = now
                    if count > 1:
                        status_text = (
                            f"📥 **Batch Buffer: {count} files collected!**\n\n"
                            f"💡 *Keep forwarding files (movies or series supported).*\n"
                            f"⏳ Auto-processing will begin 12s after last file arrives..."
                        )
                    else:
                        status_text = (
                            f"📥 **Batch Buffer: 1 file collected!**\n\n"
                            f"📁 `{file_name}`\n\n"
                            f"💡 *Forward more files, or tap below to process now:*"
                        )
                    new_status = await safe_update_status(client, user_id, status_msg, status_text, reply_markup=btn)
                    if new_status:
                        _batch_buffers[user_id]["status_msg"] = new_status
                        status_msg = new_status

                # Debounce timer: wait 12.0 seconds after last forwarded message arrives
                if _batch_buffers[user_id]["task"]:
                    _batch_buffers[user_id]["task"].cancel()

                async def delayed_flush():
                    await asyncio.sleep(12.0)
                    await flush_batch(client, user_id)

                _batch_buffers[user_id]["task"] = asyncio.create_task(delayed_flush())

            except Exception as e:
                logger.error(f"Error handling media: {e}", exc_info=True)
                await message.reply_text(f"❌ **Error indexing file:** `{str(e)}`")


async def send_bin_manager_menu(message: Message, edit: bool = False):
    """Renders the Bin Storage Manager with safety warnings and options."""
    tracked = get_tracked_files()
    count = len(tracked)

    menu_text = (
        "🧹 **Bin Channel Storage Manager**\n\n"
        "⚠️ **SAFETY WARNING:**\n"
        "Deleting video files from your storage channel will **permanently break** the streaming links for those files in FilmHouse.\n\n"
        f"📊 **Tracked Video Files:** `{count} files`\n\n"
        "Select an option below:"
    )

    buttons = [
        [InlineKeyboardButton("🧹 Deduplicate Library (Clean Existing)", callback_data="bin_clean_dupes_confirm")],
        [InlineKeyboardButton("🗑️ Purge Nameless Files (.S01E...)", callback_data="bin_del_nameless_confirm")],
        [InlineKeyboardButton(f"🗑️ Delete Last 25 Test Files", callback_data="bin_del_recent")],
        [InlineKeyboardButton("⚠️ Empty All Test Files (Danger)", callback_data="bin_del_all_confirm")],
        [InlineKeyboardButton("📱 Clear Directly in Telegram", callback_data="bin_manual_help")],
        [InlineKeyboardButton("🔙 Back to Main Menu", callback_data="menu_main")],
    ]
    markup = InlineKeyboardMarkup(buttons)

    if edit:
        await message.edit_text(menu_text, reply_markup=markup)
    else:
        await message.reply_text(menu_text, reply_markup=markup)
