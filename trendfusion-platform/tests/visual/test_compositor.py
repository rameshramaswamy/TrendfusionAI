# Test image overlay logic
import sys
import os
from pathlib import Path
from PIL import Image

sys.path.append(str(Path.cwd()))
from src.services.compositor.engine import compositor_engine

def test_compositor():
    print("--- Testing Compositor Engine ---")
    
    # 1. Create a dummy "AI Texture" (Red noise)
    print("1. Creating dummy background...")
    dummy_img = Image.new('RGB', (1024, 1024), color = (200, 100, 100))
    import io
    buf = io.BytesIO()
    dummy_img.save(buf, format="PNG")
    raw_bytes = buf.getvalue()

    # 2. Run Compositor
    print("2. Applying Text Overlay...")
    try:
        final_bytes = compositor_engine.create_label_texture(
            background_bytes=raw_bytes,
            product_name="HONEY GLOW",
            tagline="Organic & Pure"
        )
        
        # 3. Save to disk to inspect
        output_path = "tests/visual/test_label_output.png"
        with open(output_path, "wb") as f:
            f.write(final_bytes)
            
        print(f"✅ Success! Check {output_path} to see the result.")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_compositor()