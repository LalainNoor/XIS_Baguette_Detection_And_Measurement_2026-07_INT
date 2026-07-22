import cv2
from pathlib import Path

from utils import (
    create_directories,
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
    VISUALIZATION_DIR,
)

def process_frame(frame):
    """
    Process a single video frame using the existing image pipeline.
    """

    blurred = gaussian_blur(frame)

    gray = convert_to_gray(blurred)

    binary = generate_binary_mask(gray)

    binary = apply_morphology(binary)

    binary = filter_connected_components(binary, debug=False)

    _, kept_objects = filter_contours(binary, debug=False)

    visualization = draw_inspection_view(frame, kept_objects)

    return visualization

def main():

    create_directories()

    # ---------------------------------------------------------
    # Input / Output paths
    # ---------------------------------------------------------

    input_video = INPUT_DIR / "vid_small 1.mp4"

    output_video = VISUALIZATION_DIR / "vid_small_processed.mp4"

    if not input_video.exists():
        print(f"Video not found: {input_video}")
        return

    # ---------------------------------------------------------
    # Open video
    # ---------------------------------------------------------

    cap = cv2.VideoCapture(str(input_video))

    if not cap.isOpened():
        print("Could not open video.")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f"Video: {input_video.name}")
    print(f"Resolution: {width} x {height}")
    print(f"FPS: {fps:.2f}")
    print(f"Frames: {total_frames}")

    # ---------------------------------------------------------
    # Video writer
    # ---------------------------------------------------------

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")

    writer = cv2.VideoWriter(
        str(output_video),
        fourcc,
        fps,
        (width, height),
    )

    frame_idx = 0

    # ---------------------------------------------------------
    # Process frames
    # ---------------------------------------------------------

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        processed = process_frame(frame)

        writer.write(processed)

        frame_idx += 1

        if frame_idx % 25 == 0 or frame_idx == total_frames:
            print(f"Processed {frame_idx}/{total_frames} frames")

    cap.release()
    writer.release()

    print("\nFinished.")
    print(f"Saved to: {output_video}")

if __name__ == "__main__":
    main() 