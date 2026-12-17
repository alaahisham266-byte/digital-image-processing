"""Make any thresholding result usable by the next tabs.

Otsu gives objects cut by dark stripes; Adaptive Mean / Gaussian give only the
outlines of the objects plus thin stripes all over the background. This step
turns all of them into solid objects on a clean background.
"""
import cv2
import numpy as np


def _fill_holes(mask):
    """Fill every black region that is not connected to the image border."""
    padded = cv2.copyMakeBorder(mask, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    flood = padded.copy()
    h, w = flood.shape
    cv2.floodFill(flood, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 255)
    holes = cv2.bitwise_not(flood)
    return (padded | holes)[1:-1, 1:-1]


def suppress_stripes(gray, size=5):
    """
    Remove thin lines (hatching, scratches) from a grayscale image before
    thresholding, without changing the shape of the objects:
      closing -> fills dark stripes that cut through a bright object
      opening -> removes faint bright stripes lying on the dark background
    Both use a window wider than the stripes, so Otsu / Manual / Adaptive
    all see solid objects.
    """
    gray = np.asarray(gray, dtype=np.uint8)
    window = 2 * max(3, int(size)) - 1
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (window, window))
    gray = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
    return cv2.morphologyEx(gray, cv2.MORPH_OPEN, kernel)


def clean_binary(binary, size=5, min_area=50):
    """
    binary   : 2D array of 0/255 (objects white)
    size     : stripe width to ignore, in pixels (odd number, 3-15)
    min_area : smaller white blobs are removed

    1. closing + fill holes -> outlines (adaptive result) become solid objects
    2. opening      -> removes thin leftovers
    3. area filter  -> removes tiny blobs
    (call suppress_stripes() on the grayscale image BEFORE thresholding)
    """
    mask = (np.asarray(binary) > 127).astype(np.uint8) * 255

    # Objects must be white: if most of the border is white (adaptive methods give a
    # white background with black outlines), work on the negative
    border = np.concatenate([mask[0], mask[-1], mask[:, 0], mask[:, -1]])
    inverted = border.mean() > 127
    if inverted:
        mask = cv2.bitwise_not(mask)

    size = max(3, int(size) | 1)
    big = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size + 2, size + 2))

    tiny = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))

    # seal small cracks, then fill the outlines (adaptive result) -> solid objects
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, tiny)
    mask = _fill_holes(mask)
    # remove thin leftovers (stripe pieces, spurs)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, big)

    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    for i in range(1, count):
        if stats[i, cv2.CC_STAT_AREA] < min_area:
            mask[labels == i] = 0

    # always return white objects on a black background, like Otsu does
    return mask
