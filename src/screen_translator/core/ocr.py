from __future__ import annotations

import logging
import threading
from typing import List

import numpy as np

from screen_translator.types import AppError, OCRResult

logger = logging.getLogger("screen_translator.ocr")


class OCREngine:
    def recognize(self, image: np.ndarray, languages: List[str]) -> OCRResult:
        raise NotImplementedError


class PaddleOCREngine(OCREngine):
    def __init__(self) -> None:
        self._ocr = None
        self._lock = threading.Lock()
        self._init_lang = None

    def _ensure_engine(self, language: str) -> None:
        if self._ocr is not None and self._init_lang == language:
            return
        with self._lock:
            if self._ocr is not None and self._init_lang == language:
                return
            try:
                from paddleocr import PaddleOCR  # type: ignore
            except Exception as exc:  # pragma: no cover - import guard
                raise RuntimeError(
                    "PaddleOCR를 불러오지 못했습니다. 패키지 설치 및 모델 상태를 확인하세요."
                ) from exc
            self._ocr = PaddleOCR(use_angle_cls=True, lang=language)
            self._init_lang = language
            logger.info("PaddleOCR 초기화 완료: lang=%s", language)

    def recognize(self, image: np.ndarray, languages: List[str]) -> OCRResult:
        language = languages[0] if languages else "en"
        try:
            self._ensure_engine(language)
        except Exception as exc:
            logger.exception("OCR 엔진 초기화 실패")
            return OCRResult(
                error=AppError(
                    message="OCR 엔진을 초기화하지 못했습니다.",
                    detail=str(exc),
                )
            )
        try:
            assert self._ocr is not None
            results = self._ocr.ocr(image, cls=True)
            texts = []
            for block in results:
                for line in block:
                    txt = line[1][0]
                    texts.append(txt)
            combined = "\n".join(texts)
            return OCRResult(text=combined, language=language)
        except Exception as exc:
            logger.exception("OCR 처리 실패")
            return OCRResult(
                error=AppError(
                    message="이미지에서 텍스트를 추출하지 못했습니다.",
                    detail=str(exc),
                )
            )

