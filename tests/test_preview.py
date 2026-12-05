import unittest

import numpy as np
from examples.annotation_preview import make_preview


class PreviewTests(unittest.TestCase):
    def test_synthetic_annotation(self):
        image = make_preview()
        self.assertEqual(image.shape, (480, 800, 3))
        self.assertEqual(image.dtype, np.uint8)
        self.assertTrue(np.all(image[132, 230] == (80, 220, 140)))
