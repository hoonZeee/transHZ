from __future__ import annotations

import logging
from typing import Optional

import numpy as np

from screen_translator.core.config import Config
from screen_translator.core.image import preprocess_image
from screen_translator.core.ocr import OCREngine
from screen_translator.core.translate import TranslationClient
from screen_translator.types import AppError, PipelineResult

logger = logging.getLogger("screen_translator.pipeline")


def run_pipeline(
    image: np.ndarray,
    config: Config,
    ocr_engine: OCREngine,
    translate_client: TranslationClient,
) -> PipelineResult:
    try:
        processed = preprocess_image(image) if config.enable_preprocess else image
        ocr_result = ocr_engine.recognize(processed, config.languages)
        if ocr_result.error:
            return PipelineResult(error=ocr_result.error)
        source_text = ocr_result.text.strip()
        if not source_text:
            return PipelineResult(
                error=AppError(message="OCR 결과가 비어 있습니다. 다른 영역을 시도하세요.")
            )
        translation = translate_client.translate(
            source_text, target_language=config.target_language
        )
        if translation.error:
            return PipelineResult(
                source_text=source_text,
                source_language=translation.detected_source or ocr_result.language,
                target_language=config.target_language,
                error=translation.error,
            )
        return PipelineResult(
            source_text=source_text,
            translated_text=translation.translated_text,
            source_language=translation.detected_source or ocr_result.language,
            target_language=config.target_language,
        )
    except Exception as exc:  # pragma: no cover - defensive catch
        logger.exception("파이프라인 실행 실패")
        return PipelineResult(
            error=AppError(message="파이프라인 실행 중 예외 발생", detail=str(exc))
        )

