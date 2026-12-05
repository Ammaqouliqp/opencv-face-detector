"""Interactive, local face detection preview."""
import argparse
import sys

import cv2

from detector import FaceDetector, read_image
from switch_camera import CameraError, CameraSession

WINDOW = "Face Detector — local preview"


def preview(camera_index=0, alternate=1, image_path=None):
    detector = FaceDetector()
    camera = CameraSession(cv2.VideoCapture)
    try:
        if image_path is not None:
            image = read_image(image_path)
            boxes = detector.detect(image)
            output = detector.annotate(image, boxes)
            print(f"Estimated frontal faces: {len(boxes)}")
            cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
            cv2.imshow(WINDOW, output)
            print("Press Q or Esc to close.")
            while True:
                key = cv2.waitKey(50) & 0xFF
                if key in (ord("q"), 27) or cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                    break
            return 0

        camera.start(camera_index)
        cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
        print("Camera preview active. Q/Esc: quit. C: switch camera. Nothing is recorded.")
        while True:
            frame = camera.read()
            boxes = detector.detect(frame)
            output = detector.annotate(frame, boxes)
            cv2.putText(output, f"Camera {camera.index} | Faces: {len(boxes)} | C: switch | Q: quit",
                        (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (80, 220, 140), 2)
            cv2.imshow(WINDOW, output)
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27) or cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
            if key == ord("c"):
                target = alternate if camera.index == camera_index else camera_index
                try:
                    camera.start(target)
                except CameraError as error:
                    print(error, file=sys.stderr)
                    if camera.capture is None:
                        return 1
        return 0
    finally:
        camera.close()
        try:
            cv2.destroyAllWindows()
        except cv2.error:
            pass


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", type=int, default=0, help="Primary camera index")
    parser.add_argument("--alternate", type=int, default=1, help="Alternate camera index")
    parser.add_argument("--image", help="Preview a local still image instead of opening a camera")
    args = parser.parse_args(argv)
    if args.camera < 0 or args.alternate < 0:
        parser.error("camera indices must be non-negative")
    try:
        return preview(args.camera, args.alternate, args.image)
    except (CameraError, ValueError, OSError, RuntimeError, cv2.error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
