from pathlib import Path
from ..utils.ffmpeg import extract_frames as ffmpeg_extract, get_video_info
from ..utils.logger import logger
from ..utils.filesystem import ensure_dir

def run_extraction(input_video: Path, frame_dir: Path):
    """Orchestrates frame extraction from a video."""
    logger.info(f"Extracting frames from {input_video} to {frame_dir}")
    ensure_dir(frame_dir)
    
    # Get video info to potentially use correct FPS
    info = get_video_info(input_video)
    logger.info(f"Video Info: {info['fps']} FPS, {info['duration']}s duration")
    
    ffmpeg_extract(input_video, frame_dir)
    return info
