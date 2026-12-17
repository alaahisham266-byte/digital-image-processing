def rectangle_kernel(size):

    radius = size // 2
    kernel = []

    for y in range(-radius, radius + 1):

        for x in range(-radius, radius + 1):

            kernel.append((x, y))

    return kernel

def ellipse_kernel(size):

    radius = size // 2
    kernel = []

    for y in range(-radius, radius + 1):

        for x in range(-radius, radius + 1):

            if (
                x * x + y * y
                <= radius * radius + 0.5
            ):

                kernel.append((x, y))

    return kernel

def create_kernel(size, shape):

    if shape == "Rectangle":

        return rectangle_kernel(size)

    elif shape == "Ellipse":

        return ellipse_kernel(size)

    else:

        raise ValueError("Invalid kernel shape.")

def erosion(image, kernel):

    height = len(image)
    width = len(image[0])

    result = [
        [0] * width
        for _ in range(height)
    ]

    for y in range(height):

        for x in range(width):

            keep_pixel = True

            for dx, dy in kernel:

                nx = x + dx
                ny = y + dy

                # Pixels outside the image are ignored (same as OpenCV),
                # so objects touching the border are not eaten away
                if (
                    nx < 0 or nx >= width or
                    ny < 0 or ny >= height
                ):

                    continue

                if image[ny][nx] == 0:

                    keep_pixel = False
                    break

            if keep_pixel:
                result[y][x] = 255

    return result

def dilation(image, kernel):

    height = len(image)
    width = len(image[0])

    result = [
        [0] * width
        for _ in range(height)
    ]

    for y in range(height):

        for x in range(width):

            found_white = False

            for dx, dy in kernel:

                nx = x + dx
                ny = y + dy

                if (
                    0 <= nx < width and
                    0 <= ny < height
                ):

                    if image[ny][nx] == 255:

                        found_white = True
                        break

            if found_white:
                result[y][x] = 255

    return result
