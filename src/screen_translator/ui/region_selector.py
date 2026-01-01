from __future__ import annotations

from PySide6 import QtCore, QtGui, QtWidgets


class RegionSelector(QtWidgets.QWidget):
    regionSelected = QtCore.Signal(QtCore.QRect)
    cancelled = QtCore.Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setWindowFlags(
            QtCore.Qt.WindowStaysOnTopHint
            | QtCore.Qt.FramelessWindowHint
            | QtCore.Qt.Tool
        )
        self.setWindowState(QtCore.Qt.WindowFullScreen)
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self._origin = QtCore.QPoint()
        self._current = QtCore.QPoint()
        self._selecting = False
        self.setCursor(QtCore.Qt.CrossCursor)

    def start(self) -> None:
        self._origin = QtCore.QPoint()
        self._current = QtCore.QPoint()
        self._selecting = False
        self.show()

    def mousePressEvent(self, event: QtGui.QMouseEvent) -> None:  # type: ignore
        if event.button() == QtCore.Qt.LeftButton:
            self._origin = event.pos()
            self._current = event.pos()
            self._selecting = True
            self.update()

    def mouseMoveEvent(self, event: QtGui.QMouseEvent) -> None:  # type: ignore
        if self._selecting:
            self._current = event.pos()
            self.update()

    def mouseReleaseEvent(self, event: QtGui.QMouseEvent) -> None:  # type: ignore
        if event.button() == QtCore.Qt.LeftButton and self._selecting:
            self._current = event.pos()
            rect = QtCore.QRect(self._origin, self._current).normalized()
            self._selecting = False
            self.hide()
            if rect.width() > 5 and rect.height() > 5:
                self.regionSelected.emit(rect)
            else:
                self.cancelled.emit()

    def keyPressEvent(self, event: QtGui.QKeyEvent) -> None:  # type: ignore
        if event.key() == QtCore.Qt.Key_Escape:
            self._selecting = False
            self.hide()
            self.cancelled.emit()

    def paintEvent(self, event: QtGui.QPaintEvent) -> None:  # type: ignore
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        overlay_color = QtGui.QColor(0, 0, 0, 80)
        painter.fillRect(self.rect(), overlay_color)

        if self._selecting:
            rect = QtCore.QRect(self._origin, self._current).normalized()
            painter.setPen(QtGui.QPen(QtGui.QColor(0, 200, 255), 2))
            painter.setBrush(QtGui.QColor(0, 200, 255, 40))
            painter.drawRect(rect)

