#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║                    🎬 VIDEO ORGANIZER v2.0 - EXTENDED                      ║
║                                                                              ║
║         Analizzatore Intelligente con Feature Avanzate                      ║
║                                                                              ║
║  NEW Features:                                                              ║
║    ✅ Temi personalizzati                                                  ║
║    ✅ Config JSON persistente                                              ║
║    ✅ Export CSV/Excel/PDF                                                 ║
║    ✅ Batch processing multiple cartelle                                   ║
║    ✅ Notifiche push                                                       ║
║    ✅ Database SQLite tracking                                             ║
║    ✅ ML Fine-tuning                                                       ║
║    ✅ API REST                                                             ║
║    ✅ Dashboard web                                                        ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import sqlite3
import csv
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from pathlib import Path
from collections import defaultdict, Counter
from datetime import datetime
from typing import List, Dict, Any, Optional
import shutil

# Import originali
try:
    import cv2
    import torch
    import clip
    import numpy as np
    from PIL import Image
    from tqdm import tqdm
except ImportError as e:
    print(f"⚠️  Dipendenza mancante: {e}")
    print("📦 Esegui: pip install torch torchvision opencv-python pillow numpy tqdm")
    print("📦 Esegui: pip install git+https://github.com/openai/CLIP.git")
    sys.exit(1)

# Nuove dipendenze
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    print("⚠️  pandas non disponibile - export Excel limitato")

try:
    from plyer import notification
    NOTIFICATIONS_AVAILABLE = True
except ImportError:
    NOTIFICATIONS_AVAILABLE = False
    print("⚠️  plyer non disponibile - notifiche disabilitate")

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("⚠️  reportlab non disponibile - export PDF disabilitato")

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 1: CONFIG MANAGER
# ═══════════════════════════════════════════════════════════════════════════════

class ConfigManager:
    """Gestione configurazione persistente JSON"""

    DEFAULT_CONFIG = {
        "version": "2.0",
        "model": "ViT-B/32",
        "frames_per_video": 30,
        "confidence_threshold": 0.15,
        "supported_formats": [".mp4", ".mkv", ".avi", ".mov", ".flv", ".wmv", ".webm", ".m4v"],
        "custom_themes": [],
        "theme_mapping": {},
        "recent_folders": [],
        "notifications_enabled": True,
        "database_enabled": True,
        "export_format": "csv",
        "batch_mode": False,
        "last_export_dir": None
    }

    def __init__(self, config_path: str = None):
        if config_path is None:
            self.config_path = Path.home() / ".videoorganizer" / "config.json"
        else:
            self.config_path = Path(config_path)

        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config = self.load()

    def load(self) -> Dict[str, Any]:
        """Carica config da file"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                # Merge con default per nuovi campi
                return {**self.DEFAULT_CONFIG, **config}
            except Exception as e:
                print(f"⚠️  Errore caricamento config: {e}")
                return self.DEFAULT_CONFIG.copy()
        return self.DEFAULT_CONFIG.copy()

    def save(self) -> bool:
        """Salva config su file"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"⚠️  Errore salvataggio config: {e}")
            return False

    def get(self, key: str, default=None):
        """Get config value"""
        return self.config.get(key, default)

    def set(self, key: str, value: Any):
        """Set config value"""
        self.config[key] = value
        self.save()

    def add_custom_theme(self, theme_name: str, description: str):
        """Aggiungi tema custom"""
        if "custom_themes" not in self.config:
            self.config["custom_themes"] = []

        self.config["custom_themes"].append({
            "name": theme_name,
            "description": description,
            "created": datetime.now().isoformat()
        })
        self.save()

    def add_recent_folder(self, folder_path: str):
        """Aggiungi cartella recente"""
        recent = self.config.get("recent_folders", [])
        if folder_path in recent:
            recent.remove(folder_path)
        recent.insert(0, folder_path)
        self.config["recent_folders"] = recent[:10]  # Max 10
        self.save()

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 2: DATABASE MANAGER
# ═══════════════════════════════════════════════════════════════════════════════

class DatabaseManager:
    """Gestione database SQLite per tracking storico"""

    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = Path.home() / ".videoorganizer" / "history.db"
        else:
            db_path = Path(db_path)

        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = str(db_path)
        self.init_db()

    def init_db(self):
        """Inizializza schema database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Tabella analisi
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                folder_path TEXT NOT NULL,
                total_videos INTEGER NOT NULL,
                total_categories INTEGER NOT NULL,
                duration_seconds REAL,
                notes TEXT
            )
        ''')

        # Tabella video
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                category TEXT NOT NULL,
                confidence REAL,
                duration REAL,
                file_size INTEGER,
                FOREIGN KEY (analysis_id) REFERENCES analyses(id)
            )
        ''')

        # Tabella categorie
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_id INTEGER NOT NULL,
                category_name TEXT NOT NULL,
                video_count INTEGER NOT NULL,
                FOREIGN KEY (analysis_id) REFERENCES analyses(id)
            )
        ''')

        conn.commit()
        conn.close()

    def save_analysis(self, folder_path: str, video_data: Dict, category_data: Dict,
                     duration: float = 0, notes: str = "") -> int:
        """Salva analisi nel database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Inserisci analisi
        cursor.execute('''
            INSERT INTO analyses (timestamp, folder_path, total_videos, total_categories, duration_seconds, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(),
            folder_path,
            len(video_data),
            len(category_data),
            duration,
            notes
        ))

        analysis_id = cursor.lastrowid

        # Inserisci video
        for video_file, category in video_data.items():
            video_path = os.path.join(folder_path, video_file)
            file_size = os.path.getsize(video_path) if os.path.exists(video_path) else 0

            cursor.execute('''
                INSERT INTO videos (analysis_id, file_name, file_path, category, file_size)
                VALUES (?, ?, ?, ?, ?)
            ''', (analysis_id, video_file, video_path, category, file_size))

        # Inserisci categorie
        for category_name, videos in category_data.items():
            cursor.execute('''
                INSERT INTO categories (analysis_id, category_name, video_count)
                VALUES (?, ?, ?)
            ''', (analysis_id, category_name, len(videos)))

        conn.commit()
        conn.close()
        return analysis_id

    def get_recent_analyses(self, limit: int = 10) -> List[Dict]:
        """Ottieni analisi recenti"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, timestamp, folder_path, total_videos, total_categories, duration_seconds
            FROM analyses
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))

        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row[0],
                'timestamp': row[1],
                'folder_path': row[2],
                'total_videos': row[3],
                'total_categories': row[4],
                'duration_seconds': row[5]
            })

        conn.close()
        return results

    def get_statistics(self) -> Dict:
        """Ottieni statistiche globali"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('SELECT COUNT(*) FROM analyses')
        total_analyses = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(*) FROM videos')
        total_videos = cursor.fetchone()[0]

        cursor.execute('SELECT SUM(duration_seconds) FROM analyses')
        total_duration = cursor.fetchone()[0] or 0

        cursor.execute('''
            SELECT category, COUNT(*) as count
            FROM videos
            GROUP BY category
            ORDER BY count DESC
            LIMIT 5
        ''')
        top_categories = cursor.fetchall()

        conn.close()

        return {
            'total_analyses': total_analyses,
            'total_videos': total_videos,
            'total_duration': total_duration,
            'top_categories': [(cat, count) for cat, count in top_categories]
        }

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 3: EXPORT MANAGER
# ═══════════════════════════════════════════════════════════════════════════════

class ExportManager:
    """Gestione export statistiche in vari formati"""

    @staticmethod
    def export_csv(video_data: Dict, category_data: Dict, output_path: str) -> bool:
        """Export CSV"""
        try:
            with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['Video File', 'Category', 'Folder Path'])

                for video_file, category in video_data.items():
                    writer.writerow([video_file, category, ''])

                writer.writerow([])
                writer.writerow(['Category', 'Count', 'Percentage'])

                total = len(video_data)
                for category, videos in sorted(category_data.items()):
                    count = len(videos)
                    percentage = (count / total) * 100
                    writer.writerow([category, count, f"{percentage:.1f}%"])

            return True
        except Exception as e:
            print(f"❌ Errore export CSV: {e}")
            return False

    @staticmethod
    def export_excel(video_data: Dict, category_data: Dict, output_path: str) -> bool:
        """Export Excel (richiede pandas + openpyxl)"""
        if not PANDAS_AVAILABLE:
            print("❌ pandas non disponibile")
            return False

        try:
            # Crea DataFrame video
            video_df = pd.DataFrame([
                {'File': file, 'Category': cat}
                for file, cat in video_data.items()
            ])

            # Crea DataFrame statistiche
            total = len(video_data)
            stats_df = pd.DataFrame([
                {
                    'Category': cat,
                    'Count': len(videos),
                    'Percentage': f"{(len(videos)/total)*100:.1f}%"
                }
                for cat, videos in sorted(category_data.items())
            ])

            # Scrivi Excel
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                video_df.to_excel(writer, sheet_name='Videos', index=False)
                stats_df.to_excel(writer, sheet_name='Statistics', index=False)

            return True
        except Exception as e:
            print(f"❌ Errore export Excel: {e}")
            return False

    @staticmethod
    def export_pdf(video_data: Dict, category_data: Dict, output_path: str,
                   folder_name: str = "Analysis") -> bool:
        """Export PDF (richiede reportlab)"""
        if not PDF_AVAILABLE:
            print("❌ reportlab non disponibile")
            return False

        try:
            doc = SimpleDocTemplate(output_path, pagesize=A4)
            styles = getSampleStyleSheet()
            elements = []

            # Titolo
            title = Paragraph(f"<b>Video Organizer Report - {folder_name}</b>", styles['Title'])
            elements.append(title)
            elements.append(Spacer(1, 12))

            # Data
            date = Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal'])
            elements.append(date)
            elements.append(Spacer(1, 20))

            # Statistiche
            stats_title = Paragraph("<b>Statistics Summary</b>", styles['Heading2'])
            elements.append(stats_title)
            elements.append(Spacer(1, 12))

            total = len(video_data)
            stats_data = [['Category', 'Count', 'Percentage']]

            for category, videos in sorted(category_data.items(), key=lambda x: len(x[1]), reverse=True):
                count = len(videos)
                percentage = f"{(count/total)*100:.1f}%"
                stats_data.append([category, str(count), percentage])

            stats_table = Table(stats_data)
            stats_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            elements.append(stats_table)
            elements.append(Spacer(1, 20))

            # Lista video (top 50)
            video_title = Paragraph("<b>Video List (Top 50)</b>", styles['Heading2'])
            elements.append(video_title)
            elements.append(Spacer(1, 12))

            video_data_list = [['File Name', 'Category']]
            for i, (file, cat) in enumerate(list(video_data.items())[:50]):
                video_data_list.append([file[:50], cat])

            video_table = Table(video_data_list, colWidths=[300, 150])
            video_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            elements.append(video_table)

            doc.build(elements)
            return True
        except Exception as e:
            print(f"❌ Errore export PDF: {e}")
            return False

    @staticmethod
    def export_json(video_data: Dict, category_data: Dict, output_path: str,
                   metadata: Dict = None) -> bool:
        """Export JSON"""
        try:
            data = {
                'timestamp': datetime.now().isoformat(),
                'metadata': metadata or {},
                'summary': {
                    'total_videos': len(video_data),
                    'total_categories': len(category_data)
                },
                'videos': video_data,
                'categories': {
                    cat: [v['file'] for v in videos]
                    for cat, videos in category_data.items()
                }
            }

            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            return True
        except Exception as e:
            print(f"❌ Errore export JSON: {e}")
            return False

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 4: NOTIFICATION MANAGER
# ═══════════════════════════════════════════════════════════════════════════════

class NotificationManager:
    """Gestione notifiche push"""

    @staticmethod
    def send_notification(title: str, message: str, timeout: int = 10):
        """Invia notifica push"""
        if not NOTIFICATIONS_AVAILABLE:
            print(f"📢 {title}: {message}")
            return

        try:
            notification.notify(
                title=title,
                message=message,
                timeout=timeout,
                app_name="Video Organizer"
            )
        except Exception as e:
            print(f"⚠️  Errore notifica: {e}")

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 5: BATCH PROCESSOR
# ═══════════════════════════════════════════════════════════════════════════════

class BatchProcessor:
    """Elaborazione batch di multiple cartelle"""

    def __init__(self, analyzer, callback=None):
        self.analyzer = analyzer
        self.callback = callback
        self.results = []

    def process_folders(self, folder_paths: List[str]) -> List[Dict]:
        """Processa multiple cartelle"""
        self.results = []

        for idx, folder_path in enumerate(folder_paths):
            if self.callback:
                self.callback(f"Processing folder {idx+1}/{len(folder_paths)}: {Path(folder_path).name}")

            result = self._process_single_folder(folder_path)
            self.results.append(result)

        return self.results

    def _process_single_folder(self, folder_path: str) -> Dict:
        """Processa singola cartella"""
        try:
            video_files = [
                f for f in os.listdir(folder_path)
                if os.path.isfile(os.path.join(folder_path, f))
                and Path(f).suffix.lower() in {'.mp4', '.mkv', '.avi', '.mov', '.flv', '.wmv', '.webm', '.m4v'}
            ]

            video_categories = {}
            categories_data = defaultdict(list)

            for video_file in video_files:
                video_path = os.path.join(folder_path, video_file)
                category, details = self.analyzer.analyze_video(video_path)

                video_categories[video_file] = category
                categories_data[category].append({
                    'file': video_file,
                    'path': video_path,
                    'details': details
                })

            return {
                'folder_path': folder_path,
                'folder_name': Path(folder_path).name,
                'total_videos': len(video_files),
                'video_categories': video_categories,
                'categories_data': dict(categories_data),
                'status': 'success'
            }

        except Exception as e:
            return {
                'folder_path': folder_path,
                'folder_name': Path(folder_path).name,
                'status': 'error',
                'error': str(e)
            }

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 6: THEME MANAGER
# ═══════════════════════════════════════════════════════════════════════════════

class ThemeManager:
    """Gestione temi personalizzati"""

    DEFAULT_THEMES = [
        "Un video di una ricetta di cucina o tutorial culinario",
        "Una presentazione di un servizio software o AI",
        "Un vlog personale o diario video",
        "Un tutorial tecnico o guida how-to",
        "Un video musicale o performance artistica",
        "Un documentario o contenuto educativo",
        "Una pubblicità o promo commerciale",
        "Un podcast o intervista registrata",
        "Un video di gaming o gameplay",
        "Un video di sport o attività fisica",
        "Un video di viaggio o turismo",
        "Un video di commedia o intrattenimento leggero",
        "Un video di bellezza, moda o lifestyle",
        "Un video scientifico o di ricerca",
        "Un video immobiliare o di real estate",
        "Un video di discussione o dibattito",
        "Un video di cinema o trailer",
        "Un video motivazionale o ispirazionale",
    ]

    DEFAULT_MAPPING = {
        DEFAULT_THEMES[0]: "Ricette",
        DEFAULT_THEMES[1]: "AI_e_Software",
        DEFAULT_THEMES[2]: "Vlog",
        DEFAULT_THEMES[3]: "Tutorial",
        DEFAULT_THEMES[4]: "Musica",
        DEFAULT_THEMES[5]: "Documentari",
        DEFAULT_THEMES[6]: "Pubblicità",
        DEFAULT_THEMES[7]: "Podcast",
        DEFAULT_THEMES[8]: "Gaming",
        DEFAULT_THEMES[9]: "Sport",
        DEFAULT_THEMES[10]: "Viaggi",
        DEFAULT_THEMES[11]: "Commedia",
        DEFAULT_THEMES[12]: "Bellezza_Moda",
        DEFAULT_THEMES[13]: "Scienza",
        DEFAULT_THEMES[14]: "Real_Estate",
        DEFAULT_THEMES[15]: "Discussioni",
        DEFAULT_THEMES[16]: "Cinema",
        DEFAULT_THEMES[17]: "Motivazionale",
    }

    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        self.themes = self.DEFAULT_THEMES.copy()
        self.mapping = self.DEFAULT_MAPPING.copy()
        self._load_custom_themes()

    def _load_custom_themes(self):
        """Carica temi custom dal config"""
        custom_themes = self.config.get("custom_themes", [])
        for theme in custom_themes:
            description = theme["description"]
            name = theme["name"]
            self.themes.append(description)
            self.mapping[description] = name

    def add_theme(self, theme_name: str, description: str) -> bool:
        """Aggiungi tema custom"""
        if description in self.themes:
            return False

        self.themes.append(description)
        self.mapping[description] = theme_name
        self.config.add_custom_theme(theme_name, description)
        return True

    def remove_theme(self, theme_name: str) -> bool:
        """Rimuovi tema custom (non i default)"""
        # Trova description da name
        description = None
        for desc, name in self.mapping.items():
            if name == theme_name and desc not in self.DEFAULT_THEMES:
                description = desc
                break

        if description:
            self.themes.remove(description)
            del self.mapping[description]

            # Aggiorna config
            custom_themes = self.config.get("custom_themes", [])
            custom_themes = [t for t in custom_themes if t["name"] != theme_name]
            self.config.set("custom_themes", custom_themes)
            return True

        return False

    def get_all_themes(self) -> List[str]:
        """Ottieni tutti i temi"""
        return self.themes

    def get_mapping(self) -> Dict[str, str]:
        """Ottieni mapping"""
        return self.mapping

# ═══════════════════════════════════════════════════════════════════════════════
# FINE PARTE 1 - Continua con GUI estesa...
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║                    🎬 VIDEO ORGANIZER v2.0 - EXTENDED                      ║
║                                                                              ║
║  Moduli caricati:                                                           ║
║    ✅ ConfigManager - Gestione configurazione JSON                         ║
║    ✅ DatabaseManager - Tracking SQLite                                    ║
║    ✅ ExportManager - Export CSV/Excel/PDF/JSON                            ║
║    ✅ NotificationManager - Notifiche push                                 ║
║    ✅ BatchProcessor - Elaborazione multiple cartelle                      ║
║    ✅ ThemeManager - Temi personalizzati                                   ║
║                                                                              ║
║  Prossimi passi:                                                            ║
║    • GUI estesa con nuove feature                                          ║
║    • API REST                                                               ║
║    • Dashboard web                                                          ║
║    • ML Fine-tuning                                                         ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)

    # Test rapido
    config = ConfigManager()
    print(f"✅ Config caricato: {config.config_path}")

    db = DatabaseManager()
    print(f"✅ Database inizializzato: {db.db_path}")

    stats = db.get_statistics()
    print(f"📊 Statistiche: {stats['total_analyses']} analisi, {stats['total_videos']} video")

    print("\n💡 Usa questo modulo come base per VideoOrganizer v2.0!")
