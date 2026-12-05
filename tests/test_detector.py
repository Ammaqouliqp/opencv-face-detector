import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

import cv2
import numpy as np

from detector import FaceDetector, clip_boxes, read_image
from switch_camera import CameraError, CameraSession


class DetectorTests(unittest.TestCase):
    def test_blank_image(self):
        image = np.zeros((200, 200, 3), dtype=np.uint8)
        self.assertEqual(FaceDetector().detect(image), [])

    def test_empty_frame(self):
        with self.assertRaises(ValueError):
            FaceDetector().detect(None)

    def test_clipping(self):
        self.assertEqual(clip_boxes([(-3, -2, 10, 10), (99, 99, 8, 8), (110, 110, 5, 5)], 100, 100),
                         [(0, 0, 7, 8), (99, 99, 1, 1)])

    def test_annotation_preserves_input(self):
        image = np.zeros((100, 100, 3), dtype=np.uint8)
        result = FaceDetector().annotate(image, [(10, 10, 40, 40)])
        self.assertFalse(image.any())
        self.assertTrue(result.any())

    def test_unicode_image_path(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "تصویر.png"
            ok, data = cv2.imencode(".png", np.zeros((40, 40, 3), dtype=np.uint8))
            self.assertTrue(ok)
            data.tofile(path)
            self.assertEqual(read_image(path).shape, (40, 40, 3))

    def test_invalid_images(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.png"
            for data in (b"", b"bad"):
                path.write_bytes(data)
                with self.assertRaises(ValueError):
                    read_image(path)
            with self.assertRaises(ValueError):
                read_image(path.with_name("missing.png"))


def capture(opened=True):
    cap = Mock()
    cap.isOpened.return_value = opened
    cap.read.return_value = (True, np.zeros((40, 40, 3), dtype=np.uint8))
    return cap


class CameraTests(unittest.TestCase):
    def test_lifecycle_and_switch(self):
        first, second = capture(), capture()
        session = CameraSession(Mock(side_effect=[first, second]))
        session.start(0)
        self.assertEqual(session.read().shape, (40, 40, 3))
        session.start(1)
        first.release.assert_called_once()
        self.assertEqual(session.index, 1)
        session.close()
        session.close()
        second.release.assert_called_once()

    def test_unavailable_camera(self):
        bad = capture(False)
        session = CameraSession(Mock(return_value=bad))
        with self.assertRaises(CameraError):
            session.start(0)
        bad.release.assert_called_once()
        self.assertIsNone(session.capture)

    def test_restore_previous_camera(self):
        first, bad, restored = capture(), capture(False), capture()
        session = CameraSession(Mock(side_effect=[first, bad, restored]))
        session.start(0)
        with self.assertRaisesRegex(CameraError, "restored camera 0"):
            session.start(1)
        self.assertIs(session.capture, restored)
        session.close()
        restored.release.assert_called_once()

    def test_failed_restore(self):
        session = CameraSession(Mock(side_effect=[capture(), capture(False), capture(False)]))
        session.start(0)
        with self.assertRaisesRegex(CameraError, "previous camera also unavailable"):
            session.start(1)
        self.assertIsNone(session.capture)
        self.assertIsNone(session.index)

    def test_read_failure(self):
        cap = capture()
        cap.read.return_value = (False, None)
        session = CameraSession(Mock(return_value=cap))
        session.start(0)
        with self.assertRaises(CameraError):
            session.read()
        session.close()
        cap.release.assert_called_once()
