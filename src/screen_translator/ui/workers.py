from __future__ import annotations

from PySide6 import QtCore

import numpy as np

from screen_translator.core.config import Config
from screen_translator.core.ocr import OCREngine
from screen_translator.core.pipeline import run_pipeline
from screen_translator.core.translate import TranslationClient
from screen_translator.types import PipelineResult


class WorkerSignals(QtCore.QObject):
    finished = QtCore.Signal(PipelineResult)


class PipelineWorker(QtCore.QRunnable):
    def __init__(
        self,
        image: np.ndarray,
        config: Config,
        ocr_engine: OCREngine,
        translate_client: TranslationClient,
    ) -> None:
        super().__init__()
        self.image = image
        self.config = config
        self.ocr_engine = ocr_engine
        self.translate_client = translate_client
        self.signals = WorkerSignals()
        self.setAutoDelete(True)

    def run(self) -> None:
        result = run_pipeline(
            self.image, self.config, self.ocr_engine, self.translate_client
        )
        self.signals.finished.emit(result)

