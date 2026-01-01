from __future__ import annotations

from PySide6 import QtWidgets

from screen_translator.core.config import Config


class SettingsDialog(QtWidgets.QDialog):
    def __init__(self, config: Config, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.config = config
        self._build_ui()
        self._load()

    def _build_ui(self) -> None:
        layout = QtWidgets.QFormLayout(self)

        self.languages_edit = QtWidgets.QLineEdit()
        layout.addRow("OCR Languages (comma)", self.languages_edit)

        self.target_edit = QtWidgets.QLineEdit()
        layout.addRow("Target Language", self.target_edit)

        self.endpoint_edit = QtWidgets.QLineEdit()
        layout.addRow("LibreTranslate URL", self.endpoint_edit)

        self.api_key_edit = QtWidgets.QLineEdit()
        self.api_key_edit.setPlaceholderText("Optional")
        layout.addRow("API Key", self.api_key_edit)

        self.preprocess_checkbox = QtWidgets.QCheckBox("Enable image preprocessing")
        layout.addRow(self.preprocess_checkbox)

        self.hotkey_edit = QtWidgets.QLineEdit()
        layout.addRow("Hotkey", self.hotkey_edit)

        buttons = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Save | QtWidgets.QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _load(self) -> None:
        self.languages_edit.setText(",".join(self.config.languages))
        self.target_edit.setText(self.config.target_language)
        self.endpoint_edit.setText(self.config.libretranslate_url)
        self.api_key_edit.setText(self.config.libretranslate_api_key or "")
        self.preprocess_checkbox.setChecked(self.config.enable_preprocess)
        self.hotkey_edit.setText(self.config.hotkey)

    def apply_changes(self) -> Config:
        languages = [
            lang.strip() for lang in self.languages_edit.text().split(",") if lang.strip()
        ]
        self.config.languages = languages or ["en"]
        self.config.target_language = self.target_edit.text().strip() or "ko"
        self.config.libretranslate_url = (
            self.endpoint_edit.text().strip() or self.config.libretranslate_url
        )
        self.config.libretranslate_api_key = self.api_key_edit.text().strip() or None
        self.config.enable_preprocess = self.preprocess_checkbox.isChecked()
        self.config.hotkey = self.hotkey_edit.text().strip() or self.config.hotkey
        return self.config

