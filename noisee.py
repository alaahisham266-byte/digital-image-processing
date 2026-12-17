
from pathlib import Path
from typing import Iterable, Optional
import random


def read_pgm(image_path: Path):
    """Read an ASCII PGM (P2) grayscale image."""

    with open(image_path, "r", encoding="ascii") as file:
        tokens = []

        for line in file:
            line = line.split("#")[0]
            tokens.extend(line.split())

    if len(tokens) < 4 or tokens[0] != "P2":
        raise ValueError("Only ASCII PGM (P2) images are supported.")

    width = int(tokens[1])
    height = int(tokens[2])
    max_value = int(tokens[3])

    if width <= 0 or height <= 0:
        raise ValueError("Invalid image dimensions.")

    if not 1 <= max_value <= 65535:
        raise ValueError("Invalid maximum pixel value.")

    pixels = [int(value) for value in tokens[4:]]

    if len(pixels) != width * height:
        raise ValueError("Incorrect number of pixel values.")

    if any(pixel < 0 or pixel > max_value for pixel in pixels):
        raise ValueError("Pixel value is outside the allowed range.")

    return pixels, width, height, max_value


def save_pgm(image, width, height, max_value, output_path):
    """Save an image as ASCII PGM (P2)."""

    with open(output_path, "w", encoding="ascii") as file:
        file.write("P2\n")
        file.write(f"{width} {height}\n")
        file.write(f"{max_value}\n")

        for y in range(height):
            start = y * width
            row = image[start:start + width]
            file.write(" ".join(map(str, row)) + "\n")


def add_salt_pepper_noise(
    image: list,
    amount: float = 0.05,
    salt_vs_pepper: float = 0.5,
    seed: Optional[int] = 42,
    max_value: int = 255,
) -> list:

    if not 0.0 <= amount <= 1.0:
        raise ValueError("amount must be between 0.0 and 1.0.")

    if not 0.0 <= salt_vs_pepper <= 1.0:
        raise ValueError("salt_vs_pepper must be between 0.0 and 1.0.")

    noisy = image.copy()

    total_pixels = len(image)
    number_of_noisy_pixels = int(round(amount * total_pixels))

    if number_of_noisy_pixels == 0:
        return noisy

    rng = random.Random(seed)

    selected = rng.sample(
        range(total_pixels),
        number_of_noisy_pixels
    )

    number_of_salt = int(
        round(number_of_noisy_pixels * salt_vs_pepper)
    )

    salt_indices = selected[:number_of_salt]
    pepper_indices = selected[number_of_salt:]

    for index in salt_indices:
        noisy[index] = max_value

    for index in pepper_indices:
        noisy[index] = 0

    return noisy


def process_image(
    image_path: str,
    output_dir: str = "results/noisy",
    noise_levels: Iterable[float] = (0.02, 0.05, 0.10),
) -> list:

    image_path = Path(image_path)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    image, width, height, max_value = read_pgm(image_path)

    saved_files = []

    for level in noise_levels:

        noisy = add_salt_pepper_noise(
            image,
            amount=level,
            seed=42,
            max_value=max_value
        )

        percentage = int(round(level * 100))

        output_path = output_dir / (
            f"{image_path.stem}_noise_{percentage}pct.pgm"
        )

        save_pgm(
            noisy,
            width,
            height,
            max_value,
            output_path
        )

        saved_files.append(output_path)

        print(f"Saved: {output_path}")

    return saved_files


if __name__ == "__main__":

    image_folder = Path("images")

    image_paths = [
        path for path in image_folder.iterdir()
        if path.is_file() and path.suffix.lower() == ".pgm"
    ] if image_folder.exists() else []

    if not image_paths:
        print("No PGM images found. Add P2 images to the 'images' folder.")

    else:
        for path in image_paths:
            process_image(path)
