# PixelBoy 🎮

A lightweight desktop utility that batch converts images to a **Game Boy-style 4-color palette** and exports them at a custom resolution.

---

## Features

- 🖼️ Batch process entire folders of images in one click
- 🎨 Applies an authentic Game Boy green palette across 4 tonal ranges
- 📐 Configurable export width and height
- ⚡ Non-blocking UI — processing runs in a background thread
- 📊 Live progress bar with a completion summary
- 🗂️ Safely skips non-image files and subdirectories

## Palette

| Brightness | Output Color |
|---|---|
| Very light (≥ 241) | `#E0F8D0` — lightest green |
| Mid-light (≥ 175) | `#88C070` — light green |
| Dark (≤ 50) | `#081820` — near black |
| Everything else | `#346856` — dark green |

## Supported Formats

`.jpg` `.jpeg` `.png` `.bmp` `.gif` `.tiff` `.webp`

---

## Requirements

- Python 3.10+
- [Pillow](https://python-pillow.org/)

## Installation

```bash
git clone https://github.com/Fenris1979/pixelboy.git
cd pixelboy
pip install Pillow
```

## Usage

```bash
python pixelboy.py
```

1. Click **Select** to choose the folder containing your source images
2. Click **Select** to choose where processed images should be saved
3. Set your desired export **W**idth and **H**eight (defaults to 500 × 438)
4. Click **Process** and watch the progress bar fill up

Processed files are saved with a `colorized_` prefix, leaving your originals untouched.

---

## Project Structure

```
pixelboy.py
│
├── colorize_image()      # Core palette + resize logic (no UI dependency)
├── process_folder()      # Batch runner with progress callback
└── ImageConverterApp     # tkinter UI class
```

## License

MIT
