import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog
from PIL import Image

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff", ".webp"}
OUTPUT_WIDTH = 500
OUTPUT_HEIGHT = 438


# ---------------------------------------------------------------------------
# Business logic
# ---------------------------------------------------------------------------

def colorize_image(im: Image.Image, out_width: int, out_height: int) -> Image.Image:
    """Apply Game Boy-style palette to a single PIL image and return it resized."""
    im = im.convert("RGB").copy()
    pixels = im.load()
    width, height = im.size

    for x in range(width):
        for y in range(height):
            r, g, b = pixels[x, y]
            if r >= 241 and g >= 241 and b >= 241:
                pixels[x, y] = (224, 248, 208)
            elif r >= 175 and g >= 175 and b >= 175:
                pixels[x, y] = (136, 192, 112)
            elif r <= 50 and g <= 50 and b <= 50:
                pixels[x, y] = (8, 24, 32)
            else:
                pixels[x, y] = (52, 104, 86)

    return im.resize((out_width, out_height), Image.NEAREST)


def process_folder(
    in_path: str,
    out_path: str,
    out_width: int,
    out_height: int,
    on_progress: callable,
) -> tuple[int, int]:
    """
    Colorize all supported images in `in_path` and save them to `out_path`.
    Calls `on_progress(current, total)` after each file attempt.
    Returns (processed_count, skipped_count).
    """
    all_files = [
        f for f in sorted(os.listdir(in_path))
        if os.path.isfile(os.path.join(in_path, f))
    ]
    total = len(all_files)
    processed = 0
    skipped = 0

    for i, filename in enumerate(all_files, start=1):
        ext = os.path.splitext(filename)[1].lower()
        input_file = os.path.join(in_path, filename)

        if ext not in SUPPORTED_EXTENSIONS:
            skipped += 1
            on_progress(i, total)
            continue

        try:
            im = Image.open(input_file)
            result = colorize_image(im, out_width, out_height)
            out_file = os.path.normpath(os.path.join(out_path, "colorized_" + filename))
            result.save(out_file)
            processed += 1
        except Exception as e:
            print(f"Skipping '{filename}': {e}")
            skipped += 1

        on_progress(i, total)

    return processed, skipped


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------

class ImageConverterApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("PixelBoy")
        self.root.geometry("750x540")

        self.input_folder = tk.StringVar()
        self.output_folder = tk.StringVar()
        self.export_width = tk.StringVar(value=str(OUTPUT_WIDTH))
        self.export_height = tk.StringVar(value=str(OUTPUT_HEIGHT))

        self._build_ui()

    def _build_ui(self):
        tk.Label(self.root, text="Select directory containing images to be processed",
                 font=("Arial", 13, "bold")).pack(pady=(15, 0))
        ttk.Button(self.root, text="Select", command=self._select_input_folder).pack(ipadx=5, pady=5)
        self.input_label = tk.Label(self.root, text="No folder selected", font=13, fg="grey")
        self.input_label.pack()

        tk.Label(self.root, text="Select directory to save processed images",
                 font=("Arial", 13, "bold")).pack(pady=(15, 0))
        ttk.Button(self.root, text="Select", command=self._select_output_folder).pack(ipadx=5, pady=5)
        self.output_label = tk.Label(self.root, text="No folder selected", font=13, fg="grey")
        self.output_label.pack()

        # Export size row
        size_frame = tk.Frame(self.root)
        size_frame.pack(pady=(15, 0))
        tk.Label(size_frame, text="Export size:", font=("Arial", 12)).grid(row=0, column=0, padx=(0, 10))
        tk.Label(size_frame, text="W", font=("Arial", 12)).grid(row=0, column=1)
        ttk.Entry(size_frame, textvariable=self.export_width, width=6).grid(row=0, column=2, padx=(2, 10))
        tk.Label(size_frame, text="H", font=("Arial", 12)).grid(row=0, column=3)
        ttk.Entry(size_frame, textvariable=self.export_height, width=6).grid(row=0, column=4, padx=(2, 0))

        self.process_btn = ttk.Button(self.root, text="Process", command=self._on_process)
        self.process_btn.pack(pady=15)

        # Progress bar
        self.progress = ttk.Progressbar(self.root, orient="horizontal", length=400, mode="determinate")
        self.progress.pack(pady=(0, 5))

        self.status_label = tk.Label(self.root, text="", font=("Arial", 13, "bold"))
        self.status_label.pack()

    def _select_input_folder(self):
        path = filedialog.askdirectory(title="Select a Folder")
        if path:
            self.input_folder.set(path)
            self.input_label.config(text=path)

    def _select_output_folder(self):
        path = filedialog.askdirectory(title="Select a Folder")
        if path:
            self.output_folder.set(path)
            self.output_label.config(text=path)

    def _on_process(self):
        in_path = self.input_folder.get()
        out_path = self.output_folder.get()

        if not in_path or not out_path:
            self.status_label.config(text="Please select both input and output folders.")
            return

        try:
            out_width = int(self.export_width.get())
            out_height = int(self.export_height.get())
            if out_width <= 0 or out_height <= 0:
                raise ValueError
        except ValueError:
            self.status_label.config(text="Export size must be positive whole numbers.")
            return

        # Disable button and reset progress before starting
        self.process_btn.config(state="disabled")
        self.progress["value"] = 0
        self.status_label.config(text="Processing...")

        def on_progress(current: int, total: int):
            # Schedule UI update back on the main thread
            self.root.after(0, self._update_progress, current, total)

        def run():
            processed, skipped = process_folder(in_path, out_path, out_width, out_height, on_progress)
            self.root.after(0, self._on_complete, processed, skipped)

        threading.Thread(target=run, daemon=True).start()

    def _update_progress(self, current: int, total: int):
        self.progress["maximum"] = total
        self.progress["value"] = current

    def _on_complete(self, processed: int, skipped: int):
        self.progress["value"] = self.progress["maximum"]
        self.status_label.config(
            text=f"Done. {processed} image(s) processed, {skipped} file(s) skipped."
        )
        self.process_btn.config(state="normal")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    root = tk.Tk()
    ImageConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
