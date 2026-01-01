from pathlib import Path

from screen_translator.core import config


def test_load_config_creates_file(tmp_path: Path) -> None:
    cfg_file = tmp_path / "config.json"
    cfg = config.load_config(cfg_file)
    assert cfg_file.exists()
    assert "ko" in cfg.languages or cfg.target_language == "ko"


def test_save_and_load_roundtrip(tmp_path: Path) -> None:
    cfg_file = tmp_path / "config.json"
    cfg = config.default_config()
    cfg.target_language = "en"
    config.save_config(cfg, cfg_file)
    loaded = config.load_config(cfg_file)
    assert loaded.target_language == "en"
    assert loaded.languages == cfg.languages

