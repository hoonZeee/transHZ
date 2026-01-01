from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional

from platformdirs import user_config_dir

APP_NAME = "screen_translator"


@dataclass
class Config:
    languages: list[str] = field(default_factory=list)
    target_language: str = "ko"
    libretranslate_url: str = "https://libretranslate.de/translate"
    libretranslate_api_key: Optional[str] = None
    enable_preprocess: bool = True
    hotkey: str = "Ctrl+Shift+T"
    log_path: Optional[str] = None


def default_config() -> Config:
    return Config(
        languages=["en", "ko", "ja", "ch"],
        target_language="ko",
        libretranslate_url="https://libretranslate.de/translate",
        enable_preprocess=True,
        hotkey="Ctrl+Shift+T",
    )


def config_dir() -> Path:
    return Path(user_config_dir(APP_NAME, APP_NAME))


def config_path() -> Path:
    return config_dir() / "config.json"


def ensure_config_dir(path: Optional[Path] = None) -> Path:
    directory = path or config_dir()
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def load_config(path: Optional[Path] = None) -> Config:
    cfg_path = path or config_path()
    if not cfg_path.exists():
        ensure_config_dir(cfg_path.parent)
        cfg = default_config()
        save_config(cfg, cfg_path)
        return cfg
    try:
        with cfg_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        cfg = Config(**data)
    except Exception:
        cfg = default_config()
    return cfg


def save_config(cfg: Config, path: Optional[Path] = None) -> Path:
    cfg_path = path or config_path()
    ensure_config_dir(cfg_path.parent)
    with cfg_path.open("w", encoding="utf-8") as f:
        json.dump(asdict(cfg), f, ensure_ascii=False, indent=2)
    return cfg_path


def log_file_path(cfg: Config) -> Path:
    if cfg.log_path:
        return Path(cfg.log_path).expanduser()
    ensure_config_dir()
    return config_dir() / "screen_translator.log"

