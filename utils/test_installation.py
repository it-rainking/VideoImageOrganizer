#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    🧪 VIDEO ORGANIZER - INSTALLATION TEST                  ║
║                                                                              ║
║  Verifica che tutte le dipendenze e feature siano funzionanti              ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import sys
import os
from pathlib import Path

def print_header(title):
    """Print section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")

def test_python_version():
    """Test Python version"""
    print("🐍 Python Version:")
    version = sys.version_info
    print(f"   Version: {version.major}.{version.minor}.{version.micro}")

    if version.major >= 3 and version.minor >= 8:
        print("   ✅ Python 3.8+ OK")
        return True
    else:
        print("   ❌ Python 3.8+ richiesto")
        return False

def test_core_dependencies():
    """Test core dependencies"""
    print("\n📦 Core Dependencies:")

    deps = {
        'torch': 'PyTorch',
        'torchvision': 'TorchVision',
        'cv2': 'OpenCV',
        'PIL': 'Pillow',
        'numpy': 'NumPy',
        'clip': 'OpenAI CLIP',
        'tqdm': 'tqdm'
    }

    results = {}
    for module, name in deps.items():
        try:
            __import__(module)
            print(f"   ✅ {name}")
            results[module] = True
        except ImportError:
            print(f"   ❌ {name} - MANCANTE")
            results[module] = False

    return all(results.values())

def test_extended_dependencies():
    """Test extended dependencies"""
    print("\n📦 Extended Dependencies (Optional):")

    deps = {
        'pandas': ('Pandas', 'Export Excel'),
        'openpyxl': ('OpenPyXL', 'Excel writer'),
        'reportlab': ('ReportLab', 'Export PDF'),
        'plyer': ('Plyer', 'Notifiche push'),
        'fastapi': ('FastAPI', 'REST API'),
        'uvicorn': ('Uvicorn', 'ASGI server')
    }

    results = {}
    for module, (name, feature) in deps.items():
        try:
            __import__(module)
            print(f"   ✅ {name:15} → {feature}")
            results[module] = True
        except ImportError:
            print(f"   ⚠️  {name:15} → {feature} (opzionale)")
            results[module] = False

    return results

def test_gpu():
    """Test GPU availability"""
    print("\n🚀 GPU Support:")

    try:
        import torch
        if torch.cuda.is_available():
            device_name = torch.cuda.get_device_name(0)
            memory = torch.cuda.get_device_properties(0).total_memory / 1e9
            print(f"   ✅ CUDA disponibile")
            print(f"   Device: {device_name}")
            print(f"   Memory: {memory:.2f} GB")
            return True
        else:
            print("   ℹ️  GPU non disponibile (userà CPU)")
            return False
    except Exception as e:
        print(f"   ⚠️  Errore GPU check: {e}")
        return False

def test_clip_model():
    """Test CLIP model loading"""
    print("\n🤖 CLIP Model:")

    try:
        import clip
        import torch

        print("   📥 Caricamento modello CLIP...")
        model, preprocess = clip.load("ViT-B/32", device="cpu")
        print("   ✅ Modello caricato con successo")

        # Test inference
        import numpy as np
        from PIL import Image

        # Crea immagine dummy
        dummy_image = Image.fromarray(np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8))

        with torch.no_grad():
            image = preprocess(dummy_image).unsqueeze(0)
            image_features = model.encode_image(image)

        print("   ✅ Inference test OK")
        return True

    except Exception as e:
        print(f"   ❌ Errore: {e}")
        return False

def test_file_structure():
    """Test file structure"""
    print("\n📁 File Structure:")

    desktop = Path.home() / "Desktop"

    required_files = [
        "VideoOrganizer.py",
        "VideoOrganizer_Extended.py",
        "VideoOrganizer_v2_Complete.py",
        "VideoOrganizer_API.py"
    ]

    optional_files = [
        "VideoOrganizer_GUI.py",
        "requirements_v2.txt",
        "README_v2.md",
        "QUICK_START.md"
    ]

    all_ok = True

    print("   Required:")
    for file in required_files:
        path = desktop / file
        if path.exists():
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file} - MANCANTE")
            all_ok = False

    print("\n   Optional:")
    for file in optional_files:
        path = desktop / file
        if path.exists():
            print(f"   ✅ {file}")
        else:
            print(f"   ⚠️  {file}")

    return all_ok

def test_config_manager():
    """Test ConfigManager"""
    print("\n⚙️  ConfigManager:")

    try:
        sys.path.insert(0, str(Path.home() / "Desktop"))
        from VideoOrganizer_Extended import ConfigManager

        config = ConfigManager()
        print(f"   ✅ Config caricato da: {config.config_path}")
        print(f"   Version: {config.get('version', 'N/A')}")
        print(f"   Model: {config.get('model', 'N/A')}")

        return True
    except Exception as e:
        print(f"   ❌ Errore: {e}")
        return False

def test_database_manager():
    """Test DatabaseManager"""
    print("\n💾 DatabaseManager:")

    try:
        from VideoOrganizer_Extended import DatabaseManager

        db = DatabaseManager()
        print(f"   ✅ Database init: {db.db_path}")

        stats = db.get_statistics()
        print(f"   Analisi totali: {stats['total_analyses']}")
        print(f"   Video totali: {stats['total_videos']}")

        return True
    except Exception as e:
        print(f"   ❌ Errore: {e}")
        return False

def test_export_manager():
    """Test ExportManager"""
    print("\n📊 ExportManager:")

    try:
        from VideoOrganizer_Extended import ExportManager

        # Test CSV
        dummy_data = {'video1.mp4': 'Ricette', 'video2.mp4': 'Gaming'}
        dummy_categories = {
            'Ricette': [{'file': 'video1.mp4'}],
            'Gaming': [{'file': 'video2.mp4'}]
        }

        test_file = Path.home() / "Desktop" / "test_export.csv"
        success = ExportManager.export_csv(dummy_data, dummy_categories, str(test_file))

        if success and test_file.exists():
            print("   ✅ Export CSV funzionante")
            test_file.unlink()  # Cleanup
            return True
        else:
            print("   ⚠️  Export CSV issue")
            return False

    except Exception as e:
        print(f"   ❌ Errore: {e}")
        return False

def test_api_imports():
    """Test API imports"""
    print("\n🌐 API Components:")

    try:
        from VideoOrganizer_API import app, VideoOrganizerAPI
        print("   ✅ FastAPI app")
        print("   ✅ VideoOrganizerAPI service")
        return True
    except Exception as e:
        print(f"   ❌ Errore: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║                    🧪 VIDEO ORGANIZER - INSTALLATION TEST                  ║
║                                                                              ║
║  Verifica completa di dipendenze, file e funzionalità                      ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)

    results = {}

    # Core tests
    print_header("CORE SYSTEM")
    results['python'] = test_python_version()
    results['core_deps'] = test_core_dependencies()
    results['gpu'] = test_gpu()

    # Extended tests
    print_header("EXTENDED FEATURES")
    results['extended_deps'] = test_extended_dependencies()

    # Model test
    print_header("AI MODEL")
    results['clip'] = test_clip_model()

    # File structure
    print_header("PROJECT FILES")
    results['files'] = test_file_structure()

    # Managers
    print_header("SYSTEM COMPONENTS")
    results['config'] = test_config_manager()
    results['database'] = test_database_manager()
    results['export'] = test_export_manager()
    results['api'] = test_api_imports()

    # Summary
    print_header("TEST SUMMARY")

    core_tests = ['python', 'core_deps', 'clip', 'files']
    extended_tests = ['config', 'database', 'export', 'api']

    core_passed = sum([results.get(t, False) for t in core_tests])
    extended_passed = sum([results.get(t, False) for t in extended_tests])

    print(f"🎯 Core Tests:      {core_passed}/{len(core_tests)} passed")
    print(f"🎯 Extended Tests:  {extended_passed}/{len(extended_tests)} passed")
    print(f"🎯 GPU Available:   {'Yes ✅' if results.get('gpu') else 'No ℹ️  (optional)'}")

    if core_passed == len(core_tests):
        print("\n✅ INSTALLATION OK - Ready to use!")
        print("\n🚀 Next steps:")
        print("   1. python3 VideoOrganizer_v2_Complete.py  # GUI Extended")
        print("   2. python3 VideoOrganizer_API.py          # REST API")
        print("   3. Read QUICK_START.md                    # Tutorial")
    else:
        print("\n⚠️  INSTALLATION INCOMPLETE")
        print("\n💡 Fixes:")
        if not results.get('core_deps'):
            print("   pip install torch torchvision opencv-python pillow numpy tqdm")
        if not results.get('clip'):
            print("   pip install git+https://github.com/openai/CLIP.git")
        if not results.get('files'):
            print("   Check that all Python files are on Desktop")

    print("\n" + "="*70 + "\n")

    return core_passed == len(core_tests)

if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrotto dall'utente")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Errore critico: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
