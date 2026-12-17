"""Tabs 1 & 2: Salt & Pepper noise and Median Filter."""
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

import cv2
import numpy as np
from PIL import Image, ImageTk

from median_filter import apply_median_filter
from noisee import process_image

OUTPUT_DIR = Path(__file__).resolve().parent / "results" / "noisy"
FILTERED_DIR = Path(__file__).resolve().parent / "results" / "filtered"
FILE_TYPES = [
    ("Image Files", "*.png *.jpg *.jpeg *.pgm *.bmp *.tif *.tiff"),
    ("All Files", "*.*"),
]
PREVIEW_SIZE = 480


class NoiseMedianTab(tk.Frame):

    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill="both", expand=True)

        self.image_path = ""
        self.original = None
        self.noisy = None
        self.filtered = None
        self.last_level = None
        self.last_kernel = None

        self.original_photo = None
        self.noisy_photo = None
        self.filtered_photo = None

        tk.Label(self, text="Noise & Median Filter",
                 font=("Arial", 18, "bold")).pack(pady=8)
        tk.Button(self, text="Choose Image", command=self.choose_image).pack(pady=3)
        self.file_label = tk.Label(self, text="No image selected")
        self.file_label.pack()

        self.noise_var = tk.StringVar(value="5")
        tk.Label(self, text="Noise Level %:").pack(pady=(6, 2))
        tk.OptionMenu(self, self.noise_var, "0", "2", "5", "10").pack()

        self.kernel_var = tk.StringVar(value="3")
        tk.Label(self, text="Kernel Size:").pack(pady=(6, 2))
        tk.OptionMenu(self, self.kernel_var, "3", "5", "7").pack()

        actions = tk.Frame(self)
        actions.pack(pady=10)
        tk.Button(actions, text="Apply Median Filter", command=self.process,
                  bg="lightblue", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=8)
        self.save_btn = tk.Button(actions, text="Save Results", command=self.save_results,
                                  bg="lightgreen", font=("Arial", 12, "bold"), state="disabled")
        self.save_btn.grid(row=0, column=1, padx=8)

        self.status_label = tk.Label(self, text="")
        self.status_label.pack()

        images = tk.Frame(self)
        images.pack(pady=5, fill="both", expand=True)
        tk.Label(images, text="Original Image", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=15)
        tk.Label(images, text="Noisy Image", font=("Arial", 12, "bold")).grid(row=0, column=1, padx=15)
        tk.Label(images, text="Filtered Image", font=("Arial", 12, "bold")).grid(row=0, column=2, padx=15)

        self.original_label = tk.Label(images)
        self.original_label.grid(row=1, column=0, padx=15)
        self.noisy_label = tk.Label(images)
        self.noisy_label.grid(row=1, column=1, padx=15)
        self.filtered_label = tk.Label(images)
        self.filtered_label.grid(row=1, column=2, padx=15)

    def choose_image(self):
        path = filedialog.askopenfilename(filetypes=FILE_TYPES)
        if path:
            self.image_path = path
            self.original = None
            self.noisy = None
            self.filtered = None
            self.save_btn.config(state="disabled")
            self.status_label.config(text="")
            self.file_label.config(text="Selected: " + path)

    def _run_noise_process(self, image_path, level):
        # Generate ONLY the noise level chosen in the menu (level is a percent).
        return process_image(image_path, noise_levels=[level / 100])

    def process(self):
        if not self.image_path:
            messagebox.showerror("Error", "Please select an image first!")
            return

        try:
            level = int(self.noise_var.get())
            kernel = int(self.kernel_var.get())

            original_gray = cv2.imread(self.image_path, cv2.IMREAD_GRAYSCALE)
            if original_gray is None:
                raise ValueError("Could not read original image!")

            noisy_files = self._run_noise_process(self.image_path, level)
            if isinstance(noisy_files, (str, bytes)):
                noisy_files = [noisy_files]
            noisy_files = list(noisy_files)
            if not noisy_files:
                raise ValueError("process_image returned no output files!")

            noisy_path = Path(noisy_files[0])
            noisy_gray = cv2.imread(str(noisy_path), cv2.IMREAD_GRAYSCALE)
            if noisy_gray is None:
                raise ValueError(f"Could not read noisy image: {noisy_path}")

            filtered_gray = apply_median_filter(noisy_gray, kernel)

            self.original = original_gray
            self.noisy = noisy_gray
            self.filtered = np.asarray(filtered_gray, dtype=np.uint8)
            self.last_level = level
            self.last_kernel = kernel
            self.save_btn.config(state="normal")
            self.status_label.config(
                text=f"Noise: {level}% | Kernel: {kernel}x{kernel} | Source: {noisy_path.name}"
            )

            self.original_photo = self.make_preview(self.original)
            self.original_label.config(image=self.original_photo)

            self.noisy_photo = self.make_preview(self.noisy)
            self.noisy_label.config(image=self.noisy_photo)

            self.filtered_photo = self.make_preview(self.filtered)
            self.filtered_label.config(image=self.filtered_photo)

        except Exception as error:
            messagebox.showerror("Error", str(error))

    def save_results(self):
        if self.filtered is None or self.noisy is None:
            messagebox.showerror("Error", "Run Apply Median Filter first!")
            return

        try:
            stem = Path(self.image_path).stem
            level = self.last_level
            kernel = self.last_kernel

            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            FILTERED_DIR.mkdir(parents=True, exist_ok=True)

            noisy_out = OUTPUT_DIR / f"{stem}_noise_{level}pct.pgm"
            filtered_pgm = FILTERED_DIR / f"{stem}_noise_{level}pct_median_k{kernel}.pgm"
            filtered_png = FILTERED_DIR / f"{stem}_noise_{level}pct_median_k{kernel}.png"

            cv2.imwrite(str(noisy_out), self.noisy)
            cv2.imwrite(str(filtered_pgm), self.filtered)
            cv2.imwrite(str(filtered_png), self.filtered)

            self.status_label.config(text=f"Saved results to: {FILTERED_DIR}")
            messagebox.showinfo("Saved", f"Results saved in:\n{FILTERED_DIR}")

        except Exception as error:
            messagebox.showerror("Error", str(error))

    def make_preview(self, image):
        pil_img = Image.fromarray(image)
        w, h = pil_img.size
        scale = PREVIEW_SIZE / max(w, h)
        new_size = (max(1, int(w * scale)), max(1, int(h * scale)))
        resized = pil_img.resize(new_size, Image.Resampling.NEAREST)
        return ImageTk.PhotoImage(resized)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Median Filter Project")
    root.geometry("1550x820")
    NoiseMedianTab(root)
    root.mainloop()