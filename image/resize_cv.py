import cv2
import numpy as np
from pathlib import Path
from ..utils.logger import logger

def resize_image_cv(input_path: Path, output_path: Path, scale: int, interpolation: str = "cubic"):
    """Resizes an image using OpenCV interpolation."""
    logger.info(f"Resizing image {input_path} by {scale}x using {interpolation} interpolation")
    
    # Map interpolation strings to OpenCV constants
    interp_map = {
        "linear": cv2.INTER_LINEAR,
        "cubic": cv2.INTER_CUBIC,
        "lanczos": cv2.INTER_LANCZOS4,
        "nearest": cv2.INTER_NEAREST
    }
    
    interp_method = interp_map.get(interpolation.lower(), cv2.INTER_CUBIC)
    
    # Load image
    img = cv2.imread(str(input_path))
    if img is None:
        raise ValueError(f"Could not read image: {input_path}")
    
    # Calculate new dimensions
    height, width = img.shape[:2]
    new_width = int(width * scale)
    new_height = int(height * scale)
    
    # Resize
    resized_img = cv2.resize(img, (new_width, new_height), interpolation=interp_method)
    
    # Save
    cv2.imwrite(str(output_path), resized_img)
    logger.info(f"Saved resized image to {output_path}")
    return output_path
