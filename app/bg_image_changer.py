from PIL import Image
import io
import numpy as np
from app.bg_remover import bg_remover

class ImageBackgroundChanger:
    def __init__(self):
        print("🖼️ Image Background Changer Ready!")
    
    def change_to_image(self, foreground_data: bytes, background_data: bytes) -> bytes:
        """Replace background with another image"""
        try:
            # Remove background from foreground image
            print("Removing background from foreground...")
            no_bg_data = bg_remover.remove_background(foreground_data)
            foreground = Image.open(io.BytesIO(no_bg_data))
            
            # Open background image
            background = Image.open(io.BytesIO(background_data)).convert('RGB')
            
            # Resize background to match foreground size
            background = background.resize(foreground.size, Image.Resampling.LANCZOS)
            
            # Convert foreground to RGBA if not already
            if foreground.mode != 'RGBA':
                foreground = foreground.convert('RGBA')
            
            # Create result image
            result = background.copy()
            
            # Paste foreground onto background (using alpha channel as mask)
            result.paste(foreground, (0, 0), foreground)
            
            # Convert to bytes
            output_buffer = io.BytesIO()
            result.save(output_buffer, format="PNG", quality=95)
            print("✅ Image background replacement successful!")
            return output_buffer.getvalue()
            
        except Exception as e:
            print(f"❌ Image background change error: {e}")
            raise

# Global instance
image_bg_changer = ImageBackgroundChanger()
