import os
import tempfile
import unittest

from app.services.meshy_service import image_to_base64


class ImageToBase64Tests(unittest.TestCase):
    def encode(self, suffix):
        handle, path = tempfile.mkstemp(suffix=suffix)
        os.write(handle, b"abc")
        os.close(handle)
        try:
            return image_to_base64(path)
        finally:
            os.remove(path)

    def test_jpg_is_labelled_jpeg(self):
        self.assertTrue(self.encode(".jpg").startswith("data:image/jpeg;base64,"))

    def test_png_is_labelled_png(self):
        self.assertTrue(self.encode(".png").startswith("data:image/png;base64,"))


if __name__ == "__main__":
    unittest.main()
