import sys
import os
from pathlib import Path

# Add project root to pythonpath
sys.path.append(str(Path.cwd()))

from src.services.visual.generator import image_gen_service
from src.services.storage.manager import storage_service

def test_visual_pipeline():
    print("--- Testing Visual Engine (Sync Mode) ---")
    
    # 1. Test DALL-E Connection
    prompt = "A futuristic packaging design for organic honey, hexagonal glass bottle, gold and black label, studio lighting, 4k"
    print(f"1. Generating Image for: '{prompt}'")
    
    try:
        image_bytes = image_gen_service.generate_moodboard(prompt)
        print(f"✅ Image Generated: {len(image_bytes)} bytes")
    except Exception as e:
        print(f"❌ DALL-E Failed. Check API Key. Error: {e}")
        return

    # 2. Test Storage Upload
    print("2. Uploading to Storage...")
    try:
        url = storage_service.upload_image_bytes(image_bytes, "tests/test_honey_bottle.png")
        print(f"✅ Upload Success!")
        print(f"🔗 URL: {url}")
        
        if url.startswith("file://"):
            print("   (Check your 'temp/tests/' folder to see the image)")
    except Exception as e:
        print(f"❌ Upload Failed. Error: {e}")

if __name__ == "__main__":
    test_visual_pipeline()