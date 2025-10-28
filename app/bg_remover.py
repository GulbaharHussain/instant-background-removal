from rembg import remove
from rembg.session_factory import new_session
from PIL import Image, ImageFilter
import io
import numpy as np

class ProfessionalBackgroundRemover:
    def __init__(self):
        print("🚀 Loading HUMAN-OPTIMIZED AI Models...")
        # Focus on models that work best for people
        self.models = {
            "human": new_session("u2net_human_seg"),  # Best for humans
            "u2net": new_session("u2net"),
            "isnet-general-use": new_session("isnet-general-use")
        }
    
    def remove_background(self, image_data: bytes) -> bytes:
        """Remove background with focus on human detection"""
        print("🎯 HUMAN-OPTIMIZED VERSION - Better people detection")
        try:
            # First try HUMAN-specific model (best for people)
            try:
                print("👤 Trying HUMAN-SPECIFIC model first...")
                human_session = self.models["human"]
                output_data = remove(image_data, session=human_session)
                
                if self._is_good_human_result(output_data):
                    print("✅ Human model worked well!")
                    return output_data
                else:
                    print("🟡 Human model result poor, trying others...")
            except Exception as e:
                print(f"❌ Human model failed: {e}")
            
            # Try other models
            best_result = None
            for model_name, session in self.models.items():
                if model_name == "human":
                    continue  # Already tried
                    
                try:
                    print(f"🔄 Trying {model_name} model...")
                    output_data = remove(image_data, session=session)
                    
                    if self._is_good_result(output_data):
                        print(f"✅ Good result with {model_name}")
                        best_result = output_data
                        break
                        
                except Exception as e:
                    print(f"❌ {model_name} failed: {e}")
                    continue
            
            if best_result:
                return best_result
            else:
                # Final fallback
                print("🟡 Using default removal...")
                return remove(image_data)
            
        except Exception as e:
            print(f"🔴 All methods failed: {e}")
            return remove(image_data)
    
    def _is_good_human_result(self, image_data: bytes) -> bool:
        """Special check for human images - more lenient"""
        try:
            image = Image.open(io.BytesIO(image_data))
            img_array = np.array(image)
            alpha = img_array[:, :, 3]
            
            # For humans, we expect more body area (less transparency)
            transparent_pixels = np.sum(alpha == 0)
            total_pixels = alpha.size
            transparency_ratio = transparent_pixels / total_pixels
            
            # Humans should have 20-60% transparency (more body area)
            return 0.2 < transparency_ratio < 0.6
            
        except:
            return False
    
    def _is_good_result(self, image_data: bytes) -> bool:
        """General quality check"""
        try:
            image = Image.open(io.BytesIO(image_data))
            img_array = np.array(image)
            alpha = img_array[:, :, 3]
            
            transparent_pixels = np.sum(alpha == 0)
            total_pixels = alpha.size
            transparency_ratio = transparent_pixels / total_pixels
            
            # Good result has reasonable transparency
            return 0.1 < transparency_ratio < 0.8
            
        except:
            return False

bg_remover = ProfessionalBackgroundRemover()