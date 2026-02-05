import shutil
import os
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from upscale_project.config import INPUT_DIR, OUTPUT_DIR, FRAMES_DIR, TEMP_DIR, DEFAULT_SCALE, DEFAULT_INTERPOLATION
from upscale_project.utils.filesystem import ensure_dir, cleanup_dir, is_image, is_video
from upscale_project.image.resize_cv import resize_image_cv
from upscale_project.image.upscale_ai import upscale_image_ai
from upscale_project.video.extract_frames import run_extraction
from upscale_project.video.upscale_frames import upscale_frames
from upscale_project.video.merge_video import run_merge
from upscale_project.utils.logger import logger

app = FastAPI(title="Image & Video Upscaler")

# Ensure required directories exist
# Using root storage as requested by user metadata: d:\PROJECT\phython-scale-up-image\storage
ROOT_STORAGE = Path("d:/PROJECT/phython-scale-up-image/storage")
INPUT_DIR_ROOT = ROOT_STORAGE / "input"
OUTPUT_DIR_ROOT = ROOT_STORAGE / "output"
FRAMES_DIR_ROOT = ROOT_STORAGE / "frames"
TEMP_DIR_ROOT = ROOT_STORAGE / "temp"

for d in [INPUT_DIR_ROOT, OUTPUT_DIR_ROOT, FRAMES_DIR_ROOT, TEMP_DIR_ROOT]:
    ensure_dir(d)

# Serve static files
if not os.path.exists("static"):
    os.makedirs("static")
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/output", StaticFiles(directory=str(OUTPUT_DIR_ROOT)), name="output")

@app.get("/", response_class=HTMLResponse)
async def index():
    with open("static/index.html", "r") as f:
        return f.read()

@app.post("/upscale")
async def upscale_media(
    file: UploadFile = File(...),
    scale: int = Form(2),
    mode: str = Form("cv"),
    interpolation: str = Form("cubic")
):
    try:
        # Save uploaded file to input directory
        input_path = INPUT_DIR_ROOT / file.filename
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        output_path = OUTPUT_DIR_ROOT / f"upscaled_{file.filename}"
        
        if is_image(str(input_path)):
            logger.info(f"Processing Image: {file.filename}")
            if mode == "ai":
                upscale_image_ai(input_path, output_path, scale)
            else:
                resize_image_cv(input_path, output_path, scale, interpolation)
                
        elif is_video(str(input_path)):
            logger.info(f"Processing Video: {file.filename}")
            
            # 1. Extract Frames
            input_frames_dir = FRAMES_DIR_ROOT / f"input_frames_{file.filename}"
            ensure_dir(input_frames_dir)
            cleanup_dir(input_frames_dir)
            info = run_extraction(input_path, input_frames_dir)
            
            # 2. Upscale Frames
            output_frames_dir = FRAMES_DIR_ROOT / f"output_frames_{file.filename}"
            ensure_dir(output_frames_dir)
            cleanup_dir(output_frames_dir)
            upscale_frames(input_frames_dir, output_frames_dir, scale, mode, interpolation)
            
            # 3. Merge Video
            run_merge(output_frames_dir, input_path, output_path, info['fps'])
            
            # Cleanup frames
            cleanup_dir(input_frames_dir)
            cleanup_dir(output_frames_dir)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")

        return JSONResponse({
            "status": "success",
            "message": f"Successfully upscaled. Result saved to storage/output/{output_path.name}",
            "filename": output_path.name,
            "url": f"/output/{output_path.name}"
        })

    except Exception as e:
        logger.exception(f"Error processing {file.filename}: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
