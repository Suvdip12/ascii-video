# ascii-video

Play any video as grayscale ASCII art in a Pygame window.

![ASCII video preview](preview.gif)

## Requirements

- Python 3.8+
- `opencv-python`
- `numpy`
- `pygame`

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python ascii_video.py path/to/video.mp4
```

Optional flags:

- `--cols` — number of characters per row (default: `160`)

```bash
python ascii_video.py path/to/video.mp4 --cols 120
```

Press **Esc** or close the window to quit.

## How it works

- Downscales every frame to the target character grid while correcting for monospace character cell aspect ratio (`cell_w / cell_h`).
- Computes one global 5th–95th percentile contrast range across the video to avoid frame-to-frame flicker.
- Pre-renders each ASCII glyph (`" .:-=+*#%@"`) once onto a Pygame surface and blits them per frame for smooth playback.
