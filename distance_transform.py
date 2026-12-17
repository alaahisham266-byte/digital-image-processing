
import cv2
import numpy as np


# Extract internal objects from both polarities
def extract_objects_from_both_polarities(input_image):

    # White regions
    white_mask = np.where(
        input_image >= 128, 255, 0
    ).astype(np.uint8)

    # Black regions
    black_mask = cv2.bitwise_not(white_mask)

    combined_mask = np.zeros_like(input_image, dtype=np.uint8)

    # Process both masks
    for mask in [white_mask, black_mask]:

        num_labels, labels, stats, centroids = (
            cv2.connectedComponentsWithStats(mask, 8)
        )

        for i in range(1, num_labels):

            x, y, w, h, area = stats[i]

            # Ignore components touching image borders
            touches_border = (
                x == 0 or
                y == 0 or
                x + w >= input_image.shape[1] or
                y + h >= input_image.shape[0]
            )

            if not touches_border:
                combined_mask[labels == i] = 255

    return combined_mask


# Calculate Distance Transform
def calculate_distance_transform(binary_image):

    distance_map = cv2.distanceTransform(
        binary_image,
        cv2.DIST_L2,
        5
    )

    return distance_map


# Calculate Sure Foreground
def calculate_sure_foreground(distance_map):

    threshold_value, sure_foreground = cv2.threshold(
        distance_map,
        0.4 * distance_map.max(),
        255,
        cv2.THRESH_BINARY
    )

    sure_foreground = sure_foreground.astype(np.uint8)

    # A small object must not disappear: give every object at least one marker
    objects = (distance_map > 0).astype(np.uint8)
    count, labels = cv2.connectedComponents(objects)

    for label in range(1, count):
        region = labels == label

        if not sure_foreground[region].any():
            peak = distance_map[region].max()
            sure_foreground[region & (distance_map >= 0.7 * peak)] = 255

    return sure_foreground


# Calculate Sure Background
def calculate_sure_background(binary_image):

    kernel = np.ones((3, 3), np.uint8)

    sure_background = cv2.dilate(
        binary_image,
        kernel,
        iterations=3
    )

    return sure_background


# Calculate Unknown Region
def calculate_unknown_region(sure_background, sure_foreground):

    unknown = cv2.subtract(
        sure_background,
        sure_foreground
    )

    return unknown


# Create Markers
def create_markers(sure_foreground, unknown):

    num_labels, markers = cv2.connectedComponents(
        sure_foreground
    )

    markers = markers + 1

    markers[unknown == 255] = 0

    return markers.astype(np.int32)


# Run all processing functions
def process_image(input_image):

    # Extract black and white objects
    binary_image = extract_objects_from_both_polarities(
        input_image
    )

    distance_map = calculate_distance_transform(
        binary_image
    )

    sure_foreground = calculate_sure_foreground(
        distance_map
    )

    sure_background = calculate_sure_background(
        binary_image
    )

    unknown = calculate_unknown_region(
        sure_background,
        sure_foreground
    )

    markers = create_markers(
        sure_foreground,
        unknown
    )

    return (
        distance_map,
        sure_foreground,
        sure_background,
        unknown,
        markers
    )
