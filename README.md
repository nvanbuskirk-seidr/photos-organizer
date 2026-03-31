# photos-organizer

Automatically organize your macOS Photos library by content type using SQLite metadata, AppleScript, and Vision OCR.

**Non-destructive.** Only creates albums and adds references. Never deletes, moves, or modifies your photos.

## What it does

Reads your Photos library's SQLite database to categorize every item, then creates albums via AppleScript:

| Album | Detection method |
|---|---|
| Videos | `ZKIND = 1` |
| Selfies | Front camera (`ZCAMERACAPTUREDEVICE = 1`) |
| Portrait | Depth data (`ZDEPTHTYPE > 0`) |
| Screenshots | Apple ML detection (`ZISDETECTEDSCREENSHOT = 1`) |
| From Messages | Import source = "Messages" |
| From ChatGPT | Import source = "ChatGPT" |
| Camera | Import source = "Camera" |
| Other Saved | Everything else |
| Review - Duplicates | Items with identical `ZORIGINALSTABLEHASH` |
| Review - Old Screenshots | Screenshots older than 1 year |

### Screenshot sub-categorization (optional)

For screenshot-heavy libraries, an OCR pipeline classifies screenshots by content:

- **Text conversations** — further split by contact name
- **ChatGPT conversations**
- **Social media** (Instagram, TikTok, Reddit, etc.)
- **Work** (Slack, Jira, AWS, etc.)
- **Financial** (Venmo, Zelle, bank screenshots)
- **Email**, **Security**, **Settings**

Uses macOS Vision framework (via Swift) for OCR — no external dependencies.

## Requirements

- macOS 13+ (Ventura or later)
- Python 3.10+
- Swift (included with Xcode or Command Line Tools)
- Photos.app must be running for album creation

## Install

```bash
git clone https://github.com/YOUR_USERNAME/photos-organizer.git
cd photos-organizer
pip install -e ".[dev]"
```

## Usage

### Quick organize

```bash
# See what would be created (dry run)
photos-organizer organize --dry-run

# Create albums
photos-organizer organize

# Library stats
photos-organizer stats
```

### Screenshot OCR pipeline

```bash
# Run the full screenshot analysis + album creation
python src/photos_organizer/screenshot_pipeline.py
```

### As a library

```python
from photos_organizer.db import connect, fetch_all_media
from photos_organizer.categorize import categorize_by_content_type
from photos_organizer.applescript import create_album, add_items_to_album

conn = connect()
items = fetch_all_media(conn)
result = categorize_by_content_type(items)

for album_name, uuids in result.albums.items():
    create_album(album_name)
    add_items_to_album(album_name, uuids)
```

## How it works

### Architecture

```
Photos.sqlite ──read-only──→ Python ──osascript──→ Photos.app
                                │
                                └──export──→ temp dir ──swift Vision──→ OCR text
```

1. **SQLite** (read-only) for instant metadata queries — categorization, duplicate detection, source tracking
2. **AppleScript** for mutations — creating albums, adding items (batched at 50 items per call)
3. **Swift Vision** for OCR — zero-dependency text recognition on exported screenshots

### Key technical details

- **UUID bridge**: AppleScript media item ID = `{ZASSET.ZUUID}/L0/001`
- **Core Data epoch**: Photo timestamps are seconds since 2001-01-01 (offset: +978307200 from Unix)
- **Export format conversion**: Photos silently converts PNG→JPEG on export. All filename matching uses basenames without extensions.
- **Batch size**: 50 items per AppleScript call. Larger batches cause argument overflow.

### Photos SQLite schema (undocumented)

The key tables and columns used:

**ZASSET** — main media item table:
- `ZUUID` — unique identifier, bridges to AppleScript
- `ZKIND` — 0=photo, 1=video
- `ZISDETECTEDSCREENSHOT` — Apple ML screenshot detection
- `ZDEPTHTYPE` — >0 means portrait mode
- `ZDATECREATED` — Core Data epoch timestamp

**ZADDITIONALASSETATTRIBUTES** — joined via `ZASSET.Z_PK`:
- `ZCAMERACAPTUREDEVICE` — 0=back, 1=front (selfie)
- `ZIMPORTEDBYDISPLAYNAME` — source app name
- `ZORIGINALSTABLEHASH` — file hash for duplicate detection
- `ZORIGINALFILENAME` — original filename

## Tests

```bash
# Run all unit tests
pytest

# Skip integration tests (require Photos.app)
pytest -m "not integration"

# Verbose with test names
pytest -v
```

Tests are behavior-driven with descriptive class names:
- `TestVideosAreIdentifiedByKind`
- `TestSelfiesAreDetectedByFrontCamera`
- `TestBasenameMapStripsExtensions`
- `TestDuplicatesFoundByHash`
- `TestChatGPTScreenshotsAreDetected`

## Project structure

```
photos-organizer/
├── src/photos_organizer/
│   ├── __init__.py          # Package version
│   ├── db.py                # SQLite read-only access
│   ├── categorize.py        # Content type categorization
│   ├── ocr.py               # Vision OCR + text categorization
│   ├── applescript.py       # Photos.app AppleScript bridge
│   └── cli.py               # Command-line interface
├── scripts/
│   └── ocr_batch.swift      # Swift Vision OCR batch processor
├── tests/
│   ├── conftest.py          # Shared fixtures + in-memory DB
│   ├── test_categorize_by_content_type.py
│   ├── test_categorize_screenshot_text.py
│   ├── test_db_reads_photos_schema.py
│   ├── test_basename_mapping_handles_format_conversion.py
│   ├── test_applescript_id_conversion.py
│   └── test_find_duplicates.py
├── pyproject.toml
└── README.md
```

## License

MIT
