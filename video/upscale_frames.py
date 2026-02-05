from pathlib import Path
from ..image.resize_cv import resize_image_cv
from ..image.upscale_ai import upscale_image_ai
from ..utils.logger import logger
from ..utils.filesystem import ensure_dir

def upscale_frames(frame_dir: Path, output_dir: Path, scale: int, mode: str, interpolation: str = "cubic"):
    """Upscales all frames in a directory."""
    logger.info(f"Upscaling frames in {frame_dir} using {mode} mode")
    ensure_dir(output_dir)
    
    frames = sorted(list(frame_dir.glob("frame_*.png")))
    total = len(frames)
    
    for i, frame_path in enumerate(frames):
        output_frame_path = output_dir / frame_path.name
        
        if mode == "ai":
            upscale_image_ai(frame_path, output_frame_path, scale)
        else:
            resize_image_cv(frame_path, output_frame_path, scale, interpolation)
            
        if (i + 1) % 10 == 0 or (i + 1) == total:
            logger.info(f"Processed {i + 1}/{total} frames")
            
    return output_dir
