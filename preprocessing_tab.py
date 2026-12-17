import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import math

import cv2

from background import remove_background
from binary_cleanup import clean_binary, suppress_stripes
from image_io import FILE_TYPES, read_color


# Stripe width (px) that the cleaning step ignores
STRIPE_WIDTH = 5


class Preprocessing:

    def __init__(self, root):
        self.root = root
        self.source = None
        self.gray = None
        self.binary = None

        self.original_photo = None
        self.gray_photo = None
        self.binary_photo = None

        self.create_gui()

    def create_gui(self):

        ttk.Label(
            self.root,
            text="Grayscale & Thresholding",
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        controls = ttk.Frame(self.root)
        controls.pack(pady=10)

        ttk.Button(
            controls,
            text="Load Image",
            command=self.load_image
        ).grid(row=0, column=0, padx=5)

        ttk.Button(
            controls,
            text="Process Image",
            command=self.process
        ).grid(row=0, column=1, padx=5)

        ttk.Button(
            controls,
            text="Save Binary Image",
            command=self.save_result
        ).grid(row=0, column=2, padx=5)

        settings = ttk.LabelFrame(
            self.root,
            text="Threshold Settings",
            padding=10
        )
        settings.pack(fill="x", padx=15, pady=10)

        ttk.Label(
            settings,
            text="Method:"
        ).grid(row=0, column=0)

        self.method = tk.StringVar(value="Otsu")

        ttk.Combobox(
            settings,
            textvariable=self.method,
            values=[
                "Manual",
                "Otsu",
                "Adaptive Mean",
                "Adaptive Gaussian"
            ],
            state="readonly",
            width=22
        ).grid(row=0, column=1, padx=10)

        ttk.Label(
            settings,
            text="Threshold (0-255):"
        ).grid(row=1, column=0, pady=5)

        self.threshold = tk.IntVar(value=50)

        tk.Scale(
            settings,
            from_=0,
            to=255,
            orient="horizontal",
            variable=self.threshold,
            length=220
        ).grid(row=1, column=1)

        ttk.Label(
            settings,
            text="Block Size (odd):"
        ).grid(row=2, column=0)

        self.block_size = tk.IntVar(value=11)

        tk.Spinbox(
            settings,
            from_=3,
            to=31,
            increment=2,
            textvariable=self.block_size,
            width=8
        ).grid(row=2, column=1, sticky="w")

        ttk.Label(
            settings,
            text="C Value:"
        ).grid(row=3, column=0)

        self.c_value = tk.IntVar(value=0)

        tk.Spinbox(
            settings,
            from_=-20,
            to=20,
            textvariable=self.c_value,
            width=8
        ).grid(row=3, column=1, sticky="w")

        images = ttk.Frame(self.root)
        images.pack(fill="both", expand=True, padx=10)

        self.labels = []

        titles = [
            "Original Image",
            "Grayscale Image",
            "Binary Image"
        ]

        for i, title in enumerate(titles):
            panel = ttk.LabelFrame(
                images,
                text=title,
                padding=5
            )
            panel.grid(
                row=0,
                column=i,
                padx=5,
                sticky="nsew"
            )

            label = ttk.Label(
                panel,
                text="No Image",
                anchor="center"
            )
            label.pack(fill="both", expand=True)
            self.labels.append(label)

            images.columnconfigure(i, weight=1)

        self.status = ttk.Label(
            self.root,
            text="Ready"
        )
        self.status.pack(pady=8)

    # Load image

    def load_image(self):

        path = filedialog.askopenfilename(filetypes=FILE_TYPES)

        if not path:
            return

        try:
            self.set_image(read_color(path))

        except (tk.TclError, ValueError, OSError) as error:
            messagebox.showerror("Image Error", str(error))

    def set_image(self, image):
        """Accept a grayscale or BGR numpy image."""
        code = cv2.COLOR_GRAY2RGB if image.ndim == 2 else cv2.COLOR_BGR2RGB
        pixels = [
            [tuple(pixel) for pixel in row]
            for row in cv2.cvtColor(image, code).tolist()
        ]

        self.source = pixels
        self.original_photo = self.make_photo(pixels)
        self.gray = None
        self.binary = None
        self.binary_photo = None

        self.show_photo(self.original_photo, self.labels[0])
        self.clear_panel(self.labels[1])
        self.clear_panel(self.labels[2])

        self.status.config(
            text=f"Image loaded: {len(pixels[0])} x {len(pixels)}"
        )

    # Grayscale

    def convert_to_grayscale(self, image):

        gray = []

        for row in image:
            gray_row = []

            for r, g, b in row:

                # Round instead of truncating: truncation can turn a
                # grayscale value such as 101 into 100 because of
                # floating-point precision, changing threshold results.
                value = round(
                    0.299 * r +
                    0.587 * g +
                    0.114 * b
                )

                gray_row.append(value)

            gray.append(gray_row)

        return gray

    # Otsu Threshold

    def otsu_threshold(self, image):

        histogram = [0] * 256

        height = len(image)
        width = len(image[0])

        for row in image:
            for pixel in row:
                histogram[pixel] += 1

        total = width * height

        total_sum = sum(
            i * histogram[i]
            for i in range(256)
        )

        background_weight = 0
        background_sum = 0
        max_variance = -1
        best_threshold = 127

        for t in range(256):

            background_weight += histogram[t]

            if background_weight == 0:
                continue

            foreground_weight = total - background_weight

            if foreground_weight == 0:
                break

            background_sum += t * histogram[t]

            mean_background = (
                background_sum / background_weight
            )

            mean_foreground = (
                (total_sum - background_sum)
                / foreground_weight
            )

            variance = (
                background_weight *
                foreground_weight *
                (mean_background - mean_foreground) ** 2
            )

            if variance > max_variance:
                max_variance = variance
                best_threshold = t

        return best_threshold

    # Adaptive Gaussian weights

    def gaussian_kernel(self, size):

        sigma = max(1, size / 6)
        center = size // 2
        kernel = []

        for y in range(size):
            row = []

            for x in range(size):

                dx = x - center
                dy = y - center

                weight = math.exp(
                    -(dx * dx + dy * dy)
                    / (2 * sigma * sigma)
                )

                row.append(weight)

            kernel.append(row)

        return kernel

    # Thresholding

    def apply_threshold(self, image):

        method = self.method.get()

        height = len(image)
        width = len(image[0])

        result = [
            [0] * width
            for _ in range(height)
        ]

        if method == "Manual":
            threshold = self.threshold.get()

            for y in range(height):
                for x in range(width):

                    result[y][x] = (
                        255 if image[y][x] > threshold else 0
                    )

        elif method == "Otsu":

            threshold = self.otsu_threshold(image)

            for y in range(height):
                for x in range(width):

                    result[y][x] = (
                        255 if image[y][x] > threshold else 0
                    )

            self.status.config(
                text=f"Otsu Threshold = {threshold}"
            )

        else:

            size = self.block_size.get()

            if size < 3 or size % 2 == 0:
                raise ValueError(
                    "Block size must be an odd number >= 3."
                )

            c = self.c_value.get()
            radius = size // 2

            if method == "Adaptive Gaussian":
                kernel = self.gaussian_kernel(size)
                total_weight = sum(
                    sum(row) for row in kernel
                )

            for y in range(height):
                for x in range(width):

                    total = 0
                    weight_sum = 0

                    for dy in range(-radius, radius + 1):
                        for dx in range(-radius, radius + 1):

                            ny = y + dy
                            nx = x + dx

                            if (
                                0 <= ny < height and
                                0 <= nx < width
                            ):

                                value = image[ny][nx]

                                if method == "Adaptive Gaussian":

                                    weight = kernel[
                                        dy + radius
                                    ][dx + radius]

                                    total += value * weight
                                    weight_sum += weight

                                else:
                                    total += value
                                    weight_sum += 1

                    local_mean = total / weight_sum

                    if image[y][x] > local_mean - c:
                        result[y][x] = 255
                    else:
                        result[y][x] = 0

        return result

    # Process

    def process(self):

        if self.source is None:
            messagebox.showwarning(
                "Warning",
                "Load an image first."
            )
            return

        try:
            self.gray = self.convert_to_grayscale(
                self.source
            )

            # Always: remove the gradient background, then erase thin stripes,
            # so every threshold method sees solid objects.
            to_threshold = remove_background(self.gray)
            to_threshold = suppress_stripes(
                to_threshold,
                STRIPE_WIDTH
            ).tolist()

            self.status.config(text="Grayscale and Thresholding completed.")

            self.binary = self.apply_threshold(
                to_threshold
            )

            # Every method (Manual / Otsu / Adaptive) must hand the next tabs
            # the same kind of image: solid white objects on a clean black background.
            self.binary = clean_binary(
                self.binary,
                STRIPE_WIDTH
            ).tolist()

            self.gray_photo = self.make_photo(
                self.gray
            )

            self.binary_photo = self.make_photo(
                self.binary
            )

            self.show_photo(
                self.gray_photo,
                self.labels[1]
            )

            self.show_photo(
                self.binary_photo,
                self.labels[2]
            )

        except (ValueError, tk.TclError) as error:
            messagebox.showerror(
                "Processing Error",
                str(error)
            )

    # Convert pixels to Tk PhotoImage

    def make_photo(self, pixels):

        height = len(pixels)
        width = len(pixels[0])

        photo = tk.PhotoImage(
            width=width,
            height=height
        )

        for y, row in enumerate(pixels):

            colors = []

            for value in row:

                if isinstance(value, int):
                    r = g = b = value
                else:
                    r, g, b = value

                colors.append(
                    f"#{r:02x}{g:02x}{b:02x}"
                )

            photo.put(
                "{" + " ".join(colors) + "}",
                to=(0, y)
            )

        return photo

    # Display image (UPDATED)

    def show_photo(self, photo, label):

        max_display_size = 380
        largest_dimension = max(photo.width(), photo.height())

        if largest_dimension < max_display_size:
            scale = max(1, max_display_size // largest_dimension)
            preview = photo.zoom(scale, scale)

        else:
            scale = max(1, math.ceil(largest_dimension / max_display_size))
            preview = photo.subsample(scale, scale)

        label.config(
            image=preview,
            text=""
        )

        label.image = preview

    def clear_panel(self, label):
        label.config(image="", text="No Image")
        label.image = None

    # Save binary image for Member 4

    def save_result(self):

        if self.binary_photo is None:
            messagebox.showwarning(
                "Warning",
                "Process the image first."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".ppm",
            filetypes=[("PPM Image", "*.ppm")]
        )

        if not path:
            return

        try:
            self.binary_photo.write(
                path,
                format="PPM"
            )

            messagebox.showinfo(
                "Saved",
                "Binary image saved successfully!"
            )

        except tk.TclError as error:
            messagebox.showerror(
                "Save Error",
                str(error)
            )

