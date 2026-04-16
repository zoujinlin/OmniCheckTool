# OmniCheckTool

<p align="center"><strong>OmniCheckTool v1.2.0</strong></p>

OmniCheckTool 是一款面向现代工作流的跨平台文件哈希校验桌面应用。采用直观的拖拽式交互设计，工具全程本地运行，无网络请求与数据上传，保障文件隐私；支持**单文件和文件夹批量校验**、双哈希对比、历史记录回溯与一键复制，兼顾开发者的构建验证需求与普通用户的下载文件防篡改场景。轻量、快速、安全，为文件完整性验证提供一站式 GUI 解决方案。

---

## Features

- **Drag-and-Drop / Browse** — select files or **folders** via drag-and-drop (requires `tkinterdnd2`) or the built-in browse buttons.
- **Folder Batch Hashing** — drop or browse a folder to hash **all files** inside it recursively; results display in a scrollable table.
- **Algorithm Selection** — choose from MD5, SHA-1, SHA-256, SHA-512, SHA3-256, CRC32.
- **Expected Hash Comparison** — paste a known hash to verify integrity (✅ Match / ❌ Mismatch).
- **Full Hash Display** — result rows show the complete hash value in a selectable, copyable entry field.
- **Per-Row & Bulk Copy** — copy individual file hashes or all results at once with "Copy All".
- **Real-Time Progress** — progress bar updates in real time for large files and batch operations.
- **History Log** — scrollable list of all verifications with status icons and timestamps.
- **Multi-Language UI** — English, 简体中文, 繁體中文, 日本語, 한국어; language persists across sessions.
- **Light / Dark Theme** — toggle with a single button.
- **Embedded Usage Guide** — built-in help dialog with operation instructions and algorithm explanations, auto-switches language.
- **100 % Offline** — zero network requests, no telemetry, no cloud dependencies.
- **Memory Efficient** — fixed 4 MiB chunk reading for multi-GB files without RAM spikes.
- **Non-Blocking UI** — all hashing runs in a background thread pool.

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/your-org/OmniCheckTool.git
cd OmniCheckTool

# 2. Create a virtual environment (recommended)
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

> **Note:** `tkinterdnd2` enables native drag-and-drop. If installation fails on your platform the app still works — file selection falls back to the browse buttons.

---

## Usage

### From source

```bash
python main.py
```

### Build executable (portable, no Python required)

```bash
# Single-file EXE (all-in-one)
python build.py

# Or one-directory bundle (faster startup)
python build.py --onedir

# Force clean rebuild
python build.py --clean
```

Output is placed in `dist/OmniCheckTool.exe` (or `dist/OmniCheckTool/` for `--onedir`).

> **Cross-platform:** Run `python build.py` on each target OS (Windows/macOS/Linux) to produce a native executable for that platform.

### Workflow

1. **Select a file or folder** — drag onto the drop zone, or use *Browse File* / *Browse Folder*.
2. **Choose algorithm** — pick from the dropdown (default: MD5).
3. *(Optional)* **Paste expected hash** — the tool compares automatically (single-file mode only).
4. Click **Calculate** (auto-triggered on file/folder drop) — watch the progress bar.
5. **Copy** individual hashes per row, or **Copy All** for batch results.
6. Review the **History** panel for a log of all verifications.

---

## Architecture Overview

```
OmniCheckTool/
├── main.py                     # Entry point
├── version.py                  # Version & app name constants
├── build.py                    # Cross-platform build script
├── OmniCheckTool.spec          # PyInstaller packaging spec
├── requirements.txt
├── algorithms/                 # Strategy / Plugin pattern
│   ├── __init__.py             # Default registry factory
│   ├── base.py                 # Abstract HashAlgorithm ABC
│   ├── md5.py                  # MD5 implementation
│   ├── sha1.py                 # SHA-1 implementation
│   ├── sha256.py               # SHA-256 implementation
│   ├── sha512.py               # SHA-512 implementation
│   ├── sha3_256.py             # SHA3-256 implementation
│   ├── crc32.py                # CRC32 implementation
│   └── registry.py             # Name → algorithm lookup
├── core/                       # Hashing engine & concurrency
│   ├── __init__.py
│   ├── engine.py               # Facade: resolves algorithm + computes hash
│   └── task_manager.py         # ThreadPoolExecutor wrapper
├── gui/                        # CustomTkinter UI
│   ├── __init__.py
│   ├── app.py                  # Main window, wires everything together
│   ├── theme.py                # Light / Dark mode manager
│   └── components/
│       ├── __init__.py
│       ├── drop_zone.py        # Drag-and-drop + browse (file & folder)
│       ├── controls.py         # Algorithm dropdown, expected hash, button
│       ├── result_panel.py     # Scrollable result table with full hashes
│       ├── history_panel.py    # Scrollable verification history
│       ├── settings_dialog.py  # Language selection dialog
│       └── help_dialog.py      # Embedded usage guide
├── i18n/                       # Internationalization
│   ├── __init__.py
│   ├── locale_manager.py       # Observable singleton for language switching
│   ├── locales.py              # String tables (5 languages)
│   └── help_content.py         # Embedded help text (5 languages)
└── utils/                      # Shared helpers
    ├── __init__.py
    ├── clipboard.py            # Tk clipboard wrapper
    ├── config.py               # Persistent JSON config (language, etc.)
    ├── file_utils.py           # Path validation, folder scanning
    └── validators.py           # Hex-hash format checks
```

### Key Design Decisions

| Concern | Approach |
|---|---|
| **Extensibility** | Strategy Pattern — every algorithm is a `HashAlgorithm` subclass registered in `AlgorithmRegistry`. |
| **Threading** | `concurrent.futures.ThreadPoolExecutor` in `TaskManager`; progress callbacks marshalled to the Tk main loop via `widget.after()`. |
| **Memory** | Fixed 4 MiB chunk reads — constant RAM usage regardless of file size. |
| **Batch** | Folder files processed sequentially via a queue to keep UI responsive and avoid thread-pool flooding. |
| **i18n** | Observer pattern — components register via `LocaleManager.on_change()` and self-update on language switch. Settings persisted to `omnicheck_config.json`. |
| **Security** | Pure offline; no network calls; file paths validated before I/O. |

---

## Adding a New Algorithm

1. Create `algorithms/your_algo.py` implementing the `HashAlgorithm` ABC.
2. Register it in `algorithms/__init__.py` → `create_default_registry()`.
3. Done — the new algorithm appears in the UI dropdown automatically.

---

## Requirements

- Python 3.10+
- `customtkinter >= 5.2.0`
- `tkinterdnd2 >= 0.4.2` *(optional — drag-and-drop support)*
- `pyinstaller >= 6.0.0` *(only needed for building executables)*

---

## Changelog

### v1.2.0
- **Folder batch hashing** — drag or browse a folder to hash all files recursively.
- **Redesigned result panel** — scrollable table with full hash display, selectable entries, per-row copy buttons, and "Copy All".
- **Browse File / Browse Folder** — separate buttons for file and folder selection.

### v1.1.0
- Added SHA-1, SHA-256, SHA-512, SHA3-256, CRC32 algorithms.
- Multi-language support (English, 简体中文, 繁體中文, 日本語, 한국어).
- Settings dialog with language persistence.
- Embedded usage guide with localized content.
- Version display in title bar.

### v1.0.0
- Initial release with MD5 hashing, drag-and-drop, progress bar, history, and theme toggle.

---

## License

MIT — see [LICENSE](LICENSE).
