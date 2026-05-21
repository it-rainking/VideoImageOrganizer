# 🚀 Video Organizer v2.0 - Quick Start

## ⚡ Inizia in 3 Minuti

### 📦 Step 1: Installazione Rapida (1 min)

```bash
# Installa dipendenze base
pip install torch torchvision opencv-python pillow numpy tqdm ftfy regex
pip install git+https://github.com/openai/CLIP.git

# Installa feature estese (opzionale)
pip install pandas openpyxl reportlab plyer
```

### 🎬 Step 2: Avvia Applicazione (30 sec)

```bash
# GUI Base (funziona già!)
python3 VideoOrganizer.py

# GUI Extended v2.0 (tutte le feature!)
python3 VideoOrganizer_v2_Complete.py

# API REST
python3 VideoOrganizer_API.py
```

### 📹 Step 3: Analizza Video (1 min)

**Nella GUI:**
1. Click **"Sfoglia"** → Seleziona cartella con video
2. Click **"▶️ Avvia Analisi"**
3. Attendi completamento
4. Visualizza risultati nel tab **"📊 Risultati"**

**Fatto!** I tuoi video sono categorizzati! 🎉

---

## 🎯 Casi d'Uso Comuni

### 1. Organizzare Libreria Video Personale

```bash
python3 VideoOrganizer_v2_Complete.py
```

1. Seleziona cartella: `/Users/me/Videos`
2. Avvia analisi
3. Export risultati: File → Export CSV
4. Organizza fisicamente: Click "📁 Organizza Video"

**Risultato:** Video spostati in sottocartelle per categoria!

---

### 2. Batch Analysis (Multiple Cartelle)

**Via API:**
```bash
# Avvia server
python3 VideoOrganizer_API.py &

# Analizza più cartelle
for folder in folder1 folder2 folder3; do
  curl -X POST http://localhost:8000/analyze \
    -H "Content-Type: application/json" \
    -d "{\"folder_path\": \"$folder\"}"
done
```

---

### 3. Aggiungi Categorie Custom

**GUI:**
1. Tab **"🎨 Temi"**
2. Nome: `Fitness`
3. Descrizione: `Un video di fitness o allenamento`
4. Click **"➕ Aggiungi"**

**API:**
```bash
curl -X POST http://localhost:8000/themes \
  -H "Content-Type: application/json" \
  -d '{"name": "Fitness", "description": "Un video di fitness o allenamento"}'
```

---

### 4. Export Statistiche

**CSV:**
```bash
# Nella GUI: File → Export CSV
# Oppure dopo analisi: Click "💾 Export"
```

**Excel con Charts:**
```bash
# Nella GUI: File → Export Excel
# Include sheets separati per video e statistiche
```

**PDF Report:**
```bash
# Nella GUI: File → Export PDF
# Report professionale pronto per stampa
```

---

### 5. Monitoraggio Storico

**GUI:**
1. Tab **"📚 Storia"**
2. Visualizza:
   - Statistiche globali
   - Analisi recenti (ultimi 20)
   - Top categorie

**API:**
```bash
# Statistiche
curl http://localhost:8000/stats

# Storico
curl http://localhost:8000/history?limit=10
```

---

## 🔥 Tips & Tricks

### Performance

**GPU Acceleration:**
```python
import torch
print(f"GPU disponibile: {torch.cuda.is_available()}")
# Se True → 5-10x più veloce!
```

**Ottimizza Velocità:**
```json
// ~/.videoorganizer/config.json
{
  "frames_per_video": 15  // Dimezza tempo (default: 30)
}
```

### Notifiche

**Abilita:**
```bash
# GUI: Checkbox "🔔 Notifiche"
# Ricevi alert quando analisi completa!
```

### Database

**Location:**
```bash
~/.videoorganizer/history.db
```

**Query Manuale:**
```bash
sqlite3 ~/.videoorganizer/history.db
SELECT * FROM analyses ORDER BY timestamp DESC LIMIT 5;
```

---

## 🆘 Problemi Comuni

### ❌ "ModuleNotFoundError: No module named 'clip'"

**Fix:**
```bash
pip install git+https://github.com/openai/CLIP.git
```

### ❌ "FFmpeg not found"

**Fix macOS:**
```bash
brew install ffmpeg
```

**Fix Ubuntu:**
```bash
sudo apt install ffmpeg
```

### ❌ Progress bar error

**Fix:** Usa versione aggiornata:
```bash
python3 VideoOrganizer_v2_Complete.py  # Versione corretta!
```

### ❌ GPU non rilevata

**Check:**
```bash
python3 -c "import torch; print(torch.cuda.is_available())"
```

Se `False` → Installa CUDA Toolkit o usa CPU (funziona comunque!)

---

## 📊 Esempi Output

### Console Output
```
🎬 Video Organizer v2.0
✅ Modello CLIP caricato
📂 Selezionata: /Users/me/Videos
📹 Trovati 50 video
  → video1.mp4... ✅ Ricette
  → video2.mp4... ✅ Gaming
  → video3.mp4... ✅ Tutorial
...
✅ Analisi completata!
💾 Analisi salvata nel database
```

### Risultati GUI
```
📊 RISULTATI ANALISI
====================================================================

📈 Statistiche:
   • Video totali: 50
   • Categorie: 8
   • Durata: 45.2s

📁 Distribuzione per Categoria:
--------------------------------------------------------------------
Ricette              ████████████████████  15 (30.0%)
Gaming               ████████████          10 (20.0%)
Tutorial             ████████              8  (16.0%)
Vlog                 ██████                6  (12.0%)
...
```

---

## 🎓 Next Steps

### Beginner
✅ Analizza prima cartella
✅ Esporta CSV
✅ Organizza video in cartelle

### Intermediate
✅ Aggiungi temi custom
✅ Usa batch processing
✅ Configura notifiche

### Advanced
✅ Deploy API REST
✅ Integra con workflow esistente
✅ Fine-tune CLIP (coming soon)

---

## 🌟 Pro Tips

1. **Backup Prima di Organizzare**
   ```bash
   # L'operazione "Organizza Video" SPOSTA i file!
   cp -r /path/to/videos /path/to/backup
   ```

2. **Test su Piccola Cartella**
   ```bash
   # Prima volta? Testa con 5-10 video
   mkdir test && cp video*.mp4 test/
   ```

3. **Esporta Sempre i Risultati**
   ```bash
   # Prima di organizzare, export JSON come backup
   File → Export JSON
   ```

4. **Usa Config Custom**
   ```bash
   # Crea profili diversi
   cp ~/.videoorganizer/config.json ~/.videoorganizer/config_slow.json
   # Modifica frames_per_video per precisione vs velocità
   ```

5. **Monitoring API**
   ```bash
   # Health check
   curl http://localhost:8000/health

   # Metrics
   watch -n 5 'curl -s http://localhost:8000/stats'
   ```

---

## 📚 Learn More

- 📖 [Full Documentation](README_v2.md)
- 🌐 [API Reference](http://localhost:8000/docs)
- 🐛 [Report Issues](https://github.com/yourrepo/issues)
- 💬 [Community Discord](#)

---

## ✨ Enjoy!

Hai completato il Quick Start! Ora sei pronto per:
- ✅ Analizzare migliaia di video
- ✅ Organizzare automaticamente la tua libreria
- ✅ Esportare statistiche professionali
- ✅ Creare categorie personalizzate
- ✅ Integrare con i tuoi workflow

**Buona organizzazione! 🎬**

---

*Video Organizer v2.0 - Powered by OpenAI CLIP*
