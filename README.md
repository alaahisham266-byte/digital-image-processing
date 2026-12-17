# Digital Image Processing Project

An image-processing pipeline with a desktop GUI (Python + Tkinter). The program takes a grayscale image, adds salt & pepper noise, removes it, converts the result to a binary image, cleans it with morphology, separates touching objects with the Distance Transform and the Watershed algorithm, then counts and measures every object. The quality of the denoising is measured with MSE and PSNR.

Everything is in one window with 7 tabs. Each tab does one stage and can pass its result to the next tab.

## Team

1. سلمى صلاح محمد محمد صادق الأسطى
2. شهد ياسر عبده محمد الشناوي
3. شروق حسام نجيب محمد
4. باسنت صالح محمد محمد
5. سارة سامي غريب
6. عائشة خالد محمود حسن
7. آلاء هشام عبد الفتاح إسماعيل
8. شروق خالد سعد الرداد
9. منة الله هاني عبد السلام
10. شهد حامد سعد حامد

## Libraries used

| Library | Used for |
|---|---|
| `tkinter` / `ttk` | The whole GUI (comes with Python) |
| `numpy` | Array operations on images |
| `opencv-python` (`cv2`) | Reading/writing images, median blur, thresholding helpers, distance transform, connected components, watershed |
| `Pillow` (`PIL`) | Showing images in Tkinter (`ImageTk`) and reading formats OpenCV can't |
| `matplotlib` | Only in the stand-alone demo inside `median_filter.py` |
| `csv`, `random`, `math`, `pathlib`, `unittest` | Python standard library |

Some algorithms are written by hand (not taken from OpenCV): the salt & pepper noise and the PGM reader/writer (`noisee.py`), Erosion / Dilation / Opening / Closing (`morphology.py`, `opening_closing.py`), Otsu threshold and Gaussian kernel (`preprocessing_tab.py`), and MSE / PSNR (`metrics.py`).

## How to run

1. Install Python 3.10 or newer.
2. Install the libraries:
   ```bash
   pip install -r requirements.txt
   ```
   On Linux, Tkinter is a separate package: `sudo apt install python3-tk`.
3. Start the program **from inside the project folder**:
   ```bash
   cd DIP_project
   python main.py
   ```

### Using the program

1. **Noise & Median** – click *Choose Image*. Noise generation reads **ASCII PGM (P2)** files only, so use `images/photo2.pgm`. Choose the noise level (0, 2, 5, 10 %) and the kernel size (3, 5, 7), then *Apply Median Filter*.
2. **Preprocessing** – click *Use previous tab result*, choose the method (Manual, Otsu, Adaptive Mean, Adaptive Gaussian), then *Process Image*.
3. **Morphology** – *Use previous tab result*, choose the operation, kernel shape, size and iterations, then *Process Image*. This tab is optional.
4. **Distance Transform** – *Use previous tab result*, then *Process* to build the markers.
5. **Watershed** – *Use previous tab result*, then *Process*. Use *View Extracted Objects* to see each object.
6. **Object Analysis & Summary** – click *Analyze Objects*. You can export the objects table and the summary as CSV.
7. **Comparison (MSE & PSNR)** – click *Calculate MSE & PSNR*. You can export the report as TXT or CSV.

The button **Use previous tab result** (top-left) sends the output of the previous tab into the current one. Every tab also has its own *Load* and *Save* buttons if you want to start from a saved image.

## Project structure

```
DIP_project/
├── main.py                    # Main window, connects all tabs
├── gui.py                     # Tab 1-2: noise + median filter GUI
├── noisee.py                  # Salt & pepper noise, PGM read/write
├── median_filter.py           # Median filter (3x3, 5x5, 7x7)
├── preprocessing_tab.py       # Tab 3: grayscale + thresholding GUI
├── background.py              # Gradient background removal
├── binary_cleanup.py          # Cleaning of the thresholded image
├── tab4.py, morphology_tab.py # Tab 4: morphology GUI
├── morphology.py              # Erosion / Dilation (manual implementation)
├── opening_closing.py         # Opening / Closing
├── distance_transform.py      # Distance transform, sure fg/bg, markers
├── distance_transform_tab.py  # Tab 5 GUI
├── watershed_processing.py    # Watershed, boundaries, coloring, extraction
├── watershed_processing_tab.py# Tab 6 GUI
├── object_analysis.py         # Tab 7: object table + summary
├── metrics.py                 # MSE and PSNR
├── comparison_tab.py          # MSE / PSNR GUI
├── test_object_analysis.py    # Unit tests
├── test_watershed.py          # Watershed test script
├── images/                    # Input image (photo2.pgm)
└── results/                   # Sample outputs of every stage
```

## Main algorithms

- **Salt & Pepper noise** – a chosen percentage of pixels is set randomly to 0 or 255 (fixed seed 42, so results repeat).
- **Median filter** – replaces each pixel with the median of its k×k neighborhood.
- **Thresholding** – Manual, Otsu, Adaptive Mean and Adaptive Gaussian, followed by `clean_binary` (closing, hole filling, opening, removal of blobs smaller than 50 px).
- **Morphology** – Erosion, Dilation, Opening and Closing with a rectangle or ellipse kernel.
- **Distance Transform** – Euclidean distance of every object pixel to the background; the sure foreground is 40 % of the maximum distance, the sure background is a dilation of the mask, and the area in between is the unknown region.
- **Watershed** – `cv2.watershed` on the markers; regions smaller than 50 pixels are ignored.
- **Object analysis** – for each region: position (x, y), width, height and area; summary of count, total, average, largest and smallest area.
- **MSE / PSNR** – `MSE = mean((ref - img)²)`, `PSNR = 10·log10(255² / MSE)`.

## Sample results

The `results/` folder contains the output of each stage for `photo2.pgm`:

| Folder | Content |
|---|---|
| `results/noisy/` | Noisy images (0, 2, 5, 10 %) |
| `results/filtered/` | Median-filtered image |
| `results/member4/` | Erosion, Dilation |
| `results/member5/` | Opening, Closing |
| `results/member6/` | Watershed markers |
| `results/member7/` | Watershed boundaries, colored regions, extracted objects |
| `results/comparison_metrics.*` | MSE / PSNR report (5 % noise, 3×3 median: MSE 24.967, PSNR 34.16 dB) |

## Tests

```bash
python -m unittest test_object_analysis
```
