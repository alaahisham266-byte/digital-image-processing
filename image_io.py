"""Shared image loading: every tab uses it (any format, Arabic paths too)."""
import cv2
import numpy as np
from PIL import Image

FILE_TYPES = [
    ("Images", "*.png *.jpg *.jpeg *.jfif *.bmp *.tif *.tiff *.gif *.webp *.pbm *.pgm *.ppm"),
    ("All files", "*.*"),
]


def read_color(path):
    """Return a BGR image."""
    data = np.fromfile(path, dtype=np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None
    if image is None:
        try:
            with Image.open(path) as picture:
                image = cv2.cvtColor(np.array(picture.convert("RGB")), cv2.COLOR_RGB2BGR)
        except OSError:
            raise ValueError(f"Cannot read image: {path}") from None
    return image


def read_gray(path):
    return cv2.cvtColor(read_color(path), cv2.COLOR_BGR2GRAY)


def write_image(path, image):
    ok, buffer = cv2.imencode("." + str(path).rsplit(".", 1)[-1], image)
    if not ok:
        raise OSError(f"Cannot save image: {path}")
    buffer.tofile(str(path))
