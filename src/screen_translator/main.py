from __future__ import annotations

import sys

from screen_translator.app_controller import AppController
from screen_translator.core.config import load_config, log_file_path
from screen_translator.core.hotkey import KeyboardHotkeyProvider, NoOpHotkeyProvider
from screen_translator.core.logging import setup_logging
from screen_translator.core.ocr import PaddleOCREngine
from screen_translator.core.translate import LibreTranslateClient
from screen_translator.ui.app import create_application


def main() -> None:
    config = load_config()
    logger = setup_logging(log_file_path(config))

    try:
        hotkey_provider = KeyboardHotkeyProvider()
    except Exception:
        hotkey_provider = NoOpHotkeyProvider()

    ocr_engine = PaddleOCREngine()
    translate_client = LibreTranslateClient(
        endpoint=config.libretranslate_url, api_key=config.libretranslate_api_key
    )

    app = create_application()
    controller = AppController(
        app=app,
        config=config,
        ocr_engine=ocr_engine,
        translate_client=translate_client,
        hotkey_provider=hotkey_provider,
    )
    controller.start()
    logger.info("Screen Translator 시작")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

