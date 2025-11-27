import io
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from typing import Tuple

class CompositorEngine:
    def __init__(self):
        self.default_font_size = 80
        self.font_path = None 
        
        # --- Optimization 1: Asset Pre-loading (RAM Cache) ---
        # We load fonts and static masks ONCE when the worker starts, 
        # not every time a job runs.
        self._font_cache = {}
        self._watermark_layer = None
        
        # Pre-load default fonts
        self._get_font(self.default_font_size)
        self._get_font(int(self.default_font_size * 0.4))
        
        # Pre-generate Watermark Layer
        self._create_watermark_pattern()

    def _get_font(self, size: int):
        """Cached Font Loader"""
        if size not in self._font_cache:
            try:
                if self.font_path:
                    font = ImageFont.truetype(self.font_path, size)
                else:
                    font = ImageFont.load_default() # In prod, ensure .ttf exists
            except IOError:
                font = ImageFont.load_default()
            self._font_cache[size] = font
        return self._font_cache[size]

    def _create_watermark_pattern(self):
        """Generates a reusable 1024x1024 watermark overlay"""
        # Create a small tile
        tile_size = 200
        tile = Image.new("RGBA", (tile_size, tile_size), (0,0,0,0))
        d = ImageDraw.Draw(tile)
        
        # Draw "DRAFT" rotated
        font = self._get_font(30)
        # (Simple watermark logic - in prod, use rotated text properly)
        d.text((50, 80), "CONFIDENTIAL", fill=(255, 255, 255, 30), font=font)
        
        # Tile it to fill 1024x1024
        # We create this ONCE and keep it in memory
        full_overlay = Image.new("RGBA", (1024, 1024), (0,0,0,0))
        for x in range(0, 1024, tile_size):
            for y in range(0, 1024, tile_size):
                full_overlay.paste(tile, (x, y), tile)
        
        self._watermark_layer = full_overlay


    def create_label_texture(self, background_bytes: bytes, product_name: str, tagline: str, is_draft: bool = True) -> bytes:
        """
        Composites text onto the AI-generated background texture.
        Applies a 'Bottle Safe Zone' vertical strip and text shadows.
        Returns the bytes of the new PNG.
        """
        try:
            # 1. Load the AI Texture
            base_image = Image.open(io.BytesIO(background_bytes)).convert("RGBA")
            width, height = base_image.size
            
            # 2. Create the Overlay Layer (For the Label Background)
            overlay = Image.new("RGBA", base_image.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            
            # --- Optimization: Cylindrical Safe Zone ---
            # Instead of a box in the middle, we create a vertical strip 
            # that wraps correctly around the front face of a cylinder.
            label_w = width * 0.45  # 45% of width (Front Face)
            label_h = height * 0.7  # 70% of height
            
            rect_x = (width - label_w) / 2
            rect_y = (height - label_h) / 2
            
            # Draw "Frosted Glass" Label Background
            draw.rectangle(
                [rect_x, rect_y, rect_x + label_w, rect_y + label_h],
                fill=(255, 255, 255, 200), # White with ~80% opacity
                outline=(255, 255, 255, 255),
                width=2
            )
            
            # 3. Text Setup
            font_title = self._get_font(self.default_font_size)
            font_tag = self._get_font(int(self.default_font_size * 0.4))

            # 4. Create Text Layer (For Shadows)
            text_layer = Image.new("RGBA", base_image.size, (0, 0, 0, 0))
            text_draw = ImageDraw.Draw(text_layer)

            # --- Calculate Positions ---
            # Title
            bbox_title = text_draw.textbbox((0, 0), product_name, font=font_title)
            title_w = bbox_title[2] - bbox_title[0]
            title_h = bbox_title[3] - bbox_title[1]
            title_x = (width - title_w) / 2
            title_y = (height / 2) - title_h - 20 # Shift up

            # Tagline
            bbox_tag = text_draw.textbbox((0, 0), tagline, font=font_tag)
            tag_w = bbox_tag[2] - bbox_tag[0]
            tag_x = (width - tag_w) / 2
            tag_y = (height / 2) + 20 # Shift down

            # --- Optimization: Drop Shadows for Legibility ---
            shadow_offset = 3
            # Draw Shadows (Black, semi-transparent)
            text_draw.text((title_x + shadow_offset, title_y + shadow_offset), product_name, font=font_title, fill=(0, 0, 0, 80))
            text_draw.text((tag_x + shadow_offset, tag_y + shadow_offset), tagline, font=font_tag, fill=(0, 0, 0, 80))

            # Draw Main Text (Black/Dark Grey)
            text_draw.text((title_x, title_y), product_name, font=font_title, fill=(20, 20, 20, 255))
            text_draw.text((tag_x, tag_y), tagline, font=font_tag, fill=(60, 60, 60, 255))
            
            # 5. Composite Layers
            # Base -> White Label Box -> Text
            final_image = Image.alpha_composite(base_image, overlay)
            final_image = Image.alpha_composite(final_image, text_layer)
            
            # --- Optimization 2: Apply Watermark ---
            if is_draft and self._watermark_layer:
                # Resize watermark if base image size differs
                if self._watermark_layer.size != base_image.size:
                    wm_resized = self._watermark_layer.resize(base_image.size)
                    final_image = Image.alpha_composite(final_image, wm_resized)
                else:
                    final_image = Image.alpha_composite(final_image, self._watermark_layer)

            # 6. Export
            output_buffer = io.BytesIO()
            final_image.save(output_buffer, format="PNG")
            return output_buffer.getvalue()

        except Exception as e:
            print(f"❌ Compositing Error: {e}")
            raise e

    def _load_font(self, size: int) -> ImageFont.FreeTypeFont:
        """Helper to load font or fallback safely"""
        try:
            if self.font_path:
                return ImageFont.truetype(self.font_path, size)
            else:
                return ImageFont.load_default()
        except IOError:
            return ImageFont.load_default()

# Singleton
compositor_engine = CompositorEngine()