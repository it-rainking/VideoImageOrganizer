#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    🌐 VIDEO ORGANIZER - REST API                           ║
║                                                                              ║
║  Espone VideoOrganizer come servizio REST API                              ║
║                                                                              ║
║  Endpoints:                                                                 ║
║    POST /analyze        - Analizza cartella                                ║
║    GET  /status/{id}    - Status analisi                                   ║
║    GET  /results/{id}   - Ottieni risultati                                ║
║    GET  /themes         - Lista temi                                       ║
║    POST /themes         - Aggiungi tema                                    ║
║    GET  /history        - Storico analisi                                  ║
║    GET  /stats          - Statistiche globali                              ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import uuid
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from collections import defaultdict

# FastAPI
try:
    from fastapi import FastAPI, BackgroundTasks, HTTPException, File, UploadFile
    from fastapi.middleware.cors import CORSMiddleware
    from pydantic import BaseModel
    import uvicorn
except ImportError:
    print("❌ FastAPI non installato")
    print("📦 Esegui: pip install fastapi uvicorn pydantic")
    sys.exit(1)

# Import moduli VideoOrganizer
sys.path.insert(0, str(Path(__file__).parent))

try:
    from VideoOrganizer import VideoAnalyzer, Config
    from VideoOrganizer_Extended import (
        ConfigManager, DatabaseManager, ThemeManager,
        ExportManager
    )
    import torch
    import clip
except ImportError as e:
    print(f"❌ Errore import: {e}")
    print("💡 Assicurati che VideoOrganizer.py e VideoOrganizer_Extended.py siano presenti")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════════════════════
# MODELS
# ═══════════════════════════════════════════════════════════════════════════════

class AnalyzeRequest(BaseModel):
    folder_path: str
    save_to_db: bool = True
    notify: bool = False

class AnalyzeResponse(BaseModel):
    job_id: str
    status: str
    message: str

class ThemeRequest(BaseModel):
    name: str
    description: str

class AnalysisResult(BaseModel):
    job_id: str
    status: str
    folder_path: str
    total_videos: int
    total_categories: int
    categories: Dict[str, int]
    duration_seconds: Optional[float] = None
    error: Optional[str] = None

# ═══════════════════════════════════════════════════════════════════════════════
# API SERVICE
# ═══════════════════════════════════════════════════════════════════════════════

class VideoOrganizerAPI:
    """API Service per VideoOrganizer"""

    def __init__(self):
        self.config_manager = ConfigManager()
        self.db_manager = DatabaseManager()
        self.theme_manager = ThemeManager(self.config_manager)

        # Carica CLIP
        print("📥 Caricamento modello CLIP...")
        model_name = self.config_manager.get("model", "ViT-B/32")
        self.model, self.processor = clip.load(model_name, device=Config.DEVICE)
        self.analyzer = VideoAnalyzer(self.model, self.processor)
        print("✅ Modello caricato")

        # Job storage
        self.jobs: Dict[str, Dict] = {}

    def create_job(self, folder_path: str) -> str:
        """Crea nuovo job"""
        job_id = str(uuid.uuid4())
        self.jobs[job_id] = {
            'status': 'pending',
            'folder_path': folder_path,
            'created_at': datetime.now().isoformat(),
            'total_videos': 0,
            'processed': 0,
            'results': None,
            'error': None
        }
        return job_id

    def analyze_folder_background(self, job_id: str, folder_path: str, save_to_db: bool):
        """Analizza cartella in background"""
        try:
            self.jobs[job_id]['status'] = 'running'
            start_time = datetime.now()

            # Trova video
            video_files = [
                f for f in os.listdir(folder_path)
                if os.path.isfile(os.path.join(folder_path, f))
                and Path(f).suffix.lower() in set(self.config_manager.get("supported_formats", Config.SUPPORTED_FORMATS))
            ]

            self.jobs[job_id]['total_videos'] = len(video_files)

            if not video_files:
                self.jobs[job_id]['status'] = 'completed'
                self.jobs[job_id]['error'] = 'No videos found'
                return

            # Analizza
            video_categories = {}
            categories_data = defaultdict(list)

            for idx, video_file in enumerate(video_files):
                video_path = os.path.join(folder_path, video_file)

                category, details = self.analyzer.analyze_video(video_path)
                video_categories[video_file] = category
                categories_data[category].append({
                    'file': video_file,
                    'path': video_path,
                    'details': details
                })

                self.jobs[job_id]['processed'] = idx + 1

            # Risultati
            duration = (datetime.now() - start_time).total_seconds()

            category_counts = {
                cat: len(videos)
                for cat, videos in categories_data.items()
            }

            self.jobs[job_id]['results'] = {
                'video_categories': video_categories,
                'category_counts': category_counts,
                'duration_seconds': duration
            }

            # Salva in DB
            if save_to_db:
                self.db_manager.save_analysis(
                    folder_path,
                    video_categories,
                    categories_data,
                    duration
                )

            self.jobs[job_id]['status'] = 'completed'

        except Exception as e:
            self.jobs[job_id]['status'] = 'error'
            self.jobs[job_id]['error'] = str(e)

    def get_job_status(self, job_id: str) -> Optional[Dict]:
        """Ottieni status job"""
        return self.jobs.get(job_id)

    def get_themes(self) -> List[Dict]:
        """Ottieni tutti i temi"""
        themes = []
        mapping = self.theme_manager.get_mapping()

        for description, name in mapping.items():
            themes.append({
                'name': name,
                'description': description
            })

        return themes

    def add_theme(self, name: str, description: str) -> bool:
        """Aggiungi tema"""
        return self.theme_manager.add_theme(name, description)

# ═══════════════════════════════════════════════════════════════════════════════
# FASTAPI APP
# ═══════════════════════════════════════════════════════════════════════════════

# Inizializza service
service = VideoOrganizerAPI()

# Create app
app = FastAPI(
    title="Video Organizer API",
    description="REST API per analisi intelligente video con CLIP",
    version="2.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ═══ ENDPOINTS ═══

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "name": "Video Organizer API",
        "version": "2.0.0",
        "status": "running",
        "device": Config.DEVICE,
        "endpoints": {
            "analyze": "POST /analyze",
            "status": "GET /status/{job_id}",
            "results": "GET /results/{job_id}",
            "themes": "GET /themes",
            "add_theme": "POST /themes",
            "history": "GET /history",
            "stats": "GET /stats"
        }
    }

@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest, background_tasks: BackgroundTasks):
    """Avvia analisi cartella"""

    # Valida path
    if not os.path.exists(request.folder_path):
        raise HTTPException(status_code=404, detail="Folder not found")

    if not os.path.isdir(request.folder_path):
        raise HTTPException(status_code=400, detail="Path is not a directory")

    # Crea job
    job_id = service.create_job(request.folder_path)

    # Avvia analisi in background
    background_tasks.add_task(
        service.analyze_folder_background,
        job_id,
        request.folder_path,
        request.save_to_db
    )

    return AnalyzeResponse(
        job_id=job_id,
        status="pending",
        message=f"Analysis started for: {Path(request.folder_path).name}"
    )

@app.get("/status/{job_id}")
def get_status(job_id: str):
    """Ottieni status analisi"""
    job = service.get_job_status(job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "job_id": job_id,
        "status": job['status'],
        "folder_path": job['folder_path'],
        "total_videos": job['total_videos'],
        "processed": job['processed'],
        "created_at": job['created_at'],
        "error": job.get('error')
    }

@app.get("/results/{job_id}", response_model=AnalysisResult)
def get_results(job_id: str):
    """Ottieni risultati analisi"""
    job = service.get_job_status(job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job['status'] != 'completed':
        raise HTTPException(status_code=400, detail=f"Job status: {job['status']}")

    results = job['results']

    return AnalysisResult(
        job_id=job_id,
        status=job['status'],
        folder_path=job['folder_path'],
        total_videos=job['total_videos'],
        total_categories=len(results['category_counts']),
        categories=results['category_counts'],
        duration_seconds=results['duration_seconds'],
        error=job.get('error')
    )

@app.get("/themes")
def get_themes():
    """Ottieni lista temi"""
    themes = service.get_themes()
    return {
        "total": len(themes),
        "themes": themes
    }

@app.post("/themes")
def add_theme(request: ThemeRequest):
    """Aggiungi tema custom"""
    success = service.add_theme(request.name, request.description)

    if success:
        return {"status": "success", "message": f"Theme '{request.name}' added"}
    else:
        raise HTTPException(status_code=400, detail="Theme already exists")

@app.get("/history")
def get_history(limit: int = 20):
    """Ottieni storico analisi"""
    analyses = service.db_manager.get_recent_analyses(limit)
    return {
        "total": len(analyses),
        "analyses": analyses
    }

@app.get("/stats")
def get_stats():
    """Ottieni statistiche globali"""
    stats = service.db_manager.get_statistics()
    return stats

@app.get("/health")
def health():
    """Health check"""
    return {
        "status": "healthy",
        "model": "CLIP loaded" if service.model else "No model",
        "device": Config.DEVICE
    }

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    🌐 VIDEO ORGANIZER - REST API                           ║
║                                                                              ║
║  Starting server...                                                         ║
║                                                                              ║
║  API Documentation:                                                         ║
║    • Swagger UI: http://localhost:8000/docs                                ║
║    • ReDoc: http://localhost:8000/redoc                                    ║
║                                                                              ║
║  Example Usage:                                                             ║
║    curl -X POST http://localhost:8000/analyze \\                           ║
║         -H "Content-Type: application/json" \\                             ║
║         -d '{"folder_path": "/path/to/videos"}'                            ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
