"""Create an explicitly simulated annotation preview without photos or a camera."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
from detector import FaceDetector, clip_boxes


def make_preview():
    canvas = np.full((480, 800, 3), (30, 25, 20), dtype=np.uint8)
    cv2.putText(canvas, "FACE DETECTOR / ANNOTATION DEMO", (36, 54),
                cv2.FONT_HERSHEY_SIMPLEX, .88, (225, 238, 245), 2, cv2.LINE_AA)
    cv2.putText(canvas, "Synthetic shapes and supplied boxes - not detection results", (36, 85),
                cv2.FONT_HERSHEY_SIMPLEX, .48, (175, 190, 202), 1, cv2.LINE_AA)
    boxes = [(124, 132, 212, 225), (464, 132, 212, 225)]
    for x, y, w, h in boxes:
        cx, cy = x+w//2, y+h//2
        cv2.ellipse(canvas, (cx, cy), (78, 93), 0, 0, 360, (137, 166, 199), -1, cv2.LINE_AA)
        for dx in (-29, 29):
            cv2.circle(canvas, (cx+dx, cy-21), 9, (45, 50, 59), -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (cx, cy+30), (26, 13), 0, 0, 180, (45, 50, 59), 3, cv2.LINE_AA)
    output = FaceDetector().annotate(canvas, clip_boxes(boxes, canvas.shape[1], canvas.shape[0]))
    cv2.putText(output, "2 illustrative regions | Local processing | No identity matching", (36, 430),
                cv2.FONT_HERSHEY_SIMPLEX, .52, (80, 220, 140), 1, cv2.LINE_AA)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("outputs/annotation-preview.png"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    ok, encoded = cv2.imencode(".png", make_preview())
    if not ok:
        raise RuntimeError("Unable to encode demonstration")
    with args.output.open("xb") as stream:
        stream.write(encoded.tobytes())
    print("Created:", args.output)


if __name__ == "__main__":
    main()
