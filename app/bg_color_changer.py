from PIL import Image, ImageColor
import io
import numpy as np
from app.bg_remover import bg_remover

class BackgroundColorChanger:
    def __init__(self):
        print("🎨 Background Color Changer Ready!")
    
    def change_to_color(self, image_data: bytes, color_hex: str = "#FFFFFF") -> bytes:
        """Change background to solid color"""
        try:
            # First remove original background using our AI
            no_bg_data = bg_remover.remove_background(image_data)
            foreground = Image.open(io.BytesIO(no_bg_data))
            
            # Convert hex color to RGB
            rgb_color = ImageColor.getcolor(color_hex, "RGB")
            
            # Create new image with solid color background
            background = Image.new("RGB", foreground.size, rgb_color)
            
            # Paste foreground on colored background
            background.paste(foreground, (0, 0), foreground)
            
            # Convert to bytes
            output_buffer = io.BytesIO()
            background.save(output_buffer, format="PNG", quality=95)
            return output_buffer.getvalue()
            
        except Exception as e:
            print(f"Background change error: {e}")
            raise

# Global instance
bg_color_changer = BackgroundColorChanger()
