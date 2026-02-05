import subprocess
from pathlib import Path
from .logger import logger

def run_ffmpeg_command(command: list[str]):
    """Runs an FFmpeg command and logs the output."""
    logger.info(f"Running FFmpeg command: {' '.join(command)}")
    try:
        process = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True
        )
        return process.stdout
    except subprocess.CalledProcessError as e:
        logger.error(f"FFmpeg command failed: {e.stderr}")
        raise RuntimeError(f"FFmpeg error: {e.stderr}")

def extract_frames(input_video: Path, output_dir: Path, fps: float = None):
    """Extracts frames from a video using FFmpeg."""
    command = [
        'ffmpeg', '-i', str(input_video),
        '-q:v', '2',  # High quality frames
    ]
    if fps:
        command.extend(['-vf', f'fps={fps}'])
    
    command.append(str(output_dir / 'frame_%04d.png'))
    run_ffmpeg_command(command)

def get_video_info(input_video: Path):
    """Gets video info (fps, duration) using ffprobe."""
    command = [
        'ffprobe', '-v', 'error',
        '-select_streams', 'v:0',
        '-show_entries', 'stream=avg_frame_rate,duration',
        '-of', 'default=noprint_wrappers=1:nokey=1',
        str(input_video)
    ]
    output = run_ffmpeg_command(command).splitlines()
    
    # avg_frame_rate can be a fraction (e.g., 24000/1001)
    fps_str = output[0]
    if '/' in fps_str:
        num, den = map(float, fps_str.split('/'))
        fps = num / den
    else:
        fps = float(fps_str)
        
    duration = float(output[1])
    return {'fps': fps, 'duration': duration}

def merge_frames_to_video(frame_dir: Path, original_video: Path, output_video: Path, fps: float):
    """Merges frames back into a video, copying audio from the original."""
    command = [
        'ffmpeg', '-y',
        '-framerate', str(fps),
        '-i', str(frame_dir / 'frame_%04d.png'),
        '-i', str(original_video),
        '-map', '0:v',      # Use frames for video
        '-map', '1:a?',     # Use audio from original video (if exists)
        '-c:v', 'libx264',
        '-pix_fmt', 'yuv420p',
        '-crf', '18',       # Constant Rate Factor for high quality
        '-c:a', 'copy',     # Copy audio without re-encoding
        '-shortest',        # Ensure video doesn't exceed audio
        str(output_video)
    ]
    run_ffmpeg_command(command)
