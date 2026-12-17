import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import cv2
from PIL import Image, ImageTk

from image_io import FILE_TYPES, read_gray, write_image
from watershed_processing import (
    apply_watershed,
    mark_boundaries,
    color_objects,
    extract_objects,
    count_objects,
)


class WatershedProcessingTab(ttk.Frame):
    """Tab 7: Watershed Segmentation."""

    def __init__(self, parent):
        super().__init__(parent, padding=12)

        self.image_path = None
        self.gray_image = None
        self.watershed_result = None
        self.boundaries_image = None
        self.colored_image = None
        self.extracted_objects = []

        self.display_photo_original = None
        self.display_photo_result = None
        self.extracted_window = None

        self._build_interface()

    def _build_interface(self):
        title = ttk.Label(
            self,
            text="Watershed Segmentation",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=(8, 20))

        buttons_frame = ttk.Frame(self)
        buttons_frame.pack(fill="x", pady=(0, 18))

        ttk.Button(
            buttons_frame,
            text="Load Image",
            command=self.load_image
        ).pack(side="left", padx=(4, 12))

        self.process_button = ttk.Button(
            buttons_frame,
            text="Process",
            command=self.process_image,
            state="disabled"
        )
        self.process_button.pack(side="left", padx=4)

        ttk.Button(
            buttons_frame,
            text="Save",
            command=self.save_results
        ).pack(side="right", padx=4)

        images_frame = ttk.Frame(self)
        images_frame.pack(fill="both", expand=True)

        self.original_frame = ttk.LabelFrame(
            images_frame,
            text="Original Image",
            padding=8
        )
        self.original_frame.pack(
            side="left", fill="both", expand=True,
            padx=(4, 10), pady=4
        )

        self.result_frame = ttk.LabelFrame(
            images_frame,
            text="Watershed Result",
            padding=8
        )
        self.result_frame.pack(
            side="left", fill="both", expand=True,
            padx=(10, 4), pady=4
        )

        self.original_label = ttk.Label(
            self.original_frame,
            text="Load an image to start",
            anchor="center"
        )
        self.original_label.pack(fill="both", expand=True)

        self.result_label = ttk.Label(
            self.result_frame,
            text="The result will appear here",
            anchor="center"
        )
        self.result_label.pack(fill="both", expand=True)

        options_frame = ttk.Frame(self)
        options_frame.pack(fill="x", pady=(12, 2))

        ttk.Label(options_frame, text="Result view:").pack(
            side="left", padx=4
        )

        self.result_view = tk.StringVar(value="Boundaries")
        self.result_selector = ttk.Combobox(
            options_frame,
            textvariable=self.result_view,
            values=("Boundaries", "Colored Objects"),
            state="readonly",
            width=18
        )
        self.result_selector.pack(side="left", padx=6)
        self.result_selector.bind(
            "<<ComboboxSelected>>",
            self.change_result_view
        )

        self.extracted_button = ttk.Button(
            options_frame,
            text="View Extracted Objects",
            command=self.show_extracted_objects,
            state="disabled"
        )
        self.extracted_button.pack(side="left", padx=12)

        self.count_label = ttk.Label(
            options_frame,
            text="Objects detected: -",
            font=("Arial", 10, "bold")
        )
        self.count_label.pack(side="right", padx=8)

        self.status_label = ttk.Label(
            self,
            text="Ready",
            anchor="center"
        )
        self.status_label.pack(fill="x", pady=(12, 0))

    def load_image(self):
        path = filedialog.askopenfilename(
            title="Select an image",
            filetypes=FILE_TYPES
        )

        if not path:
            return

        try:
            self.set_image(read_gray(path), os.path.basename(path))
        except (ValueError, OSError) as error:
            messagebox.showerror("Image Error", str(error))
            return

        self.image_path = path

    def set_image(self, image, name):
        self.gray_image = image
        self.watershed_result = None
        self.boundaries_image = None
        self.colored_image = None
        self.extracted_objects = []

        self._show_image(self.original_label, image, "original")
        self.result_label.configure(image="", text="Click Process to run Watershed")
        self.display_photo_result = None

        self.count_label.configure(text="Objects detected: -")
        self.extracted_button.configure(state="disabled")
        self.process_button.configure(state="normal")
        self.status_label.configure(text=f"Loaded: {name}")

    def process_image(self):
        if self.gray_image is None:
            messagebox.showwarning("No Image", "Please load an image first.")
            return

        try:
            self.status_label.configure(text="Processing...")
            self.update_idletasks()

            self.watershed_result = apply_watershed(self.gray_image)
            self.boundaries_image = mark_boundaries(
                self.gray_image, self.watershed_result
            )
            self.colored_image = color_objects(self.watershed_result)
            self.extracted_objects = extract_objects(
                self.gray_image, self.watershed_result
            )

            total_objects = count_objects(self.extracted_objects)
            self.count_label.configure(
                text=f"Objects detected: {total_objects}"
            )

            self._display_selected_result()
            self.extracted_button.configure(
                state="normal" if total_objects > 0 else "disabled"
            )
            self.status_label.configure(
                text="Watershed processing completed"
            )

        except Exception as error:
            self.status_label.configure(text="Processing failed")
            messagebox.showerror(
                "Processing Error",
                f"An error occurred while processing the image:\n{error}"
            )

    def change_result_view(self, _event=None):
        if self.watershed_result is not None:
            self._display_selected_result()

    def _display_selected_result(self):
        if self.result_view.get() == "Colored Objects":
            image = self.colored_image
        else:
            image = self.boundaries_image

        self._show_image(self.result_label, image, "result")

    def _show_image(self, label, image, image_type):
        if image is None:
            return

        if len(image.shape) == 2:
            display_image = Image.fromarray(image)
        else:
            display_image = Image.fromarray(
                cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            )

        display_image.thumbnail((560, 560), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(display_image)
        label.configure(image=photo, text="")

        if image_type == "original":
            self.display_photo_original = photo
        else:
            self.display_photo_result = photo

    def show_extracted_objects(self):
        if not self.extracted_objects:
            messagebox.showinfo(
                "No Objects",
                "No objects were extracted from this image."
            )
            return

        # If the window is already open, bring it to the front.
        if (
            self.extracted_window is not None
            and self.extracted_window.winfo_exists()
        ):
            self.extracted_window.lift()
            return

        window = tk.Toplevel(self)
        self.extracted_window = window
        window.title("Extracted Objects")
        window.geometry("900x650")
        window.minsize(600, 400)

        heading = ttk.Label(
            window,
            text=f"Extracted Objects  ({len(self.extracted_objects)} found)",
            font=("Arial", 16, "bold")
        )
        heading.pack(pady=12)

        # Scrollable area for all extracted object images.
        container = ttk.Frame(window)
        container.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        canvas = tk.Canvas(container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(
            container, orient="vertical", command=canvas.yview
        )
        objects_frame = ttk.Frame(canvas)

        objects_frame.bind(
            "<Configure>",
            lambda _event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas_window = canvas.create_window(
            (0, 0), window=objects_frame, anchor="nw"
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                canvas_window, width=event.width
            )
        )

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Keep PhotoImage references alive for the lifetime of this window.
        window.object_photos = []

        columns = 3
        for index, obj in enumerate(self.extracted_objects, start=1):
            row = (index - 1) // columns
            column = (index - 1) % columns

            card = ttk.LabelFrame(
                objects_frame,
                text=f"Object {index}",
                padding=10
            )
            card.grid(
                row=row, column=column,
                padx=10, pady=10, sticky="nsew"
            )

            object_image = Image.fromarray(obj)
            object_image.thumbnail((220, 220), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(object_image)
            window.object_photos.append(photo)

            image_label = ttk.Label(card, image=photo)
            image_label.pack(padx=5, pady=5)

            ttk.Label(
                card,
                text=f"Object {index}",
                anchor="center"
            ).pack(fill="x")

        for column in range(columns):
            objects_frame.columnconfigure(column, weight=1)

        window.protocol(
            "WM_DELETE_WINDOW",
            lambda: self._close_extracted_window(window)
        )

    def _close_extracted_window(self, window):
        if window.winfo_exists():
            window.destroy()
        self.extracted_window = None

    def save_results(self):
        if self.watershed_result is None:
            messagebox.showwarning(
                "No Results",
                "Please load an image and click Process first."
            )
            return

        folder = filedialog.askdirectory(
            title="Choose a folder to save Watershed results"
        )

        if not folder:
            return

        try:
            write_image(
                os.path.join(folder, "watershed_boundaries.png"),
                self.boundaries_image
            )
            write_image(
                os.path.join(folder, "watershed_colored.png"),
                self.colored_image
            )

            for index, obj in enumerate(self.extracted_objects, start=1):
                write_image(
                    os.path.join(folder, f"object_{index}.png"),
                    obj
                )

            messagebox.showinfo(
                "Saved",
                f"Results were saved successfully in:\n{folder}"
            )
            self.status_label.configure(text="Results saved successfully")

        except Exception as error:
            messagebox.showerror(
                "Save Error",
                f"Could not save the results:\n{error}"
            )