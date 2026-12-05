"""Local frontal-face detection; no identity recognition or frame retention."""
from pathlib import Path


class FaceDetector:
    def __init__(self, cv=None):
        if cv is None:
            import cv2 as cv
        self.cv = cv
        self.cascade = cv.CascadeClassifier(cv.data.haarcascades + "haarcascade_frontalface_default.xml")
        if self.cascade.empty():
            raise RuntimeError("Unable to load OpenCV frontal-face detector.")

    def detect(self, frame):
        if frame is None or frame.size == 0:
            raise ValueError("No image data received.")
        gray = self.cv.cvtColor(frame, self.cv.COLOR_BGR2GRAY)
        boxes = self.cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        return clip_boxes(boxes, frame.shape[1], frame.shape[0])

    def annotate(self, frame, boxes):
        result = frame.copy()
        for x, y, w, h in boxes:
            self.cv.rectangle(result, (x, y), (x+w-1, y+h-1), (80, 220, 140), 2)
        return result


def clip_boxes(boxes, width, height):
    result = []
    for x, y, w, h in boxes:
        x, y, w, h = map(int, (x, y, w, h))
        left, top = max(0, x), max(0, y)
        right, bottom = min(width, x+w), min(height, y+h)
        if right > left and bottom > top:
            result.append((left, top, right-left, bottom-top))
    return result


def read_image(path):
    import cv2
    import numpy as np
    path = Path(path)
    if not path.is_file():
        raise ValueError("Choose an existing image file.")
    raw = np.fromfile(path, dtype=np.uint8)
    if raw.size == 0:
        raise ValueError("Image is empty.")
    image = cv2.imdecode(raw, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Image format is invalid or unsupported.")
    return image
