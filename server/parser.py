import os
import json
import re
import threading
from pathlib import Path
from typing import Dict, Any, Optional

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUSTOM_MERGES_FILE = DATA_DIR / "custom_merges.json"
_custom_merges_lock = threading.RLock()
_custom_merges_cache: Optional[Dict[str, Dict[str, Any]]] = None
_custom_merges_mtime: float = -1.0


def normalize_merge_key(title: str) -> str:
    """Normalizes a title into a punctuation-free lowercase key for auto-merge lookups."""
    s = re.sub(r"['’`]", "", str(title or "").lower())
    s = s.replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def load_custom_merges() -> Dict[str, Dict[str, Any]]:
    """Loads persistent user-defined folder merge rules from data/custom_merges.json (mtime cached)."""
    global _custom_merges_cache, _custom_merges_mtime
    with _custom_merges_lock:
        try:
            mtime = CUSTOM_MERGES_FILE.stat().st_mtime if CUSTOM_MERGES_FILE.exists() else 0.0
        except OSError:
            mtime = 0.0
        if _custom_merges_cache is not None and mtime == _custom_merges_mtime:
            return _custom_merges_cache
        data: Dict[str, Dict[str, Any]] = {}
        if CUSTOM_MERGES_FILE.exists():
            try:
                with open(CUSTOM_MERGES_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        data = loaded
            except Exception:
                data = {}
        _custom_merges_cache = data
        _custom_merges_mtime = mtime
        return _custom_merges_cache


def save_custom_merge(
    old_titles: list,
    target_title: str,
    is_series: bool,
    category: Optional[str] = None,
    year: Optional[int] = None,
) -> None:
    """Persists auto-merge alias rules so future uploads with any of old_titles land in target_title."""
    global _custom_merges_cache, _custom_merges_mtime
    target_clean = str(target_title or "").strip()
    if not target_clean:
        return
    with _custom_merges_lock:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        merges = dict(load_custom_merges())
        rule: Dict[str, Any] = {
            "title": target_clean,
            "is_series": bool(is_series),
        }
        if category:
            rule["category"] = str(category).strip().lower()
        if year is not None:
            rule["year"] = year

        all_sources = list(old_titles or []) + [target_clean]
        for t in all_sources:
            k = normalize_merge_key(t)
            if k:
                merges[k] = dict(rule)

        tmp_path = CUSTOM_MERGES_FILE.with_suffix(".json.tmp")
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(merges, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, CUSTOM_MERGES_FILE)
        _custom_merges_cache = merges
        try:
            _custom_merges_mtime = CUSTOM_MERGES_FILE.stat().st_mtime
        except OSError:
            _custom_merges_mtime = 0.0


# Common garbage tags to strip from titles
CLEANUP_TAGS = [
    r"@[\w\d_\-\.]+",  # Telegram handles like @pharaohsofm
    r"\b(?:2160p|1440p|1080p|720p|576p|540p|480p)[\s\.\-_]+web\b",
    r"\b(2160p|4k|1440p|1080p|1080i|720p|576p|540p|480p|360p|240p|bd1080p|bd720p|bd480p)\b",
    r"\b(uhd|fhd|hd|sd|hq)\b",
    r"\b(hd-in|hd_in|hdin|hd-tc|hdtc|hd-cam|hdcam|hd-ts|hdts|hdtv|hdrip)\b",
    r"\b(blu[\s\-_]?ray|web[\s\-_]?dl|web[\s\-_]?rip|web[\s\-_]?hd|web-d|dvd[\s\-_]?rip|brrip|bdrip|camrip|dvd|dl|bd)\b",
    r"\bweb(?=[\s\.\-_]+(?:x264|x265|h264|h265|hevc|avc|10bit|8bit|aac|ac3|ddp|dts|eac3|nf|amzn|dsnp)\b)",
    r"\b(x264|x265|h264|h265|264|265|hevc|avc|10bit|8bit|hdr|hdr10|hdr10\+|dovi|dv)\b",
    r"\b(aac|ac3|dts|dtshd|eac3|mp3|flac|ddp5\.1|dd5\.1|ddp|dd|truehd|atmos)\b",
    r"\b(2ch|2\.0ch|2\.1ch|5\.1ch|6ch|8ch|stereo|mono|ch)\b",
    r"\b(dd5[\.\s]?1|ddp5[\.\s]?1|dd\+?5[\.\s]?1|dts[\.\s]?hd|true[\.\s]?5[\.\s]?1|5[\.\s]?1|7[\.\s]?1)\b",
    r"\b(nf|amzn|dsnp|dplus|hulu|atvp|max|stan|zee5|hotstar)\b",  # Streamer tags
    r"\b(yts|rarbg|psa|pahe|galaxytv|galaxyrg|tgx|cinevood|katmoviehd|mkvcinemas|nk|yomoviecenter|nextgentv|legnafiles)\b",
    r"\b(esub|esubs|multisubs|multi-sub|multi audio|dual audio|dual|dubbed|subbed|eng[\s\-_]*dub|eng[\s\-_]*sub|msub|msubs)\b",
    r"(?:2160p|1440p|1080p|720p|576p|540p|480p)[\s\._\-]+(?:sub|dub)\b",
    r"\b(hindi|hin|telugu|tamil|malayalam|kannada|kor|jap|japanese|korean|mandarin|org)\b",
    r"\b(repack|proper|remastered|unrated|imax|complete)\b",
    r"\b\d+(\.\d+)?\s*(mb|gb)\b",  # File sizes like 800mb, 1.4gb
    r"\b(iq|iqiyi)\b",  # iQIYI streaming platform tag
    r"\b(fi|fil|filmh|filmho|filmhou|filmhous|filmhouse|filmhousemain|telefilm|telegram|stream|mkv_source|source|mp4|mkv|avi|webm)\b",
    r"\b(full movie)\b",  # Trailing descriptor words
    r"\[.*?\]",  # Bracketed group names like [TGx]
    r"\{.*?\}",  # Curly-braced rip editions like {EDITION UNCUT}
    r"\(.*?\b(1080p|720p|540p|480p|bluray|web)\b.*?\)",
]

# Words that should NEVER be considered episode titles on their own
GARBAGE_EPISODE_WORDS = {
    "hd", "in", "hd in", "hd-in", "sd", "hq", "uhd", "fhd", "4k", "720p", "1080p", "480p",
    "web", "web dl", "webdl", "web rip", "webrip", "bluray", "hdtv", "dvdrip", "brrip",
    "x264", "x265", "hevc", "h264", "h265", "aac", "ac3", "dts", "ddp", "atmos", "truehd",
    "hindi", "eng", "english", "dual", "dual audio", "esub", "esubs", "sub", "dub", "dubbed",
    "filmhouse", "filmh", "stream", "telefilm", "galaxy", "tgx", "psa", "pahe", "rarbg",
    "2ch", "6ch"
}

FIXIES_PHRASES = (
    "remote and the barcode", "robot and friction", "pen and noliks cube", "refrigerator and the airbag",
    "oven and the magnifying glass", "paper and the knots", "microphone and the mixer", "music box and modelling clay",
    "magnet and the doorbell", "magic wand and the chain reaction", "magifying glass and the zipper", "lever and the microwave",
    "lie detector and tubes", "keyboard and the catapult", "globe and the disguise", "instructions and the shadow play",
    "electric kettle and the hair dryer", "flashlight and the prosthesis", "drain and the motion sensor", "and the keycard",
    "draftsmen and the internet", "compass and the washing machine", "constructor set", "combination lock and the wires",
    "cartoon and the alarm", "cell phone and the night light", "can and the piggy bank", "balloon and the batteries",
    "armor and the dog", "baby monitor", "alarm clock and the talking doll", "aquarium and the drum", "level and the camera",
    "sms and the laboratory", "chess and the stain", "invisible ink and the gramophone", "candy and the chick",
    "tideesh", "why do fixies", "who are the fixies", "what is friction", "where do fixies", "pack-o-mat",
    "dangerous place for fixies", "meet professor eugenius", "how do talking dolls", "teach their kids", "save electricity",
    "whipped cream and the kaleidoscope", "video call and the bee", "vacuum and the manipulator", "toothbrush and the antenna",
    "tools and the fixiphone", "thermometer and the pack o mat", "thermos and the electric train", "stapler and the suction cup",
    "spare part and the team", "short circuit and gps", "solar battery and the crowbar", "scale and the mirror",
    "screws and the ecotester", "different kinds of robots", "different uses for sensors", "how does a drain trap work",
    "how does a microphone work", "how does a mobile phone work", "how does a motion sensor work",
    "how does a remote work", "how does a vacuum work", "how does an alarm clock work",
    "how does a keycard work", "how does a lever work", "our world without friction",
    "what cant you put in a microwave", "hockeys our game", "my smart phone", "telephone is ringing"
)

VEGGIETALES_PHRASES = (
    "penniless princess", "lyle the kindly viking", "stnicholas", "pistachio", "wheres god when im scared",
    "sweetpeabeauty", "sillysongcountdown", "girl who became queen", "autotainment", "star of christmas",
    "toy that saved christmas", "sumo of the opera", "little joe", "rack shack and benny", "sheerluck holmes",
    "moe and the big exit", "madam blueberry", "samsons hairbrush", "lord of the beans", "josh and the big wall",
    "king george and the ducky", "great pie war", "forgive them", "are you my neighbor", "giant pickle",
    "easter carol", "snoodles tale"
)

# Patterns for Season and Episode detection
SERIES_PATTERNS = [
    # Multi-episode: S01E01-E02, S01E01-02, S01E01E02, S01E01 - E02, S01E01&02, S01E01+02, S3EP3&4
    re.compile(r"[sS](?P<season>\d{1,2})[\s\.\-_]*(?:[eE]p(?:isode)?|[eE])(?P<episode>\d{1,4})[\s\.\-_]*(?:-|to|e|ep|E|EP|&|\+)[\s\.\-_]*(?:[eE]p(?:isode)?|[eE])?(?P<end_episode>\d{1,4})", re.IGNORECASE),
    # Multi-episode Season X Episode Y-Z, Season X Ep Y-Z, Season X Episode Y & Z
    re.compile(r"[sS]eason[\s\.\-_]*(?P<season>\d{1,2})[\s\.\-_]*[eE]p(?:isode)?[\s\.\-_]*(?P<episode>\d{1,4})[\s\.\-_]*(?:-|to|&|\+)[\s\.\-_]*(?:[eE]p(?:isode)?)?[\s\.\-_]*(?P<end_episode>\d{1,4})", re.IGNORECASE),
    # 1x01-02, 01x01-02
    re.compile(r"(?P<season>\d{1,2})[xX](?P<episode>\d{1,4})[\s\.\-_]*(?:-|to|&|\+)[\s\.\-_]*(?P<end_episode>\d{1,4})"),
    # Multi-episode standalone: Episode 12-13, Ep 12-13, Ep 12 & 13, Ep 12-E13, Episode 12 to 13 (must NOT be preceded by a hyphen like danny-phantom-episode-52-53)
    re.compile(r"(?<![\-_])\b(?:[eE]p(?:isode)?|EP)[\s\.\-_]*(?P<episode>\d{1,4})[\s\.\-_]*(?:-|to|&|\+)[\s\.\-_]*(?:[eE]p(?:isode)?)?[\s\.\-_]*(?P<end_episode>\d{1,4})\b", re.IGNORECASE),
    # Anime Blu-ray batch format: e.g. "Hoshizora.E.Kakaru.Hashi.01.bd.12.S80E720.mp4"
    re.compile(r"[\s\.\-_]+(?P<episode>\d{1,3})[\s\.\-_]+bd[\s\.\-_]+\d{1,3}(?:[\s\.\-_]+[sS]\d{1,3}[eE]\d{1,4})?", re.IGNORECASE),
    # S01E02, S1E2, s01e02, S010e02, S01.E02, S01 - E02, S01_E02, S01 Episode 02, S1_Ep1, WandaVisionS1Ep5 (glued S1Ep5)
    re.compile(r"(?:^|(?<=[\s\.\-_\[\]\(\)#])|(?<=[a-zA-Z]))[sS](?P<season>\d{1,3})[\s\.\-_]*(?:[eE]p(?:isode)?|[eE])[\s\.\-_]*(?P<episode>\d{1,4})(?=[\s\.\-_\[\]\(\)]|$|\b)", re.IGNORECASE),
    # S1 - 01, S01 - 02, _S01_01_, S01-08, S1 01, S01.01 (never match release years like S01 2024)
    re.compile(r"(?:^|(?<=[\s\.\-_\[\]\(\)#]))[sS](?P<season>\d{1,2})[\s\.\-_]+(?!(?:19\d{2}|20[0-3]\d)\b)(?P<episode>\d{1,4})(?=[\s\.\-_\[\]\(\)]|$)"),
    # 1x02, 01x02
    re.compile(r"(?P<season>\d{1,2})[xX](?P<episode>\d{1,4})"),
    # Season 1 Episode 2, Season 01 Ep 2
    re.compile(r"[sS]eason[\s\.\-_]*(?P<season>\d{1,2})[\s\.\-_]*[eE]p(?:isode)?[\s\.\-_]*(?P<episode>\d{1,4})", re.IGNORECASE),
    # S01 Part 1, S1 Part 2, S0 Part 1, S01.Part1
    re.compile(r"[sS](?P<season>\d{1,2})[\s\.\-_]*(?:part|pt)[\s\.\-_]*(?P<episode>\d{1,4})", re.IGNORECASE),
    # Season 1 Part 2
    re.compile(r"[sS]eason[\s\.\-_]*(?P<season>\d{1,2})[\s\.\-_]*(?:part|pt)[\s\.\-_]*(?P<episode>\d{1,4})", re.IGNORECASE),
    # Standalone Part / Pt (assumes Season 1) ONLY when not a movie with year + rip tag
    # Spanish/Portuguese/French: T1 Episodio 01, T02 Episodio 60, T1 Ep 01, T01E02, T1 01
    re.compile(r"\b[tT](?P<season>\d{1,2})[\s\.\-_]*(?:episodio|capitulo|episode|ep|e)?[\s\.\-_]*(?P<episode>\d{1,4})\b", re.IGNORECASE),
    # Temporada 1 Episodio 02
    re.compile(r"\b[tT]emporada[\s\.\-_]*(?P<season>\d{1,2})[\s\.\-_]*(?:episodio|capitulo|episode|ep|e)?[\s\.\-_]*(?P<episode>\d{1,4})\b", re.IGNORECASE),
    # Hyphenated episode format: e.g. "danny-phantom-episode-52-53", "danny-phantom-episode-1"
    re.compile(r"[\s\.\-_]+(?:[eE]p(?:isode)?|EP)[\s\.\-_]*(?P<episode>\d{1,4})[\s\.\-_]*(?:-|to)[\s\.\-_]*(?P<end_episode>\d{1,4})\b", re.IGNORECASE),
    re.compile(r"[\s\.\-_]+(?:[eE]p(?:isode)?|EP)[\s\.\-_]*(?P<episode>\d{1,4})\b", re.IGNORECASE),
    # Anime Eng Dub/Sub episode format: e.g. "Marvel Disk Wars The Avengers - 480p Eng Dub -7 Captain Amer", "... Eng Dub 43 ..."
    re.compile(r"\b(?:eng[\s\.\-_]*dub|eng[\s\.\-_]*sub)[\s\.\-_]+-?(?P<episode>\d{1,4})\b", re.IGNORECASE),
    # Anime Dash-Episode format: e.g. "Tonari.No.Kaibutsu-kun.-.13.Bd1080p.F.mkv", "Show Name - 01"
    re.compile(r"[\s\.\-_]+-[\s\.\-_]+(?P<episode>\d{1,4})(?:[\s\.\-_]|\b)"),
    # Just Episode / Ep 01 (assumes Season 1)
    re.compile(r"\b(?:[eE]p(?:isode)?|EP)[\s\.\-_]*(?P<episode>\d{1,4})\b"),
    # Standalone E01, E02, E101, E170 (assumes Season 1) (e.g. The.Remarried.Empress.E01.720p, E017 Black Clover)
    re.compile(r"(?:^|[\s\.\-_])[eE](?P<episode>\d{1,4})(?:[\s\.\-_]|\b)"),
    # S01 Special, Season 1 Special, S1 Specials, S01 OVA
    re.compile(r"[sS](?P<season>\d{1,2})[\s\.\-_]+(?P<special>special|specials|sp|ova)\b", re.IGNORECASE),
    re.compile(r"[sS]eason[\s\.\-_]*(?P<season>\d{1,2})[\s\.\-_]+(?P<special>special|specials|sp|ova)\b", re.IGNORECASE),
]

# Pattern for bare episode names with no show name (e.g. "01", "02", "Ep 03", "Episode 4", "S01E05")
BARE_EPISODE_REGEX = re.compile(r"^[\s\.\-_]*(?:[sS]\d{1,2}[\s\.\-_]*)?(?:[eE]p(?:isode)?|EP|\d{1,4})[\s\.\-_0-9]*$", re.IGNORECASE)
# Must NOT match multi-number series titles like "12 12 12"
BARE_EPISODE_REGEX = re.compile(r"^[\s\.\-_]*(?:[sS]\d{1,2}[\s\.\-_]*)?(?:[eE]p(?:isode)?|EP|\d{1,4})[\s\.\-_]*$", re.IGNORECASE)

QUALITY_PATTERN = re.compile(r"\b(2160p|4K|1440p|1080p|720p|576p|540p|480p|360p|240p|bd1080p|bd720p|bd480p)\b", re.IGNORECASE)
YEAR_PATTERN = re.compile(r"(?:^|(?<=[\s\.\-_\(\[]))(19\d{2}|20\d{2})(?=[\s\.\-_\)\]]|$)")


def parse_filename(raw_filename: str) -> Dict[str, Any]:
    """
    Parses a media filename to automatically identify:
    - Series vs Movie
    - Season & Episode numbers
    - Quality (1080p, 720p, etc.)
    - Cleaned Title & Release Year
    """
    if not raw_filename:
        return {
            "is_series": False,
            "title": "Unknown Media",
            "season": None,
            "episode": None,
            "quality": None,
            "year": None,
            "clean_name": "Unknown Media",
        }

    # Remove file extension (.mkv, .mp4, .avi, etc.) and newlines
    name = re.sub(r"[\r\n]+", " ", raw_filename)
    name = re.sub(r"\.[a-zA-Z0-9]{2,4}$", "", name).strip()

    # 0. Evasion / Alias preprocessing
    # Strip decorative symbols/bullets used by anime channels (e.g. "๏ 01 God Eater", "720p ⌯ Dual", "™️")
    name = re.sub(r"[๏⌯★☆•●◆◇▶►❖➤⚡™®©]", " ", name)
    # Normalize copyright-evasion "€" episode markers (e.g. "[S01-€03]" -> "[S01-E03]")
    name = re.sub(r"([sS]\d{1,2}[\s\.\-_]*)€(\d{1,4})", r"\1E\2", name)
    name = re.sub(r"\[\s*€(\d{1,4})\s*\]", r" E\1 ", name)
    # Unwrap bracketed season/episode markers BEFORE stripping [Group] brackets (e.g. [E017], [S01-08], [S01- E01])
    name = re.sub(r"\[\s*([sS]\d{1,2}[\s\.\-_]*(?:[eE]p?(?:isode)?[\s\.\-_]*)?\d{1,4})\s*\]", r" \1 ", name)
    name = re.sub(r"\[\s*((?:[eE]p(?:isode)?|[eE])[\s\.\-_]*\d{1,4})\s*\]", r" \1 ", name)

    # 1917 (2019) title disambiguation
    if "1917" in name and "2019" in name:
        name = re.sub(r"^.*?2019.*?1917", "1917.2019", name, flags=re.IGNORECASE)

    # Mission: Impossible obfuscation (M0n Imp0ble, M0n Imp0bl)
    name = re.sub(r"\bm0n[\s\._-]*imp0bl?e?[\s\._-]*ghost[\s\._-]*protocol\b", "Mission.Impossible.Ghost.Protocol", name, flags=re.IGNORECASE)
    name = re.sub(r"\bm0n[\s\._-]*imp0bl?e?[\s\._-]*rogue[\s\._-]*nation\b", "Mission.Impossible.Rogue.Nation", name, flags=re.IGNORECASE)
    name = re.sub(r"\bm0n[\s\._-]*imp0bl?e?[\s\._-]*fallout\b", "Mission.Impossible.Fallout", name, flags=re.IGNORECASE)
    name = re.sub(r"\bm0n[\s\._-]*imp0bl?e?[\s\._-]*iii\b", "Mission.Impossible.III", name, flags=re.IGNORECASE)
    name = re.sub(r"\bm0n[\s\._-]*imp0bl?e?[\s\._-]*ii\b", "Mission.Impossible.II", name, flags=re.IGNORECASE)
    name = re.sub(r"\bm0n[\s\._-]*imp0bl?e?\b", "Mission.Impossible", name, flags=re.IGNORECASE)

    # Captain Underpants Tfem
    name = re.sub(r"\bcaptain[\s\._-]*underpants[\s\._-]*tfem\b", "Captain.Underpants.The.First.Epic.Movie", name, flags=re.IGNORECASE)

    # Typo: Coiony -> Colony, Constatine -> Constantine, 202o -> 2020
    name = re.sub(r"\bcoiony\b", "Colony", name, flags=re.IGNORECASE)
    name = re.sub(r"\bconstatine\b", "Constantine", name, flags=re.IGNORECASE)
    name = re.sub(r"\b(19|20)(\d)[oO]\b", r"\g<1>\g<2>0", name)
    name = re.sub(r"\b2[oO](\d{2})\b", r"20\1", name)
    name = re.sub(r"\bvoltron[\s\._\-\(]+ld\)?", "Voltron.Legendary.Defender", name, flags=re.IGNORECASE)
    name = re.sub(r"\bmarvel[\s\._-]+anime[\s\._-]+iron[\s\._-]*man\b", "Iron.Man", name, flags=re.IGNORECASE)

    # Nightborn A.K.A. Yon Lapsi -> Nightborn
    name = re.sub(r"\bnightborn[\s\._-]+a[\s\._]*k[\s\._]*a[\s\._-]+(?:yon[\s\._-]+lapsi|yön[\s\._-]+lapsi)?\b", "Nightborn", name, flags=re.IGNORECASE)

    # Strip leading bracketed release tags and channel prefixes BEFORE underscores become spaces
    name = re.sub(r"^[Ⓜm]ovie[:\s\._\-]+", "", name, flags=re.IGNORECASE)
    if "2025" in name and "blood" in name.lower() and "white" in name.lower():
        name = "2025.Blood.White.and.Blue.2022"
    # Restore "@TheEndOfTheFuckingWorldOfficial[S01E01]" where channel name WAS the show title!
    if re.search(r"@theendofthefuckingworld", raw_filename, re.IGNORECASE):
        name = re.sub(r"@theendofthefuckingworld(?:official)?", "The.End.of.the.Fucking.World.", name, flags=re.IGNORECASE)
    else:
        # Strip known single-underscore leading channel handles without eating real title words
        name = re.sub(r"^\s*@(?:movies_lux|seriesresort|hezz_series|xaglerz|cinema_villa|mm_new)[\s\._\-]*", "", name, flags=re.IGNORECASE)
        # Strip leading @handle separated by space, dot, double underscore, or bracket
        name = re.sub(r"^\s*@[a-zA-Z0-9_\-]+(?:__+|\s+|\.+|(?=\[))[\s\._\-]*", "", name)
    # Strip any remaining @channel_handle anywhere in the filename before underscores turn to spaces
    name = re.sub(r"@[\w\d_\-\.]+", " ", name)

    name = re.sub(r"^\s*(?:\[[^\]]{1,24}\][\s\._\-]*)+", "", name)
    name = re.sub(r"^\s*(?:\(\s*@?[^\)]{1,24}\s*\)[\s\._\-]*)+", "", name)
    # Strip leading "NA_" anime rip prefix (without touching Naruto / Nana / etc.)
    name = re.sub(r"^na_(?=[a-z]{2,}_)", "", name, flags=re.IGNORECASE)
    # Strip leading "Series." or "Movie." prefix (e.g. "Series.One.of.Us.Is.Lying")
    name = re.sub(r"^(?:tv[\s\._\-]+)?series[\s\._\-]+(?!of\s+unfortunate\b)", "", name, flags=re.IGNORECASE)
    name = re.sub(r"^(?:cc|ct|hw|mf|mm|ft|tg|tc|hd|wml|lcm|cs|ms|pd|lux)[\s\._\-]+(?!quiet\b|hail\b|of\s+us\b|the\b|american\b|about\b|dogs\b|eyez\b|good\b|my\b|saints\b|souls\b|star\b)", "", name, flags=re.IGNORECASE)
    name = re.sub(r"^all[\s\._\-]+(?=wandavision\b)", "", name, flags=re.IGNORECASE)
    name = re.sub(r"^ft(?=[a-z])", "", name, flags=re.IGNORECASE)

    # Strip ripper / release group tags like Filmhousemain, Pharaohsofmovies, World.Movies, Uel.Movies, Darkweb, YouthTrendx, MkvCage, YIFY
    name = re.sub(r"[\s\._-]+(?:filmhousemain|pharaohsofmovies|world[\s\._-]+movies|uel[\s\._-]+movies|darkweb|youthtrendx|youtht|blueray|mkvcage|yify|moviemania|legnascinema)\b", "", name, flags=re.IGNORECASE)
    name = re.sub(r"\bdualaudio\b", "", name, flags=re.IGNORECASE)

    # Strip leading collection index before Harry Potter (e.g. "1.Harry.Potter...", "6.Harry.Potter...")
    name = re.sub(r"^\d{1,2}[\s\._-]+(?=harry[\s\._-]+potter)", "", name, flags=re.IGNORECASE)
    name = re.sub(r"prisioner", "Prisoner", name, flags=re.IGNORECASE)

    # Strip leading "All." prefix before WandaVision
    name = re.sub(r"^all[\s\._-]+(?=wandavision)", "", name, flags=re.IGNORECASE)

    # Obfuscated & alias titles
    name = re.sub(r"m![\$s]{2}!0n[\s\._-]*imp0[\$s]{2}!bl[£e]*", "Mission.Impossible", name, flags=re.IGNORECASE)
    name = re.sub(r"t!t[@a]n![¢c]", "Titanic", name, flags=re.IGNORECASE)
    name = re.sub(r"th[£e\$]*[\s\._-]*gr[£e\$@a]*t[£e\$]*[\$s]*t*[\s\._-]*[\$s]*h0wm[@a]*n*", "The.Greatest.Showman", name, flags=re.IGNORECASE)
    name = re.sub(r"\bcowboy[\s\._-]*up[\s\._-]*tom[\s\._&-]*jerry\b", "Tom.and.Jerry.Cowboy.Up", name, flags=re.IGNORECASE)
    name = re.sub(r"\bspider[\s\._-]*man[\s\._-]*3[\s\._-]*venom\b", "Spider-Man.3", name, flags=re.IGNORECASE)

    # Classic Mr. Bean numbered episodes: "Mr.Bean.2.-.The.Return.Of.Mr.Bean" -> "Mr.Bean.S01E02.The.Return.Of.Mr.Bean"
    mr_bean_ep = re.match(r"^mr[\s\._]*bean[\s\._]+(\d{1,2})[\s\._]*-[\s\._]*(.+)$", name, re.IGNORECASE)
    if mr_bean_ep and "animated" not in name.lower():
        ep_n = int(mr_bean_ep.group(1))
        sub_t = mr_bean_ep.group(2)
        name = f"Mr.Bean.S01E{ep_n:02d}.{sub_t}"

    # Strip channel watermark signatures like "- Telegram .F." or "Telegram F"
    name = re.sub(r"[\s\._-]+telegram[\s\._-]*[a-z]?[\s\._-]+(?=[sS]\d|\d{1,3}|[eE]\d|1080|720|480|2160|\b)", ".", name, flags=re.IGNORECASE)
    name = re.sub(r"[\s\._-]+telegram[\s\._-]*[a-z]?$", "", name, flags=re.IGNORECASE)

    # Flex Cop / Flex X Cop normalization
    name = re.sub(r"\bflex[\s\._-]*cop\b", "Flex.X.Cop", name, flags=re.IGNORECASE)
    name = re.sub(r"\bflexxcop\b", "Flex.X.Cop", name, flags=re.IGNORECASE)

    # Handle leading year + separator: e.g. "2019.-.In.1917" or "2019 - 1917"
    lead_year_m = re.match(r"^(\d{4})[\s\._-]+(?:-|in)?[\s\._-]+(\d{4})\b", name, re.IGNORECASE)
    if lead_year_m:
        y_val, t_val = lead_year_m.group(1), lead_year_m.group(2)
        name = name[lead_year_m.end():].strip(" .-_")
        name = f"{t_val} {y_val} {name}".strip()

    # Normalize common letter 'o' / 'O' typos in S01E02 (e.g. So1e03 -> S01E03, S01eO3 -> S01E03)
    name = re.sub(r"\b[sS][oO](\d{1,2})", r"S0\1", name)
    name = re.sub(r"[eE][oO](\d{1,2})", r"E0\1", name)
    
    # Replace dots, underscores, and dashes with spaces for analysis
    name = re.sub(r"\s+", " ", name).strip()
    working_name = name.replace(".", " ").replace("_", " ")

    # 1. Detect Quality
    quality_match = QUALITY_PATTERN.search(working_name)
    if quality_match:
        matched_str = quality_match.group(1).lower()
        if matched_str in ("4k", "2160p"):
            quality = "4K"
        elif "1080p" in matched_str:
            quality = "1080p"
        elif "720p" in matched_str:
            quality = "720p"
        elif "480p" in matched_str:
            quality = "480p"
        else:
            quality = matched_str
    else:
        quality = None

    # 2. Detect Season & Episode
    season = None
    episode = None
    end_episode = None
    episode_title = None
    is_series = False

    for pat in SERIES_PATTERNS:
        m = pat.search(name)
        if m:
            is_series = True
            groups = m.groupdict()
            if "season" in groups and groups["season"]:
                season = int(groups["season"])
                if season == 0:
                    season = 1  # S0 with episode or part is almost always a Season 1 typo
            else:
                season = 1  # Default to Season 1 if only Episode is mentioned
            if "episode" in groups and groups["episode"]:
                episode = int(groups["episode"])
            if "special" in groups and groups["special"]:
                episode = 0
                episode_title = "Special"
            if "end_episode" in groups and groups["end_episode"]:
                end_episode = int(groups["end_episode"])
            
            # Extract subtitle / episode name after the SxxExx tag
            after_text = name[m.end():].replace(".", " ").replace("_", " ")
            for tag_pattern in CLEANUP_TAGS + [r"\bfilmhouse\b"]:
                after_text = re.sub(tag_pattern, "", after_text, flags=re.IGNORECASE)
            # Repeatedly strip trailing descriptor words like -hd, -in, -sub, -dub, etc.
            after_text = re.sub(r"[\s\.\-_]+(hd|in|sd|hq|uhd|fhd|4k|1080p|720p|480p|x264|x265|hevc|aac|ac3|hindi|eng|sub|dub|eng\s*dub|eng\s*sub|esub|tgx|galaxy|filmhouse|filmh)$", "", after_text, flags=re.IGNORECASE)
            after_text = re.sub(r"\s+", " ", after_text).strip(" -_")

            # If multi-episode, strip any remaining secondary episode marker from after_text (e.g. "E02", "-E02", "02")
            if end_episode:
                after_text = re.sub(rf"^(?:[\s\.\-_]*(?:e|ep|episode)?[\s\.\-_]*0?{end_episode}\b)", "", after_text, flags=re.IGNORECASE).strip(" -_")

            # Extract title before the season/episode marker (also strip trailing '[' or '#' from e.g. Trinkets.[S02E01] or WandaVision #S01E05)
            before_text = name[:m.start()].replace(".", " ").replace("_", " ").replace("-", " ")
            before_text = re.sub(r"[\[\(\{#]+$", "", before_text).strip()
            for tag_pattern in CLEANUP_TAGS + [r"\bfilmhouse\b"]:
                before_text = re.sub(tag_pattern, "", before_text, flags=re.IGNORECASE)
            before_text = re.sub(r"[\[\(\{#]+$", "", before_text)
            before_text = re.sub(r"\s+", " ", before_text).strip(" -_")

            # CRITICAL FIX for "Episode 1 - Show Name" or "_S01_01_Show_Name" or "KDG_E01_Show_Name" filenames:
            # If before_text is empty, bare, or release channel prefix (e.g. "kdg", "na", "ac"):
            # The real series title is in after_text!
            if (not before_text or BARE_EPISODE_REGEX.match(before_text) or before_text.lower() in ("kdg", "kdrama", "na", "ac")) and after_text:
                working_name = re.sub(r"[\s\.\-_]+(?:sub|dub|eng\s+dub|eng\s+sub)$", "", after_text, flags=re.IGNORECASE).strip(" -_")
                episode_title = None
            else:
                working_name = before_text
                # Check if after_text is pure release junk or empty
                words = after_text.lower().split()
                all_garbage = len(words) > 0 and all(w in GARBAGE_EPISODE_WORDS for w in words)
                if (
                    after_text
                    and len(after_text) > 3
                    and not re.match(r"^[\d\s\-_]+$", after_text)
                    and not all_garbage
                    and after_text.lower() not in GARBAGE_EPISODE_WORDS
                ):
                    episode_title = " ".join([w.capitalize() for w in after_text.split()])
                else:
                    episode_title = None
            break

    # 2b. Episodic detection for bare numeric filenames, End/Finale markers, and franchise series
    if not is_series:
        lower_name = name.lower()
        norm_lower_name = re.sub(r"[\._\-]+", " ", lower_name)
        has_movie_release_sig = bool(
            YEAR_PATTERN.search(name)
            and re.search(r"\b(bluray|blu-ray|bdrip|brrip|webrip|web-dl|webdl|hdrip|dvdrip|remastered|imax)\b", name, re.IGNORECASE)
        )
        # Check for Finale / End markers: e.g. "End Hotel Del Luna", "End Mr Queen", "Hotel Del Luna End"
        # NOTE: Never match "End of ..." (e.g. End of the Spear, End of Watch, End of Days)!
        end_lead_match = re.search(r"^(?:the\s+)?(?:end|finale|final\s+episode)[\s\.\-_]+(?!of\b)(.+)$", name, re.IGNORECASE)
        end_trail_match = re.search(r"^(.+?)[\s\.\-_]+(?:the\s+)?(?:end|finale|final\s+episode)(?:[\s\.\-_]+.*)?$", name, re.IGNORECASE)
        movie_end_exceptions = ("avengers end", "pirates end", "world's end", "worlds end", "dead end", "deep end", "week end", "weekend", "this is the end", "at world's end")

        if end_lead_match and not has_movie_release_sig:
            is_series = True
            season = 1
            num_m = re.search(r"\b(?:ep|episode|e)?\s*0?(\d{1,3})\b", name, re.IGNORECASE)
            episode = int(num_m.group(1)) if num_m else 999
            working_name = end_lead_match.group(1).replace(".", " ").replace("_", " ").strip()
            working_name = re.sub(r"[\s\.\-_]+0?(\d{1,3})$", "", working_name).strip()
        elif end_trail_match and not has_movie_release_sig and not any(ex in norm_lower_name for ex in movie_end_exceptions):
            is_series = True
            season = 1
            num_m = re.search(r"\b(?:ep|episode|e)?\s*0?(\d{1,3})\b", name, re.IGNORECASE)
            episode = int(num_m.group(1)) if num_m else 999
            working_name = end_trail_match.group(1).replace(".", " ").replace("_", " ").strip()
            working_name = re.sub(r"[\s\.\-_]+0?(\d{1,3})$", "", working_name).strip()
        else:
            # Check leading episode number: e.g. "08 A Killer Paradox.mkv", "10 - Undefeated Bahamut Chronicals.mkv", "13 God Eater Dual 1080p.mkv"
            lead_ep_match = re.search(r"^(?:(?:ep|episode|e)[\s\.\-_]*)?(\d{1,4})[\s\.\-_]+([a-zA-Z].+)$", name, re.IGNORECASE)
            lead_handled = False
            if lead_ep_match:
                lead_raw_num = lead_ep_match.group(1)
                lead_pot_title = lead_ep_match.group(2).replace(".", " ").replace("_", " ").strip()
                lead_low_title = lead_pot_title.lower()
                lead_has_zero = lead_raw_num.startswith("0") and len(lead_raw_num) >= 2
                lead_has_prefix = bool(re.match(r"^(?:ep|episode|e)[\s\.\-_]*\d", name, re.IGNORECASE))
                lead_has_dash = bool(re.match(r"^\s*\d{1,4}\s*-\s+[a-zA-Z]", name))
                lead_has_anime_sig = bool(
                    (
                        re.search(r"\b(dual|sub|esub|1080p|720p)\b", name, re.IGNORECASE)
                        or (len(lead_raw_num) == 2 and 10 <= int(lead_raw_num) <= 99)
                    )
                    and not YEAR_PATTERN.search(name)
                    and not has_movie_release_sig
                )
                lead_is_known_series = (
                    any(k in lead_low_title for k in (
                        "killer paradox", "my demon", "chucky", "demon", "squid game", "queen of tears",
                        "flex", "bean", "koleoso", "yoruba", "fixie", "veggie", "noobee", "sweet home",
                        "the glory", "vincenzo", "all of us are dead", "true beauty", "lovely runner",
                        "marry my husband", "business proposal", "goblin", "hotel del luna", "mr queen",
                        "hidden love", "good day to be a dog", "bahamut", "god eater", "black clover",
                        "ossan newbie"
                    ))
                    and "home sweet home" not in lead_low_title
                )
                lead_is_known_movie = any(k in lead_low_title for k in ("cloverfield lane", "years a slave", "jump street", "first dates", "meters down", "hours", "monkeys", "rounds", "underground", "mile", "guns", "dalmatians", "things i hate", "nights"))

                if (lead_has_zero or lead_has_prefix or lead_has_dash or lead_has_anime_sig or lead_is_known_series) and not lead_is_known_movie and not (1920 <= int(lead_raw_num) <= 2035):
                    is_series = True
                    season = 1
                    episode = int(lead_raw_num)
                    # Extract trailing season number if present (e.g. "13 Sweet Home 2.FilmHouse" -> Sweet Home, Season 2)
                    cleaned_lead_pot = re.sub(r"\[.*?\]", "", lead_pot_title)
                    cleaned_lead_pot = re.sub(r"\b(?:filmhouse|filmhous|filmho|filmh|fil|fi)\b", "", cleaned_lead_pot, flags=re.IGNORECASE).strip(" .-_")
                    trail_s = re.match(r"^(.+?)\s+([2-9])$", cleaned_lead_pot)
                    if trail_s:
                        working_name = trail_s.group(1).strip()
                        season = int(trail_s.group(2))
                        if working_name.lower() == "sweet home" and season == 2 and episode > 10:
                            episode -= 10
                    else:
                        working_name = re.sub(r"^\s*-\s*", "", cleaned_lead_pot or lead_pot_title).strip()
                    lead_handled = True

            if not lead_handled:
                # Universal episode detector: allows quality or format tags after the number (e.g. Flex X Cop 01 720p)
                bare_ep_match = re.search(r"^(.*?)(?:[\s\.\-_]+(?:ep|episode|part|pt|e)?[\s\.\-_]*)(\d{1,4})(?:[\s\.\-_]+(?:1080p|720p|480p|4k|2160p|bluray|webrip|web-dl|web|hdrip|hd|hevc|x264|x265|aac|ac3|hindi|eng|dual|sub|dub|filmhouse|filmh|\b).*)?$", name, re.IGNORECASE)
                if bare_ep_match:
                    pot_title = bare_ep_match.group(1).replace(".", " ").replace("_", " ").strip()
                    raw_num_str = bare_ep_match.group(2)
                    pot_num = int(raw_num_str)
                    lower_pot = pot_title.lower()
                    has_ep_keyword = bool(re.search(r"[\s\.\-_]+(?:ep|episode|e)[\s\.\-_]*\d{1,4}", name, re.IGNORECASE))
                    has_leading_zero = bool(raw_num_str.startswith("0") and len(raw_num_str) >= 2)
                    is_known_series = any(k in lower_pot for k in ("flex", "bean", "koleoso", "yoruba", "fixie", "veggie", "noobee", "chucky", "killer paradox", "my demon", "black clover", "god eater", "goblin slayer"))
                    is_known_movie = any(k in lower_pot for k in ("return of beyonce", "iron man", "spider-man", "deadpool", "avatar", "moana", "frozen", "top gun", "gladiator", "shrek", "toy story", "taken", "john wick", "quiet place", "despicable me", "inside out", "dune", "bad boys", "godzilla", "transformers", "jurassic", "mission impossible", "fast", "furious", "365 days"))

                    # Bare single digits (1..9) without 'ep' or leading zero are MOVIE SEQUELS (e.g. Return of Beyonce 1, Iron Man 2)
                    # Codec numbers (264/265) and movies with year+rip tags (BluRay/WEBRip/WEB-DL) without explicit 'ep' are NEVER episodes
                    # Numbers that are part of movie titles (e.g. "40 Dates And 40 Nights", "Room 203", "Sappho 68", "Trap 48", "The Invention of Lying 2009 720p BluRay 999MB") are NEVER episodes
                    is_codec_num = pot_num in (264, 265)
                    is_movie_with_year = bool(YEAR_PATTERN.search(name)) and not has_ep_keyword and not is_known_series
                    if has_ep_keyword or is_known_series or (
                        not has_movie_release_sig
                        and not is_movie_with_year
                        and not is_codec_num
                        and not is_known_movie
                        and (has_leading_zero or (len(raw_num_str) >= 2 and 10 <= pot_num <= 300 and not (1920 <= pot_num <= 2030)))
                    ):
                        is_series = True
                        season = 1
                        episode = pot_num
                        working_name = pot_title
                elif any(k in lower_name for k in ("flex x cop", "flexxcop", "flex cop", "mr bean", "mr. bean")):
                    is_series = True
                    season = 1
                    num_match = re.search(r"\b(\d{1,3})\b", name)
                    episode = int(num_match.group(1)) if num_match else 1
                    if "flex" in lower_name:
                        working_name = "Flex X Cop"
                    elif "bean" in lower_name:
                        working_name = "Mr. Bean"

    # 3. Detect Year
    year = None
    year_match = YEAR_PATTERN.search(working_name)
    if year_match:
        year = int(year_match.group(1))
        # For movies (non-series): The clean title is everything before the release year
        if not is_series:
            before_year = working_name[:year_match.start()].strip(" -_()[]")
            if before_year and len(before_year) >= 2:
                working_name = before_year
            else:
                working_name = re.sub(rf"\b{year}\b", "", working_name)
        else:
            working_name = re.sub(rf"\b{year}\b", "", working_name)

    # 4. Clean up Title
    clean_title = working_name
    for tag_pattern in CLEANUP_TAGS + [r"\bfilmhouse\b"]:
        clean_title = re.sub(tag_pattern, "", clean_title, flags=re.IGNORECASE)

    # Special case: 1917 (2019)
    if "1917" in raw_filename and ("2019" in raw_filename or not is_series):
        clean_title = "1917"
        year = 2019

    # Strip empty parentheses and brackets: e.g. "()", "[]"
    clean_title = re.sub(r"\(\s*\)|\[\s*\]", "", clean_title)

    # Strip trailing scene release group names (e.g. "-PlayfulDarkness", "-Galaxy", "-eng"), preserving hyphenated titles like Kick-Ass, Ant-Man, Veer-Zaara, Shang-Chi, Spider-Man, X-Men, Black-ish
    clean_title = re.sub(r"\s+-\s*(?!ish\b)[\w\d]{2,}$", "", clean_title, flags=re.IGNORECASE)
    clean_title = re.sub(r"(?<!\bKick)(?<!\bAnt)(?<!\bSpider)(?<!\bX)(?<!\bShang)(?<!\bVeer)(?<!\bMan)(?<!\bHe)(?<!\bShe)(?<!\bScooby)(?<!\bYu)(?<!\bGi)-(?!ish\b|Ass\b|Man\b|Men\b|Chi\b|Zaara\b|Thing\b|Ra\b|Doo\b|Oh\b)[\w\d]{3,}$", "", clean_title, flags=re.IGNORECASE)

    clean_title = re.sub(r"\s+", " ", clean_title).strip(" -_")

    if is_series:
        # Strip any leading or trailing End / Finale keywords (preserving "End of ...")
        clean_title = re.sub(r"^(?:the\s+)?(?:end|finale|final)\s+(?!of\b)", "", clean_title, flags=re.IGNORECASE)
        clean_title = re.sub(r"[\s\.\-_]+(?:the\s+)?(?:end|finale|final)$", "", clean_title, flags=re.IGNORECASE)
        # Universal Series Title Cleanup: strip trailing batch/part/volume tokens, release tags, and years
        for _ in range(3):
            clean_title = re.sub(r"\(\s*(part|pt|vol|volume|book|chapter)\s*\d*\s*\)", "", clean_title, flags=re.IGNORECASE)
            clean_title = re.sub(r"[\s\.\-_]+(part|pt|vol|volume|book|chapter)\s*\d*$", "", clean_title, flags=re.IGNORECASE)
            clean_title = re.sub(r"[\s\.\-_]+(kdrama|cdrama|k-drama|c-drama|tv|miniseries|mini-series|complete|full)$", "", clean_title, flags=re.IGNORECASE)
            clean_title = re.sub(r"[\s\.\-_]+\(?\d{4}\)?$", "", clean_title, flags=re.IGNORECASE)
            clean_title = clean_title.strip(" -_")

    # Check if the title is actually empty or just a bare number / episode tag
    needs_title = False
    if clean_title == "1917":
        needs_title = False
    elif not clean_title or BARE_EPISODE_REGEX.match(clean_title) or clean_title.isdigit():
        needs_title = True
        # If is_series was not caught yet (e.g. "01.mp4"), parse numeric episode
        if not is_series:
            num_match = re.search(r"\b(\d{1,3})\b", name)
            if num_match:
                is_series = True
                season = 1
                episode = int(num_match.group(1))
        clean_title = f"Episode {episode}" if episode else "Unnamed Series"
    else:
        # Title Case formatting for presentation
        clean_title = " ".join([word.capitalize() for word in clean_title.split()])

        # Common short aliases
        lower_t = clean_title.lower()
        if lower_t == "bel" and is_series:
            clean_title = "Bel-Air"
        elif lower_t in ("matchbox the", "the matchbox"):
            clean_title = "Matchbox"
        elif lower_t == "girls raised in the south":
            clean_title = "GRITS"
        elif lower_t == "hard matter":
            clean_title = "Kill Code"
        elif lower_t.startswith("nymphomaniac") and ("2" in lower_t or "ii" in lower_t):
            clean_title = "Nymphomaniac: Vol. II"
        elif lower_t in ("its okay", "it's okay"):
            clean_title = "It's Okay!"
        elif lower_t in ("kdg", "it's okay to not be okay", "its okay to not be okay"):
            clean_title = "It's Okay to Not Be Okay"
            is_series = True
        elif lower_t in ("beast of no nation", "beasts of no nation"):
            clean_title = "Beasts of No Nation"
        elif lower_t in ("crazy stupid love", "crazy, stupid, love."):
            clean_title = "Crazy, Stupid, Love."
            if not year:
                year = 2011
        elif lower_t == "1917":
            clean_title = "1917"
            year = 2019
        elif lower_t in ("better sex", "better sex filmhousemain"):
            clean_title = "Better Sex"
            if not year:
                year = 2011
        elif lower_t == "where is chioma kalu":
            clean_title = "Where Is Chioma Kalu"
            if not year:
                year = 2026
        elif lower_t == "colony":
            clean_title = "Colony"
            if not year:
                year = 2026
        elif lower_t == "nightborn":
            clean_title = "Nightborn"
            if not year:
                year = 2026
        elif lower_t in ("dont look up", "don't look up"):
            clean_title = "Don't Look Up"
            if not year:
                year = 2021
        elif lower_t == "the bfg":
            clean_title = "The BFG"
            if not year:
                year = 2016
        elif lower_t in ("sex love and goop", "sex, love & goop", "sex love goop"):
            clean_title = "Sex, Love & goop"
            is_series = True
        elif lower_t in ("wandavision", "all wandavision"):
            clean_title = "WandaVision"
            is_series = True
        elif lower_t in ("tom and jerry cowboy up", "cowboy up tomjerry", "cowboy up tom&jerry"):
            clean_title = "Tom and Jerry: Cowboy Up!"
            if not year:
                year = 2022
        elif lower_t in ("spider-man 3", "spiderman 3", "spiderman 3 venom"):
            clean_title = "Spider-Man 3"
            if not year:
                year = 2007
        elif lower_t in ("la casa de papel", "la casa de papel dualaudio"):
            clean_title = "Money Heist"
            is_series = True
        elif lower_t == "stryke" and is_series:
            clean_title = "Strike"
            is_series = True
        elif lower_t == "tales of ladybug & cat noir" or lower_t == "tales of ladybug and cat noir":
            clean_title = "Miraculous: Tales of Ladybug & Cat Noir"
            is_series = True
        elif lower_t == "stargirl" and is_series:
            clean_title = "DC's Stargirl"
            is_series = True
        elif lower_t in ("ang mutya ng section e", "the jewel of section e"):
            clean_title = "The Jewel of Section E"
            is_series = True
        elif lower_t in ("hotel transylvania 4", "hotel transylvania transformania", "hotel transylvania: transformania"):
            clean_title = "Hotel Transylvania: Transformania"
            if not year:
                year = 2022
        elif lower_t in ("ant man", "ant-man"):
            clean_title = "Ant-Man"
        elif lower_t in ("spider man brand new day", "spider-man brand new day", "spider-man: brand new day"):
            clean_title = "Spider-Man: Brand New Day"
        elif lower_t in ("the craft legacy", "the craft: legacy"):
            clean_title = "The Craft: Legacy"
        elif lower_t.startswith("2025 blood white"):
            clean_title = "2025: Blood, White & Blue"
            year = 2022
        elif lower_t == "scott vs world":
            clean_title = "Scott Pilgrim vs. the World"
            if not year:
                year = 2010
        elif lower_t.startswith("parasyte the grey"):
            clean_title = "Parasyte: The Grey"
            is_series = True
        elif lower_t.startswith("spider noir"):
            clean_title = "Spider-Noir"
            is_series = True
        elif lower_t == "euphoria us":
            clean_title = "Euphoria"
            is_series = True
        elif lower_t == "death note bd":
            clean_title = "Death Note"
            is_series = True
        elif lower_t in ("im not a robot", "i'm not a robot", "i am not a robot"):
            clean_title = "I Am Not a Robot"
            is_series = True
        elif lower_t in ("love song of illusion", "love song for illusion"):
            clean_title = "Love Song for Illusion"
            is_series = True
        elif lower_t.startswith("moon lovers scarlet heart ryeo") or lower_t == "scarlet heart ryeo":
            clean_title = "Scarlet Heart: Ryeo"
            is_series = True
        elif lower_t in ("soldierthe falcon and the winter soldier", "the falcon and the winter soldier"):
            clean_title = "The Falcon and the Winter Soldier"
            is_series = True
        elif lower_t in ("iron fist", "marvels iron fist", "marvel's iron fist"):
            clean_title = "Marvel's Iron Fist"
            is_series = True
        elif lower_t.startswith("star wars the mandalorian and grogu") or lower_t == "the mandalorian and grogu":
            clean_title = "The Mandalorian and Grogu"
            is_series = False
        elif lower_t.startswith("exit 8"):
            clean_title = "Exit 8"
            is_series = False
        elif lower_t.startswith("ternet ninja") or lower_t == "checkered ninja":
            clean_title = "Checkered Ninja"
            is_series = False
        elif lower_t in ("mission impossible", "mission: impossible"):
            clean_title = "Mission: Impossible"
            if not year:
                year = 1996
        elif lower_t in ("mission impossible ii", "mission: impossible ii", "mission impossible 2"):
            clean_title = "Mission: Impossible II"
            if not year:
                year = 2000
        elif lower_t in ("mission impossible iii", "mission: impossible iii", "mission impossible 3"):
            clean_title = "Mission: Impossible III"
            if not year:
                year = 2006
        elif lower_t in ("mission impossible ghost protocol", "mission: impossible - ghost protocol"):
            clean_title = "Mission: Impossible - Ghost Protocol"
            if not year:
                year = 2011
        elif lower_t in ("mission impossible rogue nation", "mission: impossible - rogue nation"):
            clean_title = "Mission: Impossible - Rogue Nation"
            if not year:
                year = 2015
        elif lower_t in ("mission impossible fallout", "mission: impossible - fallout"):
            clean_title = "Mission: Impossible - Fallout"
            if not year:
                year = 2018
        elif lower_t in ("captain underpants the first epic", "captain underpants the first epic movie", "captain underpants: the first epic movie", "captain underpants tfem"):
            clean_title = "Captain Underpants: The First Epic Movie"
            if not year:
                year = 2017

        # Acronyms, compound titles, and collapsed aliases
        collapsed = re.sub(r"[^a-z0-9]", "", lower_t)
        if collapsed == "utd":
            clean_title = "Under the Dome"
            is_series = True
        elif collapsed == "tvd":
            clean_title = "The Vampire Diaries"
            is_series = True
        elif collapsed == "blackish" or (collapsed == "black" and is_series and season and season > 1):
            clean_title = "Black-ish"
            is_series = True
        elif collapsed == "grownish":
            clean_title = "Grown-ish"
            is_series = True
        elif collapsed == "mixedish":
            clean_title = "Mixed-ish"
            is_series = True

        # Check The Fixies (bilingual Russian/English episodic titles)
        lower_raw = raw_filename.lower()
        norm_raw = re.sub(r"[\._\-]+", " ", lower_raw).strip()
        norm_clean = re.sub(r"['’`]", "", norm_raw)
        if (
            "fixie" in lower_t
            or "fixies" in lower_t
            or "tideesh" in lower_t
            or any(p in norm_clean for p in FIXIES_PHRASES)
            or any(p in lower_t for p in FIXIES_PHRASES)
            or (re.search(r"[\u0400-\u04FF]", raw_filename) and any(w in norm_clean for w in ("remote", "robot", "pen", "refrigerator", "oven", "paper", "microphone", "magnet", "lever", "keyboard", "globe", "flashlight", "drain", "compass", "alarm", "aquarium", "chess", "candy", "screws", "sensor", "vacuum", "tools", "thermometer", "thermos", "stapler", "battery", "mirror")))
        ):
            if not episode_title and clean_title != "The Fixies":
                episode_title = clean_title
            clean_title = "The Fixies"
            is_series = True
            if not season:
                season = 1
            if not episode:
                episode = 1

        # Check VeggieTales (franchise movies and episodes)
        elif lower_raw.startswith("veggietales") or any(p in norm_clean for p in VEGGIETALES_PHRASES) or any(p in lower_t for p in VEGGIETALES_PHRASES):
            clean_title = "VeggieTales"
            is_series = True
            if not season:
                season = 1
            if not episode:
                episode = 1

        # Strip any residual resolution, codec, season prefix/suffix, A.K.A. alt-titles, or truncated watermark tags stuck in clean_title
        clean_title = re.sub(r"\s+a[\s\.]*k[\s\.]*a[\s\.]+.*$", "", clean_title, flags=re.IGNORECASE).strip()
        clean_title = re.sub(r"^(?:[sS]\d{1,2}|[sS]eason\s*\d{1,2})\s+", "", clean_title).strip()
        clean_title = re.sub(r"^(?:tv\s+)?series\s+(?!of\s+unfortunate\b)", "", clean_title, flags=re.IGNORECASE).strip()
        clean_title = re.sub(r"\s+(?:[sS]\d{1,2}|[sS]eason\s*\d{1,2})$", "", clean_title).strip()
        clean_title = re.sub(r"\b(?:2160p|1440p|1080p|720p|576p|540p|480p|360p|240p|264|265|x264|x265|h264|h265|sub|dub|eng\s+dub|eng\s+sub)\b", "", clean_title, flags=re.IGNORECASE).strip()
        clean_title = re.sub(r"[\s\-_]+(?:telegram(?:\s+[a-z])?|fi|fil|film|filmh|filmho|filmhou|filmhous|d)$", "", clean_title, flags=re.IGNORECASE).strip()
        clean_title = re.sub(r"\b(?:marvel\s+s|marvels)\b", "Marvel's", clean_title, flags=re.IGNORECASE)
        clean_title = re.sub(r"\b(?:earth\s+s|earths)\b", "Earth's", clean_title, flags=re.IGNORECASE)
        clean_title = re.sub(r"\b(?:world\s+s|worlds)\b", "World's", clean_title, flags=re.IGNORECASE)
        clean_title = re.sub(r"\s+", " ", clean_title).strip(" -_.#[]()")
        lower_t = clean_title.lower()

        # Canonical Series Normalization (unifies truncated titles and missing apostrophes)
        norm_t = re.sub(r"['’`]", "", lower_t)
        norm_t = re.sub(r"&", "and", norm_t)
        norm_t = re.sub(r"\s+", " ", norm_t).strip()

        if norm_t.startswith("flex cop") or norm_t.startswith("flex x cop") or norm_t.startswith("flexxcop"):
            clean_title = "Flex X Cop"
            is_series = True
        elif norm_t == "arcane" or norm_t.startswith("arcane league of legends"):
            clean_title = "Arcane"
            is_series = True
        elif "ossan newbie adventurer" in norm_t:
            clean_title = "The Ossan Newbie Adventurer"
            is_series = True
        elif "undefeated bahamut" in norm_t:
            clean_title = "Undefeated Bahamut Chronicle"
            is_series = True
        elif "knights of the apocalypse" in norm_t:
            clean_title = "Four Knights of the Apocalypse"
            is_series = True
        elif "let this grieving soul retire" in norm_t:
            clean_title = "Let This Grieving Soul Retire"
            is_series = True
        elif norm_t in ("gods game", "gods games we play"):
            clean_title = "Gods' Games We Play"
            is_series = True
        elif norm_t.startswith("irregular at magic"):
            clean_title = "The Irregular at Magic High School"
            is_series = True
        elif norm_t.startswith("fog hill of five"):
            clean_title = "Fog Hill of Five Elements"
            is_series = True
        elif "marvel disk wars" in norm_t:
            clean_title = "Marvel Disk Wars: The Avengers"
            is_series = True
        elif "silver surfer" in norm_t and "animated" in norm_t:
            clean_title = "Silver Surfer: The Animated Series"
            is_series = True
        elif "hoshizora e kakaru hashi" in norm_t:
            clean_title = "A Bridge to the Starry Skies"
            is_series = True
        elif norm_t in ("lioness", "special ops lioness", "special ops: lioness"):
            clean_title = "Special Ops: Lioness"
            is_series = True
        elif norm_t in ("voltron ld", "voltron legendary defender"):
            clean_title = "Voltron: Legendary Defender"
            is_series = True
        elif norm_t.startswith("team thor"):
            clean_title = "Team Thor"
            is_series = False
            season = None
            episode = None
            if not year:
                year = 2016
        elif "x men 97" in norm_t:
            clean_title = "X-Men '97"
            is_series = True
        elif "agents of s h i e l" in norm_t or "agent of shield" in norm_t:
            if "slingshot" in norm_t:
                clean_title = "Marvel's Agents of S.H.I.E.L.D.: Slingshot"
            else:
                clean_title = "Marvel's Agents of S.H.I.E.L.D."
            is_series = True
        elif "moon girl and devil dinosaur" in norm_t:
            clean_title = "Marvel's Moon Girl and Devil Dinosaur"
            is_series = True
        elif "avengers earths mightiest heroes" in norm_t:
            clean_title = "The Avengers: Earth's Mightiest Heroes"
            is_series = True
        elif "avengers assemble" in norm_t or "avengers ultron revolution" in norm_t or "avengers secret wars" in norm_t:
            clean_title = "Marvel's Avengers Assemble"
            is_series = True
        elif "jessica jones" in norm_t and is_series:
            clean_title = "Marvel's Jessica Jones"
        elif "runaways" in norm_t and is_series:
            clean_title = "Marvel's Runaways"
        elif "guardians of the galaxy" in norm_t and is_series:
            clean_title = "Marvel's Guardians of the Galaxy"
        elif norm_t in ("marvels spider man", "marvels spider-man") and is_series:
            clean_title = "Marvel's Spider-Man"
        elif "one of us is lying" in norm_t or "on of us is lying" in norm_t or norm_t == "of us is lying":
            clean_title = "One of Us Is Lying"
            is_series = True
        elif norm_t.startswith("wandavision"):
            clean_title = "WandaVision"
            is_series = True
        elif "legend of korra" in norm_t:
            clean_title = "The Legend of Korra"
            is_series = True
        elif "casa de papel" in norm_t or "money heist" in norm_t:
            clean_title = "Money Heist"
            is_series = True
        elif "tales of ladybug" in norm_t or "miraculous" in norm_t:
            clean_title = "Miraculous: Tales of Ladybug & Cat Noir"
            is_series = True
        elif "mother of the bride" in norm_t or "mother of brides" in norm_t:
            if is_series:
                clean_title = "Mother Of The Brides"
        elif "love other than yours" in norm_t:
            clean_title = "A Love Other Than Yours"
            is_series = True
        elif "baker and the beauty" in norm_t:
            clean_title = "The Baker and the Beauty"
            is_series = True
        elif "on my block" in norm_t:
            clean_title = "On My Block"
            is_series = True
        elif norm_t in ("marvel", "ms marvel") and ("ms" in raw_filename.lower() or "ms marvel" in norm_t):
            clean_title = "Ms. Marvel"
            is_series = True
        elif norm_t in ("her fault", "all her fault"):
            clean_title = "All Her Fault"
            is_series = True
        elif norm_t in ("of us are dead", "all of us are dead"):
            clean_title = "All of Us Are Dead"
            is_series = True
        elif norm_t in ("that we loved", "all that we loved"):
            clean_title = "All That We Loved"
            is_series = True
        elif "i know what you did last summer" in norm_t and is_series:
            clean_title = "I Know What You Did Last Summer"
            is_series = True
        elif "generator rex" in norm_t:
            clean_title = "Generator Rex"
            is_series = True
        elif "end of the fucking world" in norm_t or "end of the f***ing world" in norm_t:
            clean_title = "The End of the F***ing World"
            is_series = True
        elif "trinkets" in norm_t:
            clean_title = "Trinkets"
            is_series = True
        elif "alrawabi school for girls" in norm_t:
            clean_title = "AlRawabi School for Girls"
            is_series = True
        elif norm_t.startswith("girls hostel"):
            clean_title = "Girls Hostel"
            is_series = True
        elif norm_t.startswith("georgie and mandy"):
            clean_title = "Georgie & Mandy's First Marriage"
        elif "ruthless" in norm_t:
            clean_title = "Tyler Perry's Ruthless"
        elif "sista" in norm_t:
            clean_title = "Tyler Perry's Sistas"
        elif "the oval" in norm_t or norm_t == "oval":
            clean_title = "Tyler Perry's The Oval"
        elif "zatima" in norm_t:
            clean_title = "Tyler Perry's Zatima"
        elif norm_t.startswith("all the queens men"):
            clean_title = "All The Queen's Men"
            is_series = True
        elif norm_t.startswith("maxton hall"):
            clean_title = "Maxton Hall"
            is_series = True
        elif norm_t in ("mother of the bride", "mother of the brides") and is_series:
            clean_title = "Mother Of The Brides"
        elif norm_t.startswith("love with flaws"):
            clean_title = "Love With Flaws"
            is_series = True
        elif "hotel del luna" in norm_t:
            clean_title = "Hotel Del Luna"
            is_series = True
        elif "early spring" in norm_t:
            clean_title = "The Early Spring"
            is_series = True
        elif "mystic nine" in norm_t:
            clean_title = "Mystic Nine"
            is_series = True
        elif "see you at work tomorrow" in norm_t:
            clean_title = "See You At Work Tomorrow"
            is_series = True
        elif norm_t.startswith("ghost doctor"):
            clean_title = "Ghost Doctor"
            is_series = True
        elif norm_t.startswith("embrace in the dark night"):
            clean_title = "Embrace In The Dark Night"
            is_series = True
        elif "baby sitters club" in norm_t or "babysitters club" in norm_t:
            clean_title = "The Baby-Sitters Club"
            is_series = True
        elif norm_t == "under the dome":
            clean_title = "Under the Dome"
            is_series = True
        elif "its okay to not be okay" in norm_t:
            clean_title = "It's Okay to Not Be Okay"
            is_series = True
        elif "x men the animated" in norm_t or "xmen the animated" in norm_t:
            clean_title = "X-Men: The Animated Series"
            is_series = True
        elif "zoey 102" in lower_raw or ("zoey" in norm_t and episode == 102 and year == 2023):
            clean_title = "Zoey 102"
            is_series = False
            season = None
            episode = None
            year = 2023
        elif (
            ("wing" in norm_t and ("innovat" in norm_t or "initiat" in norm_t))
            or norm_t in ("wings", "the wings", "the wings initiative", "wings initiative", "wings innovative")
        ):
            clean_title = "The Wings Initiative"
        elif norm_t.startswith("the low priest") or norm_t.startswith("low priest"):
            clean_title = "The Low Priest"
        elif norm_t.startswith("avatar aang") or norm_t.startswith("avatar the last airbender") or norm_t.startswith("the legend of aang") or "last airbender" in norm_t:
            clean_title = "Avatar: The Last Airbender"
            is_series = True
        elif norm_t == "macgyver":
            clean_title = "MacGyver"
            is_series = True
            if not year:
                year = 2016
        elif norm_t == "forever":
            clean_title = "Forever"
            is_series = True
            if not year:
                year = 2025
        elif norm_t == "love in disguise":
            clean_title = "Love in Disguise"
            is_series = True
            if not year:
                year = 2026
        elif "koleoso" in norm_t:
            clean_title = "Koleoso"
            is_series = True
            if not season:
                season = 1
        elif norm_t == "friends":
            clean_title = "Friends"
            is_series = True
            # Special handling for Friends Season 8 two-part finale ("The One Where Rachel Has a Baby", Ep 23 & 24)
            # Frequently tagged in rip packs as Friends.S0.part1 / Friends.S0.part2
            lower_raw = raw_filename.lower()
            if re.search(r"\bpart[\s\.\-_]*1\b", lower_raw) or re.search(r"part1\b", lower_raw):
                season = 8
                episode = 23
                episode_title = "The One Where Rachel Has a Baby: Part 1"
            elif re.search(r"\bpart[\s\.\-_]*2\b", lower_raw) or re.search(r"part2\b", lower_raw):
                season = 8
                episode = 24
                episode_title = "The One Where Rachel Has a Baby: Part 2"
        elif lower_t in ("the", "the series", "the chi") and is_series:
            if "chi" in raw_filename.lower():
                clean_title = "The Chi"
            else:
                clean_title = "The Vampire Diaries"
        elif "tonari no kaibutsu" in norm_t or "kaibutsu" in norm_t:
            clean_title = "Tonari no Kaibutsu-kun"
            is_series = True
            if not season:
                season = 1
        elif "adthe bible" in norm_t or "ad the bible" in norm_t or "a d the bible" in norm_t:
            clean_title = "A.D. The Bible Continues"
            is_series = True
        elif "nero the assassin" in norm_t or "néro the assassin" in lower_t:
            clean_title = "Néro The Assassin"
            is_series = True
        elif norm_t.startswith("the testaments") or norm_t in ("testament", "testaments"):
            clean_title = "The Testaments"
            is_series = True
        elif norm_t.startswith("aiyetoro"):
            clean_title = "Aiyetoro Town"
            is_series = True
        elif norm_t.startswith("anikulapo"):
            clean_title = "Aníkúlápó: Rise of the Spectre"
            is_series = True
        elif "legend of aang" in norm_t or "aang t l a" in norm_t or "aang tla" in norm_t:
            clean_title = "Avatar: The Last Airbender"
            is_series = True
        elif norm_t.startswith("noobees"):
            clean_title = "Noobees"
            is_series = True
        elif "chucky" in norm_t:
            clean_title = "Chucky"
            is_series = True
            if not season:
                s_m = re.search(r"\b[sS](\d{1,2})\b", raw_filename)
                season = int(s_m.group(1)) if s_m else 1
            if not episode:
                m = re.search(r"\b0?(\d{1,3})\b", raw_filename)
                episode = int(m.group(1)) if m else 1
        elif "killer paradox" in norm_t:
            clean_title = "A Killer Paradox"
            is_series = True
            if not season:
                season = 1
            if not episode or episode == 999:
                m = re.search(r"\b0?(\d{1,3})\b", raw_filename)
                episode = int(m.group(1)) if m else 1
        elif "my demon" in norm_t or "mydemon" in norm_t:
            clean_title = "My Demon"
            is_series = True
            if not season:
                season = 1
            if not episode or episode == 999:
                m = re.search(r"\b0?(\d{1,3})\b", raw_filename)
                episode = int(m.group(1)) if m else 1

    # Apply user-defined persistent WebApp folder merge rules (data/custom_merges.json)
    custom_override_cat = None
    if not needs_title:
        merges = load_custom_merges()
        mk = normalize_merge_key(clean_title)
        if mk in merges:
            mrule = merges[mk]
            if mrule.get("title"):
                clean_title = mrule["title"]
            if "is_series" in mrule:
                is_series = bool(mrule["is_series"])
                if is_series and not episode:
                    season = season or 1
                    episode = 1
            if mrule.get("year") and not year:
                year = mrule["year"]
            if mrule.get("category"):
                custom_override_cat = mrule["category"]

    # 5. Build Human-Readable Display Name
    if is_series:
        s_str = f"S{season:02d}" if season else "S01"
        if end_episode and episode is not None:
            e_str = f"E{episode:02d}-E{end_episode:02d}"
        else:
            e_str = f"E{episode:02d}" if episode else "E01"
        ep_sub = f" — {episode_title}" if episode_title else ""
        clean_name = f"{clean_title} {s_str}{e_str}{ep_sub}"
        if quality:
            clean_name += f" ({quality})"
    else:
        year_str = f" ({year})" if year else ""
        qual_str = f" [{quality}]" if quality else ""
        clean_name = f"{clean_title}{year_str}{qual_str}"

    category = custom_override_cat or detect_category(raw_filename, clean_title, is_series)

    result = {
        "is_series": is_series,
        "title": clean_title,
        "season": season,
        "episode": episode,
        "end_episode": end_episode,
        "episode_title": episode_title,
        "quality": quality,
        "year": year,
        "clean_name": clean_name,
        "original_filename": raw_filename,
        "needs_title": needs_title,
        "category": category,
    }
    result["golden_name"] = build_golden_filename(result, raw_filename)
    return result


def safe_int(val, default=None):
    """Safely coerces any value (string, float, int) to an int, returning default on failure."""
    if val is None:
        return default
    try:
        s = str(val).strip()
        if not s or s.lower() == "none":
            return default
        return int(float(s))
    except Exception:
        return default


def build_golden_filename(parsed: dict, original_filename: str) -> str:
    """Builds the pure Golden Dot standard filename for movies and series."""
    ext_match = re.search(r"\.([a-zA-Z0-9]{2,4})$", original_filename or "")
    ext = f".{ext_match.group(1).lower()}" if ext_match else ".mkv"

    clean_title = re.sub(r"[^\w\s\-]", "", str(parsed.get("title") or "Unknown Media")).strip()
    dots_title = ".".join(clean_title.split())

    if parsed.get("is_series"):
        s_num = safe_int(parsed.get("season"), default=1)
        e_num = safe_int(parsed.get("episode"), default=1)
        end_e_num = safe_int(parsed.get("end_episode"), default=None)
        if end_e_num and end_e_num > e_num:
            s_tag = f"S{s_num:02d}E{e_num:02d}-E{end_e_num:02d}"
        else:
            s_tag = f"S{s_num:02d}E{e_num:02d}"
        q_tag = f".{parsed['quality']}" if parsed.get("quality") else ""
        return f"{dots_title}.{s_tag}{q_tag}{ext}"
    else:
        y_tag = f".{parsed['year']}" if parsed.get("year") else ""
        q_tag = f".{parsed['quality']}" if parsed.get("quality") else ""
        return f"{dots_title}{y_tag}{q_tag}{ext}"


def detect_category(raw_filename: str, clean_title: str, is_series: bool) -> str:
    """
    Auto-detects media category:
    - movies (Hollywood & Global Movies)
    - series (Western & Hollywood TV Series)
    - anime (Anime Series & Movies)
    - kdrama (K-Drama & Asian Drama)
    - african (African Cinema & Nollywood/Ghallywood)
    - bollywood (Bollywood & Indian Cinema)
    - cartoons (Cartoons & Western Animation)
    """
    text = f"{raw_filename} {clean_title}".lower()

    # 1. Anime
    anime_patterns = [
        r"\[(subsplease|erai-raws|judas|asw|horriblesubs|commie|ember|kayo|neohevc|cleo|pas)\]",
        r"@(infinite_anime|animes_ocean|ongoing_sensei|nxivm_ongoing|ongoing_n|animated_seriez)",
        r"\b(anime|manga|otaku|tonari no kaibutsu|kaibutsu-kun|kaibutsu kun|donghua)\b",
        r"\b(jap|japanese)\b",
        r"\b(solo leveling|demon slayer|kimetsu no yaiba|jujutsu kaisen|attack on titan|shingeki no kyojin)\b",
        r"\b(naruto|boruto|one piece|bleach|chainsaw man|death note|my hero academia|boku no hero)\b",
        r"\b(dragon ball|black clover|hunter x hunter|spy x family|tokyo ghoul|vinland saga|blue lock)\b",
        r"\b(kaiju no|dan da dan|dandadan|frieren|wind breaker|oshi no ko|sword art online|overlord)\b",
        r"\b(fullmetal alchemist|haikyuu|mob psycho|one punch man|hells paradise|jigokuraku)\b",
        r"\b(goblin slayer|god eater|ossan newbie adventurer|undefeated bahamut|sakamoto days|bucchigiri)\b",
        r"\b(let this grieving soul retire|knights of the apocalypse|irregular at magic|classroom for heroes)\b",
        r"\b(gods' games we play|gods game|fog hill of five|marvel disk wars|future avengers|hoshizora e kakaru hashi|bridge to the starry skies)\b",
        r"\b(certain magical index|certain scientific railgun|ninja and an assassin|herbivorous dragon)\b",
    ]
    for pat in anime_patterns:
        if re.search(pat, text):
            return "anime"

    # 2. K-Drama & Asian Drama
    kdrama_patterns = [
        r"\b(kdrama|k-drama|cdrama|c-drama|korean drama|asian drama)\b",
        r"\b(the remarried empress|queen of tears|crash landing on you|squid game|all of us are dead)\b",
        r"\b(the glory|vincenzo|itaewon class|descendants of the sun|goblin|business proposal)\b",
        r"\b(twinkling watermelon|marry my husband|lovely runner|hotel del luna|strong girl)\b",
        r"\b(weightlifting fairy|true beauty|extraordinary attorney woo|sweet home|moving|pyramid game)\b",
        r"\b(a good day to be a dog|hidden love|mr queen|mr. queen|flex x cop|flexxcop|flex cop|a killer paradox|killer paradox|my demon)\b",
    ]
    for pat in kdrama_patterns:
        if re.search(pat, text):
            return "kdrama"

    # 3. African Cinema & Series (Nollywood / Ghallywood)
    # Notice: NEVER use 'filmhouse' keyword as it is the bot/channel branding!
    african_patterns = [
        r"\b(nollywood|ghallywood|kumawood|african movie|african series|koleoso|yoruba|yorubahood)\b",
        r"\b(accra medic|a tribe called judah|jagun jagun|anikulapo|king of boys|the black book|aiyetoro)\b",
        r"\b(blood sisters|shanty town|far from home|brotherhood|gangs of lagos|lisabi|breath of life)\b",
        r"\b(olishe|afamefuna|house of ga'a|house of gaa|battle on buka street|wedding party)\b",
        r"\b(return of beyonce|the return of beyonce)\b",
        r"\b(accra|ghanaian|nigerian)\b",
    ]
    for pat in african_patterns:
        if re.search(pat, text):
            return "african"

    # 4. Bollywood & Indian Cinema
    bollywood_patterns = [
        r"\b(bollywood|kollywood|tollywood|mollywood|sandalwood)\b",
        r"\b(stree 2|stree|jawan|pathaan|dangal|rrr|kgf|pushpa|bahubali|salaar|kalki 2898|kalki|devara|shaitaan)\b",
    ]
    for pat in bollywood_patterns:
        if re.search(pat, text):
            return "bollywood"

    # 5. Cartoons & Western Animation
    cartoon_patterns = [
        r"\b(disney|pixar|dreamworks|illumination|nickelodeon|cartoon network|the fixies|fixies|veggietales|avatar aang|the last airbender)\b",
        r"\b(moana|inside out|kung fu panda|despicable me|minions|toy story|frozen|shrek|zootopia)\b",
        r"\b(spider-man across the spider-verse|spider-man into the spider-verse|puss in boots|sing 2)\b",
        r"\b(encanto|coco|the lion king|madagascar|ice age|cars|ratatouille|finding nemo|the incredibles)\b",
    ]
    for pat in cartoon_patterns:
        if re.search(pat, text):
            return "cartoons"

    # 6. Default Western / Hollywood
    return "series" if is_series else "movies"
