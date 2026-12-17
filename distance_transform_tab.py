import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk

import cv2
import numpy as np

from distance_transform import process_image
from image_io import FILE_TYPES, read_gray


class DistanceTransformTab:

    def __init__(self, parent):

        self.parent = parent

        self.original = None
        self.result = None

        self.distance_map = None
        self.sure_foreground = None
        self.sure_background = None
        self.unknown = None
        self.markers = None

        self.original_photo = None
        self.result_photo = None

        self.frame = ttk.Frame(parent)
        self.frame.pack(fill="both", expand=True)

        self.create_gui()

    def create_gui(self):

        # Title
        title = ttk.Label(
            self.frame,
            text="Distance Transform",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=20)

        # Buttons
        control_frame = ttk.Frame(self.frame)
        control_frame.pack(fill="x", padx=20, pady=10)

        self.load_button = ttk.Button(
            control_frame,
            text="Load Image",
            command=self.load_image
        )
        self.load_button.pack(side="left", padx=10)

        self.process_button = ttk.Button(
            control_frame,
            text="Process",
            command=self.process
        )
        self.process_button.pack(side="left", padx=10)

        self.save_button = ttk.Button(
            control_frame,
            text="Save",
            command=self.save_result
        )
        self.save_button.pack(side="right", padx=10)

        # Images Area
        images_frame = ttk.Frame(self.frame)
        images_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        # Original Image
        original_frame = ttk.LabelFrame(
            images_frame,
            text="Original Image"
        )
        original_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10
        )

        self.original_label = ttk.Label(original_frame)
        self.original_label.pack(
            expand=True,
            padx=10,
            pady=10
        )

        # Processed Image
        result_frame = ttk.LabelFrame(
            images_frame,
            text="Markers Result"
        )
        result_frame.pack(
            side="right",
            fill="both",
            expand=True,
            padx=10
        )

        self.result_label = ttk.Label(result_frame)
        self.result_label.pack(
            expand=True,
            padx=10,
            pady=10
        )

        # Status
        self.status = ttk.Label(
            self.frame,
            text="Ready"
        )
        self.status.pack(pady=10)

    # Load Image
    def load_image(self):

        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=FILE_TYPES
        )

        if file_path:

            try:
                self.set_image(read_gray(file_path))

            except (ValueError, OSError) as error:
                messagebox.showerror("Error", str(error))

    def set_image(self, image):

        self.original = image

        self.display_image(
            self.original,
            self.original_label,
            "original"
        )

        self.result = None
        self.markers = None
        self.distance_map = None
        self.sure_foreground = None
        self.sure_background = None
        self.unknown = None

        self.result_label.config(image="")
        self.result_photo = None

        self.status.config(text="Image loaded successfully")

    # Process Image
    def process(self):

        if self.original is None:
            messagebox.showwarning(
                "Warning",
                "Please load an image first."
            )
            return

        try:

            (
                self.distance_map,
                self.sure_foreground,
                self.sure_background,
                self.unknown,
                self.markers
            ) = process_image(self.original)

            self.result = cv2.normalize(
                self.markers,
                None,
                0,
                255,
                cv2.NORM_MINMAX
            ).astype(np.uint8)

            self.display_image(
                self.result,
                self.result_label,
                "result"
            )

            self.status.config(
                text="Image processed successfully"
            )

        except Exception as error:

            messagebox.showerror(
                "Processing Error",
                str(error)
            )

    # Save Markers Result
    def save_result(self):

        if self.markers is None:
            messagebox.showwarning(
                "Warning",
                "Please process an image first."
            )
            return

        file_path = filedialog.asksaveasfilename(
            title="Save Markers Image",
            defaultextension=".ppm",
            filetypes=[
                ("PPM Image", "*.ppm")
            ],
            initialfile="markers.ppm"
        )

        if file_path:

            try:
                Image.fromarray(self.result).convert("RGB").save(
                    file_path,
                    format="PPM"
                )

                messagebox.showinfo(
                    "Success",
                    "Markers image saved successfully!"
                )

                self.status.config(
                    text="Markers image saved successfully"
                )

            except Exception as error:

                messagebox.showerror(
                    "Save Error",
                    str(error)
                )

    # Display Image
    def display_image(self, image, label, image_type):

        image = np.asarray(image, dtype=np.uint8)

        pil_image = Image.fromarray(image)
        pil_image.thumbnail((450, 350))

        photo = ImageTk.PhotoImage(pil_image)

        label.config(image=photo)

        if image_type == "original":
            self.original_photo = photo
        else:
            self.result_photo = photo