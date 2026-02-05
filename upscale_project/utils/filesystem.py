import os
import shutil
from pathlib import Path
from .logger import logger

def ensure_dir(path: Path):
    """Creates directory if it doesn't exist."""
    path.mkdir(parents=True, exist_ok=True)

def cleanup_dir(path: Path):
    """Removes all files and subdirectories within a directory."""
    if not path.exists():
        return
    
    logger.info(f"Cleaning up directory: {path}")
    for item in path.iterdir():
        try:
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                shutil.rmtree(item)
        except Exception as e:
            logger.error(f"Failed to delete {item}: {e}")

def get_file_extension(filename: str) -> str:
    """Returns the lowercase file extension."""
    return Path(filename).suffix.lower()

def is_image(filename: str) -> bool:
    """Checks if the file is a supported image format."""
    return get_file_extension(filename) in {'.jpg', '.jpeg', '.png', '.webp'}

def is_video(filename: str) -> bool:
    """Checks if the file is a supported video format."""
    return get_file_extension(filename) in {'.mp4', '.mov', '.webm'}
