import cv2
import numpy as np
from pathlib import Path

from config import *


# =============================================================================
# DIRECTORY FUNCTIONS
# =============================================================================

def create_directories():
    MASK_DIR.mkdir(parents=True, exist_ok=True)
    VISUALIZATION_DIR.mkdir(parents=True, exist_ok=True)
    DEBUG_DIR.mkdir(parents=True, exist_ok=True)

# =============================================================================
# IMAGE I/O
# =============================================================================

def get_image_paths():
    """Return all supported image paths without duplicates."""

    supported_extensions = {
        ".jpg",
        ".jpeg",
        ".png",
        ".bmp",
        ".tif",
        ".tiff",
        ".jfif",
    }

    image_paths = sorted({
        file.resolve()
        for file in INPUT_DIR.iterdir()
        if file.is_file() and file.suffix.lower() in supported_extensions
    })

    return image_paths


def read_image(image_path):
    """Read image from disk."""
    return cv2.imread(str(image_path))


def save_image(save_path, image):
    """Save image to disk."""
    cv2.imwrite(str(save_path), image)


# =============================================================================
# PREPROCESSING
# =============================================================================

def gaussian_blur(image):
    """Apply Gaussian blur."""
    return cv2.GaussianBlur(
        image,
        GAUSSIAN_KERNEL,
        GAUSSIAN_SIGMA,
    )


def convert_to_gray(image):
    """Convert BGR image to grayscale."""
    return cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )


# =============================================================================
# THRESHOLDING
# =============================================================================
def generate_binary_mask(gray):
    if USE_OTSU:
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    elif USE_ADAPTIVE:
        binary = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            blockSize=31, C=-5
        )
    else:
        _, binary = cv2.threshold(gray, FIXED_THRESHOLD, 255, cv2.THRESH_BINARY)
    return binary

# =============================================================================
# MORPHOLOGY
# =============================================================================

def apply_morphology(binary):
    """Apply opening and closing."""

    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        MORPH_KERNEL,
    )

    binary = cv2.morphologyEx(
        binary,
        cv2.MORPH_OPEN,
        kernel,
        iterations=OPEN_ITERATIONS,
    )

    binary = cv2.morphologyEx(
        binary,
        cv2.MORPH_CLOSE,
        kernel,
        iterations=CLOSE_ITERATIONS,
    )

    return binary

# =============================================================================
# CONNECTED COMPONENT FILTERING
# =============================================================================

def filter_connected_components(binary, debug=True):
    """
    Remove small connected components.
    """

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(binary)

    if debug:
        print(f"\nConnected Components Found: {num_labels - 1}")

    output = np.zeros_like(binary)

    kept = 0
    removed = 0

    for i in range(1, num_labels):

        area = stats[i, cv2.CC_STAT_AREA]

        if area >= MIN_COMPONENT_AREA:
            output[labels == i] = 255
            kept += 1
        else:
            removed += 1

    if debug:
        print(f"Components kept   : {kept}")
        print(f"Components removed: {removed}")

    return output


# =============================================================================
# CONTOUR FILTERING
# =============================================================================

def filter_contours(binary, debug=True):
    """
    Keep only contours satisfying shape constraints and
    compute measurements for each detected baguette.
    """

    contours, _ = cv2.findContours(
        binary,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_NONE,
    )

    if debug:
        print(f"\nContours found: {len(contours)}")

    mask = np.zeros_like(binary)
    kept_objects = []

    for i, contour in enumerate(contours):

        # ---------------------------------------------------------
        # Area
        # ---------------------------------------------------------
        area = cv2.contourArea(contour)

        if area < MIN_CONTOUR_AREA:
            continue

        if area > MAX_CONTOUR_AREA:
            continue

        # ---------------------------------------------------------
        # Minimum Area Rectangle
        # ---------------------------------------------------------
        rect = cv2.minAreaRect(contour)

        (cx, cy), (w, h), angle = rect

        if w > h:
            w, h = h, w

        aspect_ratio = h / max(w, 1)

        # ---------------------------------------------------------
        # Aspect Ratio
        # ---------------------------------------------------------
        if aspect_ratio < MIN_ASPECT_RATIO:
            continue

        if aspect_ratio > MAX_ASPECT_RATIO:
            continue

        # ---------------------------------------------------------
        # Solidity
        # ---------------------------------------------------------
        hull = cv2.convexHull(contour)
        hull_area = cv2.contourArea(hull)

        if hull_area == 0:
            continue

        solidity = area / hull_area

        if solidity < MIN_SOLIDITY:
            continue

        # ---------------------------------------------------------
        # Measurements
        # ---------------------------------------------------------
        length_px = max(w, h)
        width_px = min(w, h)

        length_mm = length_px * PIXEL_TO_MM
        width_mm = width_px * PIXEL_TO_MM

        # ---------------------------------------------------------
        # Filled Mask
        # ---------------------------------------------------------
        cv2.drawContours(
            mask,
            [contour],
            -1,
            MASK_COLOR,
            -1,
        )

        box = cv2.boxPoints(rect)
        box = np.int32(box)

        kept_objects.append(
        {
            "contour": contour,
            "box": box,
            "center": (int(cx), int(cy)),
            "length_px": length_px,
            "width_px": width_px,
            "length_mm": length_mm,
            "width_mm": width_mm,
            "area": area,
            "aspect_ratio": aspect_ratio,
            "solidity": solidity,
        }
    )

    if debug:
        print(
            f"Contour {i}: "
            f"L={length_mm:.1f}mm "
            f"W={width_mm:.1f}mm "
            f"Area={area:.1f} "
            f"Solidity={solidity:.3f} "
            f"-> KEPT"
        )    

    if debug:
        print("\n==============================")
        print(f"Contours found : {len(contours)}")
        print(f"Contours kept  : {len(kept_objects)}")
        print("==============================\n")
    
    return mask, kept_objects

# =============================================================================
# VISUALIZATION
# =============================================================================

def draw_inspection_view(image, kept_objects):
    """
    Draw inspection-style visualization similar to the reference.
    """

    output = image.copy()
    overlay = image.copy()

    # ---------------------------------------------------------
    # Draw semi-transparent masks
    # ---------------------------------------------------------

    overlay = output.copy()

    for obj in kept_objects:

        cv2.drawContours(
            overlay,
            [obj["contour"]],
            -1,
            (180, 255, 180),
           -1,
    )

    output = cv2.addWeighted(
        output,
        0.75,
        overlay,
        0.25,
        0,
    )

    for obj in kept_objects:

        cv2.drawContours(
            output,
            [obj["contour"]],
            -1,
            (0, 220, 0),
            1,
        )

    h, w = output.shape[:2]

    # ---------------------------------------------------------
    # Header
    # ---------------------------------------------------------

    if kept_objects:

        avg_length = sum(o["length_mm"] for o in kept_objects) / len(kept_objects)
        avg_width = sum(o["width_mm"] for o in kept_objects) / len(kept_objects)

        header = (
            f"Detected: {len(kept_objects)}    "
            f"Avg L: {avg_length:.1f} mm    "
            f"Avg W: {avg_width:.1f} mm"
        )

        cv2.putText(
            output,
            header,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )

    # ---------------------------------------------------------
    # Draw every baguette
    # ---------------------------------------------------------

    for idx, obj in enumerate(
        sorted(
            kept_objects,
            key=lambda x: (x["center"][1], x["center"][0])
            ),                 
            start=1
    ):

        cx, cy = obj["center"]

        box = obj["box"]

        xs = box[:, 0]
        ys = box[:, 1]

        top = max(35, ys.min() - 45)
        bottom = min(h - 5, ys.max() + 25)

        # ---------------------------------------------
        # Vertical guide line
        # ---------------------------------------------

        for y in range(top, bottom, 8):
            cv2.line(
                output,
                (cx, y),
                (cx, min(y + 3, bottom)),
                (0, 180, 0),
                1,
                cv2.LINE_AA,
            )

        # ---------------------------------------------
        # Object ID
        # ---------------------------------------------

        id_text = str(idx)

        (tw, th), _ = cv2.getTextSize(
            id_text,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            2,
        )

        cv2.putText(
            output,
            id_text,
            (cx - tw // 2, top - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        # ---------------------------------------------
        # Width indicator (red)
        # ---------------------------------------------

        pts = box.astype(int)

        edges = []

        for i in range(4):

            p1 = pts[i]
            p2 = pts[(i + 1) % 4]

            length = np.linalg.norm(p1 - p2)

            edges.append((length, p1, p2))

        short_edge = min(edges, key=lambda x: x[0])

        _, p1, p2 = short_edge

        cv2.line(
            output,
            tuple(p1),
            tuple(p2),
            (0, 0, 255),
            2,
            cv2.LINE_AA,
        )

        # ---------------------------------------------
        # Measurement text
        # ---------------------------------------------

        text = (
            f"{obj['length_mm']:.0f}"
            f"x"
            f"{obj['width_mm']:.0f}"
        )

        (tw, th), _ = cv2.getTextSize(
            text,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            1,
        )

        text_x = cx - tw // 2
        text_y = bottom + th + 15

        # black outline
        cv2.putText(
            output,
            text,
            (text_x, text_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (0, 0, 0),
            3,
            cv2.LINE_AA,
        )

        # white text
        cv2.putText(
            output,
            text,
            (text_x, text_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )

    return output