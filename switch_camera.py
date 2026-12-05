"""Explicit camera lifecycle and switching."""


class CameraError(RuntimeError):
    pass


class CameraSession:
    def __init__(self, factory):
        self.factory = factory
        self.capture = None
        self.index = None

    def start(self, index):
        if self.capture is not None and self.index == index:
            return
        previous = self.index
        self.close()
        try:
            self._open(index)
        except CameraError as error:
            if previous is not None:
                try:
                    self._open(previous)
                except CameraError:
                    raise CameraError(f"Camera {index} unavailable; previous camera also unavailable.") from error
                raise CameraError(f"Camera {index} unavailable; restored camera {previous}.") from error
            raise

    def _open(self, index):
        cap = self.factory(index)
        try:
            if not cap.isOpened():
                raise CameraError(f"Cannot open camera {index}. Check availability and permissions.")
            self.capture = cap
            self.index = index
        except Exception:
            cap.release()
            raise

    def read(self):
        if self.capture is None:
            raise CameraError("Camera is not running.")
        ok, frame = self.capture.read()
        if not ok or frame is None or frame.size == 0:
            raise CameraError(f"Camera {self.index} stopped providing frames.")
        return frame

    def close(self):
        capture = self.capture
        self.capture = None
        self.index = None
        if capture is not None:
            capture.release()
