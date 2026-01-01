import numpy as np

from screen_translator.core import image as image_module


def test_preprocess_returns_array() -> None:
    img = np.zeros((10, 10, 3), dtype=np.uint8)
    processed = image_module.preprocess_image(img)
    assert isinstance(processed, np.ndarray)
    if image_module.cv2 is not None:
        assert processed.ndim == 2
    else:
        assert processed.shape == img.shape

