from pathlib import Path
from ..utils.ffmpeg import merge_frames_to_video
from ..utils.logger import logger

def run_merge(frame_dir: Path, original_video: Path, output_video: Path, fps: float):
    """Orchestrates video reassembly."""
    logger.info(f"Reassembling video to {output_video}")
    merge_frames_to_video(frame_dir, original_video, output_video, fps)
    return output_video
