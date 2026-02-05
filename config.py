import os
from pathlib import Path

# Base project directory
BASE_DIR = Path(__file__).resolve().parent

# Storage directories
STORAGE_DIR = BASE_DIR / "storage"
INPUT_DIR = STORAGE_DIR / "input"
OUTPUT_DIR = STORAGE_DIR / "output"
FRAMES_DIR = STORAGE_DIR / "frames"
TEMP_DIR = STORAGE_DIR / "temp"

# Supported Formats
SUPPORTED_IMAGE_FORMATS = {".jpg", ".jpeg", ".png", ".webp"}
SUPPORTED_VIDEO_FORMATS = {".mp4", ".mov", ".webm"}

# Upscaling Settings
SCALE_FACTORS = [2, 4]
DEFAULT_SCALE = 2
DEFAULT_INTERPOLATION = "cubic" # linear, cubic, lanczos

# Real-ESRGAN Model Settings
# Can be changed to specific model names if using PyTorch backend
REALESRGAN_MODEL = "RealESRGAN_x4plus" 

# Environment Variables
# Allow GPU/CPU selection if needed via env
USE_GPU = os.getenv("UPSCALE_USE_GPU", "true").lower() == "true"
