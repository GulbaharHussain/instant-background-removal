from fastapi import HTTPException
from PIL import Image, UnidentifiedImageError
import io
import numpy as np

def validate_image(file_data: bytes, max_size_mb: int = 10) -> bool:
    """Comprehensive image validation with security checks"""
    
    # 1. Check file size
    if len(file_data) > max_size_mb * 1024 * 1024:
        raise HTTPException(400, f"File too large. Max {max_size_mb}MB allowed.")
    
    # 2. Check minimum size (not empty)
    if len(file_data) < 100:
        raise HTTPException(400, "File too small or corrupted")
    
    # 3. Check file signature (magic bytes) for common image formats
    if not is_valid_image_signature(file_data):
        raise HTTPException(400, "Invalid image format or corrupted file")
    
    try:
        # 4. Open and verify image with PIL
        image = Image.open(io.BytesIO(file_data))
        image.verify()  # This checks for file corruption
        
        # 5. Check image dimensions
        width, height = image.size
        if width > 4000 or height > 4000:
            raise HTTPException(400, "Image dimensions too large. Max 4000x4000 pixels")
        if width < 10 or height < 10:
            raise HTTPException(400, "Image dimensions too small")
            
        # 6. Check for acceptable formats
        acceptable_formats = ['JPEG', 'PNG', 'WEBP', 'BMP']
        if image.format not in acceptable_formats:
            raise HTTPException(400, f"Format {image.format} not supported. Use: {', '.join(acceptable_formats)}")
        
        return True
        
    except UnidentifiedImageError:
        raise HTTPException(400, "Cannot identify image file - may be corrupted")
    except Exception as e:
        raise HTTPException(400, f"Invalid image file: {str(e)}")

def is_valid_image_signature(file_data: bytes) -> bool:
    """Check file magic bytes for common image formats"""
    signatures = {
        b'\xFF\xD8\xFF': 'JPEG',
        b'\x89PNG\r\n\x1a\n': 'PNG', 
        b'RIFF': 'WEBP',
        b'BM': 'BMP'
    }
    
    for signature, format_name in signatures.items():
        if file_data.startswith(signature):
            return True
    return False

def sanitize_image(file_data: bytes) -> bytes:
    """Remove metadata and sanitize image"""
    try:
        image = Image.open(io.BytesIO(file_data))
        
        # Remove EXIF data and metadata
        image_data = io.BytesIO()
        image.save(image_data, format=image.format, quality=95)
        
        return image_data.getvalue()
    except Exception:
        return file_data  # Return original if sanitization fails

def downscale_image(image_data: bytes, max_dimension: int = 1024) -> bytes:
    """Downscale large images for better performance"""
    image = Image.open(io.BytesIO(image_data))
    width, height = image.size
    
    if max(width, height) <= max_dimension:
        return image_data
    
    if width > height:
        new_width = max_dimension
        new_height = int(height * (max_dimension / width))
    else:
        new_height = max_dimension
        new_width = int(width * (max_dimension / height))
    
    resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    output_buffer = io.BytesIO()
    
    if image.format == 'PNG':
        resized_image.save(output_buffer, format="PNG", optimize=True)
    else:
        resized_image.save(output_buffer, format="JPEG", quality=90, optimize=True)
    
    return output_buffer.getvalue()
