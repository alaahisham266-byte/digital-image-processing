import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import math
from morphology import create_kernel, erosion, dilation
from opening_closing import opening, closing
from image_io import FILE_TYPES, read_gray

class MorphologyTab:

    def __init__(self, parent, operations, title):

        self.parent = parent
        self.operations = operations

        self.original = None
        self.root_input = None
        self.result = None

        self.original_photo = None
        self.result_photo = None

        self.frame = ttk.Frame(parent)
        self.frame.pack(fill="both", expand=True)

        self.create_gui(title)

    # ---------------- GUI ----------------

    def create_gui(self, title):

        ttk.Label(
            self.frame,
            text=title,
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        buttons = ttk.Frame(self.frame)
        buttons.pack(pady=10)

        ttk.Button(
            buttons,
            text="Load Binary Image",
            command=self.load_image
        ).grid(row=0, column=0, padx=5)

        ttk.Button(
            buttons,
            text="Process Image",
            command=self.process
        ).grid(row=0, column=1, padx=5)

        ttk.Button(
            buttons,
            text="Save Result",
            command=self.save_result
        ).grid(row=0, column=2, padx=5)

        ttk.Button(
            buttons,
            text="Use Result as Input",
            command=self.use_result_as_input
        ).grid(row=0, column=3, padx=5)

        settings = ttk.LabelFrame(
            self.frame,
            text="Morphological Settings",
            padding=10
        )
        settings.pack(fill="x", padx=15, pady=10)

        ttk.Label(settings, text="Operation:").grid(
            row=0, column=0, padx=5, pady=5
        )

        self.operation = tk.StringVar(
            value=self.operations[0]
        )

        operation_box = ttk.Combobox(
            settings,
            textvariable=self.operation,
            values=self.operations,
            state="readonly",
            width=18
        )
        operation_box.grid(row=0, column=1, padx=5)
        operation_box.bind("<<ComboboxSelected>>", self.auto_process)

        ttk.Label(settings, text="Kernel Shape:").grid(
            row=1, column=0, padx=5, pady=5
        )

        self.shape = tk.StringVar(value="Rectangle")

        shape_box = ttk.Combobox(
            settings,
            textvariable=self.shape,
            values=["Rectangle", "Ellipse"],
            state="readonly",
            width=18
        )
        shape_box.grid(row=1, column=1, padx=5)
        shape_box.bind("<<ComboboxSelected>>", self.auto_process)

        ttk.Label(settings, text="Kernel Size:").grid(
            row=2, column=0, padx=5, pady=5
        )

        self.kernel_size = tk.IntVar(value=3)

        tk.Scale(
            settings,
            from_=3,
            to=21,
            resolution=2,
            orient="horizontal",
            variable=self.kernel_size,
            length=220
        ).grid(row=2, column=1)

        ttk.Label(settings, text="Iterations:").grid(
            row=3, column=0, padx=5, pady=5
        )

        self.iterations = tk.IntVar(value=1)

        tk.Spinbox(
            settings,
            from_=1,
            to=10,
            textvariable=self.iterations,
            width=8
        ).grid(row=3, column=1, sticky="w")

        images = ttk.Frame(self.frame)
        images.pack(fill="both", expand=True, padx=10)

        self.input_label = self.create_panel(
            images, "Input Binary Image", 0
        )

        self.output_label = self.create_panel(
            images, "Processed Image", 1
        )

        self.status = ttk.Label(self.frame, text="Ready")
        self.status.pack(pady=10)

    # ---------------- Image Panels ----------------

    def create_panel(self, parent, title, column):

        panel = ttk.LabelFrame(
            parent,
            text=title,
            padding=5
        )

        panel.grid(
            row=0,
            column=column,
            padx=10,
            sticky="nsew"
        )

        parent.columnconfigure(column, weight=1)

        label = ttk.Label(
            panel,
            text="No Image",
            anchor="center"
        )

        label.pack(fill="both", expand=True)

        return label

    def clear_panel(self, label):

        label.config(image="", text="No Image")
        label.image = None

    # ---------------- Load Image ----------------

    def load_image(self):

        path = filedialog.askopenfilename(filetypes=FILE_TYPES)

        if not path:
            return

        try:
            self.set_image(read_gray(path).tolist())

        except (tk.TclError, ValueError, OSError) as error:
            messagebox.showerror("Image Error", str(error))

    def set_image(self, pixels, chained=False):
        """Accept a 2D list; anything >= 128 is white."""
        image = [[255 if v >= 128 else 0 for v in row] for row in pixels]
        if not chained:
            # the image this chain of operations started from
            self.root_input = image

        self.original = image
        self.original_photo = self.make_photo(image)
        self.result = None
        self.result_photo = None

        self.display_photo(self.original_photo, self.input_label)
        self.clear_panel(self.output_label)

        self.status.config(
            text=f"Image loaded: {len(image[0])} x {len(image)}"
        )

    def use_result_as_input(self):
        """Chain operations: e.g. Erosion first, then Dilation on its result."""
        if self.result is None:
            messagebox.showwarning("Warning", "Process the image first.")
            return
        self.set_image(self.result, chained=True)

    # ---------------- Process ----------------

    def auto_process(self, event=None):
        """Re-run when the operation / shape changes (only if an image is loaded)."""
        if self.original is not None:
            self.process()

    def process(self):

        if self.original is None:
            messagebox.showwarning(
                "Warning",
                "Load a binary image first."
            )
            return

        try:

            size = int(self.kernel_size.get())
            iterations = int(self.iterations.get())

            if size < 3 or size % 2 == 0:
                raise ValueError("Kernel size must be odd and >= 3.")

            if iterations < 1 or iterations > 10:
                raise ValueError("Iterations must be between 1 and 10.")

            kernel = create_kernel(size, self.shape.get())

            current = [row.copy() for row in self.original]

            operation = self.operation.get()

            if operation == "Erosion":
                for _ in range(iterations):
                    current = erosion(current, kernel)

            elif operation == "Dilation":
                for _ in range(iterations):
                    current = dilation(current, kernel)

            elif operation == "Opening":
                current = opening(current, kernel, iterations)

            elif operation == "Closing":
                current = closing(current, kernel, iterations)

            self.result = current
            self.result_photo = self.make_photo(self.result)

            self.display_photo(
                self.result_photo,
                self.output_label
            )

            self.status.config(
                text=(
                    f"{operation} completed | "
                    f"{self.shape.get()} | "
                    f"{size}x{size} | "
                    f"Iterations: {iterations}"
                )
            )

        except (ValueError, tk.TclError) as error:

            messagebox.showerror(
                "Processing Error",
                str(error)
            )

    # ---------------- Create Photo ----------------

    def make_photo(self, pixels):

        height = len(pixels)
        width = len(pixels[0])

        photo = tk.PhotoImage(width=width, height=height)

        for y, row in enumerate(pixels):

            colors = []

            for value in row:
                colors.append(
                    "#ffffff" if value == 255 else "#000000"
                )

            photo.put(
                "{" + " ".join(colors) + "}",
                to=(0, y)
            )

        return photo

    # ---------------- Display Photo ----------------

    def display_photo(self, photo, label):

        max_width = 550
        max_height = 450

        width = photo.width()
        height = photo.height()

        scale = max(
            1,
            math.ceil(width / max_width),
            math.ceil(height / max_height)
        )

        if scale > 1:
            preview = photo.subsample(scale, scale)
        else:
            preview = photo

        label.config(image=preview, text="")
        label.image = preview

    # ---------------- Save Result ----------------

    def save_result(self):

        if self.result_photo is None:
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

            self.result_photo.write(path, format="PPM")

            messagebox.showinfo(
                "Saved",
                "Image saved successfully!"
            )

        except tk.TclError as error:

            messagebox.showerror("Save Error", str(error))


