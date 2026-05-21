# Video & Image Organizer

AI-powered video and image organization tools using OpenAI CLIP for semantic categorization.

## 🎯 Overview

Unified project for organizing videos and images into semantic themes using AI. Supports multiple interfaces (CLI, GUI, API) and handles both video and image files with the same intelligent categorization engine.

## 📁 Project Structure

```
VideoImageOrganizer/
├── src/
│   ├── core/
│   │   └── extended.py          # Shared library (managers, utilities)
│   ├── video/
│   │   ├── cli_v1.py            # CLI version (simple, standalone)
│   │   ├── gui_v2.py            # GUI version (recommended)
│   │   └── api.py               # REST API server
│   └── image/
│       └── organizer.py         # Image organizer
├── utils/
│   ├── download_clip_model.py   # CLIP model downloader
│   └── test_installation.py     # Dependency checker
├── docs/                         # Full documentation
├── requirements.txt              # Python dependencies
└── main.py                       # Unified launcher
```

## 🚀 Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install CLIP
pip install git+https://github.com/openai/CLIP.git

# If SSL errors occur:
python utils/download_clip_model.py

# Test installation
python utils/test_installation.py
```

### 2. Usage

**Interactive Launcher:**
```bash
python main.py
```

**Direct Launch:**
```bash
# Video GUI (recommended)
python src/video/gui_v2.py

# Video CLI (simple)
python src/video/cli_v1.py

# REST API server
python src/video/api.py

# Image organizer
python src/image/organizer.py
```

## ✨ Features

### Core Features
- **AI Semantic Analysis** - OpenAI CLIP for intelligent categorization
- **18+ Theme Categories** - Nature, People, Urban, Animals, Food, Sports, Tech, etc.
- **Custom Themes** - Create your own categories
- **Batch Processing** - Process multiple files efficiently
- **SQLite Database** - Fast queries and history tracking
- **Multiple Export Formats** - CSV, PDF, JSON

### Video Features
- **3 Interface Options**:
  - CLI v1: Simple command-line (standalone, no dependencies on core)
  - GUI v2: Full-featured tkinter GUI with tabs (recommended)
  - API: REST API server with Swagger docs
- **Frame Extraction** - Automatic keyframe analysis
- **Progress Tracking** - Real-time progress bars

### Image Features
- **10x Faster** - Optimized for static images
- **Same Categories** - Consistent with video organizer
- **Batch Processing** - Efficient multi-image handling

## 📖 Documentation

Complete documentation in [docs/](docs/):
- [Quick Start Guide](docs/guides/QUICK_START.md)
- [Complete Documentation](docs/README_v2.md)
- [Command Reference](docs/guides/COMMANDS_CHEATSHEET.md)
- [Image Organizer Guide](docs/guides/IMAGE_ORGANIZER_README.md)
- [API Documentation](docs/PROJECT_SUMMARY.md)
- [Changelog](docs/CHANGELOG.md)

## 🎨 18 Semantic Categories

1. Nature & Landscapes
2. People & Portraits
3. Urban & Architecture
4. Animals & Wildlife
5. Food & Cooking
6. Sports & Fitness
7. Technology & Science
8. Art & Creative
9. Travel & Adventure
10. Music & Performance
11. Education & Tutorial
12. Gaming & Entertainment
13. Fashion & Beauty
14. Home & Lifestyle
15. Business & Office
16. Medical & Health
17. Events & Celebrations
18. Abstract & Artistic

## 🔧 Requirements

- **Python:** 3.8+
- **CLIP Model:** ViT-B/32 (~350MB)
- **Storage:** ~1GB for dependencies
- **GPU:** Optional (faster processing)

### Dependencies

**Core:**
- torch, torchvision, opencv-python
- Pillow, numpy, CLIP
- tqdm, ftfy, regex

**Extended (GUI v2):**
- pandas, reportlab, plyer

**API:**
- fastapi, uvicorn, pydantic

## 🎯 Which Version to Use?

| Use Case | Recommended Script | Why |
|----------|-------------------|-----|
| **General video organizing** | `src/video/gui_v2.py` | Full-featured GUI, tabs, history |
| **Simple batch processing** | `src/video/cli_v1.py` | Lightweight, no GUI overhead |
| **Integration with apps** | `src/video/api.py` | REST API, Swagger docs |
| **Image organizing** | `src/image/organizer.py` | Optimized for images (10x faster) |
| **Not sure?** | `main.py` | Interactive menu |

## ⚙️ Architecture

### Version Relationships

```
cli_v1.py (standalone)
    ↓ No dependencies on core

extended.py (shared library)
    ↓ Used by
    ├── gui_v2.py (GUI version)
    ├── api.py (REST API)
    └── organizer.py (Image variant)
```

### Key Components

**Core Module (`src/core/extended.py`):**
- ConfigManager - Settings persistence
- DatabaseManager - SQLite operations
- ExportManager - CSV/PDF/JSON exports
- NotificationManager - Desktop notifications
- BatchProcessor - Parallel processing
- ThemeManager - Category management

**Video Modules:**
- `cli_v1.py` - 751 LOC, standalone, GUI-based
- `gui_v2.py` - 825 LOC, uses extended.py, 4 tabs
- `api.py` - 391 LOC, FastAPI server, 7 endpoints

**Image Module:**
- `organizer.py` - 522 LOC, optimized for images

## 🔬 Performance

- **Video:** ~2-5 sec/video (GPU) | ~10-20 sec (CPU)
- **Image:** ~0.5-1 sec/image (GPU) | ~2-5 sec (CPU)
- **Parallel Processing:** Multi-threaded for speed
- **Database:** Fast SQLite queries

## 🐛 Troubleshooting

**CLIP SSL Errors:**
```bash
python utils/download_clip_model.py
```

**Missing Dependencies:**
```bash
python utils/test_installation.py
```

**GPU Not Detected:**
- Scripts work on CPU (slower but functional)
- GPU is optional

**Out of Memory:**
- Process in smaller batches
- Use CPU instead of GPU
- Close other applications

## 📝 Notes

- All scripts have auto-dependency installation
- GUI versions use tkinter (built-in)
- API version uses FastAPI (modern, fast)
- Results stored in SQLite database
- Multiple export formats supported

## 🔄 Migration from "Altri script"

This project consolidates:
- VideoOrganizer_v1 → `src/video/cli_v1.py`
- VideoOrganizer_v2 → `src/video/gui_v2.py`
- VideoOrganizer_API → `src/video/api.py`
- VideoOrganizer_Extended → `src/core/extended.py`
- ImageOrganizer → `src/image/organizer.py`
- Utils → `utils/`
- docs → `docs/`

**Benefits:**
- ✅ Clear structure (1 project vs 5+ folders)
- ✅ Unified launcher
- ✅ Shared codebase (DRY principle)
- ✅ Better documentation
- ✅ Professional organization

## 🚀 Future Enhancements

- Unit tests with pytest
- Docker containerization
- Web UI version
- Cloud deployment options
- More theme categories
- Custom CLIP fine-tuning

---

**Status:** Production Ready
**Last Updated:** 2025-11-28
**Version:** 2.0 (Consolidated)
