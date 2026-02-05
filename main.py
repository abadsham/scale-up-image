import argparse
import sys
from pathlib import Path
from upscale_project.config import INPUT_DIR, OUTPUT_DIR, FRAMES_DIR, TEMP_DIR, DEFAULT_SCALE, DEFAULT_INTERPOLATION
from upscale_project.utils.logger import logger
from upscale_project.utils.filesystem import ensure_dir, cleanup_dir, is_image, is_video
from upscale_project.image.resize_cv import resize_image_cv
from upscale_project.image.upscale_ai import upscale_image_ai
from upscale_project.video.extract_frames import run_extraction
from upscale_project.video.upscale_frames import upscale_frames
from upscale_project.video.merge_video import run_merge

def main():
    parser = argparse.ArgumentParser(description="Image and Video Upscaling Tool")
    parser.add_argument("input", help="Path to input image or video")
    parser.add_argument("--scale", type=int, default=DEFAULT_SCALE, choices=[2, 4], help="Scale factor (2 or 4)")
    parser.add_argument("--mode", choices=["cv", "ai"], default="cv", help="Upscaling mode: cv (OpenCV) or ai (Real-ESRGAN)")
    parser.add_argument("--interpolation", default=DEFAULT_INTERPOLATION, choices=["linear", "cubic", "lanczos"], help="Interpolation for CV mode")
    parser.add_argument("--output", help="Custom output path")
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    if not input_path.exists():
        logger.error(f"Input file not found: {input_path}")
        sys.exit(1)
        
    # Ensure directories exist
    ensure_dir(OUTPUT_DIR)
    ensure_dir(FRAMES_DIR)
    ensure_dir(TEMP_DIR)
    
    # Determine default output path if not provided
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = OUTPUT_DIR / f"upscaled_{input_path.name}"

    try:
        if is_image(str(input_path)):
            logger.info("Detected Media Type: Image")
            if args.mode == "ai":
                upscale_image_ai(input_path, output_path, args.scale)
            else:
                resize_image_cv(input_path, output_path, args.scale, args.interpolation)
                
        elif is_video(str(input_path)):
            logger.info("Detected Media Type: Video")
            
            # 1. Extract Frames
            input_frames_dir = FRAMES_DIR / "input_frames"
            cleanup_dir(input_frames_dir) # Clear previous runs
            info = run_extraction(input_path, input_frames_dir)
            
            # 2. Upscale Frames
            output_frames_dir = FRAMES_DIR / "output_frames"
            cleanup_dir(output_frames_dir) # Clear previous runs
            upscale_frames(input_frames_dir, output_frames_dir, args.scale, args.mode, args.interpolation)
            
            # 3. Merge Video
            run_merge(output_frames_dir, input_path, output_path, info['fps'])
            
            # Cleanup frames
            cleanup_dir(input_frames_dir)
            cleanup_dir(output_frames_dir)
            
        else:
            logger.error(f"Unsupported file format: {input_path.suffix}")
            sys.exit(1)
            
        logger.info(f"Successfully upscaled media. Result saved to: {output_path}")
        
    except Exception as e:
        logger.exception(f"An error occurred during processing: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
