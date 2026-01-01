from __future__ import annotations

import logging
from typing import Tuple

import mss
import numpy as np

try:
    import cv2
except Exception:  # pragma: no cover - optional dependency
    cv2 = None

logger = logging.getLogger("screen_translator.image")


def capture_region(rect: Tuple[int, int, int, int]) -> np.ndarray:
    left, top, width, height = rect
    with mss.mss() as sct:
        monitor = {"left": left, "top": top, "width": width, "height": height}
        shot = sct.grab(monitor)
    img = np.array(shot)
    if img.shape[2] == 4:
        img = img[:, :, :3]
    img = img[:, :, ::-1].copy()  # BGRA to BGR
    logger.info("영역 캡처 완료: %s", rect)
    return img


def preprocess_image(image: np.ndarray) -> np.ndarray:
    if cv2 is None:
        logger.warning("OpenCV 미사용: 원본 이미지를 반환합니다.")
        return image
    try:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        resized = cv2.resize(
            gray, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC
        )
        filtered = cv2.medianBlur(resized, 3)
        thresh = cv2.adaptiveThreshold(
            filtered, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        return thresh
    except Exception as exc:  # pragma: no cover - defensive
        logger.exception("이미지 전처리 중 오류: %s", exc)
        return image

