from pathlib import Path

# =============================================================================
# PATHS
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_DIR = PROJECT_ROOT / "data" / "input"

OUTPUT_DIR = PROJECT_ROOT / "data" / "output"

MASK_DIR = OUTPUT_DIR / "masks"

VISUALIZATION_DIR = OUTPUT_DIR / "visualization"

DEBUG_DIR = PROJECT_ROOT / "data" / "debug"

# =============================================================================
# IMAGE PROCESSING
# =============================================================================

GAUSSIAN_KERNEL = (5, 5)
GAUSSIAN_SIGMA = 0

# =============================================================================
# THRESHOLDING
# =============================================================================

USE_OTSU = False

FIXED_THRESHOLD = 160

USE_ADAPTIVE = True

# =============================================================================
# MORPHOLOGY
# =============================================================================

MORPH_KERNEL = (5, 5)

OPEN_ITERATIONS = 0

CLOSE_ITERATIONS = 1

# =============================================================================
# COMPONENT FILTERING
# =============================================================================

MIN_COMPONENT_AREA = 500

# =============================================================================
# CONTOUR FILTERING
# =============================================================================

MIN_CONTOUR_AREA = 800

MAX_CONTOUR_AREA = 9000

MIN_ASPECT_RATIO = 2.5

MAX_ASPECT_RATIO = 8.0

MIN_SOLIDITY = 0.70

# =============================================================================
# DRAWING
# =============================================================================

MASK_COLOR = 255

CONTOUR_COLOR = (0, 255, 0)

CONTOUR_THICKNESS = 2

# =============================================================================
# IMAGE EXTENSIONS
# =============================================================================

IMAGE_EXTENSIONS = (
    "*.jpg",
    "*.jpeg",
    "*.png",
    "*.bmp",
    "*.tif",
    "*.tiff",
    "*.jfif",
    "*.JPG",
    "*.JPEG",
    "*.PNG",
    "*.BMP",
    "*.JFIF",
)

#Measurement
PIXEL_TO_MM = 0.5
TEXT_FONT_SCALE = 0.5
TEXT_THICKNESS = 2
MASK_ALPHA = 0.25