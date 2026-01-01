from __future__ import annotations

import logging
import time
from typing import Optional

import requests

from screen_translator.types import AppError, TranslationResult

logger = logging.getLogger("screen_translator.translate")


class TranslationClient:
    def translate(self, text: str, target_language: str) -> TranslationResult:
        raise NotImplementedError


class LibreTranslateClient(TranslationClient):
    def __init__(
        self,
        endpoint: str,
        api_key: Optional[str] = None,
        timeout: float = 8.0,
        retries: int = 2,
        backoff: float = 0.6,
        session: Optional[requests.Session] = None,
    ) -> None:
        self.endpoint = endpoint
        self.api_key = api_key
        self.timeout = timeout
        self.retries = retries
        self.backoff = backoff
        self.session = session or requests.Session()

    def translate(self, text: str, target_language: str) -> TranslationResult:
        payload = {
            "q": text,
            "source": "auto",
            "target": target_language,
            "format": "text",
        }
        if self.api_key:
            payload["api_key"] = self.api_key

        for attempt in range(1, self.retries + 2):
            try:
                response = self.session.post(
                    self.endpoint,
                    json=payload,
                    timeout=(self.timeout, self.timeout),
                )
                response.raise_for_status()
                data = response.json()
                translated = data.get("translatedText")
                detected = data.get("detectedLanguage") or data.get("source")
                return TranslationResult(
                    translated_text=translated, detected_source=detected
                )
            except Exception as exc:
                logger.exception("번역 실패 (시도 %s/%s)", attempt, self.retries + 1)
                if attempt > self.retries:
                    return TranslationResult(
                        error=AppError(
                            message="번역 서버에 연결하지 못했습니다.",
                            detail=str(exc),
                        )
                    )
                time.sleep(self.backoff * attempt)

