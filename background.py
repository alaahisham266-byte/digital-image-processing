"""Remove a gradient background before thresholding."""
import numpy as np


def remove_background(gray, border=10):
    """
    Fit a plane to the border pixels (assumed to be background), then return
    |image - plane|: background becomes dark, objects (light or dark) become bright.
    Objects must not touch the image border.
    """
    image = np.asarray(gray, dtype=np.float64)
    height, width = image.shape
    mask = np.zeros(image.shape, dtype=bool)
    mask[:border] = mask[-border:] = True
    mask[:, :border] = mask[:, -border:] = True
    y, x = np.mgrid[0:height, 0:width]
    A = np.c_[x[mask], y[mask], np.ones(mask.sum())]
    a, b, c = np.linalg.lstsq(A, image[mask], rcond=None)[0]
    return np.clip(np.abs(image - (a * x + b * y + c)), 0, 255).astype(np.uint8)
