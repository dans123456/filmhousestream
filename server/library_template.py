LIBRARY_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
  <title>FilmHouse Cinema Library</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&display=swap" rel="stylesheet">
  <script src="https://telegram.org/js/telegram-web-app.js"></script>
  <!-- Monetag Telegram Mini App Rewarded Ad SDK (Loaded asynchronously so it never blocks page load) -->
  <script async src="https://libtl.com/sdk.js" data-zone="12146431" data-sdk="show_12146431"></script>
  <style>
    *, *::before, *::after {
      margin: 0;
      padding: 0;
      box-sizing: border-box;
      font-family: 'Outfit', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    html, body {
      width: 100%;
      max-width: 100vw;
      min-height: 100vh;
      overflow-x: hidden;
      background: #090a0f;
      color: #f1f5f9;
      -webkit-font-smoothing: antialiased;
      -webkit-tap-highlight-color: transparent;
    }
    .glow-bg {
      position: fixed;
      top: 0;
      left: 0;
      width: 100vw;
      height: 100vh;
      background: radial-gradient(circle at 80% 10%, rgba(99, 102, 241, 0.14) 0%, rgba(9, 10, 15, 0) 65%);
      pointer-events: none;
      z-index: 0;
    }
    .container {
      width: 100%;
      max-width: 580px;
      margin: 0 auto;
      padding: max(14px, env(safe-area-inset-top)) 14px 100px 14px;
      position: relative;
      z-index: 1;
    }
    .header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 14px;
      gap: 10px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .logo {
      width: 38px;
      height: 38px;
      background: linear-gradient(135deg, #ffd700, #ff8c00);
      border-radius: 11px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 800;
      font-size: 20px;
      color: #000;
      box-shadow: 0 4px 14px rgba(255, 188, 0, 0.35);
      flex-shrink: 0;
    }
    .title-area h1 {
      font-size: 1.25rem;
      font-weight: 700;
      color: #fff;
      letter-spacing: -0.01em;
      line-height: 1.2;
    }
    .header-actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-shrink: 0;
    }
    .stats-badge {
      font-size: 0.72rem;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 20px;
      background: rgba(255, 188, 0, 0.12);
      color: #ffbc00;
      border: 1px solid rgba(255, 188, 0, 0.25);
      white-space: nowrap;
    }
    .btn-select-toggle {
      font-size: 0.72rem;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 20px;
      background: rgba(99, 102, 241, 0.15);
      color: #a5b4fc;
      border: 1px solid rgba(99, 102, 241, 0.3);
      cursor: pointer;
      transition: all 0.2s;
    }
    .btn-select-toggle.active {
      background: #6366f1;
      color: #fff;
      border-color: #6366f1;
    }
    .btn-refresh {
      font-size: 0.72rem;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 20px;
      background: rgba(16, 185, 129, 0.15);
      color: #34d399;
      border: 1px solid rgba(16, 185, 129, 0.35);
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: all 0.2s ease;
      user-select: none;
      white-space: nowrap;
    }
    .btn-refresh:hover:not(:disabled) {
      background: rgba(16, 185, 129, 0.25);
      border-color: rgba(16, 185, 129, 0.55);
      transform: translateY(-1px);
    }
    .btn-refresh:active:not(:disabled) {
      transform: translateY(0);
    }
    .btn-refresh:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }
    .refresh-icon {
      display: inline-block;
      font-size: 0.82rem;
      line-height: 1;
    }
    .refresh-icon.spinning {
      animation: spinRefresh 0.75s linear infinite;
    }
    @keyframes spinRefresh {
      0% { transform: rotate(0deg); }
      100% { transform: rotate(360deg); }
    }
    @media (max-width: 400px) {
      .btn-refresh .refresh-text {
        display: none;
      }
    }
    .search-box {
      width: 100%;
      position: relative;
      margin-bottom: 12px;
    }
    .search-input {
      width: 100%;
      padding: 11px 36px 11px 38px;
      border-radius: 12px;
      background: rgba(18, 20, 29, 0.9);
      border: 1px solid rgba(255, 255, 255, 0.1);
      color: #fff;
      font-size: 0.9rem;
      outline: none;
      transition: all 0.2s ease;
    }
    .search-input:focus {
      border-color: #6366f1;
      background: rgba(22, 25, 38, 0.95);
      box-shadow: 0 0 14px rgba(99, 102, 241, 0.25);
    }
    .search-icon {
      position: absolute;
      left: 12px;
      top: 50%;
      transform: translateY(-50%);
      color: #94a3b8;
      font-size: 0.95rem;
      pointer-events: none;
    }
    .search-clear {
      position: absolute;
      right: 12px;
      top: 50%;
      transform: translateY(-50%);
      color: #64748b;
      cursor: pointer;
      display: none;
      font-size: 0.9rem;
      padding: 4px;
    }
    .filter-tabs {
      display: flex;
      gap: 8px;
      margin-bottom: 14px;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
      padding-bottom: 2px;
      width: 100%;
    }
    .filter-tabs::-webkit-scrollbar {
      display: none;
    }
    .tab {
      flex: 0 0 auto;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 7px 13px;
      border-radius: 9px;
      font-size: 0.8rem;
      font-weight: 600;
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.08);
      color: #94a3b8;
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.2s;
    }
    .tab.active {
      background: linear-gradient(135deg, #6366f1, #7c3aed);
      color: #fff;
      border-color: #6366f1;
      box-shadow: 0 2px 10px rgba(99, 102, 241, 0.35);
    }
    .tab-count {
      font-size: 0.68rem;
      font-weight: 700;
      background: rgba(0, 0, 0, 0.3);
      padding: 1px 6px;
      border-radius: 999px;
      color: #cbd5e1;
    }
    .tab.active .tab-count {
      background: rgba(255, 255, 255, 0.25);
      color: #fff;
    }
    .category-section {
      display: flex;
      flex-direction: column;
      gap: 12px;
      margin-bottom: 22px;
      width: 100%;
    }
    .category-section-banner {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 11px 15px;
      background: linear-gradient(90deg, rgba(28, 33, 54, 0.95), rgba(18, 21, 35, 0.9));
      border: 1px solid rgba(99, 102, 241, 0.25);
      border-left: 4px solid #6366f1;
      border-radius: 14px;
      cursor: pointer;
      user-select: none;
      transition: all 0.2s ease;
    }
    .category-section-banner:hover {
      background: linear-gradient(90deg, rgba(34, 40, 66, 0.95), rgba(22, 26, 44, 0.9));
      border-color: rgba(99, 102, 241, 0.45);
    }
    .category-banner-left {
      display: flex;
      align-items: center;
      gap: 10px;
      flex: 1;
      min-width: 0;
    }
    .category-banner-icon {
      font-size: 1.25rem;
      line-height: 1;
      flex-shrink: 0;
    }
    .category-banner-title {
      font-size: 0.93rem;
      font-weight: 700;
      color: #f8fafc;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .category-banner-count {
      font-size: 0.72rem;
      font-weight: 600;
      background: rgba(99, 102, 241, 0.2);
      color: #a5b4fc;
      border: 1px solid rgba(99, 102, 241, 0.35);
      padding: 2px 8px;
      border-radius: 999px;
      white-space: nowrap;
      flex-shrink: 0;
    }
    .category-banner-toggle {
      width: 28px;
      height: 28px;
      border-radius: 8px;
      background: rgba(255, 255, 255, 0.05);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 0.75rem;
      color: #94a3b8;
      transition: transform 0.2s ease;
      flex-shrink: 0;
    }
    .category-banner-toggle.collapsed {
      transform: rotate(-90deg);
    }
    .category-section-content {
      display: flex;
      flex-direction: column;
      gap: 12px;
      width: 100%;
    }
    .category-section-content.collapsed {
      display: none;
    }
    .badge-category {
      font-size: 0.68rem;
      font-weight: 700;
      padding: 2px 7px;
      border-radius: 6px;
      background: rgba(255, 188, 0, 0.12);
      color: #facc15;
      border: 1px solid rgba(255, 188, 0, 0.25);
      cursor: pointer;
      white-space: nowrap;
      user-select: none;
      transition: all 0.15s ease;
      display: inline-flex;
      align-items: center;
      gap: 3px;
    }
    .badge-category:hover {
      background: rgba(255, 188, 0, 0.22);
      border-color: rgba(255, 188, 0, 0.45);
    }
    .btn-bulk-category {
      background: rgba(255, 188, 0, 0.15);
      color: #facc15;
      border: 1px solid rgba(255, 188, 0, 0.3);
      padding: 6px 12px;
      border-radius: 8px;
      font-size: 0.78rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s;
    }
    .btn-bulk-category:disabled {
      opacity: 0.4;
      cursor: not-allowed;
    }
    .category-modal-options {
      display: flex;
      flex-direction: column;
      gap: 7px;
      width: 100%;
      margin: 10px 0;
    }
    .cat-modal-btn {
      width: 100%;
      padding: 10px 14px;
      border-radius: 10px;
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.08);
      color: #f1f5f9;
      font-size: 0.84rem;
      font-weight: 600;
      text-align: left;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 8px;
      transition: all 0.15s ease;
    }
    .cat-modal-btn:hover {
      background: rgba(99, 102, 241, 0.2);
      border-color: rgba(99, 102, 241, 0.45);
      color: #fff;
    }
    .media-grid {
      display: flex;
      flex-direction: column;
      gap: 12px;
      width: 100%;
    }
    .media-card {
      width: 100%;
      background: rgba(18, 20, 29, 0.95);
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 16px;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      transition: all 0.2s ease;
      position: relative;
    }
    .media-card.selected {
      border-color: rgba(255, 188, 0, 0.5);
      background: rgba(30, 28, 22, 0.95);
      box-shadow: 0 0 16px rgba(255, 188, 0, 0.15);
    }
    .card-top {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      width: 100%;
    }
    .card-checkbox {
      display: none;
      align-items: center;
      justify-content: center;
      margin-top: 2px;
      flex-shrink: 0;
    }
    .card-checkbox input[type="checkbox"] {
      width: 20px;
      height: 20px;
      accent-color: #ffbc00;
      cursor: pointer;
      border-radius: 5px;
    }
    .select-mode-active .card-checkbox {
      display: flex;
    }
    .card-title-wrap {
      flex: 1;
      min-width: 0;
    }
    .card-title {
      font-size: 0.96rem;
      font-weight: 700;
      color: #f8fafc;
      line-height: 1.35;
      word-break: break-word;
      overflow-wrap: break-word;
    }
    .badge-quality {
      font-size: 0.7rem;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 6px;
      background: rgba(99, 102, 241, 0.2);
      color: #a5b4fc;
      border: 1px solid rgba(99, 102, 241, 0.35);
      white-space: nowrap;
      flex-shrink: 0;
    }
    .card-meta {
      display: flex;
      flex-direction: column;
      gap: 6px;
      width: 100%;
    }
    .file-badge {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 0.72rem;
      color: #94a3b8;
      background: rgba(255, 255, 255, 0.03);
      border: 1px solid rgba(255, 255, 255, 0.06);
      padding: 5px 8px;
      border-radius: 8px;
      word-break: break-all;
      overflow-wrap: anywhere;
      line-height: 1.3;
    }
    .size-badge {
      font-size: 0.73rem;
      color: #cbd5e1;
      font-weight: 500;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }
    .card-actions {
      display: flex;
      flex-direction: column;
      gap: 6px;
      width: 100%;
      margin-top: 2px;
      box-sizing: border-box;
    }
    .action-row {
      display: flex;
      gap: 6px;
      width: 100%;
      box-sizing: border-box;
    }
    .btn {
      min-height: 36px;
      padding: 6px 10px;
      border-radius: 10px;
      font-size: 0.78rem;
      font-weight: 600;
      text-decoration: none;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      border: 1px solid rgba(255, 255, 255, 0.1);
      transition: all 0.15s ease;
      user-select: none;
      box-sizing: border-box;
      white-space: nowrap;
    }
    .btn:active {
      transform: scale(0.97);
    }
    .btn-watch {
      flex: 1;
      background: linear-gradient(135deg, #6366f1, #7c3aed);
      color: #fff;
      border-color: #6366f1;
      font-weight: 700;
      box-shadow: 0 3px 10px rgba(99, 102, 241, 0.3);
    }
    .btn-blogger {
      flex: 1;
      background: #191c2b;
      color: #ffbc00;
      border-color: rgba(255, 188, 0, 0.3);
      font-weight: 600;
    }
    .btn-copy {
      flex: 1;
      background: rgba(255, 255, 255, 0.05);
      color: #e2e8f0;
      border-color: rgba(255, 255, 255, 0.1);
    }
    .btn-del {
      width: 38px;
      flex: 0 0 38px;
      background: rgba(239, 68, 68, 0.12);
      color: #fca5a5;
      border-color: rgba(239, 68, 68, 0.25);
      padding: 0;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      border-radius: 8px;
      transition: all 0.2s;
    }
    .btn-edit {
      width: 38px;
      flex: 0 0 38px;
      background: rgba(99, 102, 241, 0.15);
      color: #a5b4fc;
      border: 1px solid rgba(99, 102, 241, 0.3);
      padding: 0;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border-radius: 8px;
      transition: all 0.2s ease;
    }
    .btn-edit:hover {
      background: rgba(99, 102, 241, 0.3);
      border-color: rgba(99, 102, 241, 0.6);
      transform: translateY(-1px);
    }
    .btn-edit-full {
      flex: 1;
      background: rgba(99, 102, 241, 0.12);
      color: #a5b4fc;
      border-color: rgba(99, 102, 241, 0.25);
    }
    .btn-edit-full:hover {
      background: rgba(99, 102, 241, 0.25);
      border-color: rgba(99, 102, 241, 0.5);
    }
    .btn-del-full {
      flex: 1;
      background: rgba(239, 68, 68, 0.12);
      color: #fca5a5;
      border-color: rgba(239, 68, 68, 0.25);
    }
    .btn-del-full:hover {
      background: rgba(239, 68, 68, 0.25);
      border-color: rgba(239, 68, 68, 0.5);
    }
    .btn-complete-toggle {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 3px 8px;
      border-radius: 7px;
      font-size: 0.72rem;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.15s ease;
      user-select: none;
      border: 1px solid rgba(255, 255, 255, 0.15);
      background: rgba(255, 255, 255, 0.06);
      color: #94a3b8;
    }
    .btn-complete-toggle:hover {
      background: rgba(255, 255, 255, 0.14);
      color: #f8fafc;
      transform: translateY(-1px);
    }
    .btn-complete-toggle.is-complete {
      background: rgba(34, 197, 94, 0.16);
      color: #86efac;
      border-color: rgba(34, 197, 94, 0.4);
    }
    .btn-complete-toggle.is-complete:hover {
      background: rgba(34, 197, 94, 0.28);
      border-color: rgba(34, 197, 94, 0.65);
    }
    /* Series Folder Card Styling */
    .series-folder-card {
      width: 100%;
      background: linear-gradient(180deg, rgba(24, 27, 40, 0.98) 0%, rgba(14, 16, 26, 0.98) 100%);
      border: 1px solid rgba(99, 102, 241, 0.25);
      border-radius: 18px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      transition: all 0.2s ease;
      position: relative;
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    }
    .folder-header {
      display: flex;
      flex-direction: column;
      gap: 10px;
      cursor: pointer;
      user-select: none;
    }
    .folder-header-top {
      display: flex;
      align-items: center;
      gap: 10px;
      width: 100%;
    }
    .folder-icon {
      width: 40px;
      height: 40px;
      border-radius: 12px;
      background: linear-gradient(135deg, rgba(99, 102, 241, 0.3), rgba(168, 85, 247, 0.3));
      border: 1px solid rgba(99, 102, 241, 0.4);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
      flex-shrink: 0;
    }
    .folder-title-wrap {
      flex: 1;
      min-width: 140px;
      display: flex;
      flex-direction: column;
      gap: 3px;
    }
    .folder-name-row {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .folder-title-text {
      font-size: 1.05rem;
      font-weight: 700;
      color: #fff;
      line-height: 1.3;
      word-break: normal;
      overflow-wrap: break-word;
    }
    .badge-year {
      font-size: 0.82rem;
      color: #94a3b8;
      font-weight: 600;
      margin-left: 4px;
    }
    .btn-rename-series {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 3px 8px;
      border-radius: 7px;
      font-size: 0.72rem;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.15s ease;
      user-select: none;
      border: 1px solid rgba(99, 102, 241, 0.35);
      background: rgba(99, 102, 241, 0.15);
      color: #a5b4fc;
    }
    .btn-rename-series:hover {
      background: rgba(99, 102, 241, 0.3);
      color: #fff;
      transform: translateY(-1px);
    }
    .status-badge {
      display: inline-block;
      font-size: 0.68rem;
      font-weight: 700;
      padding: 2px 7px;
      border-radius: 6px;
      white-space: nowrap;
      flex-shrink: 0;
    }
    .badge-incomplete {
      background: rgba(239, 68, 68, 0.22);
      border: 1px solid rgba(239, 68, 68, 0.45);
      color: #fca5a5;
    }
    .badge-complete {
      background: rgba(34, 197, 94, 0.18);
      border: 1px solid rgba(34, 197, 94, 0.4);
      color: #86efac;
    }
    .folder-meta-text {
      font-size: 0.74rem;
      color: #94a3b8;
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
      line-height: 1.35;
    }
    .folder-header-actions {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      width: 100%;
      padding-top: 8px;
      border-top: 1px solid rgba(255, 255, 255, 0.05);
      flex-wrap: wrap;
    }
    .folder-actions-left {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }
    .folder-actions-right {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }
    .folder-toggle-btn {
      width: 32px;
      height: 32px;
      border-radius: 8px;
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.08);
      color: #cbd5e1;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 0.8rem;
      transition: transform 0.2s ease;
      flex-shrink: 0;
      cursor: pointer;
    }
    .folder-toggle-btn.expanded {
      transform: rotate(180deg);
      background: rgba(99, 102, 241, 0.2);
      color: #a5b4fc;
    }

    /* Season Tabs within Series Folder */
    .season-tabs {
      display: flex;
      gap: 6px;
      overflow-x: auto;
      scrollbar-width: none;
      padding-bottom: 2px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.06);
      padding-top: 4px;
    }
    .season-tabs::-webkit-scrollbar { display: none; }
    .season-tab {
      padding: 5px 12px;
      border-radius: 8px;
      font-size: 0.76rem;
      font-weight: 700;
      background: rgba(255, 255, 255, 0.04);
      color: #94a3b8;
      border: 1px solid rgba(255, 255, 255, 0.06);
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.15s;
    }
    .season-tab.active {
      background: #ffbc00;
      color: #000;
      border-color: #ffbc00;
      box-shadow: 0 2px 8px rgba(255, 188, 0, 0.35);
    }

    /* Season Subfolders Inside Series Card */
    .season-subfolders-container {
      display: flex;
      flex-direction: column;
      gap: 10px;
      margin-top: 6px;
    }
    .season-subfolder-box {
      background: rgba(10, 12, 18, 0.95);
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 14px;
      overflow: hidden;
      transition: all 0.2s ease;
    }
    .season-subfolder-header {
      padding: 10px 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      cursor: pointer;
      user-select: none;
      background: rgba(255, 255, 255, 0.03);
      transition: background 0.2s ease;
      flex-wrap: wrap;
    }
    .season-subfolder-header:hover {
      background: rgba(99, 102, 241, 0.12);
    }
    .season-subfolder-title {
      font-size: 0.9rem;
      font-weight: 700;
      color: #f8fafc;
    }
    .season-badge-count {
      font-size: 0.72rem;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 6px;
      background: rgba(255, 188, 0, 0.15);
      color: #ffbc00;
    }

    /* Multi-Quality Movie Grouping */
    .multi-quality-card {
      width: 100%;
      background: linear-gradient(180deg, rgba(24, 27, 40, 0.98) 0%, rgba(14, 16, 26, 0.98) 100%);
      border: 1px solid rgba(168, 85, 247, 0.35);
      border-radius: 18px;
      padding: 14px 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    }
    .multi-quality-badge {
      font-size: 0.72rem;
      font-weight: 800;
      background: linear-gradient(135deg, rgba(168, 85, 247, 0.25), rgba(99, 102, 241, 0.25));
      border: 1px solid rgba(168, 85, 247, 0.4);
      color: #d8b4fe;
      padding: 3px 9px;
      border-radius: 7px;
      white-space: nowrap;
    }
    .quality-versions-list {
      display: flex;
      flex-direction: column;
      gap: 8px;
      margin-top: 4px;
    }
    .quality-version-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
      padding: 8px 10px;
      background: rgba(10, 12, 18, 0.7);
      border: 1px solid rgba(255, 255, 255, 0.05);
      border-radius: 10px;
    }
    .quality-version-info {
      display: flex;
      align-items: center;
      gap: 8px;
      flex: 1;
      min-width: 180px;
    }
    .quality-version-actions {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }

    /* Episode Row within Folder */
    .episodes-wrapper {
      display: flex;
      flex-direction: column;
      gap: 8px;
      margin-top: 4px;
      box-sizing: border-box;
      max-width: 100%;
    }
    .episode-row {
      background: rgba(10, 12, 18, 0.85);
      border: 1px solid rgba(255, 255, 255, 0.06);
      border-radius: 12px;
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      box-sizing: border-box;
      max-width: 100%;
      overflow: hidden;
    }
    .episode-row-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      min-width: 0;
      width: 100%;
      box-sizing: border-box;
    }
    .episode-num-badge {
      font-weight: 800;
      font-size: 0.8rem;
      color: #ffbc00;
      background: rgba(255, 188, 0, 0.1);
      padding: 2px 8px;
      border-radius: 6px;
      white-space: nowrap;
    }
    .episode-title-text {
      font-size: 0.84rem;
      font-weight: 600;
      color: #f1f5f9;
      flex: 1;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .folder-admin-bar {
      display: flex;
      gap: 8px;
      padding-top: 8px;
      border-top: 1px solid rgba(255, 255, 255, 0.06);
      margin-top: 4px;
    }
    .btn-folder-all {
      flex: 1;
      background: rgba(255, 188, 0, 0.12);
      color: #ffbc00;
      border: 1px solid rgba(255, 188, 0, 0.3);
      font-size: 0.78rem;
      font-weight: 700;
      padding: 8px 12px;
      border-radius: 9px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
    }
    .btn-folder-all:active {
      transform: scale(0.97);
    }
    .empty-state {
      text-align: center;
      padding: 40px 16px;
      color: #94a3b8;
      font-size: 0.88rem;
    }
    .toast {
      position: fixed;
      bottom: max(24px, env(safe-area-inset-bottom, 24px));
      left: 50%;
      transform: translateX(-50%);
      background: #10b981;
      color: #fff;
      font-weight: 600;
      font-size: 0.8rem;
      padding: 9px 18px;
      border-radius: 20px;
      box-shadow: 0 4px 18px rgba(0, 0, 0, 0.5);
      z-index: 9999;
      display: none;
      max-width: 90vw;
      width: auto;
      text-align: center;
      line-height: 1.35;
      box-sizing: border-box;
      word-break: break-word;
    }

    /* Floating Bulk Delete Action Bar */
    .bulk-bar {
      position: fixed;
      bottom: max(14px, env(safe-area-inset-bottom));
      left: 50%;
      transform: translateX(-50%);
      width: calc(100% - 28px);
      max-width: 550px;
      background: #141724;
      border: 1px solid rgba(255, 188, 0, 0.35);
      border-radius: 16px;
      padding: 10px 14px;
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.7);
      z-index: 200;
    }
    .bulk-count {
      font-size: 0.82rem;
      font-weight: 700;
      color: #ffbc00;
      white-space: nowrap;
    }
    .btn-bulk-text {
      background: transparent;
      border: none;
      color: #a5b4fc;
      font-size: 0.8rem;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 4px;
    }
    .btn-bulk-delete {
      padding: 8px 14px;
      background: #ef4444;
      color: #fff;
      border: none;
      border-radius: 10px;
      font-weight: 700;
      font-size: 0.8rem;
      cursor: pointer;
      transition: all 0.2s;
      white-space: nowrap;
    }
    .btn-bulk-delete:disabled {
      opacity: 0.4;
      cursor: not-allowed;
    }
    .btn-bulk-merge {
      padding: 8px 14px;
      background: linear-gradient(135deg, #6366f1, #8b5cf6);
      color: #fff;
      border: 1px solid rgba(165, 180, 252, 0.4);
      border-radius: 10px;
      font-weight: 700;
      font-size: 0.8rem;
      cursor: pointer;
      transition: all 0.2s;
      white-space: nowrap;
    }
    .btn-bulk-merge:disabled {
      opacity: 0.4;
      cursor: not-allowed;
    }
    .series-folder-card.selected, .multi-quality-card.selected {
      border-color: rgba(255, 188, 0, 0.65) !important;
      box-shadow: 0 0 18px rgba(255, 188, 0, 0.2);
    }
    .ep-range-tabs {
      display: flex;
      gap: 6px;
      overflow-x: auto;
      scrollbar-width: none;
      padding: 8px 10px 4px 10px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    }
    .ep-range-tabs::-webkit-scrollbar { display: none; }
    .ep-range-pill {
      padding: 4px 10px;
      border-radius: 8px;
      font-size: 0.72rem;
      font-weight: 700;
      background: rgba(255, 255, 255, 0.05);
      color: #cbd5e1;
      border: 1px solid rgba(255, 255, 255, 0.1);
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.15s;
    }
    .ep-range-pill.active {
      background: linear-gradient(135deg, #6366f1, #7c3aed);
      color: #fff;
      border-color: #818cf8;
      box-shadow: 0 2px 8px rgba(99, 102, 241, 0.35);
    }
    .merge-chips-wrap {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 10px;
    }
    .merge-chip {
      padding: 4px 10px;
      border-radius: 8px;
      background: rgba(99, 102, 241, 0.16);
      border: 1px solid rgba(99, 102, 241, 0.35);
      color: #c7d2fe;
      font-size: 0.75rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s;
    }
    .merge-chip:hover {
      background: rgba(99, 102, 241, 0.35);
      color: #fff;
    }
    .audit-banner-alert {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 10px 14px;
      margin-bottom: 12px;
      border-radius: 12px;
      background: linear-gradient(90deg, rgba(239, 68, 68, 0.16), rgba(245, 158, 11, 0.12));
      border: 1px solid rgba(239, 68, 68, 0.38);
      color: #fca5a5;
      font-size: 0.8rem;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .audit-banner-alert:hover {
      background: linear-gradient(90deg, rgba(239, 68, 68, 0.24), rgba(245, 158, 11, 0.18));
      border-color: rgba(239, 68, 68, 0.6);
    }
    .audit-banner-progress {
      display: flex;
      flex-direction: column;
      gap: 6px;
      padding: 10px 14px;
      margin-bottom: 12px;
      border-radius: 12px;
      background: rgba(99, 102, 241, 0.14);
      border: 1px solid rgba(99, 102, 241, 0.38);
      color: #e0e7ff;
      font-size: 0.78rem;
      font-weight: 600;
    }
    .audit-progress-track {
      width: 100%;
      height: 6px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.08);
      overflow: hidden;
    }
    .audit-progress-fill {
      height: 100%;
      border-radius: 999px;
      background: linear-gradient(90deg, #6366f1, #f59e0b);
      transition: width 0.3s ease;
    }
    .incomplete-filters-bar {
      display: flex;
      flex-direction: column;
      gap: 8px;
      padding: 10px 12px;
      background: rgba(18, 20, 29, 0.85);
      border: 1px solid rgba(239, 68, 68, 0.22);
      border-radius: 12px;
      margin-bottom: 6px;
    }
    .inc-sub-row {
      display: flex;
      gap: 6px;
      overflow-x: auto;
      scrollbar-width: none;
    }
    .inc-sub-row::-webkit-scrollbar { display: none; }
    .inc-pill {
      flex: 0 0 auto;
      padding: 5px 10px;
      border-radius: 8px;
      font-size: 0.73rem;
      font-weight: 700;
      background: rgba(255, 255, 255, 0.05);
      color: #94a3b8;
      border: 1px solid rgba(255, 255, 255, 0.08);
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.15s;
    }
    .inc-pill.active {
      background: rgba(239, 68, 68, 0.22);
      color: #fca5a5;
      border-color: rgba(239, 68, 68, 0.55);
    }
    .inc-pill.cat-active {
      background: rgba(99, 102, 241, 0.25);
      color: #c7d2fe;
      border-color: rgba(99, 102, 241, 0.55);
    }
    @media (max-width: 520px) {
      .bulk-bar {
        flex-wrap: wrap;
        gap: 6px;
        padding: 8px 10px;
      }
      .btn-bulk-merge, .btn-bulk-category, .btn-bulk-delete {
        padding: 7px 10px;
        font-size: 0.74rem;
      }
    }
    .btn-bulk-cancel {
      background: rgba(255, 255, 255, 0.08);
      border: none;
      color: #94a3b8;
      width: 32px;
      height: 32px;
      border-radius: 8px;
      cursor: pointer;
      font-size: 0.9rem;
    }

    .auth-overlay {
      position: fixed;
      top: 0;
      left: 0;
      width: 100vw;
      height: 100vh;
      background: rgba(9, 10, 15, 0.95);
      backdrop-filter: blur(14px);
      display: none;
      align-items: center;
      justify-content: center;
      z-index: 1000;
      padding: 20px;
      box-sizing: border-box;
    }
    .auth-card {
      background: #141724;
      border: 1px solid rgba(255, 188, 0, 0.35);
      border-radius: 18px;
      padding: 28px 20px;
      max-width: 360px;
      width: 100%;
      text-align: center;
      box-shadow: 0 12px 50px rgba(0, 0, 0, 0.8);
      box-sizing: border-box;
    }
    .auth-icon {
      font-size: 2.2rem;
      margin-bottom: 10px;
    }
    .auth-card h2 {
      font-size: 1.2rem;
      color: #fff;
      margin-bottom: 6px;
    }
    .auth-card p {
      font-size: 0.8rem;
      color: #94a3b8;
      margin-bottom: 18px;
      line-height: 1.4;
    }
    .auth-input {
      width: 100%;
      padding: 12px 14px;
      background: #090a0f;
      border: 1px solid rgba(255, 255, 255, 0.15);
      border-radius: 10px;
      color: #fff;
      font-size: 0.92rem;
      text-align: center;
      letter-spacing: 1px;
      margin-bottom: 12px;
      outline: none;
      box-sizing: border-box;
    }
    .auth-input:focus {
      border-color: #ffbc00;
      box-shadow: 0 0 12px rgba(255, 188, 0, 0.3);
    }
    .auth-btn {
      width: 100%;
      padding: 12px;
      background: linear-gradient(135deg, #ffd700, #ff8c00);
      color: #000;
      border: none;
      border-radius: 10px;
      font-weight: 700;
      font-size: 0.92rem;
      cursor: pointer;
      box-sizing: border-box;
    }
    .auth-btn:active {
      transform: scale(0.98);
    }
    .auth-error {
      color: #ef4444;
      font-size: 0.78rem;
      margin-top: 10px;
      display: none;
    }

    /* Mobile Responsive Optimizations */
    @media (max-width: 640px) {
      .header {
        flex-wrap: wrap;
        gap: 8px;
      }
      .brand {
        flex: 1 0 auto;
      }
      .header-actions {
        flex-wrap: wrap;
        gap: 6px;
        justify-content: flex-end;
      }
      .category-section-banner {
        flex-wrap: wrap;
        gap: 8px;
        padding: 10px 12px;
      }
      .category-banner-left {
        flex-wrap: wrap;
        gap: 6px;
      }
      .category-banner-title {
        white-space: normal;
        word-break: break-word;
        font-size: 0.88rem;
        line-height: 1.25;
      }
    }

    @media (max-width: 480px) {
      .container {
        padding-left: 10px;
        padding-right: 10px;
        padding-bottom: 90px;
      }
      .header {
        margin-bottom: 10px;
      }
      .title-area h1 {
        font-size: 1.1rem;
      }
      .logo {
        width: 32px;
        height: 32px;
        font-size: 17px;
        border-radius: 9px;
      }
      .stats-badge, .btn-select-toggle, .btn-refresh {
        font-size: 0.68rem;
        padding: 4px 8px;
      }
      .filter-tabs {
        gap: 6px;
        margin-bottom: 12px;
      }
      .tab {
        padding: 6px 10px;
        font-size: 0.76rem;
      }
      .series-folder-card {
        padding: 12px 10px;
        border-radius: 14px;
        gap: 10px;
      }
      .folder-header {
        gap: 8px;
      }
      .folder-icon {
        width: 34px;
        height: 34px;
        font-size: 17px;
        border-radius: 10px;
      }
      .folder-name {
        font-size: 0.94rem;
        white-space: normal;
        word-break: break-word;
        line-height: 1.3;
      }
      .folder-meta {
        font-size: 0.72rem;
        flex-wrap: wrap;
        gap: 4px;
        line-height: 1.35;
      }
      .badge-category {
        font-size: 0.64rem;
        padding: 2px 6px;
      }
      .badge-quality {
        font-size: 0.64rem;
        padding: 2px 5px;
      }
      .folder-toggle-btn {
        width: 28px;
        height: 28px;
        font-size: 0.72rem;
      }
      .audit-warning-box {
        margin: 6px 2px 10px 2px !important;
        padding: 8px 10px !important;
        font-size: 0.75rem !important;
        line-height: 1.4 !important;
      }
      .season-subfolders-container {
        padding: 4px;
        gap: 8px;
      }
      .season-subfolder-box {
        border-radius: 10px;
      }
      .season-subfolder-header {
        padding: 8px 10px;
      }
      .season-subfolder-title {
        font-size: 0.84rem;
      }
      .season-badge-count {
        font-size: 0.68rem;
        padding: 2px 6px;
      }
      .episodes-wrapper {
        padding: 6px 4px !important;
        gap: 6px;
      }
      .episode-row {
        padding: 8px 10px;
        gap: 6px;
        border-radius: 10px;
      }
      .episode-num-badge {
        font-size: 0.72rem;
        padding: 2px 6px;
      }
      .episode-title-text {
        font-size: 0.78rem;
      }
      .action-row {
        gap: 5px;
      }
      .btn {
        min-height: 32px;
        font-size: 0.74rem;
        padding: 4px 6px;
      }
      .btn-del, .btn-edit {
        width: 34px;
        flex: 0 0 34px;
      }
      .quality-version-row {
        flex-direction: column;
        align-items: flex-start;
        gap: 8px;
        padding: 8px;
      }
      .quality-version-info {
        width: 100%;
        min-width: 0;
      }
      .quality-version-actions {
        width: 100%;
        display: flex;
        gap: 5px;
      }
      .quality-version-actions .btn {
        flex: 1;
        min-width: 0;
        padding: 4px 6px;
        font-size: 0.72rem;
      }
      .quality-version-actions .btn-edit,
      .quality-version-actions .btn-del {
        flex: 0 0 34px;
        width: 34px;
      }
      .media-card {
        padding: 10px 10px;
        border-radius: 14px;
      }
      .card-title {
        font-size: 0.88rem;
      }
    }

    @media (max-width: 380px) {
      .header-actions {
        width: 100%;
        justify-content: space-between;
      }
      .btn-refresh .refresh-text {
        display: none;
      }
      .folder-header {
        align-items: flex-start;
      }
    }
  </style>
</head>
<body>
  <div class="glow-bg"></div>
  <div class="container">
    <div class="header">
      <div class="brand">
        <div class="logo">F</div>
        <div class="title-area">
          <h1>FilmHouse Library</h1>
        </div>
      </div>
      <div class="header-actions">
        <span id="statsBadge" class="stats-badge">Loading...</span>
        <button id="refreshBtn" class="btn-refresh" onclick="refreshLibrary(event)" title="Refresh library without reloading the page">
          <span class="refresh-icon" id="refreshIcon">🔄</span>
          <span class="refresh-text">Refresh</span>
        </button>
        <button id="syncTmdbHeaderBtn" class="btn-refresh" onclick="syncAuditTMDB(event)" title="Sync TV Series with TMDB" style="background:rgba(239,68,68,0.15); border-color:rgba(239,68,68,0.35); color:#fca5a5;">
          <span class="refresh-icon">📡</span>
          <span class="refresh-text">Sync TMDB</span>
        </button>
        <button id="selectToggleBtn" class="btn-select-toggle" onclick="toggleSelectMode()">☑️ Select</button>
      </div>
    </div>

    <div class="search-box">
      <span class="search-icon">🔍</span>
      <input type="text" id="searchInput" class="search-input" placeholder="Search movies, episodes, seasons...">
      <span id="searchClear" class="search-clear" onclick="clearSearch()">✕</span>
    </div>

    <div class="filter-tabs" id="categoryTabs">
      <button class="tab active" data-filter="all">🌐 All <span class="tab-count" id="count-all">0</span></button>
      <button class="tab" data-filter="incomplete" style="border-color:rgba(239,68,68,0.35); color:#fca5a5;" title="Series with missing episodes or incomplete seasons">⚠️ Incomplete <span class="tab-count" id="count-incomplete" style="background:rgba(239,68,68,0.25); color:#fca5a5;">0</span></button>
      <button class="tab" data-filter="movies">🎬 Movies <span class="tab-count" id="count-movies">0</span></button>
      <button class="tab" data-filter="series">📺 Series <span class="tab-count" id="count-series">0</span></button>
      <button class="tab" data-filter="anime">⚔️ Anime <span class="tab-count" id="count-anime">0</span></button>
      <button class="tab" data-filter="kdrama">🌸 K-Drama <span class="tab-count" id="count-kdrama">0</span></button>
      <button class="tab" data-filter="african">🌍 African <span class="tab-count" id="count-african">0</span></button>
      <button class="tab" data-filter="bollywood">👳 Bollywood <span class="tab-count" id="count-bollywood">0</span></button>
      <button class="tab" data-filter="cartoons">🎨 Cartoons <span class="tab-count" id="count-cartoons">0</span></button>
    </div>

    <div id="auditLiveBanner"></div>

    <div id="mediaGrid" class="media-grid">
      <div id="loadingPlaceholder" class="empty-state" style="padding: 50px 20px;">
        <div style="font-size:2.4rem; margin-bottom:12px;">🍿</div>
        <div style="font-size:1.05rem; font-weight:700; color:#fff; margin-bottom:6px;">Opening Cinema Library...</div>
        <div style="font-size:0.8rem; color:#94a3b8;">Loading over 6,400 titles...</div>
      </div>
    </div>
  </div>

  <!-- Floating Bulk Action Bar -->
  <div id="bulkActionBar" class="bulk-bar">
    <button class="btn-bulk-text" onclick="toggleSelectAll()">
      <span id="selectAllIcon">☑️</span> <span id="selectAllLabel">All</span>
    </button>
    <span id="selectedCountBadge" class="bulk-count">0 Selected</span>
    <button id="bulkMergeBtn" class="btn-bulk-merge" onclick="openMergeModal()" disabled>🔗 Merge</button>
    <button id="bulkCatBtn" class="btn-bulk-category" onclick="openBulkCategoryModal()" disabled>🏷️ Category</button>
    <button id="bulkDeleteBtn" class="btn-bulk-delete" onclick="executeBulkDelete()" disabled>🗑️ Delete</button>
    <button class="btn-bulk-cancel" onclick="exitSelectMode()" title="Cancel Selection">✕</button>
  </div>

  <div id="copyToast" class="toast">✅ Stream URL copied to clipboard!</div>

  <!-- Admin Verification Modal -->
  <div id="authModal" class="auth-overlay">
    <div class="auth-card">
      <div class="auth-icon">🔐</div>
      <h2>Admin Access Required</h2>
      <p>This library contains private streaming keys. Please enter your Admin Passcode to unlock:</p>
      <input type="password" id="adminKeyInput" class="auth-input" placeholder="Admin Passcode..." onkeydown="if(event.key==='Enter') submitAuth()">
      <button onclick="submitAuth()" class="auth-btn">Unlock Library</button>
      <div id="authError" class="auth-error">❌ Unauthorized or invalid passcode.</div>
    </div>
  </div>

  <!-- Category Change Modal -->
  <div id="categoryModal" class="auth-overlay" style="display:none;">
    <div class="auth-card" style="max-width: 360px;">
      <div class="auth-icon">🏷️</div>
      <h2 id="catModalTitle" style="font-size:1.1rem; margin-bottom:4px;">Set Category</h2>
      <p id="catModalDesc" style="font-size:0.8rem; margin-bottom:12px; color:#94a3b8;">Choose a category for this media:</p>
      <div class="category-modal-options">
        <button class="cat-modal-btn" onclick="applyCategoryChange('movies')">🎬 Hollywood & Global Movies</button>
        <button class="cat-modal-btn" onclick="applyCategoryChange('series')">📺 Western TV Series</button>
        <button class="cat-modal-btn" onclick="applyCategoryChange('anime')">⚔️ Anime</button>
        <button class="cat-modal-btn" onclick="applyCategoryChange('kdrama')">🌸 K-Drama & Asian Drama</button>
        <button class="cat-modal-btn" onclick="applyCategoryChange('african')">🌍 African Cinema & Series</button>
        <button class="cat-modal-btn" onclick="applyCategoryChange('bollywood')">👳 Bollywood & Indian Cinema</button>
        <button class="cat-modal-btn" onclick="applyCategoryChange('cartoons')">🎨 Cartoons & Animation</button>
      </div>
      <button onclick="closeCategoryModal()" class="btn" style="width:100%; margin-top:10px; background:rgba(255,255,255,0.06); color:#94a3b8;">Cancel</button>
    </div>
  </div>

  <!-- Merge Split Folders / Movies Modal -->
  <div id="mergeModal" class="auth-overlay" style="display:none;">
    <div class="auth-card" style="max-width: 390px; text-align: left;">
      <div style="display:flex; align-items:center; gap:8px; margin-bottom:12px;">
        <span style="font-size:1.4rem;">🔗</span>
        <div>
          <h2 style="font-size:1.1rem; margin:0; color:#fff;">Merge Into One Folder</h2>
          <p id="mergeModalDesc" style="font-size:0.75rem; color:#94a3b8; margin:0;">Combine split anime, series, or movie files into one unified folder</p>
        </div>
      </div>

      <div id="mergeTitleChipsLabel" style="font-size:0.72rem; color:#94a3b8; margin-bottom:5px; font-weight:600;">Tap a detected title to use it:</div>
      <div id="mergeTitleChips" class="merge-chips-wrap"></div>

      <div style="margin-bottom:10px;">
        <label style="font-size:0.75rem; color:#a5b4fc; font-weight:600; display:block; margin-bottom:4px;">Unified Folder / Title Name</label>
        <input type="text" id="mergeTitleInput" class="auth-input" style="width:100%; box-sizing:border-box; margin:0; text-align:left; letter-spacing:0;" placeholder="e.g. Black Clover or Four Knights of the Apocalypse">
      </div>

      <div style="display:flex; gap:10px; margin-bottom:10px;">
        <div style="flex:1.4;">
          <label style="font-size:0.75rem; color:#a5b4fc; font-weight:600; display:block; margin-bottom:4px;">Folder Type</label>
          <select id="mergeTypeSelect" class="auth-input" style="width:100%; box-sizing:border-box; margin:0; background:#12141d; color:#fff; text-align:left; letter-spacing:0;">
            <option value="true">📺 Series / Anime Folder</option>
            <option value="false">🎬 Movie Card (Same Folder)</option>
          </select>
        </div>
        <div style="flex:1;">
          <label style="font-size:0.75rem; color:#a5b4fc; font-weight:600; display:block; margin-bottom:4px;">Year (Opt.)</label>
          <input type="number" id="mergeYearInput" class="auth-input" style="width:100%; box-sizing:border-box; margin:0;" placeholder="e.g. 2024" min="1900" max="2099">
        </div>
      </div>

      <div style="margin-bottom:10px;">
        <label style="font-size:0.75rem; color:#a5b4fc; font-weight:600; display:block; margin-bottom:4px;">Category Hub</label>
        <select id="mergeCategorySelect" class="auth-input" style="width:100%; box-sizing:border-box; margin:0; background:#12141d; color:#fff; text-align:left; letter-spacing:0;">
          <option value="anime">⚔️ Anime</option>
          <option value="series">📺 Western TV Series</option>
          <option value="movies">🎬 Hollywood & Global Movies</option>
          <option value="kdrama">🌸 K-Drama & Asian Drama</option>
          <option value="african">🌍 African Cinema & Nollywood</option>
          <option value="bollywood">👳 Bollywood & Indian</option>
          <option value="cartoons">🎨 Cartoons & Animation</option>
        </select>
      </div>

      <div style="margin-bottom:14px; background:rgba(99,102,241,0.12); border:1px solid rgba(99,102,241,0.3); border-radius:8px; padding:8px 10px; display:flex; align-items:center; gap:8px;">
        <input type="checkbox" id="mergeRememberRule" checked style="width:16px; height:16px; accent-color:#6366f1; cursor:pointer;">
        <label for="mergeRememberRule" style="font-size:0.76rem; color:#e0e7ff; cursor:pointer; font-weight:600;">Remember rule &amp; auto-merge future uploads with these names</label>
      </div>

      <div style="display:flex; gap:8px;">
        <button onclick="closeMergeModal()" class="btn" style="flex:1; background:rgba(255,255,255,0.06); color:#94a3b8;">Cancel</button>
        <button onclick="submitMergeMedia()" class="btn" style="flex:1.6; background:linear-gradient(135deg, #6366f1, #8b5cf6); color:#fff; font-weight:700;">🔗 Merge Into One</button>
      </div>
    </div>
  </div>

  <!-- Edit Media Metadata Modal -->
  <div id="editModal" class="auth-overlay" style="display:none;">
    <div class="auth-card" style="max-width: 380px; text-align: left;">
      <div style="display:flex; align-items:center; gap:8px; margin-bottom:12px;">
        <span style="font-size:1.4rem;">✏️</span>
        <div>
          <h2 style="font-size:1.1rem; margin:0; color:#fff;">Edit Media Info</h2>
          <p style="font-size:0.75rem; color:#94a3b8; margin:0;">Fix title, season, episode, or category</p>
        </div>
      </div>

      <input type="hidden" id="editMid">

      <div style="margin-bottom:10px;">
        <label style="font-size:0.75rem; color:#a5b4fc; font-weight:600; display:block; margin-bottom:4px;">Title</label>
        <input type="text" id="editTitle" class="auth-input" style="width:100%; box-sizing:border-box; margin:0;" placeholder="e.g. Friends">
      </div>

      <div style="display:flex; gap:10px; margin-bottom:10px;">
        <div style="flex:1;">
          <label style="font-size:0.75rem; color:#a5b4fc; font-weight:600; display:block; margin-bottom:4px;">Release Year</label>
          <input type="number" id="editYear" class="auth-input" style="width:100%; box-sizing:border-box; margin:0;" placeholder="e.g. 2026" min="1900" max="2099">
        </div>
        <div style="flex:1;">
          <label style="font-size:0.75rem; color:#a5b4fc; font-weight:600; display:block; margin-bottom:4px;">TMDB ID (Optional)</label>
          <input type="number" id="editTmdbId" class="auth-input" style="width:100%; box-sizing:border-box; margin:0;" placeholder="e.g. 126947" min="1">
        </div>
      </div>

      <div style="margin-bottom:10px;">
        <label style="font-size:0.75rem; color:#a5b4fc; font-weight:600; display:block; margin-bottom:4px;">Type</label>
        <select id="editIsSeries" class="auth-input" style="width:100%; box-sizing:border-box; margin:0; background:#12141d; color:#fff;" onchange="toggleEditSeriesFields()">
          <option value="true">📺 TV / Web Series</option>
          <option value="false">🎬 Movie</option>
        </select>
      </div>

      <div id="editSeriesFields" style="display:flex; gap:10px; margin-bottom:10px;">
        <div style="flex:1;">
          <label style="font-size:0.75rem; color:#a5b4fc; font-weight:600; display:block; margin-bottom:4px;">Season #</label>
          <input type="number" id="editSeason" class="auth-input" style="width:100%; box-sizing:border-box; margin:0;" placeholder="1" min="1">
        </div>
        <div style="flex:1;">
          <label style="font-size:0.75rem; color:#a5b4fc; font-weight:600; display:block; margin-bottom:4px;">Episode #</label>
          <input type="number" id="editEpisode" class="auth-input" style="width:100%; box-sizing:border-box; margin:0;" placeholder="16" min="1">
        </div>
      </div>

      <div id="editApplyAllContainer" style="margin-bottom:10px; background:rgba(99,102,241,0.12); border:1px solid rgba(99,102,241,0.3); border-radius:8px; padding:8px 10px; display:flex; align-items:center; gap:8px;">
        <input type="checkbox" id="editApplyAll" style="width:16px; height:16px; accent-color:#6366f1; cursor:pointer;">
        <label for="editApplyAll" style="font-size:0.78rem; color:#e0e7ff; cursor:pointer; font-weight:600;">Apply Title, Year & Hub to ALL episodes in this series</label>
      </div>

      <div style="margin-bottom:14px;">
        <label style="font-size:0.75rem; color:#a5b4fc; font-weight:600; display:block; margin-bottom:4px;">Category Hub</label>
        <select id="editCategory" class="auth-input" style="width:100%; box-sizing:border-box; margin:0; background:#12141d; color:#fff;">
          <option value="series">📺 Western TV Series</option>
          <option value="movies">🎬 Hollywood & Global Movies</option>
          <option value="anime">⚔️ Anime</option>
          <option value="kdrama">🌸 K-Drama & Asian Drama</option>
          <option value="african">🌍 African Cinema & Nollywood</option>
          <option value="bollywood">👳 Bollywood & Indian</option>
          <option value="cartoons">🎨 Cartoons & Animation</option>
        </select>
      </div>

      <div style="display:flex; gap:8px;">
        <button onclick="closeEditModal()" class="btn" style="flex:1; background:rgba(255,255,255,0.06); color:#94a3b8;">Cancel</button>
        <button onclick="submitEditMedia()" class="btn" style="flex:1.5; background:linear-gradient(135deg, #10b981, #059669); color:#fff; font-weight:700;">💾 Save Changes</button>
      </div>
    </div>
  </div>

  <script>
    // Initialize Telegram WebApp API if inside Telegram
    if (window.Telegram && window.Telegram.WebApp) {
      window.Telegram.WebApp.ready();
      window.Telegram.WebApp.expand();
      try {
        window.Telegram.WebApp.setHeaderColor('#090a0f');
        window.Telegram.WebApp.setBackgroundColor('#090a0f');
      } catch(e) {}
    }

    let allMedia = [];
    let currentFilter = "all";
    let incompleteSubFilter = "all";
    let incompleteCatFilter = "all";
    let isSelectMode = false;
    let selectedIds = new Set();

    function showToast(text) {
      const toast = document.getElementById('copyToast');
      toast.textContent = text;
      toast.style.display = 'block';
      setTimeout(() => { toast.style.display = 'none'; }, 2200);
    }

    function copyToClipboard(text) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(() => {
          showToast("✅ Stream URL copied!");
        }).catch(() => {
          prompt("Copy Stream URL:", text);
        });
      } else {
        prompt("Copy Stream URL:", text);
      }
    }

    // Monetag Rewarded Interstitial Ad Integration
    function openWithAd(event, targetUrl) {
      if (event) {
        try { event.preventDefault(); } catch(e) {}
      }

      function proceed() {
        if (window.Telegram?.WebApp?.openLink) {
          window.Telegram.WebApp.openLink(targetUrl);
        } else {
          window.open(targetUrl, '_blank');
        }
      }

      // Check if Monetag SDK is loaded and available
      if (typeof show_12146431 === 'function') {
        show_12146431()
          .then(() => {
            proceed();
          })
          .catch((err) => {
            console.warn('Monetag ad error or closed:', err);
            proceed();
          });
      } else {
        proceed();
      }
    }

    function showAuthModal() {
      document.getElementById('authModal').style.display = 'flex';
      document.getElementById('adminKeyInput').focus();
    }

    function hideAuthModal() {
      document.getElementById('authModal').style.display = 'none';
    }

    function getAuthHeaders() {
      const headers = { 'Content-Type': 'application/json' };
      const tgInit = window.Telegram?.WebApp?.initData;
      if (tgInit) {
        headers['X-Telegram-Init-Data'] = tgInit;
      }
      const urlKey = new URLSearchParams(window.location.search).get('admin_key');
      const storedKey = sessionStorage.getItem('filmhouse_admin_key') || urlKey;
      if (storedKey) {
        headers['X-Admin-Key'] = storedKey;
      }
      return headers;
    }

    async function refreshLibrary(event) {
      if (event) event.stopPropagation();
      const btn = document.getElementById('refreshBtn');
      const icon = document.getElementById('refreshIcon');
      if (btn) btn.disabled = true;
      if (icon) icon.classList.add('spinning');

      try {
        await loadMedia(true);
      } finally {
        setTimeout(() => {
          if (btn) btn.disabled = false;
          if (icon) icon.classList.remove('spinning');
        }, 400);
      }
    }

    function safeParseJson(rawText) {
      if (!rawText || typeof rawText !== 'string') return null;
      const trimmed = rawText.trim();
      try {
        return JSON.parse(trimmed);
      } catch (e) {
        const sIdx = trimmed.indexOf('{');
        const eIdx = trimmed.lastIndexOf('}');
        if (sIdx !== -1 && eIdx > sIdx) {
          try {
            return JSON.parse(trimmed.substring(sIdx, eIdx + 1));
          } catch (inner) {}
        }
        const aIdx = trimmed.indexOf('[');
        const aeIdx = trimmed.lastIndexOf(']');
        if (aIdx !== -1 && aeIdx > aIdx) {
          try {
            return JSON.parse(trimmed.substring(aIdx, aeIdx + 1));
          } catch (inner) {}
        }
        throw new Error(trimmed.substring(0, 40));
      }
    }

    async function loadMedia(isManualRefresh = false) {
      const statsBadge = document.getElementById('statsBadge');
      if (statsBadge && isManualRefresh) statsBadge.textContent = 'Loading...';
      try {
        const tgInit = window.Telegram?.WebApp?.initData || '';
        const urlKey = new URLSearchParams(window.location.search).get('admin_key') || '';
        if (urlKey) {
          try { sessionStorage.setItem('filmhouse_admin_key', urlKey); } catch(e) {}
        }
        const storedKey = sessionStorage.getItem('filmhouse_admin_key') || urlKey;

        let apiUrl = '/api/media';
        const params = new URLSearchParams();
        if (tgInit) params.append('tgWebAppData', tgInit);
        if (storedKey) params.append('admin_key', storedKey);
        if (isManualRefresh) {
          params.append('refresh', '1');
          params.append('_t', String(Date.now()));
        }
        const qs = params.toString();
        if (qs) apiUrl += '?' + qs;

        let res;
        try {
          res = await fetch(apiUrl, { headers: getAuthHeaders() });
        } catch (fetchErr) {
          // Auto-retry once in case the server was starting up or pre-warming cache
          console.warn("Initial media fetch failed, retrying in 1.2s...", fetchErr);
          await new Promise(r => setTimeout(r, 1200));
          res = await fetch(apiUrl, { headers: getAuthHeaders() });
        }

        if (res.status === 401 || res.status === 403) {
          if (statsBadge) statsBadge.textContent = 'Auth Required';
          showAuthModal();
          return;
        }

        if (!res.ok) {
          throw new Error(`Server status ${res.status}`);
        }

        const rawText = await res.text();
        const data = safeParseJson(rawText);
        if (!data || !data.success) {
          throw new Error((data && data.error) || 'Invalid server response');
        }

        hideAuthModal();
        allMedia = data.items || [];
        if (statsBadge) statsBadge.textContent = `${allMedia.length} Titles`;
        updateCategoryCounts();
        renderMedia();
        fetchAuditData();

        if (isManualRefresh) {
          showToast(`🔄 Library refreshed! (${allMedia.length} titles)`);
        }

        // Quietly preload Monetag ad in background
        try {
          if (typeof show_12146431 === 'function') {
            show_12146431({ type: 'preload' });
          }
        } catch(e) {}
      } catch (e) {
        console.error("loadMedia error:", e);
        if (statsBadge) statsBadge.textContent = 'Connection Error';
        if (isManualRefresh) {
          showToast('⚠️ Refresh failed: ' + (e.message || 'Check network connection.'));
        } else {
          document.getElementById('mediaGrid').innerHTML = `
            <div class="empty-state">
              <p>⚠️ Failed to load media: ${escapeHtml(e.message || 'Check network connection')}.</p>
              <button onclick="loadMedia(true)" class="btn btn-watch" style="margin-top:12px; display:inline-block;">🔄 Retry</button>
            </div>`;
        }
      }
    }

    async function submitAuth() {
      const input = document.getElementById('adminKeyInput');
      const key = input.value.trim();
      const err = document.getElementById('authError');
      if (!key) return;

      sessionStorage.setItem('filmhouse_admin_key', key);
      try {
        const res = await fetch('/api/media?admin_key=' + encodeURIComponent(key), {
          headers: getAuthHeaders()
        });

        if (res.ok) {
          const rawText = await res.text();
          const data = safeParseJson(rawText);
          if (data && data.success) {
            err.style.display = 'none';
            hideAuthModal();
            allMedia = data.items || [];
            document.getElementById('statsBadge').textContent = `${allMedia.length} Titles`;
            updateCategoryCounts();
            renderMedia();
            fetchAuditData();
            return;
          }
        }
        err.textContent = '❌ Incorrect Admin Passcode or Unauthorized Account.';
        err.style.display = 'block';
      } catch (e) {
        err.textContent = '❌ Connection failed.';
        err.style.display = 'block';
      }
    }

    // Toggle Multi-Select Mode
    function toggleSelectMode() {
      isSelectMode = !isSelectMode;
      const btn = document.getElementById('selectToggleBtn');
      const bulkBar = document.getElementById('bulkActionBar');
      const grid = document.getElementById('mediaGrid');

      if (isSelectMode) {
        btn.classList.add('active');
        btn.textContent = 'Done';
        bulkBar.style.display = 'flex';
        grid.classList.add('select-mode-active');
      } else {
        exitSelectMode();
      }
      updateBulkUI();
    }

    function exitSelectMode() {
      isSelectMode = false;
      selectedIds.clear();
      document.getElementById('selectToggleBtn').classList.remove('active');
      document.getElementById('selectToggleBtn').textContent = '☑️ Select';
      document.getElementById('bulkActionBar').style.display = 'none';
      document.getElementById('mediaGrid').classList.remove('select-mode-active');
      document.querySelectorAll('.media-card, .episode-row, .quality-version-row, .series-folder-card, .multi-quality-card').forEach(c => c.classList.remove('selected'));
      document.querySelectorAll('.card-checkbox input').forEach(cb => cb.checked = false);
    }

    function onCardCheck(event, messageId) {
      event.stopPropagation();
      const card = document.getElementById(`card-${messageId}`);
      if (event.target.checked) {
        selectedIds.add(messageId);
        card?.classList.add('selected');
      } else {
        selectedIds.delete(messageId);
        card?.classList.remove('selected');
      }
      updateBulkUI();
    }

    function onGroupCheck(event, canonicalKey) {
      event.stopPropagation();
      const meta = window.seriesMetaMap && window.seriesMetaMap[canonicalKey];
      const mids = (meta && meta.mids) || [];
      if (event.target.checked) {
        mids.forEach(id => selectedIds.add(id));
      } else {
        mids.forEach(id => selectedIds.delete(id));
      }
      updateBulkUI();
      renderMedia();
    }

    function onMovieGroupCheck(event, groupKey) {
      event.stopPropagation();
      const mids = (window.movieGroupMap && window.movieGroupMap[groupKey]) || [];
      if (event.target.checked) {
        mids.forEach(id => selectedIds.add(id));
      } else {
        mids.forEach(id => selectedIds.delete(id));
      }
      updateBulkUI();
      renderMedia();
    }

    function toggleSelectAll() {
      const query = document.getElementById('searchInput').value.toLowerCase().trim();
      const visible = allMedia.filter(item => {
        const titleMatch = (item.display_name || item.file_name || item.series_title || '').toLowerCase().includes(query);
        if (!titleMatch) return false;
        if (currentFilter === "all") return true;
        if (currentFilter === "incomplete" || currentFilter === "single_ep") {
          if (!item.is_series || !item.series_title) return false;
          const k = getCanonicalSeriesKey(item.series_title);
          const auditInfo = getActiveAuditInfo(k, item.series_title);
          if (!auditInfo) return false;
          const itemCat = item.category || auditInfo.category || 'series';
          if (incompleteCatFilter !== 'all' && itemCat !== incompleteCatFilter) return false;
          if (incompleteSubFilter !== 'all') {
            const sumTypes = (auditInfo.seasons_summary || []).map(s => s.issue_type || 'tail');
            const topTypes = Array.isArray(auditInfo.issue_types) ? auditInfo.issue_types : [];
            if (!sumTypes.includes(incompleteSubFilter) && !topTypes.includes(incompleteSubFilter)) return false;
          }
          return true;
        }
        const itemCat = item.category || (item.is_series ? 'series' : 'movies');
        return itemCat === currentFilter;
      });

      if (selectedIds.size === visible.length && visible.length > 0) {
        selectedIds.clear();
      } else {
        visible.forEach(item => selectedIds.add(item.message_id));
      }
      renderMedia();
      updateBulkUI();
    }

    function updateBulkUI() {
      const count = selectedIds.size;
      const countBadge = document.getElementById('selectedCountBadge');
      const deleteBtn = document.getElementById('bulkDeleteBtn');
      const bulkCatBtn = document.getElementById('bulkCatBtn');
      const bulkMergeBtn = document.getElementById('bulkMergeBtn');
      const selectAllLabel = document.getElementById('selectAllLabel');

      countBadge.textContent = `${count} Selected`;
      deleteBtn.disabled = count === 0;
      deleteBtn.textContent = count > 0 ? `🗑️ Delete (${count})` : '🗑️ Delete';
      if (bulkCatBtn) {
        bulkCatBtn.disabled = count === 0;
        bulkCatBtn.textContent = count > 0 ? `🏷️ Category (${count})` : '🏷️ Category';
      }
      if (bulkMergeBtn) {
        bulkMergeBtn.disabled = count < 2;
        bulkMergeBtn.textContent = count >= 2 ? `🔗 Merge (${count})` : '🔗 Merge';
      }

      const visibleCount = document.querySelectorAll('.media-card, .episode-row, .quality-version-row').length;
      selectAllLabel.textContent = (count === visibleCount && visibleCount > 0) ? 'None' : 'All';
    }

    function openMergeModal() {
      if (selectedIds.size < 2) {
        showToast("⚠️ Select at least 2 files or folders to merge.");
        return;
      }
      const selectedItems = allMedia.filter(m => selectedIds.has(m.message_id));
      if (selectedItems.length < 2) return;

      // Gather unique candidate titles from selected items for 1-tap selection
      const titleSet = new Map();
      const catCounts = {};
      let seriesVotes = 0;
      let movieVotes = 0;
      let detectedYear = null;

      selectedItems.forEach(it => {
        const rawT = it.series_title || (it.display_name || it.file_name || '').replace(/\s*[\[\(].*$/, '').trim();
        if (rawT && !titleSet.has(rawT.toLowerCase())) {
          titleSet.set(rawT.toLowerCase(), rawT);
        }
        const c = it.category || (it.is_series ? 'series' : 'movies');
        catCounts[c] = (catCounts[c] || 0) + 1;
        if (it.is_series) seriesVotes++; else movieVotes++;
        if (it.year && !detectedYear) detectedYear = it.year;
      });

      const candidates = Array.from(titleSet.values());
      const topCat = Object.entries(catCounts).sort((a, b) => b[1] - a[1])[0]?.[0] || 'anime';
      const defaultIsSeries = seriesVotes > 0;
      const defaultTitle = candidates.find(t => t.length >= 3) || candidates[0] || '';

      document.getElementById('mergeModalDesc').textContent = `Combine ${selectedItems.length} selected files into one unified folder`;
      document.getElementById('mergeTitleInput').value = defaultTitle;
      document.getElementById('mergeTypeSelect').value = defaultIsSeries ? 'true' : 'false';
      document.getElementById('mergeCategorySelect').value = topCat;
      document.getElementById('mergeYearInput').value = detectedYear || '';
      document.getElementById('mergeRememberRule').checked = true;

      const chipsEl = document.getElementById('mergeTitleChips');
      const chipsLbl = document.getElementById('mergeTitleChipsLabel');
      if (candidates.length > 0) {
        chipsLbl.style.display = 'block';
        chipsEl.innerHTML = candidates.map(t =>
          `<button type="button" class="merge-chip" onclick="document.getElementById('mergeTitleInput').value = this.dataset.title" data-title="${escapeHtml(t)}">${escapeHtml(t)}</button>`
        ).join('');
      } else {
        chipsLbl.style.display = 'none';
        chipsEl.innerHTML = '';
      }

      document.getElementById('mergeModal').style.display = 'flex';
    }

    function closeMergeModal() {
      document.getElementById('mergeModal').style.display = 'none';
    }

    async function submitMergeMedia() {
      const targetTitle = document.getElementById('mergeTitleInput').value.trim();
      const isSeries = document.getElementById('mergeTypeSelect').value === 'true';
      const category = document.getElementById('mergeCategorySelect').value;
      const rawYear = document.getElementById('mergeYearInput').value.trim();
      const year = rawYear ? parseInt(rawYear) : null;
      const rememberRule = Boolean(document.getElementById('mergeRememberRule')?.checked);
      const mids = Array.from(selectedIds);

      if (!targetTitle || mids.length < 2) {
        alert("Please enter a unified folder/title name and select at least 2 items.");
        return;
      }

      closeMergeModal();
      showToast("🔗 Merging into one folder...");

      try {
        const res = await fetch('/api/media/merge', {
          method: 'POST',
          headers: getAuthHeaders(),
          body: JSON.stringify({
            message_ids: mids,
            target_title: targetTitle,
            is_series: isSeries,
            category: category,
            year: year,
            remember_rule: rememberRule
          })
        });
        const data = await res.json();
        if (data.success) {
          showToast(`✅ Merged ${data.updated_count} files into "${targetTitle}"!`);
          exitSelectMode();
          await loadMedia(true);
        } else {
          alert("Error merging folder: " + (data.error || "Unknown error"));
        }
      } catch (e) {
        alert("Failed to merge folder: " + e.message);
      }
    }

    async function executeBulkDelete() {
      const count = selectedIds.size;
      if (count === 0) return;
      if (!confirm(`Permanently delete ${count} selected files from your storage channel?`)) return;

      const idsToDelete = Array.from(selectedIds);
      try {
        const res = await fetch('/api/media/delete', {
          method: 'POST',
          headers: getAuthHeaders(),
          body: JSON.stringify({ message_ids: idsToDelete })
        });
        const result = await res.json();
        if (result.success) {
          showToast(`🗑️ ${count} items deleted!`);
          allMedia = allMedia.filter(m => !selectedIds.has(m.message_id));
          document.getElementById('statsBadge').textContent = `${allMedia.length} Titles`;
          updateCategoryCounts();
          exitSelectMode();
          renderMedia();
        } else {
          alert("Error: " + (result.error || "Could not delete items."));
        }
      } catch (e) {
        alert("Failed to delete items: " + e.message);
      }
    }

    async function deleteMedia(messageId, optionalTitle) {
      const item = allMedia.find(m => m.message_id === messageId);
      const title = optionalTitle || (item && (item.display_name || item.file_name)) || 'this media';
      if (!confirm(`Delete "${title}" from your storage channel permanently?`)) return;
      try {
        const res = await fetch('/api/media/delete', {
          method: 'POST',
          headers: getAuthHeaders(),
          body: JSON.stringify({ message_ids: [messageId] })
        });
        const result = await res.json();
        if (result.success) {
          showToast("🗑️ Media deleted successfully!");
          allMedia = allMedia.filter(m => m.message_id !== messageId);
          document.getElementById('statsBadge').textContent = `${allMedia.length} Titles`;
          updateCategoryCounts();
          renderMedia();
        } else {
          alert("Error: " + (result.error || "Could not delete."));
        }
      } catch (e) {
        alert("Failed to delete media.");
      }
    }

    function escapeHtml(str) {
      if (!str) return '';
      return String(str)
        .replace(/&/g, '&amp;')
        .replace(/'/g, '&#39;')
        .replace(/"/g, '&quot;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');
    }

    // Safe Canonical Key Generator (strips punctuation and apostrophes so keys never break HTML attributes)
    function getCanonicalSeriesKey(rawTitle) {
      if (!rawTitle) return '';
      let norm = String(rawTitle).toLowerCase().replace(/['’`]/g, '');
      norm = norm.replace(/&/g, ' and ');
      norm = norm.replace(/[^a-z0-9\s]/g, ' ');
      norm = norm.trim().replace(/\s+/g, '_');

      // Strip leading season or "series_" prefix (e.g. "s01_the_early_spring", "series_one_of_us_is_lying")
      norm = norm.replace(/^s\d{1,2}_+/, '');
      norm = norm.replace(/^(tv_)?series_+(?!of_unfortunate)/, '');

      // Universal article stripper: "the_", "a_", "an_" so titles with/without articles unite automatically!
      norm = norm.replace(/^(the|a|an)_+/, '');

      // Strip leading and trailing End / Finale markers (never strip "End of ...")
      norm = norm.replace(/^(the_)?(end|finale|final)_(?!of_)/, '');
      norm = norm.replace(/_+(the_)?(end|finale|final)$/, '');

      // Proactively strip trailing part, season, volume, year, resolution, codec, and release descriptors
      for (let i = 0; i < 4; i++) {
        norm = norm.replace(/_(season|s|s\d{1,2}|part|pt|vol|volume|book|chapter|cdrama|kdrama|series|miniseries|tv|complete|full|hd|sd|hq|fhd|uhd|4k|2160p|1440p|1080p|720p|576p|540p|480p|360p|240p|264|265|x264|x265|h264|h265|fi|fil|film|filmh|filmho|filmhou|filmhous|filmhouse|telegram|d)(_\d+)*$/g, '');
        norm = norm.replace(/_\d{4}$/g, '');
      }
      norm = norm.replace(/_[0-9]$/, '');

      // Strip A.K.A. suffix and any residual resolution/descriptors
      norm = norm.replace(/_a_k_a_.*$/, '').replace(/^_+|_+$/g, '');

      // Known Franchise Aliases
      if (norm === 'forever' || norm.startsWith('forever_')) return 'forever';
      if (norm.startsWith('avatar_aang') || norm.startsWith('avatar_the_last_airbender') || norm.startsWith('legend_of_aang') || norm.includes('last_airbender')) return 'avatar_the_last_airbender';
      if (norm.includes('ossan_newbie_adventurer')) return 'the_ossan_newbie_adventurer';
      if (norm.includes('undefeated_bahamut')) return 'undefeated_bahamut_chronicle';
      if (norm.includes('knights_of_the_apocalypse')) return 'four_knights_of_the_apocalypse';
      if (norm.includes('let_this_grieving_soul_retire')) return 'let_this_grieving_soul_retire';
      if (norm === 'gods_game' || norm === 'gods_games_we_play') return 'gods_games_we_play';
      if (norm.startsWith('irregular_at_magic')) return 'the_irregular_at_magic_high_school';
      if (norm.startsWith('fog_hill_of_five')) return 'fog_hill_of_five_elements';
      if (norm.includes('marvel_disk_wars')) return 'marvel_disk_wars_the_avengers';
      if (norm.includes('agents_of_s_h_i_e_l') || norm.includes('agent_of_shield')) return norm.includes('slingshot') ? 'marvels_agents_of_shield_slingshot' : 'marvels_agents_of_shield';
      if (norm.includes('moon_girl_and_devil_dinosaur')) return 'marvels_moon_girl_and_devil_dinosaur';
      if (norm.includes('avengers_earths_mightiest_heroes')) return 'avengers_earths_mightiest_heroes';
      if (norm.includes('avengers_assemble') || norm.includes('avengers_ultron_revolution') || norm.includes('avengers_secret_wars')) return 'marvels_avengers_assemble';
      if (norm.includes('x_men_97')) return 'x_men_97';
      if (norm.includes('silver_surfer') && norm.includes('animated')) return 'silver_surfer_the_animated_series';
      if (norm === 'lioness' || norm === 'special_ops_lioness') return 'special_ops_lioness';
      if (norm.includes('end_of_the_fucking_world') || norm.includes('end_of_the_f_ing_world') || norm.startsWith('end_of_the_f')) return 'the_end_of_the_f_ing_world';
      if (norm.includes('legend_of_korra')) return 'the_legend_of_korra';
      if (norm.includes('one_of_us_is_lying') || norm.includes('on_of_us_is_lying') || norm === 'of_us_is_lying') return 'one_of_us_is_lying';
      if (norm.startsWith('wandavision')) return 'wandavision';
      if (norm.includes('casa_de_papel') || norm.includes('money_heist')) return 'money_heist';
      if (norm.includes('tales_of_ladybug') || norm.includes('miraculous')) return 'miraculous_tales_of_ladybug_and_cat_noir';
      if (norm.includes('baker_and_the_beauty')) return 'the_baker_and_the_beauty';
      if (norm.includes('on_my_block')) return 'on_my_block';
      if (norm.includes('love_other_than_yours')) return 'a_love_other_than_yours';
      if (norm.startsWith('girls_hostel')) return 'girls_hostel';
      if (norm.includes('generator_rex')) return 'generator_rex';
      if (norm.includes('trinkets')) return 'trinkets';
      if (norm.includes('alrawabi_school_for_girls')) return 'alrawabi_school_for_girls';
      if (norm.startsWith('macgyver')) return 'macgyver';
      if (norm.startsWith('love_in_disguise')) return 'love_in_disguise';
      if (norm.startsWith('maxton_hall')) return 'maxton_hall';
      if (norm === 'mother_of_the_bride' || norm === 'mother_of_the_brides' || norm === 'mother_of_brides') return 'mother_of_the_brides';
      if (norm.startsWith('a_good_day_to_be_a_dog') || norm.includes('good_day_to_be_a_dog')) return 'a_good_day_to_be_a_dog';
      if (norm.startsWith('hidden_love')) return 'hidden_love';
      if (norm === 'arcane' || norm.startsWith('arcane_league_of_legends')) return 'arcane';
      if (norm.startsWith('flex_x_cop') || norm.startsWith('flexxcop') || norm.startsWith('flex_cop') || norm.includes('flex_x_cop') || norm.includes('flex_cop')) return 'flex_x_cop';
      if (norm.includes('mr_bean') && norm.includes('animated')) return 'mr_bean_the_animated_series';
      if (norm.startsWith('mr_bean') || norm.startsWith('mrbean') || (norm.includes('bean') && !norm.includes('lord_of_the_beans'))) return 'mr_bean';
      if (norm.startsWith('georgie_and_mandy')) return 'georgie_and_mandys_first_marriage';
      if (norm.includes('ruthless')) return 'tyler_perrys_ruthless';
      if (norm.includes('sista')) return 'tyler_perrys_sistas';
      if (norm.includes('oval')) return 'tyler_perrys_the_oval';
      if (norm.includes('zatima')) return 'tyler_perrys_zatima';
      if (norm.startsWith('wings') || (norm.includes('wing') && (norm.includes('innovat') || norm.includes('initiat')))) return 'the_wings_initiative';
      if (norm.startsWith('low_priest')) return 'the_low_priest';
      if (norm.startsWith('koleoso')) return 'koleoso';
      if (norm === 'black_ish' || norm === 'blackish' || norm === 'black') return 'black_ish';
      if (norm === 'grown_ish' || norm === 'grownish') return 'grown_ish';
      if (norm === 'mixed_ish' || norm === 'mixedish') return 'mixed_ish';
      if (norm === 'utd' || norm === 'under_the_dome') return 'under_the_dome';
      if (norm === 'tvd' || norm === 'vampire_diaries' || norm === 'the_vampire_diaries' || norm === 'the') return 'the_vampire_diaries';
      if (norm.startsWith('noobees')) return 'noobees';
      if (norm.includes('adthe_bible') || norm.includes('ad_the_bible') || norm.includes('a_d_the_bible')) return 'a_d_the_bible_continues';
      if (norm.includes('kaibutsu') || norm === 'my_little_monster') return 'my_little_monster';
      if (norm.includes('fixie') || norm === 'the_fixies') return 'the_fixies';
      if (norm.startsWith('veggietales')) return 'veggietales';
      if (norm.includes('anikulapo')) return 'anikulapo_rise_of_the_spectre';
      if (norm.startsWith('aiyetoro')) return 'aiyetoro_town';
      if (norm.startsWith('testament')) return 'the_testaments';
      if (norm.includes('aang') || norm.includes('airbender')) return 'avatar_the_last_airbender';
      if (norm.includes('nero_the_assassin')) return 'nero_the_assassin';

      return norm;
    }

    function stripSeriesSuffix(key) {
      return key.replace(/_(part|pt|vol|volume|book|chapter|season|s|kdrama|cdrama|series|miniseries|complete|full)(_?\d+)*$/ig, '');
    }

    function canMergeKeys(keyA, keyB) {
      if (!keyA || !keyB) return false;
      if (keyA === keyB) return true;
      const baseA = stripSeriesSuffix(keyA);
      const baseB = stripSeriesSuffix(keyB);
      if (baseA.length >= 4 && baseA === baseB) return true;
      const [shorter, longer] = keyA.length < keyB.length ? [keyA, keyB] : [keyB, keyA];
      if (shorter.length >= 4 && longer.startsWith(shorter + '_')) {
        const diff = longer.slice(shorter.length + 1);
        if (/^(part|pt|vol|volume|book|chapter|season|s|kdrama|cdrama|series|miniseries|complete|full|\d{1,4})(_?\d+)*$/i.test(diff)) {
          return true;
        }
      }
      return false;
    }

    function getCleanFolderTitle(rawTitle) {
      if (!rawTitle) return '';
      const col = String(rawTitle).toLowerCase().replace(/[^a-z0-9]/g, '');
      if (col === 'blackish' || col === 'black') return 'Black-ish';
      if (col === 'grownish') return 'Grown-ish';
      if (col === 'mixedish') return 'Mixed-ish';
      if (col === 'utd' || col === 'underthedome') return 'Under the Dome';
      if (col === 'tvd' || col === 'thevampirediaries' || col === 'vampirediaries' || col === 'the') return 'The Vampire Diaries';
      if (col.startsWith('agooddaytobeadog')) return 'A Good Day to Be a Dog';
      if (col.startsWith('hiddenlove')) return 'Hidden Love';
      if (col.startsWith('noobees')) return 'Noobees';
      if (col.includes('adthebible') || col.includes('adthebiblecontinues')) return 'A.D. The Bible Continues';
      if (col.includes('kaibutsu') || col === 'mylittlemonster') return 'My Little Monster';
      if (col.includes('fixie') || col === 'thefixies') return 'The Fixies';
      if (col.startsWith('veggietales')) return 'VeggieTales';
      if (col.includes('anikulapo')) return 'Aníkúlápó: Rise of the Spectre';
      if (col.startsWith('aiyetoro')) return 'Aiyetoro Town';
      if (col.startsWith('testament')) return 'The Testaments';
      if (col.includes('aang') || col.includes('airbender')) return 'Avatar: The Last Airbender';
      if (col.includes('nerotheassassin')) return 'Néro The Assassin';

      if (col === 'arcane' || col.startsWith('arcaneleagueoflegends')) return 'Arcane';
      if (col.includes('ossannewbieadventurer')) return 'The Ossan Newbie Adventurer';
      if (col.includes('undefeatedbahamut')) return 'Undefeated Bahamut Chronicle';
      if (col.includes('knightsoftheapocalypse')) return 'Four Knights of the Apocalypse';
      if (col.includes('letthisgrievingsoulretire')) return 'Let This Grieving Soul Retire';
      if (col === 'godsgame' || col === 'godsgamesweplay') return "Gods' Games We Play";
      if (col.startsWith('irregularatmagic')) return 'The Irregular at Magic High School';
      if (col.startsWith('foghillooffive') || col.startsWith('foghilloffive')) return 'Fog Hill of Five Elements';
      if (col.includes('marveldiskwars')) return 'Marvel Disk Wars: The Avengers';
      if (col.includes('agentsofshiel') || col.includes('agentofshield')) return col.includes('slingshot') ? "Marvel's Agents of S.H.I.E.L.D.: Slingshot" : "Marvel's Agents of S.H.I.E.L.D.";
      if (col.includes('moongirlanddevildinosaur')) return "Marvel's Moon Girl and Devil Dinosaur";
      if (col.includes('avengersearthsmightiestheroes')) return "The Avengers: Earth's Mightiest Heroes";
      if (col.includes('avengersassemble') || col.includes('avengersultronrevolution') || col.includes('avengerssecretwars')) return "Marvel's Avengers Assemble";
      if (col.includes('xmen97')) return "X-Men '97";
      if (col.includes('silversurfer') && col.includes('animated')) return 'Silver Surfer: The Animated Series';
      if (col === 'lioness' || col === 'specialopslioness') return 'Special Ops: Lioness';
      if (col.includes('endofthefuckingworld') || col.includes('endofthefingworld') || col === 'ofthefkingworld' || col === 'ofthefingworld') return 'The End of the F***ing World';
      if (col.startsWith('maxtonhall')) return 'Maxton Hall';
      if (col === 'motherofthebride' || col === 'motherofthebrides' || col === 'motherofbrides') return 'Mother Of The Brides';
      if (col.includes('oneofusislying') || col.includes('onofusislying') || col === 'ofusislying') return 'One of Us Is Lying';
      if (col.startsWith('wandavision')) return 'WandaVision';
      if (col.includes('legendofkorra')) return 'The Legend of Korra';
      if (col.includes('casadepapel') || col.includes('moneyheist')) return 'Money Heist';
      if (col.includes('talesofladybug') || col.includes('miraculous')) return 'Miraculous: Tales of Ladybug & Cat Noir';
      if (col.includes('bakerandthebeauty')) return 'The Baker and the Beauty';
      if (col.includes('onmyblock')) return 'On My Block';
      if (col.includes('loveotherthanyours')) return 'A Love Other Than Yours';

      let clean = String(rawTitle).replace(/[™®©#\[\]]/g, '').trim();
      clean = clean.replace(/^(tv\s+)?series\s+(?!of\s+unfortunate)/i, '');
      clean = clean.replace(/^s\d{1,2}\s+/i, '');
      clean = clean.replace(/\s+s\d{1,2}$/i, '');
      clean = clean.replace(/^(the\s+)?(end|finale|final)\s+(?!of\b)/i, '');
      clean = clean.replace(/[\s\.\-_]+(the\s+)?(end|finale|final)$/i, '');
      clean = clean.replace(/\b(2160p|1440p|1080p|720p|576p|540p|480p|360p|240p|264|265|x264|x265|h264|h265)\b/gi, '');
      for (let i = 0; i < 3; i++) {
        clean = clean.replace(/\(\s*(part|pt|vol|volume|book|chapter|season|s)\s*\d*\s*\)/gi, '');
        clean = clean.replace(/[\s\.\-_]+(part|pt|vol|volume|book|chapter|season|s)\s*\d*$/i, '');
        clean = clean.replace(/[\s\.\-_]+(kdrama|cdrama|k-drama|c-drama|series|tv|miniseries|mini-series|complete|full|telegram|fi|fil|film|filmh|filmho|filmhou|filmhous|d)$/i, '');
        clean = clean.replace(/[\s\.\-_]+\(?\d{4}\)?$/i, '');
        clean = clean.replace(/\s+/g, ' ').trim();
      }
      return clean || rawTitle;
    }

    // Track expanded folders, collapsed seasons, and 50-ep range tabs
    const expandedFolders = new Set();
    const collapsedSeasons = new Set();
    window.seasonDataMap = {};
    window.seasonRangeMap = {};
    window.activeEpRange = {};
    window.movieGroupMap = {};

    function setSeasonEpRange(event, seasonKey, rangeIdx) {
      if (event) event.stopPropagation();
      window.activeEpRange[seasonKey] = rangeIdx;
      renderMedia();
    }

    function copyRangeLinks(event, seasonKey, label) {
      if (event) event.stopPropagation();
      const eps = (window.seasonRangeMap && window.seasonRangeMap[seasonKey]) || [];
      if (!eps || eps.length === 0) return;
      const text = eps.map(e => {
        const epNum = e.episode || 1;
        const epLabel = (e.end_episode && e.end_episode > epNum) ? `${epNum}–${e.end_episode}` : `${epNum}`;
        return `• Ep ${epLabel}: ${e.stream_url}`;
      }).join('\n');
      copyToClipboard(text);
      showToast(`📋 Copied ${eps.length} links (${label})!`);
    }

    function toggleFolder(key) {
      if (expandedFolders.has(key)) {
        expandedFolders.delete(key);
      } else {
        expandedFolders.add(key);
      }
      renderMedia();
    }

    function isFolderExpanded(groupKey) {
      return expandedFolders.has(groupKey);
    }

    function toggleSeason(event, seasonKey) {
      if (event) event.stopPropagation();
      if (collapsedSeasons.has(seasonKey)) {
        collapsedSeasons.delete(seasonKey);
      } else {
        collapsedSeasons.add(seasonKey);
      }
      renderMedia();
    }

    function isSeasonExpanded(seasonKey) {
      return !collapsedSeasons.has(seasonKey);
    }

    function copyAllSeasonLinks(event, seasonKey, seasonNum) {
      if (event) event.stopPropagation();
      const eps = (window.seasonDataMap && window.seasonDataMap[seasonKey]) || [];
      if (!eps || eps.length === 0) return;
      const text = eps.map(e => `• Ep ${e.episode || 1}: ${e.stream_url}`).join('\n');
      copyToClipboard(text);
      showToast(`📋 Copied all ${eps.length} links for Season ${seasonNum}!`);
    }

    // FilmHouse Category Definitions (Hollywood Movies & Western Series start first as requested)
    const CATEGORIES = [
      { id: 'movies', name: 'Hollywood & Global Movies', icon: '🎬', tag: 'Hollywood' },
      { id: 'series', name: 'Western TV Series', icon: '📺', tag: 'Series' },
      { id: 'anime', name: 'Anime', icon: '⚔️', tag: 'Anime' },
      { id: 'kdrama', name: 'K-Drama & Asian Drama', icon: '🌸', tag: 'K-Drama' },
      { id: 'african', name: 'African Cinema & Series', icon: '🌍', tag: 'African' },
      { id: 'bollywood', name: 'Bollywood & Indian Cinema', icon: '👳', tag: 'Bollywood' },
      { id: 'cartoons', name: 'Cartoons & Animation', icon: '🎨', tag: 'Cartoons' },
    ];

    function getCategoryObj(catId) {
      return CATEGORIES.find(c => c.id === catId) || CATEGORIES[0];
    }

    window.auditData = null;
    window.completedSeasons = new Set();

    function syncCompletedSeasons() {
      try {
        const local = JSON.parse(localStorage.getItem('filmhouse_completed_seasons') || '[]');
        if (Array.isArray(local)) local.forEach(k => window.completedSeasons.add(k));
      } catch (e) {}
      if (window.auditData && window.auditData.completed_seasons) {
        Object.keys(window.auditData.completed_seasons).forEach(k => {
          if (window.auditData.completed_seasons[k]) window.completedSeasons.add(k);
        });
      }
    }
    syncCompletedSeasons();

    async function toggleSeasonComplete(e, canonicalKey, seasonNum) {
      if (e) e.stopPropagation();
      const sKey = `${canonicalKey}__s${seasonNum}`;
      const willBeComplete = !window.completedSeasons.has(sKey);
      if (willBeComplete) {
        window.completedSeasons.add(sKey);
      } else {
        window.completedSeasons.delete(sKey);
      }
      try {
        localStorage.setItem('filmhouse_completed_seasons', JSON.stringify(Array.from(window.completedSeasons)));
      } catch (err) {}
      updateCategoryCounts();
      renderMedia();

      try {
        const tgInit = window.Telegram?.WebApp?.initData || '';
        const urlKey = new URLSearchParams(window.location.search).get('admin_key') || '';
        const storedKey = sessionStorage.getItem('filmhouse_admin_key') || urlKey;
        const params = new URLSearchParams();
        if (tgInit) params.append('tgWebAppData', tgInit);
        if (storedKey) params.append('admin_key', storedKey);
        if (isManualRefresh) {
          params.append('refresh', '1');
          params.append('_t', String(Date.now()));
        }
        const qs = params.toString();
        const url = '/api/audit/toggle-complete' + (qs ? '?' + qs : '');

        const res = await fetch(url, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            ...getAuthHeaders()
          },
          body: JSON.stringify({ key: sKey })
        });
        const d = await res.json();
        if (d.success && d.completed_seasons) {
          if (!window.auditData) window.auditData = {};
          window.auditData.completed_seasons = d.completed_seasons;
        }
      } catch (err) {
        console.warn('Sync complete status notice:', err);
      }
    }

    async function toggleSeriesComplete(e, canonicalKey) {
      if (e) e.stopPropagation();
      const willBeComplete = !window.completedSeasons.has(canonicalKey);
      if (willBeComplete) {
        window.completedSeasons.add(canonicalKey);
      } else {
        window.completedSeasons.delete(canonicalKey);
      }
      try {
        localStorage.setItem('filmhouse_completed_seasons', JSON.stringify(Array.from(window.completedSeasons)));
      } catch (err) {}
      updateCategoryCounts();
      renderMedia();

      try {
        const tgInit = window.Telegram?.WebApp?.initData || '';
        const urlKey = new URLSearchParams(window.location.search).get('admin_key') || '';
        const storedKey = sessionStorage.getItem('filmhouse_admin_key') || urlKey;
        const params = new URLSearchParams();
        if (tgInit) params.append('tgWebAppData', tgInit);
        if (storedKey) params.append('admin_key', storedKey);
        if (isManualRefresh) {
          params.append('refresh', '1');
          params.append('_t', String(Date.now()));
        }
        const qs = params.toString();
        const url = '/api/audit/toggle-complete' + (qs ? '?' + qs : '');

        const res = await fetch(url, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            ...getAuthHeaders()
          },
          body: JSON.stringify({ key: canonicalKey })
        });
        const d = await res.json();
        if (d.success && d.completed_seasons) {
          if (!window.auditData) window.auditData = {};
          window.auditData.completed_seasons = d.completed_seasons;
        }
      } catch (err) {
        console.warn('Sync series complete status notice:', err);
      }
    }

    function switchToIncompleteTab() {
      currentFilter = 'incomplete';
      document.querySelectorAll('.tab').forEach(t => {
        const isTarget = (t.dataset && t.dataset.filter === 'incomplete');
        t.classList.toggle('active', isTarget);
        if (isTarget) {
          t.scrollIntoView?.({ behavior: 'smooth', inline: 'nearest', block: 'nearest' });
        }
      });
      renderAuditLiveBanner();
      renderMedia();
    }

    function setIncompleteSubFilter(val) {
      incompleteSubFilter = val || 'all';
      renderMedia();
    }

    function setIncompleteCatFilter(val) {
      incompleteCatFilter = val || 'all';
      renderMedia();
    }

    function getLiveIncompleteCount() {
      if (!window.auditData || !Array.isArray(window.auditData.incomplete_series)) {
        return 0;
      }
      const seenKeys = new Set();
      allMedia.forEach(m => {
        if (!m.is_series || !m.series_title) return;
        const k = getCanonicalSeriesKey(m.series_title);
        if (!k || seenKeys.has(k)) return;
        if (getActiveAuditInfo(k, m.series_title)) {
          seenKeys.add(k);
        }
      });
      return seenKeys.size;
    }

    function renderAuditLiveBanner() {
      const bannerEl = document.getElementById('auditLiveBanner');
      if (!bannerEl) return;
      const status = window.auditData && window.auditData.status;
      if (status && status.is_running) {
        const cur = status.current_index || 0;
        const tot = status.total_count || 0;
        const pct = tot > 0 ? Math.min(100, Math.round((cur / tot) * 100)) : 5;
        const t = status.current_title ? ` — ${escapeHtml(status.current_title.slice(0, 28))}` : '';
        bannerEl.innerHTML = `
          <div class="audit-banner-progress">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
              <span>📡 Scanning Series with TMDB: <b>${cur} / ${tot}</b>${t}</span>
              <span style="color:#fbbf24;">${pct}%</span>
            </div>
            <div class="audit-progress-track">
              <div class="audit-progress-fill" style="width:${pct}%;"></div>
            </div>
          </div>`;
        return;
      }

      const incCount = getLiveIncompleteCount();
      if (currentFilter === 'all' && incCount > 0) {
        bannerEl.innerHTML = `
          <div class="audit-banner-alert" onclick="switchToIncompleteTab()">
            <span>⚠️ ${incCount} Incomplete Series need attention (missing episodes or gaps)</span>
            <span style="color:#fff; white-space:nowrap; background:rgba(239,68,68,0.35); padding:3px 9px; border-radius:8px;">View All →</span>
          </div>`;
      } else {
        bannerEl.innerHTML = '';
      }
    }

    async function fetchAuditData() {
      try {
        const tgInit = window.Telegram?.WebApp?.initData || '';
        const urlKey = new URLSearchParams(window.location.search).get('admin_key') || '';
        const storedKey = sessionStorage.getItem('filmhouse_admin_key') || urlKey;
        const params = new URLSearchParams();
        if (tgInit) params.append('tgWebAppData', tgInit);
        if (storedKey) params.append('admin_key', storedKey);
        if (isManualRefresh) {
          params.append('refresh', '1');
          params.append('_t', String(Date.now()));
        }
        const qs = params.toString();
        const url = '/api/audit' + (qs ? '?' + qs : '');

        const res = await fetch(url, { headers: getAuthHeaders() });
        if (res.ok) {
          const d = await res.json();
          if (d.success && d.audit) {
            window.auditData = d.audit;
            syncCompletedSeasons();
            updateCategoryCounts();
            renderAuditLiveBanner();
            renderMedia();
          }
        }
      } catch (e) {
        console.warn("Audit fetch notice:", e);
      }
    }

    let auditPollInterval = null;

    async function syncAuditTMDB(e) {
      if (e) e.stopPropagation();
      const btn1 = document.getElementById('syncTmdbBtn');
      const btn2 = document.getElementById('syncTmdbHeaderBtn');

      const setButtonSyncing = (text) => {
        if (btn1) { btn1.innerHTML = `⏳ ${text}`; btn1.disabled = true; }
        if (btn2) { btn2.innerHTML = `<span class="refresh-icon">⏳</span><span class="refresh-text">${text}</span>`; btn2.disabled = true; }
      };

      const resetButton = () => {
        if (btn1) { btn1.innerHTML = `🔄 Sync TMDB`; btn1.disabled = false; }
        if (btn2) { btn2.innerHTML = `<span class="refresh-icon">📡</span><span class="refresh-text">Sync TMDB</span>`; btn2.disabled = false; }
      };

      setButtonSyncing("Starting...");
      if (!window.auditData) window.auditData = {};
      window.auditData.status = { is_running: true, current_index: 0, total_count: 0, current_title: 'Starting...' };
      renderAuditLiveBanner();
      showToast("🚀 TMDB Background Audit Started! Scanning library series against TMDB...");

      try {
        const tgInit = window.Telegram?.WebApp?.initData || '';
        const urlKey = new URLSearchParams(window.location.search).get('admin_key') || '';
        const storedKey = sessionStorage.getItem('filmhouse_admin_key') || urlKey;
        const params = new URLSearchParams();
        if (tgInit) params.append('tgWebAppData', tgInit);
        if (storedKey) params.append('admin_key', storedKey);
        if (isManualRefresh) {
          params.append('refresh', '1');
          params.append('_t', String(Date.now()));
        }
        const qs = params.toString();
        const url = '/api/audit/sync' + (qs ? '?' + qs : '');

        let res;
        try {
          res = await fetch(url, { method: 'POST', headers: getAuthHeaders() });
        } catch(postErr) {
          res = await fetch(url);
        }
        if (!res || !res.ok) {
          try { res = await fetch(url); } catch(getErr) {}
        }
      } catch (err) {
        console.warn("Audit start trigger error:", err);
      }

      // Start live polling to track scan progress and update UI seamlessly
      if (auditPollInterval) clearInterval(auditPollInterval);
      let pollCount = 0;
      auditPollInterval = setInterval(async () => {
        pollCount++;
        try {
          const tgInit = window.Telegram?.WebApp?.initData || '';
          const urlKey = new URLSearchParams(window.location.search).get('admin_key') || '';
          const storedKey = sessionStorage.getItem('filmhouse_admin_key') || urlKey;
          const params = new URLSearchParams();
          if (tgInit) params.append('tgWebAppData', tgInit);
          if (storedKey) params.append('admin_key', storedKey);
          const qs = params.toString();
          const pollUrl = '/api/audit' + (qs ? '?' + qs : '');

          const res = await fetch(pollUrl, { headers: getAuthHeaders() });
          if (res.ok) {
            const d = await res.json();
            if (d.success && d.audit) {
              window.auditData = d.audit;
              const status = d.audit.status;
              renderAuditLiveBanner();
              if (status && status.is_running) {
                const current = status.current_index || 0;
                const total = status.total_count || 0;
                const title = status.current_title ? ` (${status.current_title.slice(0, 14)}...)` : '';
                setButtonSyncing(`${current}/${total}${title}`);
              } else {
                // Scan complete! Switch directly to Incomplete tab so user sees results immediately
                clearInterval(auditPollInterval);
                auditPollInterval = null;
                resetButton();
                syncCompletedSeasons();
                updateCategoryCounts();
                switchToIncompleteTab();
                const count = getLiveIncompleteCount();
                showToast(`✅ TMDB Audit Complete! ${count} incomplete series found.`);
                return;
              }
            }
          }
        } catch(e) {
          console.warn("Audit poll error:", e);
        }

        // Safety timeout: max 5 minutes (150 polls * 2s)
        if (pollCount > 150) {
          clearInterval(auditPollInterval);
          auditPollInterval = null;
          resetButton();
          fetchAuditData();
        }
      }, 2000);
    }

    function updateCategoryCounts() {
      const counts = { all: allMedia.length, movies: 0, series: 0, anime: 0, kdrama: 0, african: 0, bollywood: 0, cartoons: 0 };
      const seriesEpCounts = new Map();

      allMedia.forEach(m => {
        const cat = m.category || (m.is_series ? 'series' : 'movies');
        if (counts[cat] !== undefined) {
          counts[cat]++;
        } else {
          counts[m.is_series ? 'series' : 'movies']++;
        }

        if (m.is_series && m.series_title) {
          const k = getCanonicalSeriesKey(m.series_title);
          seriesEpCounts.set(k, (seriesEpCounts.get(k) || 0) + 1);
        }
      });

      for (const [key, val] of Object.entries(counts)) {
        const el = document.getElementById(`count-${key}`);
        if (el) el.textContent = val;
      }

      let incompleteCount = 0;
      if (window.auditData && Array.isArray(window.auditData.incomplete_series)) {
        incompleteCount = getLiveIncompleteCount();
      } else {
        seriesEpCounts.forEach((c) => {
          if (c === 1) incompleteCount++;
        });
      }
      const incompEl = document.getElementById('count-incomplete') || document.getElementById('count-single_ep');
      if (incompEl) incompEl.textContent = incompleteCount;
      renderAuditLiveBanner();
    }

    const collapsedSections = new Set();
    function toggleSectionCollapse(catId) {
      if (collapsedSections.has(catId)) {
        collapsedSections.delete(catId);
      } else {
        collapsedSections.add(catId);
      }
      renderMedia();
    }

    let currentCategoryTargetMids = [];
    let isBulkCategoryTarget = false;

    function openCategoryModal(event, messageIdOrIds) {
      if (event) event.stopPropagation();
      currentCategoryTargetMids = Array.isArray(messageIdOrIds) ? messageIdOrIds.filter(Boolean) : (messageIdOrIds ? [messageIdOrIds] : []);
      isBulkCategoryTarget = false;
      const count = currentCategoryTargetMids.length;
      document.getElementById('catModalTitle').textContent = count > 1 ? `Change Category (${count} Files)` : 'Change Category';
      document.getElementById('catModalDesc').textContent = count > 1 ? `Select a new category for all ${count} files in this group:` : 'Select a new category for this media:';
      document.getElementById('categoryModal').style.display = 'flex';
    }

    function openBulkCategoryModal() {
      if (selectedIds.size === 0) return;
      currentCategoryTargetMids = [];
      isBulkCategoryTarget = true;
      document.getElementById('catModalTitle').textContent = 'Change Category (Bulk)';
      document.getElementById('catModalDesc').textContent = `Assign category for all ${selectedIds.size} selected items:`;
      document.getElementById('categoryModal').style.display = 'flex';
    }

    function closeCategoryModal() {
      document.getElementById('categoryModal').style.display = 'none';
      currentCategoryTargetMids = [];
      isBulkCategoryTarget = false;
    }

    async function applyCategoryChange(category) {
      const wasBulk = isBulkCategoryTarget;
      const mids = wasBulk ? Array.from(selectedIds) : [...currentCategoryTargetMids];
      if (mids.length === 0) {
        closeCategoryModal();
        return;
      }

      closeCategoryModal();
      showToast("⏳ Updating category...");

      try {
        const res = await fetch('/api/media/category', {
          method: 'POST',
          headers: getAuthHeaders(),
          body: JSON.stringify({ message_ids: mids, category: category })
        });
        const result = await res.json();
        if (result.success) {
          showToast(`🏷️ Updated to ${getCategoryObj(category).name}!`);
          allMedia.forEach(m => {
            if (mids.includes(m.message_id)) {
              m.category = category;
            }
          });
          updateCategoryCounts();
          renderMedia();
          if (wasBulk) {
            exitSelectMode();
          }
        } else {
          alert("Error: " + (result.error || "Could not update category."));
        }
      } catch (e) {
        alert("Failed to update category.");
      }
    }

    function openEditModal(event, messageId) {
      if (event) event.stopPropagation();
      const item = allMedia.find(m => m.message_id === messageId);
      if (!item) return;

      document.getElementById('editMid').value = messageId;
      document.getElementById('editTitle').value = item.series_title || item.display_name || item.file_name || '';
      document.getElementById('editYear').value = item.year || '';
      document.getElementById('editTmdbId').value = item.tmdb_id || '';
      document.getElementById('editIsSeries').value = item.is_series ? "true" : "false";
      document.getElementById('editSeason').value = item.season || 1;
      document.getElementById('editEpisode').value = item.episode || 1;
      document.getElementById('editCategory').value = item.category || (item.is_series ? 'series' : 'movies');

      const applyAllBox = document.getElementById('editApplyAll');
      const applyAllContainer = document.getElementById('editApplyAllContainer');
      if (item.is_series) {
        applyAllContainer.style.display = 'flex';
        applyAllBox.checked = false;
      } else {
        applyAllContainer.style.display = 'none';
        applyAllBox.checked = false;
      }

      toggleEditSeriesFields();
      document.getElementById('editModal').style.display = 'flex';
    }

    window.seriesMetaMap = {};

    function openEditModalForSeriesKey(event, canonicalKey) {
      if (event) event.stopPropagation();
      const meta = window.seriesMetaMap && window.seriesMetaMap[canonicalKey];
      if (!meta) return;
      openEditModalForSeries(event, meta.firstMid, meta.title, meta.year, meta.category);
    }

    function openCategoryModalForSeriesKey(event, canonicalKey) {
      if (event) event.stopPropagation();
      const meta = window.seriesMetaMap && window.seriesMetaMap[canonicalKey];
      if (!meta || !meta.mids || meta.mids.length === 0) return;
      openCategoryModal(event, meta.mids);
    }

    function openEditModalForSeries(event, firstMid, seriesTitle, year, category) {
      if (event) event.stopPropagation();
      document.getElementById('editMid').value = firstMid;
      document.getElementById('editTitle').value = seriesTitle || '';
      document.getElementById('editYear').value = (year && year !== 'null') ? year : '';
      document.getElementById('editTmdbId').value = '';
      document.getElementById('editIsSeries').value = "true";
      document.getElementById('editSeason').value = 1;
      document.getElementById('editEpisode').value = 1;
      document.getElementById('editCategory').value = category || 'series';

      const applyAllBox = document.getElementById('editApplyAll');
      const applyAllContainer = document.getElementById('editApplyAllContainer');
      applyAllContainer.style.display = 'flex';
      applyAllBox.checked = true;

      toggleEditSeriesFields();
      document.getElementById('editModal').style.display = 'flex';
    }

    function toggleEditSeriesFields() {
      const isSeries = document.getElementById('editIsSeries').value === "true";
      const applyAll = document.getElementById('editApplyAll')?.checked;
      document.getElementById('editSeriesFields').style.display = (isSeries && !applyAll) ? 'flex' : 'none';
      if (!isSeries && document.getElementById('editCategory').value === 'series') {
        document.getElementById('editCategory').value = 'movies';
      }
    }

    function closeEditModal() {
      document.getElementById('editModal').style.display = 'none';
    }

    async function submitEditMedia() {
      const mid = parseInt(document.getElementById('editMid').value);
      const title = document.getElementById('editTitle').value.trim();
      const rawYear = document.getElementById('editYear').value.trim();
      const year = rawYear ? parseInt(rawYear) : null;
      const rawTmdb = document.getElementById('editTmdbId').value.trim();
      const tmdbId = rawTmdb ? parseInt(rawTmdb) : null;
      const isSeries = document.getElementById('editIsSeries').value === "true";
      const season = parseInt(document.getElementById('editSeason').value) || 1;
      const episode = parseInt(document.getElementById('editEpisode').value) || 1;
      const category = document.getElementById('editCategory').value;
      const applyAllSeries = Boolean(document.getElementById('editApplyAll')?.checked);

      if (!mid || !title) {
        alert("Please enter a valid title.");
        return;
      }

      closeEditModal();
      showToast("⏳ Saving changes...");

      try {
        const res = await fetch('/api/media/edit', {
          method: 'POST',
          headers: getAuthHeaders(),
          body: JSON.stringify({
            message_id: mid,
            title: title,
            year: year,
            tmdb_id: tmdbId,
            is_series: isSeries,
            season: isSeries ? season : null,
            episode: isSeries ? episode : null,
            category: category,
            apply_all_series: applyAllSeries
          })
        });

        const data = await res.json();
        if (data.success) {
          showToast(applyAllSeries ? "✨ All episodes in series updated!" : "✨ Media updated successfully!");
          await loadMedia(true);
        } else {
          alert("Error updating media: " + (data.error || "Unknown error"));
        }
      } catch (e) {
        alert("Failed to update media: " + e.message);
      }
    }

    const sectionPageLimits = {};
    function loadMoreSection(catId) {
      sectionPageLimits[catId] = (sectionPageLimits[catId] || 35) + 35;
      renderMedia();
    }

    function findAuditInfo(canonicalKey, title) {
      if (window.completedSeasons && window.completedSeasons.has(canonicalKey)) return null;
      if (!window.auditData || !window.auditData.incomplete_series) return null;
      const list = window.auditData.incomplete_series;
      if (!Array.isArray(list) || list.length === 0) return null;

      // 1. Exact canonical key match
      let found = list.find(s => s.canonical_key === canonicalKey);
      if (found) return found;

      // 2. Base key match (only single trailing digit like _1, _2; never _81 or _19)
      const baseKey = stripSeriesSuffix(canonicalKey).replace(/_[0-9]$/, '');
      found = list.find(s => {
        const sBase = stripSeriesSuffix(s.canonical_key || '').replace(/_[0-9]$/, '');
        return sBase && sBase === baseKey;
      });
      if (found) return found;

      // 3. Alphanumeric title match (strict equality to avoid false substring matches like Archive 81 vs Oddity Archive)
      if (title) {
        const normTitle = String(title).toLowerCase().replace(/[^a-z0-9]/g, '');
        found = list.find(s => {
          if (!s.title) return false;
          const sTitle = String(s.title).toLowerCase().replace(/[^a-z0-9]/g, '');
          return sTitle === normTitle;
        });
        if (found) return found;
      }
      return null;
    }

    function getActiveAuditInfo(canonicalKey, title) {
      if (window.completedSeasons && window.completedSeasons.has(canonicalKey)) return null;
      const auditInfo = findAuditInfo(canonicalKey, title);
      if (!auditInfo) return null;
      const auditKey = auditInfo.canonical_key || canonicalKey;
      if (window.completedSeasons && window.completedSeasons.has(auditKey)) return null;

      // IMPORTANT: Only filter by seasons_summary when seasons_summary actually contains entries.
      // Never hide a series whose seasons_summary is empty!
      if (Array.isArray(auditInfo.seasons_summary) && auditInfo.seasons_summary.length > 0) {
        const active = auditInfo.seasons_summary.filter(s => !(
          window.completedSeasons && (
            window.completedSeasons.has(`${canonicalKey}__s${s.season}`) ||
            window.completedSeasons.has(`${auditKey}__s${s.season}`)
          )
        ));
        if (active.length === 0) return null;
        return { ...auditInfo, seasons_summary: active };
      }
      return auditInfo;
    }

    function renderItemListHtml(items, query, catId = '') {
      // 1. Group series using smart canonical keys with O(1) Map indexing
      const seriesGroupMap = new Map();
      const seriesGroupList = [];
      const standaloneItems = [];

      items.forEach(item => {
        if (item.is_series && item.series_title) {
          const rawTitle = item.series_title;
          const normKey = getCanonicalSeriesKey(rawTitle);
          if (!normKey) return;

          let matchGroup = seriesGroupMap.get(normKey);
          if (!matchGroup) {
            const baseKey = stripSeriesSuffix(normKey);
            matchGroup = seriesGroupMap.get(baseKey);
          }

          if (!matchGroup) {
            matchGroup = {
              canonicalKey: normKey,
              title: getCleanFolderTitle(rawTitle),
              year: item.year || null,
              category: item.category || (item.is_series ? 'series' : 'movies'),
              firstMid: item.message_id,
              seasons: {},
              allEpisodes: [],
              quality: item.quality || 'HD',
            };
            seriesGroupMap.set(normKey, matchGroup);
            const baseKey = stripSeriesSuffix(normKey);
            if (baseKey && baseKey !== normKey) {
              seriesGroupMap.set(baseKey, matchGroup);
            }
            seriesGroupList.push(matchGroup);
          } else {
            if (item.year && !matchGroup.year) {
              matchGroup.year = item.year;
            }
            const candidate = getCleanFolderTitle(rawTitle);
            const hasThe = candidate.toLowerCase().startsWith('the ') && !matchGroup.title.toLowerCase().startsWith('the ');
            if (hasThe || (!matchGroup.title.toLowerCase().startsWith('the ') && candidate.length < matchGroup.title.length && candidate.length >= 4)) {
              matchGroup.title = candidate;
            }
          }

          const sNum = item.season || 1;
          if (!matchGroup.seasons[sNum]) {
            matchGroup.seasons[sNum] = [];
          }
          if (!matchGroup.seasons[sNum].some(ep => ep.message_id === item.message_id)) {
            matchGroup.seasons[sNum].push(item);
            matchGroup.allEpisodes.push(item);
          }
        } else {
          standaloneItems.push(item);
        }
      });

      // 2. Render Movies (with Smart Multi-Quality & Same-Folder Grouping)
      const movieGroups = {};
      standaloneItems.forEach(item => {
        const cleanTitle = (item.display_name || item.file_name || '')
          .replace(/\[\s*(1080p|720p|480p|2160p|4k|uhd|bluray|webrip|web-dl|hdrip|hd|cam)\s*\]/gi, '')
          .replace(/\b(1080p|720p|480p|2160p|4k|uhd|bluray|webrip|web-dl|hdrip|hd|cam|6ch|x264|x265|hevc)\b/gi, '')
          .replace(/\s+/g, ' ')
          .trim()
          .toLowerCase();

        const groupKey = cleanTitle || (item.display_name || item.file_name).toLowerCase();
        if (!movieGroups[groupKey]) {
          const cardDisplayTitle = (item.display_name || item.file_name || '')
            .replace(/\s*\[\s*(1080p|720p|480p|2160p|4k|uhd|hd)\s*\]\s*/gi, ' ')
            .replace(/\s+/g, ' ')
            .trim();
          movieGroups[groupKey] = {
            groupKey: groupKey,
            title: cardDisplayTitle || item.display_name || item.file_name,
            category: item.category || 'movies',
            items: []
          };
        }
        movieGroups[groupKey].items.push(item);
      });

      const sortedSeries = seriesGroupList.sort((a, b) => a.title.localeCompare(b.title));
      const movieGroupList = Object.values(movieGroups);
      const totalUnits = sortedSeries.length + movieGroupList.length;
      const defaultLimit = (catId === 'incomplete') ? 150 : 35;
      const maxDisplay = (!query && catId) ? (sectionPageLimits[catId] || defaultLimit) : 999999;

      let subHtml = '';
      let renderedCount = 0;

      // Render Series Folders up to display limit
      for (const group of sortedSeries) {
        if (renderedCount >= maxDisplay) break;
        renderedCount++;

        const seasonKeys = Object.keys(group.seasons).map(Number).sort((a, b) => a - b);
        const isExpanded = isFolderExpanded(group.canonicalKey);
        const totalEpCount = group.allEpisodes.length;
        const catObj = getCategoryObj(group.category);
        const auditInfo = getActiveAuditInfo(group.canonicalKey, group.title);
        const isSeriesComplete = !auditInfo;

        const folderMids = group.allEpisodes.map(ep => ep.message_id).filter(Boolean);
        window.seriesMetaMap[group.canonicalKey] = {
          firstMid: group.firstMid,
          title: group.title,
          year: group.year,
          category: group.category,
          mids: folderMids,
        };
        const allFolderChecked = folderMids.length > 0 && folderMids.every(id => selectedIds.has(id));

        subHtml += `
        <div class="series-folder-card ${auditInfo ? 'folder-incomplete' : ''} ${allFolderChecked ? 'selected' : ''}" style="${auditInfo ? 'border-color: rgba(239,68,68,0.4);' : ''}">
          <div class="folder-header" onclick="toggleFolder('${group.canonicalKey}')">
            <!-- Row 1: Checkbox, Icon, Title, Status & Expand Arrow -->
            <div class="folder-header-top">
              <div class="card-checkbox" onclick="event.stopPropagation()">
                <input type="checkbox" ${allFolderChecked ? 'checked' : ''} onchange="onGroupCheck(event, '${group.canonicalKey}')" title="Select entire folder">
              </div>
              <div class="folder-icon">${auditInfo ? '⚠️' : '📺'}</div>
              <div class="folder-title-wrap">
                <div class="folder-name-row">
                  <span class="folder-title-text" title="${escapeHtml(group.title)}">${escapeHtml(group.title)}${group.year ? ` <span class="badge-year">(${group.year})</span>` : ''}</span>
                  <span class="status-badge ${auditInfo ? 'badge-incomplete' : 'badge-complete'}">
                    ${auditInfo ? 'Incomplete' : 'Complete'}
                  </span>
                </div>
                <div class="folder-meta-text">
                  <span>${seasonKeys.length === 1 ? `Season ${seasonKeys[0]}` : `${seasonKeys.length} Seasons (S${seasonKeys[0]}–S${seasonKeys[seasonKeys.length - 1]})`}</span> • 
                  ${auditInfo && auditInfo.reasons && auditInfo.reasons.length > 0 ? 
                    `<span style="color:#f87171; font-weight:700;">⚠️ ${escapeHtml(auditInfo.reasons[0])}</span>` : 
                    `<span>${totalEpCount} Episode${totalEpCount > 1 ? 's' : ''}</span>`
                  }
                </div>
              </div>
              <div class="folder-toggle-btn ${isExpanded ? 'expanded' : ''}">▼</div>
            </div>

            <!-- Row 2: Category, Quality & Complete Toggle Button -->
            <div class="folder-header-actions">
              <div class="folder-actions-left">
                <span class="badge-category" onclick="openCategoryModalForSeriesKey(event, '${group.canonicalKey}')" title="Change Category for Entire Series">${catObj.icon} ${catObj.tag} ▾</span>
                <span class="badge-quality">${escapeHtml(group.quality || 'HD')}</span>
              </div>
              <div class="folder-actions-right">
                <button onclick="openEditModalForSeriesKey(event, '${group.canonicalKey}')" class="btn-rename-series" title="Rename entire series & update year">
                  ✏️ Rename
                </button>
                <button onclick="toggleSeriesComplete(event, '${group.canonicalKey}')" class="btn-complete-toggle ${isSeriesComplete ? 'is-complete' : ''}" title="${isSeriesComplete ? 'Series marked Complete by Admin. Tap to toggle.' : 'Tap to mark entire Series as Complete'}">
                  ${isSeriesComplete ? '✅ Complete' : 'Mark Complete'}
                </button>
              </div>
            </div>
          </div>

          ${isExpanded ? `
            <div class="season-subfolders-container">
              ${auditInfo ? `
                <div class="audit-warning-box" style="margin:8px 12px 14px 12px; background:rgba(239,68,68,0.12); border:1px solid rgba(239,68,68,0.35); border-radius:10px; padding:10px 14px; color:#fca5a5; font-size:0.8rem;">
                  <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:6px;">
                    <strong style="display:flex; align-items:center; gap:6px; color:#fca5a5; font-size:0.85rem;">
                      <span>⚠️ TMDB Season Check: Incomplete Series</span>
                    </strong>
                    ${auditInfo.tmdb_id ? `<span style="font-size:0.7rem; color:#94a3b8;">TMDB ID: ${auditInfo.tmdb_id}</span>` : ''}
                  </div>
                  <div style="display:flex; flex-direction:column; gap:4px;">
                    ${auditInfo.reasons.map(r => `<div>• <strong>${escapeHtml(r)}</strong></div>`).join('')}
                  </div>
                  <div style="margin-top:8px; padding-top:8px; border-top:1px solid rgba(239,68,68,0.25); display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:6px;">
                    <div style="font-size:0.75rem; color:#cbd5e1;">
                      💡 <em>Upload the missing episodes, or mark this series complete:</em>
                    </div>
                    <button onclick="toggleSeriesComplete(event, '${group.canonicalKey}')" class="btn-complete-toggle is-complete" style="padding:4px 10px; font-size:0.75rem;">
                      ✅ Mark Entire Series Complete
                    </button>
                  </div>
                </div>
              ` : ''}
              ${seasonKeys.map(sNum => {
                const seasonKey = `${group.canonicalKey}__s${sNum}`;
                const isSeasonOpen = isSeasonExpanded(seasonKey);
                const seasonEpisodes = (group.seasons[sNum] || []).sort((a, b) => (a.episode || 0) - (b.episode || 0));
                window.seasonDataMap[seasonKey] = seasonEpisodes;
                const isSeasonComplete = isSeriesComplete || Boolean(window.completedSeasons && window.completedSeasons.has(seasonKey));
                const sAudit = (!isSeasonComplete && auditInfo && auditInfo.seasons_summary) ? auditInfo.seasons_summary.find(s => s.season === sNum) : null;

                return `
                <div class="season-subfolder-box" style="${sAudit && sAudit.expected && seasonEpisodes.length < sAudit.expected ? 'border-color:rgba(239,68,68,0.3);' : ''}">
                  <div class="season-subfolder-header" onclick="toggleSeason(event, '${seasonKey}')">
                    <div style="display:flex; align-items:center; flex-wrap:wrap; gap:6px; flex:1; min-width:0;">
                      <span style="font-size:1.1rem;">📂</span>
                      <span class="season-subfolder-title">Season ${sNum}</span>
                      ${isSeasonComplete ?
                        `<span class="season-badge-count" style="background:rgba(34,197,94,0.18); color:#86efac; font-weight:700;">✅ ${seasonEpisodes.length} Episodes (Complete)</span>` :
                        (sAudit && sAudit.expected ? 
                          `<span class="season-badge-count" style="background:rgba(239,68,68,0.25); color:#fca5a5; font-weight:700;">⚠️ ${seasonEpisodes.length} / ${sAudit.expected} Episodes</span>
                           ${sAudit.missing_episodes_str ? `<span style="color:#fca5a5; font-size:0.75rem; font-weight:600;">(Missing: ${escapeHtml(sAudit.missing_episodes_str)})</span>` : ''}` :
                          `<span class="season-badge-count">${seasonEpisodes.length} Episodes</span>`)
                      }
                    </div>
                    <div style="display:flex; align-items:center; gap:6px;">
                      <button onclick="toggleSeasonComplete(event, '${group.canonicalKey}', ${sNum})" 
                              class="btn-complete-toggle ${isSeasonComplete ? 'is-complete' : ''}" 
                              title="${isSeasonComplete ? 'Season marked Complete. Click to toggle.' : 'Click to mark Season ' + sNum + ' as Complete'}">
                        ${isSeasonComplete ? '✅ Complete' : 'Mark Complete'}
                      </button>
                      <div class="folder-toggle-btn ${isSeasonOpen ? 'expanded' : ''}" style="width:28px; height:28px; font-size:0.75rem;">▼</div>
                    </div>
                  </div>

                  ${isSeasonOpen ? (() => {
                    const CHUNK = 50;
                    const useRangeTabs = seasonEpisodes.length > CHUNK && !query;
                    const totalChunks = useRangeTabs ? Math.ceil(seasonEpisodes.length / CHUNK) : 1;
                    let activeRange = (window.activeEpRange && window.activeEpRange[seasonKey] !== undefined) ? window.activeEpRange[seasonKey] : 0;
                    if (activeRange >= totalChunks) activeRange = 0;

                    let displayedEpisodes = seasonEpisodes;
                    let activeRangeLabel = `Ep 1–${seasonEpisodes.length}`;
                    if (useRangeTabs && activeRange !== -1) {
                      const sliceStart = activeRange * CHUNK;
                      displayedEpisodes = seasonEpisodes.slice(sliceStart, sliceStart + CHUNK);
                      const firstEp = displayedEpisodes[0]?.episode || (sliceStart + 1);
                      const lastEp = displayedEpisodes[displayedEpisodes.length - 1]?.episode || (sliceStart + displayedEpisodes.length);
                      activeRangeLabel = `Ep ${firstEp}–${lastEp}`;
                    }
                    window.seasonRangeMap[seasonKey] = displayedEpisodes;

                    let rangeTabsHtml = '';
                    if (useRangeTabs) {
                      const pills = [];
                      for (let rIdx = 0; rIdx < totalChunks; rIdx++) {
                        const rSlice = seasonEpisodes.slice(rIdx * CHUNK, (rIdx + 1) * CHUNK);
                        const fEp = rSlice[0]?.episode || (rIdx * CHUNK + 1);
                        const lEp = rSlice[rSlice.length - 1]?.episode || (rIdx * CHUNK + rSlice.length);
                        pills.push(`<button type="button" class="ep-range-pill ${activeRange === rIdx ? 'active' : ''}" onclick="setSeasonEpRange(event, '${seasonKey}', ${rIdx})">Ep ${fEp}–${lEp}</button>`);
                      }
                      pills.push(`<button type="button" class="ep-range-pill ${activeRange === -1 ? 'active' : ''}" onclick="setSeasonEpRange(event, '${seasonKey}', -1)">All (${seasonEpisodes.length})</button>`);
                      rangeTabsHtml = `<div class="ep-range-tabs">${pills.join('')}</div>`;
                    }

                    return `
                    ${rangeTabsHtml}
                    <div class="episodes-wrapper" style="padding: 10px;">
                      ${displayedEpisodes.map(ep => {
                        const isChecked = selectedIds.has(ep.message_id);
                        const epSub = ep.episode_title ? ` — ${ep.episode_title}` : '';
                        return `
                        <div id="card-${ep.message_id}" class="episode-row ${isChecked ? 'selected' : ''}">
                          <div class="episode-row-header">
                            <div style="display:flex; align-items:center; gap:8px; flex:1; min-width:0;">
                              <div class="card-checkbox">
                                <input type="checkbox" ${isChecked ? 'checked' : ''} onchange="onCardCheck(event, ${ep.message_id})">
                              </div>
                              <span class="episode-num-badge">Ep ${ep.end_episode && ep.end_episode > ep.episode ? ep.episode + '–' + ep.end_episode : (ep.episode || 1)}</span>
                              ${ep.end_episode && ep.end_episode > ep.episode ? `<span class="badge-quality" style="background:rgba(16,185,129,0.18); color:#6ee7b7; border-color:rgba(16,185,129,0.4);">Combined</span>` : ''}
                              <span class="episode-title-text" title="${escapeHtml(ep.file_name)}"><span style="font-weight:600;">${escapeHtml(ep.file_name)}</span>${epSub ? `<span style="color:#94a3b8; font-size:0.75rem; margin-left:6px;">${escapeHtml(epSub)}</span>` : ''}</span>
                            </div>
                            <span style="font-size:0.7rem; color:#94a3b8;">${escapeHtml(ep.file_size_str || '')}</span>
                          </div>
                          <div class="card-actions" style="margin-top:2px;">
                            <div class="action-row">
                              <a href="${ep.watch_url}" onclick="openWithAd(event, '${ep.watch_url}')" class="btn btn-watch" style="min-height:32px; font-size:0.75rem;">▶ Play</a>
                              <button onclick="copyToClipboard('${ep.stream_url}')" class="btn btn-copy" style="min-height:32px; font-size:0.75rem;">📋 Link</button>
                              <button onclick="openEditModal(event, ${ep.message_id})" class="btn btn-edit" style="min-height:32px; width:38px;" title="Edit Info">✏️</button>
                              <button onclick="deleteMedia(${ep.message_id})" class="btn btn-del" style="min-height:32px; width:38px;" title="Delete">🗑️</button>
                            </div>
                          </div>
                        </div>
                        `;
                      }).join('')}
                    </div>

                    <div class="folder-admin-bar" style="margin: 0 10px 10px 10px; flex-wrap:wrap;">
                      ${useRangeTabs && activeRange !== -1 ? `
                        <button class="btn-folder-all" onclick="copyRangeLinks(event, '${seasonKey}', '${activeRangeLabel}')" style="background:rgba(99,102,241,0.16); color:#c7d2fe; border-color:rgba(99,102,241,0.35);">
                          📋 Copy ${activeRangeLabel} (${displayedEpisodes.length})
                        </button>
                      ` : ''}
                      <button class="btn-folder-all" onclick="copyAllSeasonLinks(event, '${seasonKey}', ${sNum})">
                        📋 Copy All Season ${sNum} Links (${seasonEpisodes.length})
                      </button>
                    </div>
                  `;
                  })() : ''}
                </div>
                `;
              }).join('')}
            </div>
          ` : ''}
        </div>
        `;
      }

      // Render Movies up to display limit
      for (const mGroup of movieGroupList) {
        if (renderedCount >= maxDisplay) break;
        renderedCount++;

        const catObj = getCategoryObj(mGroup.category);
        if (mGroup.items.length === 1) {
          const item = mGroup.items[0];
          const isChecked = selectedIds.has(item.message_id);
          subHtml += `
          <div id="card-${item.message_id}" class="media-card ${isChecked ? 'selected' : ''}">
            <div class="card-top">
              <div class="card-checkbox">
                <input type="checkbox" ${isChecked ? 'checked' : ''} onchange="onCardCheck(event, ${item.message_id})">
              </div>
              <div class="card-title-wrap">
                <div class="card-title">🎬 ${escapeHtml(item.display_name)}</div>
              </div>
              <div style="display:flex; align-items:center; gap:6px;">
                <span class="badge-category" onclick="openCategoryModal(event, ${item.message_id})" title="Change Category">${catObj.icon} ${catObj.tag} ▾</span>
                <span class="badge-quality">${escapeHtml(item.quality || 'HD')}</span>
              </div>
            </div>
            <div class="card-meta">
              <div class="file-badge">📁 ${escapeHtml(item.file_name)}</div>
              ${item.file_size_str ? `<span class="size-badge">📦 ${escapeHtml(item.file_size_str)}</span>` : ''}
            </div>
            <div class="card-actions">
              <div class="action-row">
                <a href="${item.watch_url}" onclick="openWithAd(event, '${item.watch_url}')" class="btn btn-watch">▶ Play Stream</a>
                <button onclick="copyToClipboard('${item.stream_url}')" class="btn btn-copy">📋 Copy Link</button>
              </div>
              <div class="action-row">
                <button onclick="openEditModal(event, ${item.message_id})" class="btn btn-edit-full" title="Edit Info">✏️ Edit</button>
                <button onclick="deleteMedia(${item.message_id})" class="btn btn-del-full" title="Delete from Storage">🗑️ Delete</button>
              </div>
            </div>
          </div>
          `;
        } else {
          // Multi-Quality / Same-Folder Grouped Movie Card
          const qualityTags = mGroup.items.map(it => it.quality || 'HD');
          const mGroupMids = mGroup.items.map(it => it.message_id).filter(Boolean);
          const safeMKey = `mg_${mGroupMids.join('_')}`;
          window.movieGroupMap[safeMKey] = mGroupMids;
          const allMovieChecked = mGroupMids.length > 0 && mGroupMids.every(id => selectedIds.has(id));
          subHtml += `
          <div class="multi-quality-card ${allMovieChecked ? 'selected' : ''}">
            <div class="card-top">
              <div class="card-checkbox" onclick="event.stopPropagation()">
                <input type="checkbox" ${allMovieChecked ? 'checked' : ''} onchange="onMovieGroupCheck(event, '${safeMKey}')" title="Select entire movie folder">
              </div>
              <div class="card-title-wrap">
                <div class="card-title" style="font-size:1.05rem;">🎬 ${escapeHtml(mGroup.title)}</div>
              </div>
              <div style="display:flex; align-items:center; gap:6px;">
                <span class="badge-category" onclick="openCategoryModal(event, [${mGroupMids.join(',')}])" title="Change Category for All Versions">${catObj.icon} ${catObj.tag} ▾</span>
                <span class="multi-quality-badge">✨ ${mGroup.items.length} Files</span>
              </div>
            </div>
            <div class="card-meta" style="margin-top: -4px;">
              <span style="font-size:0.75rem; color:#94a3b8;">Versions: ${escapeHtml(qualityTags.join(' • '))}</span>
            </div>
            <div class="quality-versions-list">
              ${mGroup.items.map(v => {
                const isChecked = selectedIds.has(v.message_id);
                return `
                <div id="card-${v.message_id}" class="quality-version-row ${isChecked ? 'selected' : ''}">
                  <div class="quality-version-info">
                    <div class="card-checkbox">
                      <input type="checkbox" ${isChecked ? 'checked' : ''} onchange="onCardCheck(event, ${v.message_id})">
                    </div>
                    <span class="badge-quality">${escapeHtml(v.quality || 'HD')}</span>
                    ${v.file_size_str ? `<span class="size-badge">📦 ${escapeHtml(v.file_size_str)}</span>` : ''}
                    <span style="font-size:0.72rem; color:#94a3b8; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; max-width:180px;">${escapeHtml(v.file_name)}</span>
                  </div>
                  <div class="quality-version-actions">
                    <a href="${v.watch_url}" onclick="openWithAd(event, '${v.watch_url}')" class="btn btn-watch" style="min-height:30px; font-size:0.75rem; padding:4px 8px;">▶ Play</a>
                    <button onclick="copyToClipboard('${v.stream_url}')" class="btn btn-copy" style="min-height:30px; font-size:0.75rem; padding:4px 8px;">📋 Link</button>
                    <button onclick="openEditModal(event, ${v.message_id})" class="btn btn-edit" style="min-height:30px; padding:4px 8px;" title="Edit Info">✏️</button>
                    <button onclick="deleteMedia(${v.message_id})" class="btn btn-del" style="min-height:30px; padding:4px 8px;" title="Delete">🗑️</button>
                  </div>
                </div>
                `;
              }).join('')}
            </div>
          </div>
          `;
        }
      }

      if (totalUnits > maxDisplay) {
        subHtml += `
        <div style="text-align:center; padding:18px 0; width:100%; display:flex; justify-content:center;">
          <button onclick="loadMoreSection('${catId}')" class="btn btn-watch" style="padding:10px 24px; font-size:0.85rem; border-radius:12px; cursor:pointer;">
            ⬇️ Load More (${totalUnits - maxDisplay} remaining)
          </button>
        </div>
        `;
      }

      return subHtml;
    }

    function renderMedia() {
      const grid = document.getElementById('mediaGrid');
      const query = document.getElementById('searchInput').value.toLowerCase().trim();

      const filtered = allMedia.filter(item => {
        const titleMatch = (item.display_name || item.file_name || item.series_title || '').toLowerCase().includes(query);
        return titleMatch;
      });

      if (filtered.length === 0) {
        grid.innerHTML = '<div class="empty-state">No media found matching your filter.</div>';
        return;
      }

      let html = '';

      if (currentFilter === 'all') {
        // Render each category in the requested order: Movies, Series, Anime, K-Drama, African, Bollywood, Cartoons
        CATEGORIES.forEach(cat => {
          const catItems = filtered.filter(item => {
            const itemCat = item.category || (item.is_series ? 'series' : 'movies');
            return itemCat === cat.id;
          });

          if (catItems.length === 0 && query) {
            return;
          }

          const isCollapsed = collapsedSections.has(cat.id) && !query;

          html += `
          <div class="category-section" id="section-${cat.id}">
            <div class="category-section-banner" onclick="toggleSectionCollapse('${cat.id}')">
              <div class="category-banner-left">
                <span class="category-banner-icon">${cat.icon}</span>
                <span class="category-banner-title">${cat.name}</span>
                <span class="category-banner-count">${catItems.length} Titles</span>
              </div>
              <div class="category-banner-toggle ${isCollapsed ? 'collapsed' : ''}">▼</div>
            </div>
            <div class="category-section-content ${isCollapsed ? 'collapsed' : ''}">
              ${catItems.length > 0 ? renderItemListHtml(catItems, query, cat.id) : '<div class="empty-state" style="padding:15px; font-size:0.8rem; margin:0;">No items in this category.</div>'}
            </div>
          </div>
          `;
        });
      } else if (currentFilter === 'incomplete' || currentFilter === 'single_ep') {
        // Incomplete Series & TMDB Audit Filter
        const seriesMetaByKey = new Map();
        const subCounts = { all: 0, gap: 0, tail: 0, missing_season: 0 };
        const catCounts = { all: 0, series: 0, anime: 0, kdrama: 0, cartoons: 0, african: 0, bollywood: 0 };

        const baseIncompleteItems = filtered.filter(item => {
          if (!item.is_series || !item.series_title) return false;
          const k = getCanonicalSeriesKey(item.series_title);
          const auditInfo = getActiveAuditInfo(k, item.series_title);
          if (!auditInfo) return false;

          if (!seriesMetaByKey.has(k)) {
            const itemCat = item.category || auditInfo.category || 'series';
            const sumTypes = (auditInfo.seasons_summary || []).map(s => s.issue_type || 'tail');
            const topTypes = Array.isArray(auditInfo.issue_types) ? auditInfo.issue_types : [];
            const issueSet = new Set([...sumTypes, ...topTypes]);
            seriesMetaByKey.set(k, { auditInfo, cat: itemCat, issueSet });
            subCounts.all++;
            if (issueSet.has('gap')) subCounts.gap++;
            if (issueSet.has('tail')) subCounts.tail++;
            if (issueSet.has('missing_season')) subCounts.missing_season++;
            catCounts.all++;
            if (catCounts[itemCat] !== undefined) catCounts[itemCat]++;
          }
          return true;
        });

        const shownSeriesKeys = new Set();
        const incompleteItems = baseIncompleteItems.filter(item => {
          const k = getCanonicalSeriesKey(item.series_title);
          const meta = seriesMetaByKey.get(k);
          if (!meta) return false;
          if (incompleteCatFilter !== 'all' && meta.cat !== incompleteCatFilter) return false;
          if (incompleteSubFilter !== 'all' && !meta.issueSet.has(incompleteSubFilter)) return false;
          shownSeriesKeys.add(k);
          return true;
        });

        const subFilterPills = [
          { id: 'all', label: `All Issues (${subCounts.all})` },
          { id: 'gap', label: `🕳️ Mid-Season Gaps (${subCounts.gap})` },
          { id: 'tail', label: `📉 Missing Finale/Tail (${subCounts.tail})` },
          { id: 'missing_season', label: `📂 Missing Season (${subCounts.missing_season})` },
        ];
        const catFilterPills = [
          { id: 'all', label: `All Hubs (${catCounts.all})` },
          { id: 'series', label: `📺 Series (${catCounts.series})` },
          { id: 'anime', label: `⚔️ Anime (${catCounts.anime})` },
          { id: 'kdrama', label: `🌸 K-Drama (${catCounts.kdrama})` },
          { id: 'cartoons', label: `🎨 Cartoons (${catCounts.cartoons})` },
          { id: 'african', label: `🌍 African (${catCounts.african})` },
        ];

        html += `
        <div class="category-section" id="section-incomplete">
          <div class="category-section-banner" style="cursor:default; border-color:rgba(239,68,68,0.35); display:flex; justify-content:space-between; align-items:center;">
            <div class="category-banner-left">
              <span class="category-banner-icon">⚠️</span>
              <span class="category-banner-title" style="color:#fca5a5;">Incomplete Series (TMDB &amp; Gap Audit)</span>
              <span class="category-banner-count" style="background:rgba(239,68,68,0.25); color:#fca5a5;">${shownSeriesKeys.size} Series</span>
            </div>
            <button onclick="syncAuditTMDB(event)" class="btn btn-watch" style="padding:6px 14px; font-size:0.75rem; border-radius:10px; margin-right:8px; cursor:pointer;" id="syncTmdbBtn">
              🔄 Sync TMDB
            </button>
          </div>
          <div class="incomplete-filters-bar">
            <div class="inc-sub-row">
              ${subFilterPills.map(p => `<button type="button" class="inc-pill ${incompleteSubFilter === p.id ? 'active' : ''}" onclick="setIncompleteSubFilter('${p.id}')">${p.label}</button>`).join('')}
            </div>
            <div class="inc-sub-row">
              ${catFilterPills.filter(p => p.id === 'all' || catCounts[p.id] > 0).map(p => `<button type="button" class="inc-pill ${incompleteCatFilter === p.id ? 'cat-active' : ''}" onclick="setIncompleteCatFilter('${p.id}')">${p.label}</button>`).join('')}
            </div>
          </div>
          <div class="category-section-content">
            ${incompleteItems.length > 0 ? renderItemListHtml(incompleteItems, query, 'incomplete') : '<div class="empty-state">🎉 No incomplete series match this filter!</div>'}
          </div>
        </div>
        `;
      } else {
        // Specific Category Filter
        const activeCat = CATEGORIES.find(c => c.id === currentFilter) || CATEGORIES[0];
        const catItems = filtered.filter(item => {
          const itemCat = item.category || (item.is_series ? 'series' : 'movies');
          return itemCat === activeCat.id;
        });

        html += `
        <div class="category-section" id="section-${activeCat.id}">
          <div class="category-section-banner" style="cursor:default;">
            <div class="category-banner-left">
              <span class="category-banner-icon">${activeCat.icon}</span>
              <span class="category-banner-title">${activeCat.name}</span>
              <span class="category-banner-count">${catItems.length} Titles</span>
            </div>
          </div>
          <div class="category-section-content">
            ${catItems.length > 0 ? renderItemListHtml(catItems, query, activeCat.id) : '<div class="empty-state">No media found in this category.</div>'}
          </div>
        </div>
        `;
      }

      grid.innerHTML = html;

      if (isSelectMode) {
        grid.classList.add('select-mode-active');
      }
    }

    let searchDebounceTimer = null;
    let prevSearchVal = '';
    function clearSearch() {
      const input = document.getElementById('searchInput');
      input.value = '';
      document.getElementById('searchClear').style.display = 'none';
      prevSearchVal = '';
      renderMedia();
    }

    // Filter tabs
    document.querySelectorAll('.tab').forEach(tab => {
      tab.addEventListener('click', () => {
        document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        currentFilter = tab.dataset.filter;
        renderAuditLiveBanner();
        renderMedia();
      });
    });

    const searchInput = document.getElementById('searchInput');
    searchInput.addEventListener('input', () => {
      document.getElementById('searchClear').style.display = searchInput.value ? 'block' : 'none';
      clearTimeout(searchDebounceTimer);
      searchDebounceTimer = setTimeout(() => {
        const q = searchInput.value.toLowerCase().trim();
        if (q && q !== prevSearchVal) {
          allMedia.forEach(m => {
            if (m.is_series && m.series_title) {
              const titleMatch = (m.display_name || m.file_name || m.series_title || '').toLowerCase().includes(q);
              if (titleMatch) {
                const k = getCanonicalSeriesKey(m.series_title);
                if (k) expandedFolders.add(k);
              }
            }
          });
        }
        prevSearchVal = q;
        renderMedia();
      }, 250);
    });

    // Initial load
    loadMedia();
  </script>
</body>
</html>
"""
