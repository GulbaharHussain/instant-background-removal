import zipfile
import io
from PIL import Image
from fastapi import HTTPException
from app.bg_remover import bg_remover
from app.image_utils import validate_image, sanitize_image, downscale_image

class BatchProcessor:
    def __init__(self):
        print("📦 Batch Processor Ready!")
        self.processed_count = 0
        self.failed_count = 0
    
    def process_batch(self, files: list) -> bytes:
        """Process multiple images and return ZIP file"""
        self.processed_count = 0
        self.failed_count = 0
        
        try:
            # Check if we have any files
            if not files:
                raise HTTPException(400, "No images to process")
            
            # Create in-memory ZIP file
            zip_buffer = io.BytesIO()
            
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                for i, file_data in enumerate(files):
                    try:
                        # Validate and process each image
                        validate_image(file_data)
                        file_data = sanitize_image(file_data)
                        file_data = downscale_image(file_data)
                        
                        # Remove background
                        result_data = bg_remover.remove_background(file_data)
                        
                        # Add to ZIP with numbered filename
                        filename = f"processed_{i+1}.png"
                        zip_file.writestr(filename, result_data)
                        
                        self.processed_count += 1
                        print(f"✅ Processed image {i+1}/{len(files)}")
                        
                    except Exception as e:
                        # Skip failed images but continue processing others
                        self.failed_count += 1
                        print(f"❌ Failed to process image {i+1}: {e}")
                        continue
            
            # Check if any images were successfully processed
            if self.processed_count == 0:
                raise HTTPException(400, "All images failed to process. Please check your images and try again.")
            
            print(f"🎉 Batch processing complete: {self.processed_count} successful, {self.failed_count} failed")
            
            zip_buffer.seek(0)
            return zip_buffer.getvalue()
            
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ Batch processing failed: {e}")
            raise HTTPException(500, f"Batch processing failed: {str(e)}")

# Global instance
batch_processor = BatchProcessor()