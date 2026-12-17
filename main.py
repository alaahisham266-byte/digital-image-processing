# member 8
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

import numpy as np

from gui import NoiseMedianTab
from preprocessing_tab import Preprocessing
from tab4 import Tab4
from distance_transform_tab import DistanceTransformTab
from watershed_processing_tab import WatershedProcessingTab
from object_analysis import create_analysis_tab
from comparison_tab import ComparisonTab

try:
    from image_io import read_gray
except ImportError:
    read_gray = None

root = tk.Tk()
root.title("Image Processing Project")
root.geometry("1300x850")

# Button that passes the previous tab's result to the current tab
top_bar = ttk.Frame(root, padding=6)
top_bar.pack(fill="x")

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)

titles = [
    "Noise & Median",
    " Preprocessing",
    "Morphology",
    "Distance Transform",
    "Watershed",
]
frames = []

for title in titles:
    frame = ttk.Frame(notebook)
    notebook.add(frame, text=title)
    frames.append(frame)

tab1 = NoiseMedianTab(frames[0])
tab3 = Preprocessing(frames[1])
tab4 = Tab4(frames[2])
tab6 = DistanceTransformTab(frames[3])
tab7 = WatershedProcessingTab(frames[4])
tab7.pack(fill="both", expand=True)


analysis_tab = create_analysis_tab(notebook, tab7)
notebook.add(analysis_tab, text="Object Analysis & Summary")


def _get_reference_image():
    image_path = getattr(tab1, "image_path", None)
    if image_path and callable(read_gray):
        try:
            return read_gray(image_path)
        except Exception:
            pass
    return getattr(tab1, "original", None)


def _get_processed_image():
    return getattr(tab1, "filtered", None)


def _get_comparison_info():
    parts = []
    image_path = getattr(tab1, "image_path", None)
    if image_path:
        parts.append(Path(str(image_path)).name)
    else:
        parts.append("Tab 1-2 Image")
    parts.append("Median Filter")
    return " | ".join(parts)


# Tab 7: Image Quality Comparison (MSE & PSNR)
comparison_tab = ComparisonTab(
    notebook,
    get_reference=_get_reference_image,
    get_processed=_get_processed_image,
    get_info=_get_comparison_info,
)
notebook.add(comparison_tab, text="Comparison (MSE & PSNR)")


def require(value, message):
    if value is None:
        raise ValueError(message)
    return value


def use_previous_result():
    index = notebook.index("current")

    try:
        if index == 1:
            tab3.set_image(require(tab1.filtered, "Apply the median filter first."))

        elif index == 2:
            tab4.set_image(require(tab3.binary, "Process tab 3 first."))

        elif index == 3:
            # Morphology (tab 4) is optional: use its result only if it was made from the current binary image
            binary = require(tab3.binary, "Process tab 3 first.")
            from_tab4 = tab4.result is not None and tab4.root_input == binary
            tab6.set_image(np.array(tab4.result if from_tab4 else binary, dtype=np.uint8))

        elif index == 4:
            # Watershed needs the binary image that the distance tab used, not the markers picture
            image = require(tab6.original, "Load an image in the Distance Transform tab first.")
            tab7.set_image(image, "result from the previous tabs")

        elif index == 5:
            messagebox.showinfo(
                "Object Analysis",
                "The analysis tab reads the Watershed result automatically. "
                "Click Analyze Objects to continue."
            )

        elif index == 6:
            comparison_tab.calculate_metrics()

        else:
            raise ValueError("This is the first tab: choose an image.")

    except ValueError as error:
        messagebox.showwarning("Warning", str(error))


ttk.Button(
    top_bar,
    text="Use previous tab result",
    command=use_previous_result
).pack(side="left")

root.mainloop()