# XIS Baguette Detection and Measurement

An OpenCV-based computer vision pipeline for automatic baguette segmentation, mask generation, dimensional measurement, and inspection visualization.

---

## Project Overview

This project detects baguettes from grayscale industrial images, generates segmentation masks, measures their physical dimensions, and produces an inspection-style visualization similar to production quality control systems.

The pipeline is designed to process conveyor images containing multiple baguettes while providing measurement information for each detected object.

---

## Features

- Automatic baguette detection
- Binary mask generation
- Contour-based segmentation
- Physical dimension measurement
- Length and width estimation
- Object indexing
- Inspection visualization
- Image processing support
- Video processing support
- Summary statistics generation

---

## Pipeline

1. Read input image
2. Convert to grayscale
3. Generate binary mask using Otsu thresholding
4. Apply morphological filtering
5. Remove small connected components
6. Extract contours
7. Filter valid baguette contours
8. Measure object dimensions
9. Generate inspection visualization
10. Save masks and output images

---

## Project Structure

```
XIS_Baguette_Mask_Generation_2026-07_INT/

├── data/
│   ├── input/
│   ├── output/
│   └── debug/
│
├── src/
│   ├── config.py
│   ├── generate_masks.py
│   ├── process_video.py
│   └── utils.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Installation

Clone the repository

```bash
git clone <repository_url>
cd XIS_Baguette_Detection_And Measurement_2026-07_INT
```

Create a virtual environment

```bash
python -m venv .venv
```

Activate the environment

### Windows

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## Usage

### Image Processing

Place the input images inside

```text
data/input/
```

Run

```bash
python src/generate_masks.py
```

### Video Processing

Place the input video inside

```text
data/input/
```

Run

```bash
python src/process_video.py
```

Generated outputs will be saved in

```text
data/output/
```

Debug images (for image processing) will be stored in

```text
data/debug/
```
---

## Measurement

The pipeline measures each detected baguette using the minimum area bounding rectangle.

Measurements include:

- Length
- Width

Physical dimensions are computed using the configured pixel-to-millimeter conversion factor.

---

## Inspection Visualization

The generated inspection view includes:

- Segmentation mask overlay
- Object ID
- Vertical guide line
- Width indicator
- Length × Width measurement
- Total detected objects
- Average object length
- Average object width

---

## Configuration

Pipeline parameters can be modified from

```
src/config.py
```

Including:

- Thresholding parameters
- Morphological operations
- Minimum contour area
- Maximum contour area
- Aspect ratio limits
- Solidity threshold
- Pixel-to-millimeter conversion

---

## Output

For every processed image, the pipeline generates:

- Binary mask
- Debug images
- Inspection visualization
- Detection statistics

---

## Technologies Used

- Python
- OpenCV
- NumPy

---

## Processed Video

The processed demonstration video is available at the following Google Drive link:
**Google Drive:**  
https://drive.google.com/drive/folders/1gYDdpW-io3GZhSz7Y-XVBGe3X_23m0vQ?usp=sharing



> **Note:** The processed video is approximately **506 MB**, therefore it is hosted on Google Drive instead of being included directly in the repository.

---

## Future Improvements

- Real-time webcam support
- RTSP/IP camera support
- Conveyor speed estimation
- Quality classification
- Defect detection
- Automatic calibration
- Performance optimization

---
