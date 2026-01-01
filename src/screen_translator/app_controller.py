from __future__ import annotations

import logging
from typing import Optional

from PySide6 import QtCore, QtWidgets

from screen_translator.core.config import Config, save_config
from screen_translator.core.hotkey import HotkeyProvider
from screen_translator.core.image import capture_region
from screen_translator.core.ocr import OCREngine
from screen_translator.core.translate import TranslationClient
from screen_translator.types import AppError, PipelineResult
from screen_translator.ui import app as ui_app
from screen_translator.ui.overlay import ResultOverlay
from screen_translator.ui.region_selector import RegionSelector
from screen_translator.ui.settings_dialog import SettingsDialog
from screen_translator.ui.workers import PipelineWorker

logger = logging.getLogger("screen_translator.controller")


class AppController(QtCore.QObject):
    def __init__(
        self,
        app: QtWidgets.QApplication,
        config: Config,
        ocr_engine: OCREngine,
        translate_client: TranslationClient,
        hotkey_provider: HotkeyProvider,
    ) -> None:
        super().__init__()
        self.app = app
        self.config = config
        self.ocr_engine = ocr_engine
        self.translate_client = translate_client
        self.hotkey_provider = hotkey_provider
        self.thread_pool = QtCore.QThreadPool.globalInstance()

        self.region_selector = RegionSelector()
        self.region_selector.regionSelected.connect(self._handle_region_selected)
        self.region_selector.cancelled.connect(self._handle_cancel_selection)

        self.overlay = ResultOverlay()
        self.overlay.rerunRequested.connect(self._rerun_last)

        self.tray = ui_app.build_tray(
            app,
            on_translate=self.start_region_selection,
            on_settings=self.open_settings,
            on_quit=self.quit,
        )

        self._last_rect: Optional[QtCore.QRect] = None
        self._last_image = None

    def start(self) -> None:
        success = self.hotkey_provider.register_hotkey(
            self.config.hotkey, self.start_region_selection
        )
        if not success:
            self.tray.showMessage(
                "Screen Translator",
                "글로벌 단축키를 등록하지 못했습니다. 트레이 메뉴 또는 앱 포커스 단축키를 사용하세요.",
                QtWidgets.QSystemTrayIcon.Warning,
            )

    def start_region_selection(self) -> None:
        self.region_selector.start()

    def _handle_region_selected(self, rect: QtCore.QRect) -> None:
        global_top_left = self.region_selector.mapToGlobal(rect.topLeft())
        region_tuple = (
            global_top_left.x(),
            global_top_left.y(),
            rect.width(),
            rect.height(),
        )
        try:
            image = capture_region(region_tuple)
            self._last_image = image
            self._last_rect = rect
            worker = PipelineWorker(
                image=image,
                config=self.config,
                ocr_engine=self.ocr_engine,
                translate_client=self.translate_client,
            )
            worker.signals.finished.connect(self._handle_result)
            self.thread_pool.start(worker)
        except Exception as exc:
            logger.exception("캡처 실패")
            self._handle_result(
                PipelineResult(
                    error=AppError(message="영역을 캡처하지 못했습니다.", detail=str(exc))
                )
            )

    def _handle_result(self, result: PipelineResult) -> None:
        if self._last_rect:
            self.overlay.place_near(self._last_rect)
        self.overlay.show_result(result)

    def _rerun_last(self) -> None:
        if self._last_image is None:
            return
        worker = PipelineWorker(
            image=self._last_image,
            config=self.config,
            ocr_engine=self.ocr_engine,
            translate_client=self.translate_client,
        )
        worker.signals.finished.connect(self._handle_result)
        self.thread_pool.start(worker)

    def _handle_cancel_selection(self) -> None:
        logger.info("영역 선택이 취소되었습니다.")

    def open_settings(self) -> None:
        dialog = SettingsDialog(self.config)
        if dialog.exec() == QtWidgets.QDialog.Accepted:
            dialog.apply_changes()
            save_config(self.config)
            logger.info("설정이 저장되었습니다.")

    def quit(self) -> None:
        self.hotkey_provider.stop()
        self.tray.hide()
        self.app.quit()

