import cv2
import matplotlib.pyplot as plt
from noisee import process_image


def apply_median_filter(image, kernel_size):
    """Apply Median Filter with kernel size 3, 5, or 7."""
    if image is None:
        raise ValueError("Image not found!")

    if kernel_size not in [3, 5, 7]:
        raise ValueError("Kernel size must be 3, 5, or 7")

    return cv2.medianBlur(image, kernel_size)


def main():
    kernel_size = 3
    noisy_files = process_image("images/photo2.pgm")

    # Handle single path or list/iterable of paths
    if isinstance(noisy_files, (str, bytes)):
        noisy_files = [noisy_files]

    for image_path in noisy_files:
        noisy_image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
        filtered_image = apply_median_filter(noisy_image, kernel_size)

        plt.figure(figsize=(10, 5))

        plt.subplot(1, 2, 1)
        plt.imshow(noisy_image, cmap="gray")
        plt.title("Noisy Image")
        plt.axis("off")

        plt.subplot(1, 2, 2)
        plt.imshow(filtered_image, cmap="gray")
        plt.title(f"Median Filtered ({kernel_size}x{kernel_size})")
        plt.axis("off")

        plt.tight_layout()
        plt.show()


if __name__ == "__main__":
    main()