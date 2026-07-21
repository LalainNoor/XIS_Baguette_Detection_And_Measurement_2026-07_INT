from pathlib import Path

from utils import (
    create_directories,
    get_image_paths,
    read_image,
    save_image,
    gaussian_blur,
    convert_to_gray,
    generate_binary_mask,
    apply_morphology,
    filter_connected_components,
    filter_contours,
    draw_inspection_view,
)

from config import (
    INPUT_DIR,
    DEBUG_DIR,
    MASK_DIR,
    VISUALIZATION_DIR,
)


def process_image(image_path):
    """
    Process a single image and save outputs.
    """

    image = read_image(image_path)

    if image is None:
        print(f"Could not read: {image_path.name}")
        return

    # Image name (used for saving debug images)
    stem = Path(image_path).stem

    # -------------------------------------------------------------------------
    # Preprocessing
    # -------------------------------------------------------------------------

    blurred = gaussian_blur(image)

    gray = convert_to_gray(blurred)

    save_image(
        DEBUG_DIR / f"{stem}_gray.png",
        gray,
    )

    # -------------------------------------------------------------------------
    # Thresholding
    # -------------------------------------------------------------------------

    binary = generate_binary_mask(gray)

    save_image(
        DEBUG_DIR / f"{stem}_binary.png",
        binary,
    )

    # -------------------------------------------------------------------------
    # Morphology
    # -------------------------------------------------------------------------

    binary = apply_morphology(binary)

    save_image(
        DEBUG_DIR / f"{stem}_morphology.png",
        binary,
    )      

    # -------------------------------------------------------------------------
    # Connected Components
    # -------------------------------------------------------------------------

    binary = filter_connected_components(binary)

    save_image(
        DEBUG_DIR / f"{stem}_components.png",
        binary,
    )

    # -------------------------------------------------------------------------
    # Contour Filtering
    # -------------------------------------------------------------------------

    mask, kept_objects = filter_contours(binary)

    # -------------------------------------------------------------------------
    # Visualization
    # -------------------------------------------------------------------------

    visualization = draw_inspection_view(image, kept_objects)

    # -------------------------------------------------------------------------
    # Save Final Outputs
    # -------------------------------------------------------------------------

    save_image(
        MASK_DIR / f"{stem}.png",
        mask,
    )

    save_image(
        VISUALIZATION_DIR / f"{stem}.png",
        visualization,
    )

    print(
        f"{image_path.name} -> "
        f"{len(kept_objects)} baguette(s) detected."
    )


def main():

    print(f"Input Directory: {INPUT_DIR}")
    print(f"Directory Exists: {INPUT_DIR.exists()}")

    print("\nFiles found in input directory:")

    for file in INPUT_DIR.iterdir():
        print(file.name)

    create_directories()

    image_paths = get_image_paths()

    print(f"\nFound {len(image_paths)} image(s).\n")

    if len(image_paths) == 0:
        print("No images found.")
        return

    for index, image_path in enumerate(image_paths, start=1):

        print(
            f"[{index}/{len(image_paths)}] Processing {image_path.name}"
        )

        process_image(image_path)

    print("\nFinished processing all images.")


if __name__ == "__main__":
    main()