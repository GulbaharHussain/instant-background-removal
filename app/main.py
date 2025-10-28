from fastapi import FastAPI, UploadFile, File, HTTPException, Form, APIRouter
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from app.image_utils import validate_image, sanitize_image, downscale_image
from app.bg_remover import bg_remover
from app.bg_color_changer import bg_color_changer
from app.bg_image_changer import image_bg_changer
from app.batch_processor import batch_processor

# Auth import with error handling
try:
    from app.auth import router as auth_router
    print("✅ Auth imported successfully")
except Exception as e:
    print(f"❌ Auth import failed: {e}")
    from fastapi import APIRouter
    auth_router = APIRouter()

app = FastAPI(
    title="🎨 Professional Background Editor API",
    description="**AI-powered background editing**\n\n- 🧠 Remove backgrounds\n- 🎨 Change to solid colors\n- 🖼️ Replace with custom images\n- 📦 Batch process multiple images\n- 🔐 User authentication",
    version="3.0.0"
)

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include auth routes
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])

@app.get("/")
async def root():
    return {"message": "Professional Background Editor API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "background_editor"}

@app.post("/remove-bg")
async def remove_background(file: UploadFile = File(...)):
    """Remove background from image using AI"""
    try:
        image_data = await file.read()
        validate_image(image_data)
        image_data = sanitize_image(image_data)
        image_data = downscale_image(image_data)
        result_data = bg_remover.remove_background(image_data)

        return Response(
            content=result_data,
            media_type="image/png",
            headers={"Content-Disposition": f"attachment; filename=no_bg.png"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.post("/change-bg-color")
async def change_background_color(
    file: UploadFile = File(...),
    color: str = Form("#FFFFFF")
):
    """Change background to solid color"""
    try:
        if not color.startswith('#') or len(color) != 7:
            raise HTTPException(status_code=400, detail="Invalid color format. Use hex like #FF0000")

        image_data = await file.read()
        validate_image(image_data)
        image_data = sanitize_image(image_data)
        image_data = downscale_image(image_data)
        result_data = bg_color_changer.change_to_color(image_data, color)

        return Response(
            content=result_data,
            media_type="image/png",
            headers={"Content-Disposition": f"attachment; filename=colored_bg.png"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Background change error: {str(e)}")

@app.post("/change-bg-image")
async def change_background_image(
    foreground: UploadFile = File(...),
    background: UploadFile = File(...)
):
    """Replace background with custom image"""
    try:
        foreground_data = await foreground.read()
        background_data = await background.read()

        validate_image(foreground_data)
        validate_image(background_data)
        foreground_data = sanitize_image(foreground_data)
        background_data = sanitize_image(background_data)
        foreground_data = downscale_image(foreground_data)
        background_data = downscale_image(background_data)

        result_data = image_bg_changer.change_to_image(foreground_data, background_data)

        return Response(
            content=result_data,
            media_type="image/png",
            headers={"Content-Disposition": f"attachment; filename=custom_bg.png"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image background change error: {str(e)}")

@app.post("/batch-remove-bg")
async def batch_remove_background(files: List[UploadFile] = File(...)):
    """Remove background from multiple images at once"""
    try:
        if len(files) > 10:
            raise HTTPException(status_code=400, detail="Maximum 10 images per batch")

        file_data_list = []
        for file in files:
            data = await file.read()
            validate_image(data)
            data = sanitize_image(data)
            data = downscale_image(data)
            file_data_list.append(data)

        zip_data = batch_processor.process_batch(file_data_list)

        return Response(
            content=zip_data,
            media_type="application/zip",
            headers={"Content-Disposition": "attachment; filename=processed_images.zip"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch processing error: {str(e)}")