# OmniCheckTool

OmniCheckTool 是一款面向现代工作流的跨平台文件哈希校验桌面应用。采用直观的拖拽式交互设计，工具全程本地运行，无网络请求与数据上传，保障文件隐私；支持批量校验、双哈希对比、历史记录回溯与一键复制，兼顾开发者的构建验证需求与普通用户的下载文件防篡改场景。轻量、快速、安全，为文件完整性验证提供一站式 GUI 解决方案。

---

## ✨ Features

| Feature | Details |
|---|---|
| **Drag & Drop** | Drop any file onto the zone to instantly start hashing |
| **Algorithms** | MD5, SHA-1, SHA-256, CRC-32 (extensible via Strategy Pattern) |
| **Hash Comparison** | Paste an expected hash to get an instant ✅ / ❌ verdict |
| **Progress Bar** | Real-time 0–100 % progress for large files |
| **History** | Scrollable log of recent verifications with timestamps |
| **Clipboard** | One-click copy of the computed hash |
| **Theme** | Built-in Light / Dark mode toggle |
| **100 % Local** | Zero network requests, zero telemetry |

---

## 🚀 Installation

### Requirements

- Python 3.10 or higher
- pip

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/zoujinlin/OmniCheckTool.git
cd OmniCheckTool

# 2. (Recommended) Create a virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\activate.bat       # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python main.py
```

---

## 🖥️ Usage

1. **Select a file** — drag and drop a file onto the drop zone **or** click *Browse File…*
2. **Choose an algorithm** — pick MD5, SHA-1, SHA-256, or CRC-32 from the dropdown
3. *(Optional)* **Paste an expected hash** — the tool will show ✅ Match or ❌ Mismatch
4. **Click Calculate** (or wait — calculation auto-starts on drop/browse)
5. **Copy the hash** — use the *Copy to Clipboard* button
6. **Review history** — all completed verifications appear in the scrollable log below

---

## 🏗️ Architecture Overview

```
OmniCheckTool/
├── main.py                    # Entry point — bootstraps App
├── requirements.txt
│
├── algorithms/                # Strategy Pattern: hash algorithm implementations
│   ├── base.py                # Abstract HashAlgorithm base class
│   ├── md5.py                 # MD5Algorithm
│   ├── sha1.py                # SHA1Algorithm
│   ├── sha256.py              # SHA256Algorithm
│   ├── crc32.py               # CRC32Algorithm (via zlib)
│   └── registry.py            # REGISTRY dict + helper functions
│
├── core/                      # Hashing engine & threading
│   ├── engine.py              # HashEngine — thin orchestration layer
│   └── task_manager.py        # TaskManager wrapping ThreadPoolExecutor
│
├── gui/                       # CustomTkinter UI
│   ├── app.py                 # App (root window) — wires everything together
│   └── components/
│       ├── drop_zone.py       # DropZone widget (DnD + Browse)
│       ├── result_panel.py    # ResultPanel (hash, progress, status)
│       └── history_panel.py   # HistoryPanel (scrollable log)
│
└── utils/                     # Shared utilities
    ├── clipboard.py           # Cross-platform clipboard helper
    ├── file_dialog.py         # Native file picker wrapper
    ├── theme.py               # ThemeManager (Light/Dark)
    └── validators.py          # Hash validation, path parsing
```

### Key Design Decisions

#### Strategy / Plugin Pattern (algorithms/)
Each algorithm is a self-contained class that inherits from `HashAlgorithm`.
The `REGISTRY` dict maps display names to instances.
Consumers depend only on the abstract interface — swapping or adding algorithms
requires **zero changes** to the engine or GUI.

#### Threading Model (core/)
All CPU-bound hashing runs in a `ThreadPoolExecutor` (via `TaskManager`) so
the tkinter main loop never blocks.  Worker threads cannot touch widgets directly;
they post progress updates using `widget.after(0, callback)` which marshals the
call back to the main thread.

#### Chunked I/O
Files are read in 4 MiB chunks (`chunk_size = 4 * 1024 * 1024`).  This keeps
RAM usage constant — a 10 GB file consumes the same ~4 MiB buffer as a 1 KB file.

---

## 🔌 Adding a New Algorithm

Follow these four steps (example: SHA-512):

### Step 1 — Create the implementation file

```python
# algorithms/sha512.py
from __future__ import annotations
import hashlib
from typing import Callable, Optional
from algorithms.base import HashAlgorithm

class SHA512Algorithm(HashAlgorithm):
    @property
    def name(self) -> str:
        return "SHA-512"

    def compute(
        self,
        file_path: str,
        chunk_size: int = 4 * 1024 * 1024,
        progress_callback: Optional[Callable[[int], None]] = None,
    ) -> str:
        hasher = hashlib.sha512()
        file_size = self._file_size(file_path)
        bytes_read = 0
        with open(file_path, "rb") as fh:
            while chunk := fh.read(chunk_size):
                hasher.update(chunk)
                bytes_read += len(chunk)
                if progress_callback and file_size > 0:
                    progress_callback(int(bytes_read / file_size * 100))
        if progress_callback:
            progress_callback(100)
        return hasher.hexdigest()
```

### Step 2 — Register the algorithm

Open `algorithms/registry.py` and add two lines:

```python
from algorithms.sha512 import SHA512Algorithm   # add this import

REGISTRY: dict[str, HashAlgorithm] = {
    "MD5":     MD5Algorithm(),
    "SHA-1":   SHA1Algorithm(),
    "SHA-256": SHA256Algorithm(),
    "CRC-32":  CRC32Algorithm(),
    "SHA-512": SHA512Algorithm(),   # add this entry
}
```

### Step 3 — Update the package `__init__`

Add the import to `algorithms/__init__.py`:

```python
from algorithms.sha512 import SHA512Algorithm
```

That's it — the UI dropdown will automatically include **SHA-512** on next launch.

### Step 4 — (Optional) Add a test

```python
# tests/test_sha512.py
from algorithms.sha512 import SHA512Algorithm
def test_sha512_known_value(tmp_path):
    p = tmp_path / "hello.txt"
    p.write_bytes(b"hello")
    result = SHA512Algorithm().compute(str(p))
    assert result == "9b71d224bd62f3785d96d46ad3ea3d73319bfbc2890caadae2dff72519673ca72323c3d99ba5c11d7c7acc6e14b8c5da0c4663475c2e5c3adef46f73bcdec043"
```

---

## 🔒 Security & Privacy

- **Zero network access** — the app makes no outbound connections whatsoever.
- **No telemetry** — no usage data is collected or transmitted.
- **Read-only file access** — files are opened in binary read mode; they are never modified.

---

## 📄 License

See [LICENSE](LICENSE).
