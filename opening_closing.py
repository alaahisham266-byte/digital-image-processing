from morphology import create_kernel, erosion, dilation


def to_binary(image):
    binary_image = []
    for row in image:
        binary_row = []
        for pixel in row:
            if pixel >= 128:
                binary_row.append(255)
            else:
                binary_row.append(0)
        binary_image.append(binary_row)
    return binary_image


def opening(image, kernel, iterations=1):
    # Opening = Erosion (n times) followed by Dilation (n times).
    result = [row.copy() for row in image]
    for _ in range(iterations):
        result = erosion(result, kernel)
    for _ in range(iterations):
        result = dilation(result, kernel)
    return result


def closing(image, kernel, iterations=1):
    # Closing = Dilation (n times) followed by Erosion (n times).
    result = [row.copy() for row in image]
    for _ in range(iterations):
        result = dilation(result, kernel)
    for _ in range(iterations):
        result = erosion(result, kernel)
    return result


def process_image(image, operation, size=3, shape="Rectangle", iterations=1):
    if not image or not image[0]:
        raise ValueError("The input image is empty.")
    if iterations < 1 or iterations > 10:
        raise ValueError("Iterations must be between 1 and 10.")
    binary_image = to_binary(image)
    kernel = create_kernel(size, shape)
    if operation == "Opening":
        return opening(binary_image, kernel, iterations)
    elif operation == "Closing":
        return closing(binary_image, kernel, iterations)
    else:
        raise ValueError("Invalid operation. Choose Opening or Closing.")