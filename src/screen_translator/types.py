from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class AppError:
    message: str
    detail: Optional[str] = None


@dataclass
class OCRResult:
    text: str = ""
    language: Optional[str] = None
    error: Optional[AppError] = None


@dataclass
class TranslationResult:
    translated_text: Optional[str] = None
    detected_source: Optional[str] = None
    error: Optional[AppError] = None


@dataclass
class PipelineResult:
    source_text: str = ""
    translated_text: Optional[str] = None
    source_language: Optional[str] = None
    target_language: Optional[str] = None
    error: Optional[AppError] = None

