#!/usr/bin/env python3
"""
Script per scaricare il modello CLIP bypassando SSL verification
"""

import ssl
import clip
import torch

# Bypass SSL verification
ssl._create_default_https_context = ssl._create_unverified_context

print("📥 Download modello CLIP ViT-B/32...")
print("   (bypass SSL verification)")

try:
    model, preprocess = clip.load("ViT-B/32", device="cpu", download_root=None)
    print("\n✅ Modello scaricato con successo!")
    print(f"   Cache location: ~/.cache/clip/")
    print(f"   Device: cpu")

    # Test veloce
    print("\n🧪 Test rapido...")
    import numpy as np
    from PIL import Image

    dummy_image = Image.fromarray(np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8))

    with torch.no_grad():
        image = preprocess(dummy_image).unsqueeze(0)
        features = model.encode_image(image)

    print("✅ Test inference OK!")
    print("\n🎉 CLIP è pronto per l'uso!")

except Exception as e:
    print(f"\n❌ Errore: {e}")
    print("\n💡 Prova manualmente:")
    print("   export REQUESTS_CA_BUNDLE=''")
    print("   python3 -c \"import clip; clip.load('ViT-B/32')\"")
