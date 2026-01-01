from __future__ import annotations

from PySide6 import QtCore, QtGui, QtWidgets

from screen_translator.types import PipelineResult


class ResultOverlay(QtWidgets.QDialog):
    rerunRequested = QtCore.Signal()
    closedOverlay = QtCore.Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setWindowFlags(
            QtCore.Qt.WindowStaysOnTopHint
            | QtCore.Qt.FramelessWindowHint
            | QtCore.Qt.Tool
        )
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self._build_ui()

    def _build_ui(self) -> None:
        container = QtWidgets.QFrame()
        container.setFrameShape(QtWidgets.QFrame.Box)
        container.setStyleSheet("background: #1e1e1e; color: white; border-radius: 6px;")

        layout = QtWidgets.QVBoxLayout(container)

        self.status_label = QtWidgets.QLabel("")
        self.status_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(self.status_label)

        self.translation_view = QtWidgets.QPlainTextEdit()
        self.translation_view.setReadOnly(True)
        self.translation_view.setPlaceholderText("번역 결과가 여기에 표시됩니다.")
        self.translation_view.setMinimumWidth(320)
        layout.addWidget(self.translation_view)

        self.source_group = QtWidgets.QGroupBox("원문 보기")
        self.source_group.setCheckable(True)
        self.source_group.setChecked(False)
        source_layout = QtWidgets.QVBoxLayout(self.source_group)
        self.source_view = QtWidgets.QPlainTextEdit()
        self.source_view.setReadOnly(True)
        self.source_view.setPlaceholderText("OCR 결과가 여기에 표시됩니다.")
        source_layout.addWidget(self.source_view)
        layout.addWidget(self.source_group)

        btn_layout = QtWidgets.QHBoxLayout()
        self.copy_btn = QtWidgets.QPushButton("Copy")
        self.copy_btn.clicked.connect(self._copy_text)
        self.rerun_btn = QtWidgets.QPushButton("Re-run")
        self.rerun_btn.clicked.connect(self.rerunRequested.emit)
        self.close_btn = QtWidgets.QPushButton("Close")
        self.close_btn.clicked.connect(self._handle_close)
        btn_layout.addWidget(self.copy_btn)
        btn_layout.addWidget(self.rerun_btn)
        btn_layout.addWidget(self.close_btn)
        layout.addLayout(btn_layout)

        outer = QtWidgets.QVBoxLayout(self)
        outer.setContentsMargins(6, 6, 6, 6)
        outer.addWidget(container)

    def _copy_text(self) -> None:
        text = self.translation_view.toPlainText().strip() or self.source_view.toPlainText()
        QtWidgets.QApplication.clipboard().setText(text)

    def _handle_close(self) -> None:
        self.hide()
        self.closedOverlay.emit()

    def show_result(self, result: PipelineResult) -> None:
        if result.error:
            self.status_label.setText(f"오류: {result.error.message}")
            self.translation_view.setPlainText(result.error.detail or "")
            self.translation_view.setStyleSheet("color: #ffb3b3;")
        else:
            self.status_label.setText(
                f"{result.source_language or 'auto'} → {result.target_language or ''}"
            )
            self.translation_view.setPlainText(result.translated_text or "")
            self.translation_view.setStyleSheet("color: white;")
        self.source_view.setPlainText(result.source_text)
        self.adjustSize()
        self.show()

    def place_near(self, rect: QtCore.QRect) -> None:
        screen_geo = QtWidgets.QApplication.primaryScreen().availableGeometry()
        x = min(rect.left(), screen_geo.right() - self.width() - 10)
        y = max(screen_geo.top(), rect.top() - self.height() - 10)
        if y < screen_geo.top():
            y = rect.bottom() + 10
        self.move(max(screen_geo.left(), x), y)

