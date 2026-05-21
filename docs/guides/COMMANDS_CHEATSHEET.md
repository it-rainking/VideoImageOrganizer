# 🎬 Video Organizer v2.0 - Commands Cheatsheet

## 🚀 Quick Commands

### Installazione
```bash
# Dipendenze base
pip install torch torchvision opencv-python pillow numpy tqdm ftfy regex
pip install git+https://github.com/openai/CLIP.git

# Dipendenze complete
pip install -r requirements_v2.txt
pip install git+https://github.com/openai/CLIP.git

# FFmpeg (macOS)
brew install ffmpeg
```

### Esecuzione
```bash
# GUI v2.0 Completa (RACCOMANDATO)
python3 /Users/nf/Desktop/VideoOrganizer_v2_Complete.py

# GUI Base
python3 /Users/nf/Desktop/VideoOrganizer.py

# API REST
python3 /Users/nf/Desktop/VideoOrganizer_API.py

# Test Installazione
python3 /Users/nf/Desktop/test_installation.py
```

---

## 🔧 Comandi Setup

### Ambiente Virtuale
```bash
# Crea
python3 -m venv ~/venv_videoorg

# Attiva (macOS/Linux)
source ~/venv_videoorg/bin/activate

# Disattiva
deactivate
```

### Verifica GPU
```bash
python3 -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"
```

---

## 📊 API Commands

### Avvio Server
```bash
# Development
python3 VideoOrganizer_API.py

# Production (con gunicorn)
gunicorn VideoOrganizer_API:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### API Calls
```bash
# Health Check
curl http://localhost:8000/health

# Analizza Cartella
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"folder_path": "/path/to/videos", "save_to_db": true}'

# Status Job
curl http://localhost:8000/status/{JOB_ID}

# Risultati
curl http://localhost:8000/results/{JOB_ID}

# Lista Temi
curl http://localhost:8000/themes

# Aggiungi Tema
curl -X POST http://localhost:8000/themes \
  -H "Content-Type: application/json" \
  -d '{"name": "Fitness", "description": "Video di fitness"}'

# Statistiche
curl http://localhost:8000/stats

# Storico
curl http://localhost:8000/history?limit=20

# API Docs
open http://localhost:8000/docs
```

---

## 💾 Database Commands

### Location
```bash
~/.videoorganizer/history.db
```

### Query
```bash
# Apri database
sqlite3 ~/.videoorganizer/history.db

# Analisi recenti
SELECT * FROM analyses ORDER BY timestamp DESC LIMIT 10;

# Categorie più usate
SELECT category, COUNT(*) as count
FROM videos
GROUP BY category
ORDER BY count DESC;

# Statistiche globali
SELECT
  COUNT(DISTINCT analysis_id) as total_analyses,
  COUNT(*) as total_videos,
  COUNT(DISTINCT category) as total_categories
FROM videos;

# Video per categoria
SELECT category, COUNT(*) as count
FROM videos
GROUP BY category;

# Tempo totale analisi
SELECT SUM(duration_seconds) as total_seconds
FROM analyses;

# Esci
.quit
```

### Backup
```bash
# Backup database
cp ~/.videoorganizer/history.db ~/backup_history_$(date +%Y%m%d).db

# Backup config
cp ~/.videoorganizer/config.json ~/backup_config_$(date +%Y%m%d).json
```

---

## ⚙️ Config Commands

### Location
```bash
~/.videoorganizer/config.json
```

### Edit
```bash
# Con editor
nano ~/.videoorganizer/config.json
# oppure
code ~/.videoorganizer/config.json

# View
cat ~/.videoorganizer/config.json | jq

# Reset to default (elimina file)
rm ~/.videoorganizer/config.json
# Al prossimo avvio verrà ricreato con default
```

### Parametri Comuni
```json
{
  "frames_per_video": 30,        // Frames da analizzare (15-30)
  "notifications_enabled": true,  // Notifiche on/off
  "database_enabled": true,       // Salva in DB
  "model": "ViT-B/32",           // CLIP model
  "recent_folders": []            // Cartelle recenti
}
```

---

## 📦 Export Commands

### Da GUI
```
File → Export CSV
File → Export Excel
File → Export PDF
File → Export JSON
```

### Da Script Python
```python
from VideoOrganizer_Extended import ExportManager

video_data = {'video1.mp4': 'Ricette'}
categories = {'Ricette': [{'file': 'video1.mp4'}]}

# CSV
ExportManager.export_csv(video_data, categories, 'output.csv')

# Excel
ExportManager.export_excel(video_data, categories, 'output.xlsx')

# PDF
ExportManager.export_pdf(video_data, categories, 'output.pdf', 'My Videos')

# JSON
ExportManager.export_json(video_data, categories, 'output.json')
```

---

## 🎨 Theme Commands

### Da GUI
```
Tab "Temi" → Aggiungi/Rimuovi
```

### Da API
```bash
# Lista
curl http://localhost:8000/themes

# Aggiungi
curl -X POST http://localhost:8000/themes \
  -H "Content-Type: application/json" \
  -d '{"name": "MyTheme", "description": "Un video di..."}'
```

### Manualmente (JSON)
```bash
nano ~/.videoorganizer/config.json
```
```json
{
  "custom_themes": [
    {
      "name": "Fitness",
      "description": "Un video di fitness o allenamento",
      "created": "2025-11-05T18:00:00"
    }
  ]
}
```

---

## 🐛 Debug Commands

### Log Levels
```python
# In script, modifica:
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Test Componenti
```bash
# Test CLIP
python3 -c "import clip; model, _ = clip.load('ViT-B/32'); print('OK')"

# Test OpenCV
python3 -c "import cv2; print(f'OpenCV: {cv2.__version__}')"

# Test Torch
python3 -c "import torch; print(f'PyTorch: {torch.__version__}')"

# Test pandas
python3 -c "import pandas as pd; print(f'Pandas: {pd.__version__}')"
```

### Performance Profiling
```python
import time

start = time.time()
# ... codice da profilare ...
print(f"Tempo: {time.time() - start:.2f}s")
```

---

## 🔄 Update Commands

### Pull Updates
```bash
# Se hai git repo
git pull origin main

# Oppure scarica nuovi file manualmente
```

### Update Dependencies
```bash
# Update pip
pip install --upgrade pip

# Update packages
pip install --upgrade torch torchvision opencv-python

# Reinstall CLIP
pip uninstall clip
pip install git+https://github.com/openai/CLIP.git
```

---

## 🧹 Cleanup Commands

### Temporary Files
```bash
# Remove test exports
rm ~/Desktop/test_export.*

# Remove logs (se esistono)
rm -rf ./logs/
```

### Database Reset
```bash
# ATTENZIONE: Cancella tutto lo storico!
rm ~/.videoorganizer/history.db

# Al prossimo avvio verrà ricreato vuoto
```

### Config Reset
```bash
# Reset configurazione
rm ~/.videoorganizer/config.json
```

### Complete Cleanup
```bash
# Remove TUTTO (config + database)
rm -rf ~/.videoorganizer/

# Al prossimo avvio verrà ricreato con default
```

---

## 📊 Monitoring Commands

### API Health
```bash
# Check server
curl http://localhost:8000/health

# Continuous monitoring
watch -n 5 'curl -s http://localhost:8000/health | jq'

# Stats monitoring
watch -n 10 'curl -s http://localhost:8000/stats | jq'
```

### System Resources
```bash
# CPU/RAM usage (macOS)
top -l 1 | grep "Python"

# GPU usage (NVIDIA)
nvidia-smi

# Disk space
df -h ~
```

---

## 🚀 Batch Processing

### Multiple Folders (Shell)
```bash
# Loop su cartelle
for folder in /path/to/folder1 /path/to/folder2; do
  curl -X POST http://localhost:8000/analyze \
    -H "Content-Type: application/json" \
    -d "{\"folder_path\": \"$folder\"}"
  sleep 2
done
```

### With Python
```python
from VideoOrganizer_Extended import BatchProcessor, VideoAnalyzer
import clip
import torch

# Setup
model, processor = clip.load("ViT-B/32")
analyzer = VideoAnalyzer(model, processor)
batch = BatchProcessor(analyzer)

# Process
folders = ['/path1', '/path2', '/path3']
results = batch.process_folders(folders)
```

---

## 📚 Help Commands

### Documentation
```bash
# Open README
open ~/Desktop/README_v2.md

# Quick Start
open ~/Desktop/QUICK_START.md

# Project Summary
open ~/Desktop/PROJECT_SUMMARY.md

# This file
open ~/Desktop/COMMANDS_CHEATSHEET.md
```

### Built-in Help
```python
# In Python REPL
from VideoOrganizer_Extended import ConfigManager
help(ConfigManager)

# Or
import VideoOrganizer
help(VideoOrganizer.VideoAnalyzer)
```

---

## 🎯 Common Workflows

### Workflow 1: Analizza e Organizza
```bash
# 1. Avvia GUI
python3 VideoOrganizer_v2_Complete.py

# 2. Nella GUI:
#    - File → Apri Cartella
#    - ▶️ Avvia Analisi
#    - Attendi completamento
#    - 📁 Organizza Video
```

### Workflow 2: Analizza e Export Report
```bash
# 1. Analizza
python3 VideoOrganizer_v2_Complete.py

# 2. Export
#    - File → Export PDF
#    - Salva report

# 3. Condividi report.pdf
```

### Workflow 3: API Integration
```bash
# 1. Avvia API
python3 VideoOrganizer_API.py &

# 2. Analizza via API
JOB_ID=$(curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"folder_path": "/path"}' | jq -r '.job_id')

# 3. Wait e get results
sleep 60
curl http://localhost:8000/results/$JOB_ID | jq
```

---

## 🔐 Security

### API Authentication (TODO)
```bash
# Future: JWT tokens
curl -H "Authorization: Bearer TOKEN" http://localhost:8000/analyze
```

### File Permissions
```bash
# Proteggi config
chmod 600 ~/.videoorganizer/config.json

# Proteggi database
chmod 600 ~/.videoorganizer/history.db
```

---

## 💡 Tips & Tricks

### Alias (aggiungi a ~/.zshrc o ~/.bashrc)
```bash
# Quick launch
alias vo='python3 ~/Desktop/VideoOrganizer_v2_Complete.py'
alias voapi='python3 ~/Desktop/VideoOrganizer_API.py'
alias votest='python3 ~/Desktop/test_installation.py'

# Quick config edit
alias voconfig='nano ~/.videoorganizer/config.json'

# Quick database
alias vodb='sqlite3 ~/.videoorganizer/history.db'

# Quick stats
alias vostats='curl -s http://localhost:8000/stats | jq'
```

### Environment Variables
```bash
# Set custom paths
export VIDEOORG_CONFIG=~/custom/config.json
export VIDEOORG_DB=~/custom/history.db
```

---

## 📞 Support

### Get Version
```bash
python3 -c "from VideoOrganizer_Extended import ConfigManager; print(ConfigManager().get('version'))"
```

### System Info
```bash
python3 --version
pip list | grep torch
pip list | grep clip
```

### Report Issue
```bash
# Collect info
python3 test_installation.py > installation_report.txt
# Invia installation_report.txt al supporto
```

---

**Last updated: November 5, 2025**
*Video Organizer v2.0 - Commands Cheatsheet*
