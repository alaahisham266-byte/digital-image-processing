import cv2
import numpy as np
from distance_transform import process_image

# Watershed
def apply_watershed(gray_image):

    markers = process_image(gray_image)[-1].copy()
    color_image = cv2.cvtColor(gray_image, cv2.COLOR_GRAY2BGR)
    result = cv2.watershed(color_image, markers)

    return result

# Boundary Detection
def mark_boundaries(gray_image, result):

    output = cv2.cvtColor(gray_image, cv2.COLOR_GRAY2BGR)
    boundaries = result == -1
    # cv2.watershed always marks the outer frame as -1: do not draw it
    boundaries[[0, -1], :] = False
    boundaries[:, [0, -1]] = False
    output[boundaries] = [0, 0, 255]

    return output

# Object Coloring
def color_objects(result):

    output = np.zeros((*result.shape, 3), dtype=np.uint8)
    labels = np.unique(result)
    colors = np.random.randint(0,255,size=(len(labels), 3))

    for i, label in enumerate(labels):
        if label > 1 :
            output[result == label] = colors[i]

    return output        

# Object Extraction
def extract_objects(gray_image, result):

    labels = np.unique(result)
    objects = []

    for label in labels:
        # ignore tiny leftovers (noise) smaller than 50 pixels
        if label > 1 and np.sum(result == label) >= 50:
            mask = (result == label)
            obj = np.zeros_like(gray_image)
            obj[mask] = gray_image[mask]
            objects.append(obj)

    return objects

# Object Counting
def count_objects(objects):      
    return len(objects)


