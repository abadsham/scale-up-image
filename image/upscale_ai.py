import cv2
import numpy as np
from pathlib import Path
from ..utils.logger import logger
from ..config import REALESRGAN_MODEL, USE_GPU

try:
    from realesrgan import RealESRGANer
    from basicsr.archs.rrdbnet_arch import RRDBNet
    HAS_REALESRGAN = True
except ImportError:
    HAS_REALESRGAN = False
    logger.warning("Real-ESRGAN dependencies not found. AI upscaling will not be available.")

def upscale_image_ai(input_path: Path, output_path: Path, scale: int):
    """Upscales an image using Real-ESRGAN."""
    if not HAS_REALESRGAN:
        raise ImportError("Real-ESRGAN is not installed. Please run 'pip install realesrgan basicsrfacelib gfpgan'")

    logger.info(f"Upscaling image {input_path} by {scale}x using AI (Real-ESRGAN)")
    
    # Initialize model
    # Note: This is a simplified initialization. In a real production environment, 
    # we would handle model pathing and different architectures more robustly.
    model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
    
    # UPSCALE_USE_GPU from config determines tile size and device
    device = 'cuda' if USE_GPU else 'cpu'
    
    upsampler = RealESRGANer(
        scale=scale,
        model_path=None, # It will download automatically to default location if None
        model=model,
        tile=400,
        tile_pad=10,
        pre_pad=0,
        half=True if device == 'cuda' else False,
        device=device
    )

    # Load image
    img = cv2.imread(str(input_path), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError(f"Could not read image: {input_path}")

    # Upscale
    try:
        output, _ = upsampler.enhance(img, outscale=scale)
    except Exception as e:
        logger.error(f"AI Upscaling failed: {e}")
        raise

    # Save
    cv2.imwrite(str(output_path), output)
    logger.info(f"Saved AI upscaled image to {output_path}")
    return output_path
