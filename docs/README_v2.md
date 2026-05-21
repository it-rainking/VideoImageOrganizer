# 🎬 Video Organizer v2.0 - Extended Edition

**Analizzatore Intelligente di Video con OpenAI CLIP**

Sistema completo per organizzare automaticamente video in categorie semantiche usando intelligenza artificiale.

---

## ✨ Features

### Core Features
- 🤖 **Analisi AI Semantica** - Usa OpenAI CLIP ViT-B/32 per classificare video
- 📊 **18+ Categorie Predefinite** - Ricette, AI, Vlog, Tutorial, Musica, Gaming, etc.
- 🎨 **Temi Personalizzati** - Aggiungi categorie custom dinamicamente
- 📁 **Organizzazione Automatica** - Sposta video in cartelle per categoria

### Extended Features v2.0
- ⚙️ **Config JSON** - Configurazione persistente e personalizzabile
- 💾 **Database SQLite** - Tracking storico di tutte le analisi
- 📊 **Export Multi-Formato** - CSV, Excel, PDF, JSON
- 🎬 **Batch Processing** - Elabora multiple cartelle simultaneamente
- 🔔 **Notifiche Push** - Alert al completamento delle analisi
- 📈 **Statistiche Globali** - Dashboard con metriche aggregate
- 🌐 **REST API** - Esponi come servizio web
- 📱 **Dashboard Web** - Interfaccia web (in sviluppo)

### Advanced Features (Roadmap)
- 🎯 **ML Fine-tuning** - Addestra CLIP su tuoi video
- 🔊 **Audio Analysis** - Analisi transcript con Whisper
- 🎨 **Thumbnail AI** - Generazione thumbnail intelligente
- 📦 **Docker Deploy** - Containerizzazione completa

---

## 🚀 Installazione

### Requisiti di Sistema
- **Python**: 3.8+
- **RAM**: 4GB minimum, 8GB+ raccomandato
- **GPU**: Opzionale (CUDA per performance migliori)
- **Disk**: 2GB+ spazio libero
- **FFmpeg**: Richiesto per elaborazione video

### Step 1: Installa FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
Scarica da [ffmpeg.org](https://ffmpeg.org/download.html)

### Step 2: Crea Ambiente Python (Raccomandato)

```bash
# Con conda (raccomandato)
conda create -n videoorg python=3.10
conda activate videoorg

# Oppure con venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oppure
venv\Scripts\activate  # Windows
```

### Step 3: Installa Dipendenze

**Installazione Base (Minima):**
```bash
pip install torch torchvision opencv-python pillow numpy tqdm ftfy regex
pip install git+https://github.com/openai/CLIP.git
```

**Installazione Completa (Tutte le feature v2.0):**
```bash
pip install -r requirements_v2.txt
pip install git+https://github.com/openai/CLIP.git
```

### Step 4: GPU Support (Opzionale)

Per accelerazione GPU, installa CUDA Toolkit:
- [CUDA Downloads](https://developer.nvidia.com/cuda-downloads)
- Verifica: `torch.cuda.is_available()` → `True`

---

## 📖 Utilizzo

### Versione Base (GUI)

```bash
# Avvia interfaccia grafica originale
python3 VideoOrganizer.py

# Oppure launcher diretto GUI
python3 VideoOrganizer_GUI.py
```

### Versione Extended (GUI v2.0)

```bash
# Avvia interfaccia estesa con tutte le feature
python3 VideoOrganizer_v2_Complete.py
```

**Workflow:**
1. **File → Apri Cartella** - Seleziona cartella con video
2. **▶️ Avvia Analisi** - Inizia elaborazione AI
3. **Attendi** - Progressbar mostra avanzamento
4. **Visualizza Risultati** - Tab "Risultati" per statistiche
5. **Export** - File → Export (CSV/Excel/PDF/JSON)
6. **Organizza** - Click "📁 Organizza Video" per spostare file

### REST API

```bash
# Avvia server API
python3 VideoOrganizer_API.py

# Server in ascolto su: http://localhost:8000
# Docs interattive: http://localhost:8000/docs
```

**Esempi API:**

```bash
# Analizza cartella
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"folder_path": "/path/to/videos", "save_to_db": true}'

# Risposta
{
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "pending",
  "message": "Analysis started..."
}

# Controlla status
curl http://localhost:8000/status/123e4567-e89b-12d3-a456-426614174000

# Ottieni risultati
curl http://localhost:8000/results/123e4567-e89b-12d3-a456-426614174000

# Lista temi
curl http://localhost:8000/themes

# Aggiungi tema custom
curl -X POST http://localhost:8000/themes \
  -H "Content-Type: application/json" \
  -d '{"name": "Fitness", "description": "Un video di fitness o allenamento"}'

# Statistiche
curl http://localhost:8000/stats

# Storico
curl http://localhost:8000/history?limit=10
```

---

## 🎨 Temi Personalizzati

### GUI
1. Tab **"🎨 Temi"**
2. Inserisci **Nome** e **Descrizione**
3. Click **"➕ Aggiungi"**
4. I nuovi temi saranno usati nelle prossime analisi

### Manualmente (JSON)
```bash
# Modifica: ~/.videoorganizer/config.json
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

## 📊 Export Formati

### CSV
```csv
Video File,Category,Folder Path
video1.mp4,Ricette,
video2.mp4,Gaming,

Category,Count,Percentage
Ricette,5,50.0%
Gaming,3,30.0%
```

### Excel (.xlsx)
- **Sheet 1**: Lista video con categorie
- **Sheet 2**: Statistiche aggregate

### PDF
- Report professionale con:
  - Statistiche riassuntive
  - Distribuzione categorie
  - Lista video (top 50)

### JSON
```json
{
  "timestamp": "2025-11-05T18:30:00",
  "summary": {
    "total_videos": 50,
    "total_categories": 8
  },
  "videos": {
    "video1.mp4": "Ricette",
    "video2.mp4": "Gaming"
  },
  "categories": {
    "Ricette": ["video1.mp4", "video3.mp4"],
    "Gaming": ["video2.mp4"]
  }
}
```

---

## 💾 Database

### Struttura SQLite

**Tabelle:**
- `analyses` - Storico analisi
- `videos` - Video analizzati
- `categories` - Categorie per analisi

**Location:**
```
~/.videoorganizer/history.db
```

### Query Manuali

```bash
# Apri database
sqlite3 ~/.videoorganizer/history.db

# Query esempio
SELECT * FROM analyses ORDER BY timestamp DESC LIMIT 10;
SELECT category, COUNT(*) FROM videos GROUP BY category;
SELECT SUM(duration_seconds) FROM analyses;
```

---

## ⚙️ Configurazione

### File Config
Location: `~/.videoorganizer/config.json`

```json
{
  "version": "2.0",
  "model": "ViT-B/32",
  "frames_per_video": 30,
  "confidence_threshold": 0.15,
  "supported_formats": [".mp4", ".mkv", ".avi", ".mov"],
  "custom_themes": [],
  "recent_folders": [],
  "notifications_enabled": true,
  "database_enabled": true,
  "export_format": "csv"
}
```

### Parametri Configurabili

| Parametro | Tipo | Default | Descrizione |
|-----------|------|---------|-------------|
| `model` | string | "ViT-B/32" | Modello CLIP (ViT-B/32, ViT-L/14) |
| `frames_per_video` | int | 30 | Num frame da analizzare |
| `confidence_threshold` | float | 0.15 | Soglia minima confidence |
| `supported_formats` | array | [".mp4",...] | Estensioni video |
| `notifications_enabled` | bool | true | Abilita notifiche |
| `database_enabled` | bool | true | Salva in database |

---

## 📈 Performance

### Benchmark (MacBook Pro M1, 16GB RAM)

| Video | Durata | Frames | Tempo Analisi | FPS |
|-------|--------|--------|---------------|-----|
| 1080p | 30s | 30 | ~2.5s | 12 |
| 4K | 60s | 30 | ~3.8s | 7.9 |

**Batch 100 video (mix):**
- Tempo totale: ~4.5 min
- Media: 2.7s/video
- GPU: ~8x più veloce di CPU

### Ottimizzazione

**GPU Acceleration:**
```python
# Verifica
import torch
print(torch.cuda.is_available())  # True se GPU disponibile
```

**Reduce Frames:**
```json
{
  "frames_per_video": 15  // Più veloce, meno preciso
}
```

**Batch Processing:**
- Usa GUI v2.0 → File → Batch Mode
- Oppure API con multiple chiamate parallele

---

## 🐛 Troubleshooting

### Error: "ModuleNotFoundError: No module named 'clip'"
```bash
pip install git+https://github.com/openai/CLIP.git
```

### Error: "FFmpeg not found"
```bash
# macOS
brew install ffmpeg

# Ubuntu
sudo apt install ffmpeg
```

### Error: "CUDA out of memory"
```python
# Riduci frames_per_video in config.json
{
  "frames_per_video": 15  // Da 30 a 15
}
```

### GUI non si apre (macOS)
```bash
# Usa launcher dedicato
python3 VideoOrganizer_GUI.py
```

### Progress bar error: AttributeError 'set'
**Fix:** Aggiorna a versione corretta (bug fixato)

---

## 📚 Categorie Predefinite

Le 18 categorie semantiche di default:

1. 🍳 **Ricette** - Tutorial culinari, cooking
2. 🤖 **AI e Software** - Presentazioni tech, demo
3. 📹 **Vlog** - Video personali, diari
4. 🎓 **Tutorial** - How-to, guide tecniche
5. 🎵 **Musica** - Video musicali, performance
6. 📚 **Documentari** - Contenuti educativi
7. 📢 **Pubblicità** - Promo, commerciali
8. 🎙️ **Podcast** - Interviste, discussioni
9. 🎮 **Gaming** - Gameplay, streaming
10. ⚽ **Sport** - Attività fisica, competizioni
11. ✈️ **Viaggi** - Turismo, travel vlog
12. 😂 **Commedia** - Sketch, intrattenimento
13. 💄 **Bellezza/Moda** - Lifestyle, fashion
14. 🔬 **Scienza** - Ricerca, divulgazione
15. 🏠 **Real Estate** - Immobiliare, case
16. 💬 **Discussioni** - Dibattiti, opinioni
17. 🎬 **Cinema** - Trailer, recensioni
18. 💪 **Motivazionale** - Ispirazionale

---

## 🔮 Roadmap

### v2.1 (Q2 2025)
- [ ] Batch processing completo GUI
- [ ] Dashboard web Flask
- [ ] Fine-tuning CLIP custom
- [ ] Audio transcription (Whisper)

### v2.2 (Q3 2025)
- [ ] Docker containerization
- [ ] Cloud deployment (AWS/GCP)
- [ ] Multi-language support
- [ ] Video editing integration

### v3.0 (Q4 2025)
- [ ] Real-time video analysis
- [ ] Mobile app (iOS/Android)
- [ ] Social media integration
- [ ] Enterprise features

---

## 🤝 Contributing

Contributi benvenuti! Per aggiungere feature:

1. Fork il repository
2. Crea branch: `git checkout -b feature/AmazingFeature`
3. Commit: `git commit -m 'Add AmazingFeature'`
4. Push: `git push origin feature/AmazingFeature`
5. Apri Pull Request

---

## 📄 License

MIT License - Vedi LICENSE file

---

## 👏 Credits

- **OpenAI CLIP** - Modello AI per analisi semantica
- **PyTorch** - Deep learning framework
- **OpenCV** - Computer vision library
- **tkinter** - GUI framework

---

## 📞 Support

- 📧 Email: support@videoorganizer.com
- 💬 Discord: [Join Community](#)
- 🐛 Issues: [GitHub Issues](#)
- 📖 Docs: [Full Documentation](#)

---

## 🌟 Star History

Se trovi utile questo progetto, lascia una ⭐ su GitHub!

---

**Made with ❤️ by the VideoOrganizer Team**

*Last updated: November 5, 2025*
