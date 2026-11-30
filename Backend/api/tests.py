import numpy as np
from PIL import Image
from django.test import SimpleTestCase

from .ml_service import preprocess_image


class PreprocessImageTests(SimpleTestCase):
    """The models are Teachable Machine exports: they expect a 224x224 centre crop scaled to [-1, 1]."""

    def test_shape_and_dtype(self):
        out = preprocess_image(Image.new("RGB", (640, 480), (10, 200, 30)))
        self.assertEqual(out.shape, (1, 224, 224, 3))
        self.assertEqual(out.dtype, np.float32)

    def test_scales_pixels_to_minus_one_to_one(self):
        black = preprocess_image(Image.new("RGB", (300, 300), (0, 0, 0)))
        white = preprocess_image(Image.new("RGB", (300, 300), (255, 255, 255)))
        np.testing.assert_allclose(black, -1.0)
        np.testing.assert_allclose(white, 1.0)

    def test_crops_centre_square_instead_of_stretching(self):
        # A wide photo: red bands on the left and right, green square in the middle.
        img = Image.new("RGB", (600, 200), (255, 0, 0))
        img.paste((0, 255, 0), (200, 0, 400, 200))
        out = preprocess_image(img)[0]
        # Stretching would leave full red (+1.0) across two thirds of the frame. The tolerance only
        # allows the faint LANCZOS edge blur on the outermost columns, which Teachable Machine also has.
        np.testing.assert_allclose(out[..., 0], -1.0, atol=0.1)
        np.testing.assert_allclose(out[..., 1], 1.0, atol=0.1)

    def test_handles_non_rgb_images(self):
        out = preprocess_image(Image.new("RGBA", (224, 224), (255, 255, 255, 0)))
        self.assertEqual(out.shape, (1, 224, 224, 3))
