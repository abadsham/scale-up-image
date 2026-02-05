# Image and Video Upscaling Tool

A robust, local-first Python CLI tool for upscaling images and videos using OpenCV interpolation and Real-ESRGAN AI.

## Features

- **Image Upscaling**: Supports PNG, JPG, WEBP.
- **Video Upscaling**: Supports MP4, MOV, WEBM. Preserves audio and framerate.
- **Processing Modes**:
  - `cv`: OpenCV-based resizing (Linear, Cubic, Lanczos).
  - `ai`: AI-based super-resolution (Real-ESRGAN).
- **Local First**: No cloud dependencies.
- **Modular Architecture**: Clean separation between image, video, and utility logic.

## Prerequisites

- **Python**: >= 3.10
- **FFmpeg**: Must be installed and available in your PATH.
- **NVIDIA GPU (Optional)**: For faster AI upscaling (CUDA required).

## Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. (Optional) Install Real-ESRGAN dependencies for AI mode:
   ```bash
   pip install realesrgan basicsr facelib gfpgan
   ```

## Usage

### Image Upscaling
```bash
python -m upscale_project.main path/to/image.jpg --scale 4 --mode cv --interpolation lanczos
```

### Video Upscaling
```bash
python -m upscale_project.main path/to/video.mp4 --scale 2 --mode ai
```

### Options
- `input`: Path to input file.
- `--scale`: Scale factor (2 or 4). Default: 2.
- `--mode`: Upscaling mode (`cv` or `ai`). Default: `cv`.
- `--interpolation`: Interpolation for `cv` mode (`linear`, `cubic`, `lanczos`). Default: `cubic`.
- `--output`: Custom output path.

## Project Structure
```
/upscale_project
│
├── main.py                 # CLI entry point
├── config.py               # global settings
│
├── image/
│   ├── resize_cv.py        # OpenCV image resize
│   ├── upscale_ai.py       # Real-ESRGAN image upscale
│
├── video/
│   ├── extract_frames.py   # FFmpeg frame extraction
│   ├── upscale_frames.py   # Frame upscaling logic
│   ├── merge_video.py      # FFmpeg reassembly
│
├── utils/
│   ├── ffmpeg.py           # FFmpeg helpers
│   ├── filesystem.py       # path & cleanup helpers
│   └── logger.py           # logging utilities
│
├── storage/
│   ├── input/
│   ├── frames/
│   ├── output/
│   └── temp/
│
├── requirements.txt
└── README.md
```

## FFmpeg Commands Used
- **Extraction**: `ffmpeg -i input.mp4 -q:v 2 storage/frames/frame_%04d.png`
- **Reassembly**: `ffmpeg -y -framerate <fps> -i storage/frames/frame_%04d.png -i input.mp4 -map 0:v -map 1:a? -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a copy -shortest output.mp4`

## Limitations
- AI upscaling requires significantly more memory and time than OpenCV.
- GPU acceleration is highly recommended for video AI upscaling.
- Large videos will produce large temporary frame files in `storage/frames`.
