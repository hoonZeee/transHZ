from __future__ import annotations

import logging
from typing import Callable, Optional

logger = logging.getLogger("screen_translator.hotkey")


class HotkeyProvider:
    def register_hotkey(self, hotkey: str, callback: Callable[[], None]) -> bool:
        raise NotImplementedError

    def stop(self) -> None:
        raise NotImplementedError


class KeyboardHotkeyProvider(HotkeyProvider):
    def __init__(self) -> None:
        try:
            import keyboard  # type: ignore
        except Exception as exc:  # pragma: no cover - optional dependency
            raise RuntimeError("keyboard 패키지를 사용할 수 없습니다.") from exc
        self._keyboard = keyboard
        self._handle: Optional[str] = None

    def register_hotkey(self, hotkey: str, callback: Callable[[], None]) -> bool:
        try:
            self._handle = self._keyboard.add_hotkey(hotkey, callback)
            logger.info("글로벌 단축키 등록 성공: %s", hotkey)
            return True
        except Exception as exc:
            logger.warning("글로벌 단축키 등록 실패: %s", exc)
            return False

    def stop(self) -> None:
        if self._handle:
            try:
                self._keyboard.remove_hotkey(self._handle)
            except Exception:
                pass
            self._handle = None


class NoOpHotkeyProvider(HotkeyProvider):
    def register_hotkey(self, hotkey: str, callback: Callable[[], None]) -> bool:
        logger.info("글로벌 단축키를 지원하지 않습니다. (hotkey=%s)", hotkey)
        return False

    def stop(self) -> None:
        return None

