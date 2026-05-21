#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║                    🎬 VIDEO ORGANIZER v1.0 - ALL-IN-ONE                    ║
║                                                                              ║
║         Analizzatore Intelligente di Video con CLIP (OpenAI)               ║
║    Organizza automaticamente i video per tema usando AI semantica           ║
║                                                                              ║
║  Features:                                                                  ║
║    ✅ Setup automatico dipendenze                                          ║
║    ✅ Diagnostica sistema completa                                         ║
║    ✅ Analisi tematica CLIP ViT-B/32                                       ║
║    ✅ GUI tkinter intuitiva                                                ║
║    ✅ Editor categorie interattivo                                         ║
║    ✅ GPU auto-detect                                                       ║
║    ✅ 18 categorie semantiche                                              ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import subprocess
import importlib
import json
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from pathlib import Path
from collections import defaultdict, Counter
import cv2
import torch
import clip
import numpy as np
from PIL import Image
from datetime import datetime
from tqdm import tqdm

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 0: CONFIGURAZIONE GLOBALE
# ═══════════════════════════════════════════════════════════════════════════════

class Config:
    """Configurazione centralizzata"""
    
    # Analisi
    FRAMES_PER_VIDEO = 30
    CONFIDENCE_THRESHOLD = 0.15
    MODEL_NAME = "ViT-B/32"
    SUPPORTED_FORMATS = {'.mp4', '.mkv', '.avi', '.mov', '.flv', '.wmv', '.webm', '.m4v'}
    
    # Hardware
    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
    USE_GPU = DEVICE == "cuda"
    
    # Dipendenze
    DEPENDENCIES = {
        'torch': 'torch',
        'torchvision': 'torchvision',
        'clip': 'clip-by-openai',
        'cv2': 'opencv-python',
        'PIL': 'pillow',
        'numpy': 'numpy',
        'whisper': 'openai-whisper',
        'tqdm': 'tqdm',
    }
    
    # Categorie tematiche
    THEMATIC_PROMPTS = [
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
    
    THEME_MAPPING = {
        THEMATIC_PROMPTS[0]: "Ricette",
        THEMATIC_PROMPTS[1]: "AI_e_Software",
        THEMATIC_PROMPTS[2]: "Vlog",
        THEMATIC_PROMPTS[3]: "Tutorial",
        THEMATIC_PROMPTS[4]: "Musica",
        THEMATIC_PROMPTS[5]: "Documentari",
        THEMATIC_PROMPTS[6]: "Pubblicità",
        THEMATIC_PROMPTS[7]: "Podcast",
        THEMATIC_PROMPTS[8]: "Gaming",
        THEMATIC_PROMPTS[9]: "Sport",
        THEMATIC_PROMPTS[10]: "Viaggi",
        THEMATIC_PROMPTS[11]: "Commedia",
        THEMATIC_PROMPTS[12]: "Bellezza_Moda",
        THEMATIC_PROMPTS[13]: "Scienza",
        THEMATIC_PROMPTS[14]: "Real_Estate",
        THEMATIC_PROMPTS[15]: "Discussioni",
        THEMATIC_PROMPTS[16]: "Cinema",
        THEMATIC_PROMPTS[17]: "Motivazionale",
    }

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 1: INSTALLER DIPENDENZE
# ═══════════════════════════════════════════════════════════════════════════════

class DependencyInstaller:
    """Gestisce installazione dipendenze"""
    
    @staticmethod
    def check_module_installed(module_name):
        """Verifica se modulo è installato"""
        try:
            importlib.import_module(module_name)
            return True
        except ImportError:
            return False
    
    @staticmethod
    def install_package(package_name):
        """Installa pacchetto via pip"""
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", package_name, "-q"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            return True
        except subprocess.CalledProcessError:
            return False
    
    @classmethod
    def check_and_install(cls, verbose=True):
        """Verifica e installa dipendenze"""
        if verbose:
            print("🔍 Verifica dipendenze...\n")
        
        missing = []
        for module, package in Config.DEPENDENCIES.items():
            if cls.check_module_installed(module):
                if verbose:
                    print(f"✅ {module}")
            else:
                if verbose:
                    print(f"❌ {module}")
                missing.append(package)
        
        if not missing:
            if verbose:
                print("\n✨ Tutte le dipendenze già installate!")
            return True
        
        if verbose:
            print(f"\n📥 Installazione {len(missing)} pacchetto/i mancanti...\n")
        
        failed = []
        for package in missing:
            if verbose:
                print(f"   → {package}...", end="", flush=True)
            
            if cls.install_package(package):
                if verbose:
                    print(" ✅")
            else:
                if verbose:
                    print(" ❌")
                failed.append(package)
        
        if verbose:
            print("\n" + "="*60)
            if failed:
                print(f"⚠️  {len(failed)} pacchetto/i NON installato/i:")
                for pkg in failed:
                    print(f"   - {pkg}")
                return False
            else:
                print("✨ Tutte le dipendenze installate!")
        
        return len(failed) == 0

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 2: DIAGNOSTICA SISTEMA
# ═══════════════════════════════════════════════════════════════════════════════

class SystemDiagnostics:
    """Verifica compatibilità sistema"""
    
    @staticmethod
    def check_python_version():
        """Verifica Python 3.8+"""
        version = sys.version_info
        ok = version.major >= 3 and version.minor >= 8
        status = "✅" if ok else "❌"
        print(f"{status} Python: {version.major}.{version.minor}.{version.micro}", end="")
        print(" (richiesto 3.8+)" if not ok else "")
        return ok
    
    @staticmethod
    def check_gpu():
        """Verifica GPU"""
        if torch.cuda.is_available():
            device_name = torch.cuda.get_device_name(0)
            memory = torch.cuda.get_device_properties(0).total_memory / 1e9
            print(f"✅ CUDA: {device_name} ({memory:.2f} GB)")
            return True
        else:
            print("ℹ️  GPU: Non disponibile (userà CPU)")
            return False
    
    @staticmethod
    def check_disk_space():
        """Verifica spazio disco"""
        import shutil
        home = Path.home()
        usage = shutil.disk_usage(home)
        free_gb = usage.free / (1024**3)
        
        ok = free_gb > 5
        status = "✅" if ok else "⚠️"
        print(f"{status} Spazio disco: {free_gb:.2f} GB", end="")
        print(" (consigliato 5GB+)" if not ok else "")
        return ok
    
    @staticmethod
    def run_all(verbose=True):
        """Esegui tutti i check"""
        if verbose:
            print("\n" + "="*60)
            print("🔧 DIAGNOSTICA SISTEMA")
            print("="*60 + "\n")
        
        results = []
        results.append(SystemDiagnostics.check_python_version())
        results.append(SystemDiagnostics.check_gpu())
        results.append(SystemDiagnostics.check_disk_space())
        
        if verbose:
            print("\n" + "="*60)
            if all(results):
                print("✅ Sistema compatibile!")
            else:
                print("⚠️  Alcuni problemi rilevati - continua a rischio")
            print("="*60 + "\n")
        
        return all(results)

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 3: ANALISI VIDEO CON CLIP
# ═══════════════════════════════════════════════════════════════════════════════

class VideoAnalyzer:
    """Analizza video con CLIP"""
    
    def __init__(self, model=None, processor=None):
        self.model = model
        self.processor = processor
        self.device = Config.DEVICE
    
    @staticmethod
    def extract_frames_from_video(video_path, num_frames=Config.FRAMES_PER_VIDEO):
        """Estrae N frame equidistanziati"""
        frames = []
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            return frames
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_frames < num_frames:
            num_frames = max(1, total_frames)
        
        frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)
        
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if ret:
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(Image.fromarray(rgb_frame))
        
        cap.release()
        return frames
    
    def analyze_video(self, video_path):
        """Analizza video e restituisce categoria"""
        try:
            frames = self.extract_frames_from_video(video_path, Config.FRAMES_PER_VIDEO)
            if not frames:
                return "Non_Riconosciuto", {}
            
            # Prepara text prompts
            text_inputs = torch.cat([
                clip.tokenize(f"Questo è {prompt}") 
                for prompt in Config.THEMATIC_PROMPTS
            ]).to(self.device)
            
            theme_scores = defaultdict(float)
            
            with torch.no_grad():
                for frame in frames:
                    frame_tensor = self.processor(frame).unsqueeze(0).to(self.device)
                    image_features = self.model.encode_image(frame_tensor)
                    text_features = self.model.encode_text(text_inputs)
                    
                    image_features /= image_features.norm(dim=-1, keepdim=True)
                    text_features /= text_features.norm(dim=-1, keepdim=True)
                    
                    logits_per_image = (image_features @ text_features.t()) * self.model.logit_scale.exp()
                    probs = logits_per_image.softmax(dim=-1)
                    
                    for idx, (prompt, prob) in enumerate(zip(Config.THEMATIC_PROMPTS, probs[0])):
                        theme_scores[prompt] += float(prob)
            
            top_theme = max(theme_scores, key=theme_scores.get)
            category = Config.THEME_MAPPING.get(top_theme, "Vario")
            
            return category, dict(sorted(theme_scores.items(), key=lambda x: x[1], reverse=True)[:5])
        
        except Exception as e:
            print(f"⚠️  Errore: {str(e)}")
            return "Errore", {}

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 4: GUI PRINCIPALE TKINTER
# ═══════════════════════════════════════════════════════════════════════════════

class VideoOrganizerGUI:
    """Interfaccia grafica principale"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎬 Video Organizer v1.0")
        self.root.geometry("900x750")
        self.root.resizable(True, True)
        
        self.source_folder = None
        self.video_categories = {}
        self.categories_data = defaultdict(list)
        self.model = None
        self.processor = None
        self.analyzer = None
        self.is_analyzing = False
        
        self._setup_ui()
        self._load_model_async()
    
    def _setup_ui(self):
        """Crea interfaccia"""
        # Header
        header_frame = ttk.Frame(self.root)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(header_frame, text="🎬 Video Organizer", font=("Arial", 16, "bold")).pack(side=tk.LEFT)
        device_text = f"GPU 🚀 ({torch.cuda.get_device_name(0)})" if Config.USE_GPU else "CPU ⚙️"
        ttk.Label(header_frame, text=device_text, font=("Arial", 10), foreground="green").pack(side=tk.RIGHT)
        
        # Sezione selezione cartella
        select_frame = ttk.LabelFrame(self.root, text="1️⃣  Seleziona Cartella", padding=10)
        select_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.folder_label = ttk.Label(select_frame, text="Nessuna cartella selezionata", foreground="gray")
        self.folder_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        ttk.Button(select_frame, text="Sfoglia", command=self._select_folder).pack(side=tk.RIGHT, padx=5)
        
        # Sezione analisi
        analysis_frame = ttk.LabelFrame(self.root, text="2️⃣  Analizzatore", padding=10)
        analysis_frame.pack(fill=tk.X, padx=10, pady=5)
        
        button_frame = ttk.Frame(analysis_frame)
        button_frame.pack(fill=tk.X)
        
        self.analyze_btn = ttk.Button(button_frame, text="▶️  Avvia Analisi", command=self._start_analysis)
        self.analyze_btn.pack(side=tk.LEFT, padx=5)
        
        self.status_label = ttk.Label(button_frame, text="Pronto", foreground="blue")
        self.status_label.pack(side=tk.LEFT, padx=20)
        
        # Progress bar
        self.progress = ttk.Progressbar(analysis_frame, mode='determinate')
        self.progress.pack(fill=tk.X, pady=(10, 0))
        
        self.progress_text = ttk.Label(analysis_frame, text="0/0", font=("Arial", 9))
        self.progress_text.pack(pady=(5, 0))
        
        # Sezione risultati
        results_frame = ttk.LabelFrame(self.root, text="3️⃣  Risultati Analisi", padding=10)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, height=12, font=("Courier", 9))
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Sezione azioni
        action_frame = ttk.LabelFrame(self.root, text="4️⃣  Organizza", padding=10)
        action_frame.pack(fill=tk.X, padx=10, pady=5)
        
        button_group = ttk.Frame(action_frame)
        button_group.pack(fill=tk.X)
        
        ttk.Button(button_group, text="✏️  Modifica Categorie", command=self._edit_categories).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_group, text="📁 Organizza Video", command=self._organize_videos).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_group, text="🔄 Reset", command=self._reset).pack(side=tk.LEFT, padx=5)
    
    def _load_model_async(self):
        """Carica CLIP in background"""
        def load():
            try:
                self.status_label.config(text="📥 Caricamento CLIP...", foreground="orange")
                self.root.update()
                
                self.model, self.processor = clip.load(Config.MODEL_NAME, device=Config.DEVICE)
                self.analyzer = VideoAnalyzer(self.model, self.processor)
                
                self.status_label.config(text="✅ Pronto", foreground="green")
            except Exception as e:
                self.status_label.config(text=f"❌ Errore: {str(e)}", foreground="red")
        
        thread = threading.Thread(target=load, daemon=True)
        thread.start()
    
    def _select_folder(self):
        """Seleziona cartella"""
        folder = filedialog.askdirectory(title="Seleziona cartella con video")
        if folder:
            self.source_folder = folder
            self.folder_label.config(text=f"📁 {Path(folder).name}", foreground="black")
            self.results_text.delete(1.0, tk.END)
            self.progress['value'] = 0
    
    def _start_analysis(self):
        """Avvia analisi"""
        if not self.source_folder:
            messagebox.showwarning("Avviso", "Seleziona una cartella!")
            return
        
        if self.model is None:
            messagebox.showwarning("Avviso", "Modello CLIP in caricamento...")
            return
        
        if self.is_analyzing:
            messagebox.showwarning("Avviso", "Analisi già in corso...")
            return
        
        thread = threading.Thread(target=self._analyze_videos, daemon=True)
        thread.start()
    
    def _analyze_videos(self):
        """Thread analisi"""
        self.is_analyzing = True
        self.analyze_btn.config(state=tk.DISABLED)
        self.status_label.config(text="🔄 Analisi...", foreground="orange")
        self.root.update()
        
        try:
            video_files = [f for f in os.listdir(self.source_folder) 
                          if os.path.isfile(os.path.join(self.source_folder, f)) 
                          and Path(f).suffix.lower() in Config.SUPPORTED_FORMATS]
            
            if not video_files:
                self.status_label.config(text="❌ Nessun video", foreground="red")
                self.is_analyzing = False
                self.analyze_btn.config(state=tk.NORMAL)
                messagebox.showinfo("Info", "Nessun video trovato!")
                return
            
            self.video_categories = {}
            self.categories_data = defaultdict(list)
            self.results_text.delete(1.0, tk.END)
            self.progress['value'] = 0
            self.progress['maximum'] = len(video_files)
            
            for idx, video_file in enumerate(video_files):
                video_path = os.path.join(self.source_folder, video_file)
                
                self.status_label.config(text=f"📹 {video_file[:30]}...", foreground="blue")
                self.progress_text.config(text=f"{idx+1}/{len(video_files)}")
                self.root.update()
                
                category, details = self.analyzer.analyze_video(video_path)
                self.video_categories[video_file] = category
                self.categories_data[category].append({
                    'file': video_file,
                    'path': video_path,
                    'details': details
                })

                self.progress['value'] = idx + 1
                self.root.update()
            
            self._display_results()
            self.status_label.config(text="✅ Completato!", foreground="green")
        
        except Exception as e:
            self.status_label.config(text=f"❌ Errore: {str(e)}", foreground="red")
            messagebox.showerror("Errore", f"Errore analisi:\n{str(e)}")
        
        finally:
            self.is_analyzing = False
            self.analyze_btn.config(state=tk.NORMAL)
    
    def _display_results(self):
        """Mostra risultati"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "📊 RISULTATI ANALISI\n")
        self.results_text.insert(tk.END, "=" * 80 + "\n\n")
        
        category_summary = Counter(self.video_categories.values())
        
        self.results_text.insert(tk.END, f"📈 Statistiche:\n")
        self.results_text.insert(tk.END, f"   • Video: {len(self.video_categories)}\n")
        self.results_text.insert(tk.END, f"   • Categorie: {len(category_summary)}\n\n")
        
        self.results_text.insert(tk.END, "📁 Distribuzione:\n")
        self.results_text.insert(tk.END, "-" * 80 + "\n")
        
        for category in sorted(category_summary.keys()):
            count = category_summary[category]
            percentage = (count / len(self.video_categories)) * 100
            bar = "█" * int(percentage / 5)
            self.results_text.insert(tk.END, f"{category:20} {bar:20} {count:3} ({percentage:5.1f}%)\n")
        
        self.results_text.insert(tk.END, "\n" + "-" * 80 + "\n")
        self.results_text.insert(tk.END, "📋 Dettagli:\n\n")
        
        for category in sorted(self.categories_data.keys()):
            items = self.categories_data[category]
            self.results_text.insert(tk.END, f"🏷️  {category} ({len(items)} video)\n")
            
            for item in items[:3]:
                self.results_text.insert(tk.END, f"   └─ {item['file']}\n")
            
            if len(items) > 3:
                self.results_text.insert(tk.END, f"   ... e altri {len(items) - 3}\n")
            
            self.results_text.insert(tk.END, "\n")
    
    def _edit_categories(self):
        """Editor categorie"""
        if not self.video_categories:
            messagebox.showwarning("Avviso", "Esegui analisi prima!")
            return
        
        editor = tk.Toplevel(self.root)
        editor.title("✏️  Editor Categorie")
        editor.geometry("600x400")
        
        listbox_frame = ttk.LabelFrame(editor, text="Categorie", padding=10)
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        listbox = tk.Listbox(listbox_frame, yscrollcommand=scrollbar.set, font=("Arial", 10))
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)
        
        for category in sorted(self.categories_data.keys()):
            count = len(self.categories_data[category])
            listbox.insert(tk.END, f"{category} ({count})")
        
        edit_frame = ttk.LabelFrame(editor, text="Modifica", padding=10)
        edit_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(edit_frame, text="Nuovo nome:").grid(row=0, column=0, sticky=tk.W, pady=5)
        new_name_entry = ttk.Entry(edit_frame, width=30)
        new_name_entry.grid(row=0, column=1, sticky=tk.EW, padx=5)
        
        def rename():
            selection = listbox.curselection()
            if not selection:
                messagebox.showwarning("Avviso", "Seleziona categoria!")
                return
            
            old_name = listbox.get(selection[0]).split(" (")[0]
            new_name = new_name_entry.get().strip()
            
            if not new_name:
                messagebox.showwarning("Avviso", "Inserisci nome!")
                return
            
            if new_name in self.categories_data:
                messagebox.showwarning("Avviso", "Nome già esiste!")
                return
            
            self.categories_data[new_name] = self.categories_data.pop(old_name)
            
            for file_name, cat in self.video_categories.items():
                if cat == old_name:
                    self.video_categories[file_name] = new_name
            
            listbox.delete(0, tk.END)
            for category in sorted(self.categories_data.keys()):
                count = len(self.categories_data[category])
                listbox.insert(tk.END, f"{category} ({count})")
            
            new_name_entry.delete(0, tk.END)
            messagebox.showinfo("✅", f"Rinominato: {old_name} → {new_name}")
        
        ttk.Button(edit_frame, text="Rinomina", command=rename).grid(row=0, column=2, padx=5)
        
        ttk.Button(editor, text="💾 Salva e Chiudi", command=lambda: [self._display_results(), editor.destroy()]).pack(pady=10)
    
    def _organize_videos(self):
        """Organizza video"""
        if not self.video_categories:
            messagebox.showwarning("Avviso", "Esegui analisi prima!")
            return
        
        if messagebox.askyesno("Conferma", "Spostare i video nelle cartelle?\n\n⚠️  Non reversibile!"):
            try:
                for video_file, category in self.video_categories.items():
                    video_path = os.path.join(self.source_folder, video_file)
                    category_folder = os.path.join(self.source_folder, category)
                    
                    os.makedirs(category_folder, exist_ok=True)
                    
                    destination = os.path.join(category_folder, video_file)
                    if os.path.exists(destination):
                        base, ext = os.path.splitext(video_file)
                        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                        destination = os.path.join(category_folder, f"{base}_{timestamp}{ext}")
                    
                    os.rename(video_path, destination)
                
                messagebox.showinfo("✅", "Video organizzati!")
                self._reset()
            
            except Exception as e:
                messagebox.showerror("❌", f"Errore:\n{str(e)}")
    
    def _reset(self):
        """Reset app"""
        self.source_folder = None
        self.video_categories = {}
        self.categories_data = defaultdict(list)
        self.folder_label.config(text="Nessuna cartella", foreground="gray")
        self.results_text.delete(1.0, tk.END)
        self.progress['value'] = 0
        self.status_label.config(text="Pronto", foreground="blue")

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 5: MENU PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════════════

class MainMenu:
    """Menu principale da terminale"""
    
    @staticmethod
    def print_banner():
        """Stampa banner"""
        print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║                    🎬 VIDEO ORGANIZER v1.0 - ALL-IN-ONE                    ║
║                                                                              ║
║         Analizzatore Intelligente di Video con CLIP (OpenAI)               ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
        """)
    
    @staticmethod
    def show_menu():
        """Mostra menu opzioni"""
        print("\n" + "="*60)
        print("📋 MENU PRINCIPALE")
        print("="*60)
        print("""
1️⃣   Installa/Verifica Dipendenze
2️⃣   Diagnostica Sistema
3️⃣   Avvia GUI (App Principale)
4️⃣   Quick Test
5️⃣   Esci
        """)
        print("="*60)
    
    @staticmethod
    def run():
        """Esegui menu"""
        MainMenu.print_banner()
        
        while True:
            MainMenu.show_menu()
            choice = input("🔹 Scegli opzione (1-5): ").strip()
            
            if choice == "1":
                print("\n")
                DependencyInstaller.check_and_install(verbose=True)
            
            elif choice == "2":
                SystemDiagnostics.run_all(verbose=True)
            
            elif choice == "3":
                print("\n🚀 Avvio interfaccia grafica...\n")
                MainMenu.launch_gui()
                break
            
            elif choice == "4":
                print("\n🧪 Quick Test in fase di implementazione...")
            
            elif choice == "5":
                print("\n👋 Arrivederci!\n")
                break
            
            else:
                print("\n❌ Opzione non valida!\n")
    
    @staticmethod
    def launch_gui():
        """Avvia GUI principale"""
        try:
            root = tk.Tk()
            app = VideoOrganizerGUI(root)
            root.mainloop()
        except Exception as e:
            print(f"❌ Errore GUI: {e}")
            import traceback
            traceback.print_exc()

# ═══════════════════════════════════════════════════════════════════════════════
# SEZIONE 6: ENTRY POINT MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Main entry point"""
    try:
        # Installa dipendenze silenziosamente al primo run
        if not DependencyInstaller.check_and_install(verbose=False):
            print("⚠️  Alcune dipendenze potrebbero mancare - continuo comunque...\n")
        
        # Avvia menu
        MainMenu.run()
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Operazione annullata")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Errore: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()