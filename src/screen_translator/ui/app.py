from __future__ import annotations

import sys
from typing import Callable

from PySide6 import QtGui, QtWidgets


def create_application() -> QtWidgets.QApplication:
    app = QtWidgets.QApplication.instance()
    if app is None:
        app = QtWidgets.QApplication(sys.argv)
    QtWidgets.QApplication.setApplicationName("Screen Translator")
    QtWidgets.QApplication.setQuitOnLastWindowClosed(False)
    return app


def build_tray(
    app: QtWidgets.QApplication,
    on_translate: Callable[[], None],
    on_settings: Callable[[], None],
    on_quit: Callable[[], None],
) -> QtWidgets.QSystemTrayIcon:
    tray = QtWidgets.QSystemTrayIcon(app)
    icon = app.style().standardIcon(QtWidgets.QStyle.SP_FileDialogDetailedView)
    tray.setIcon(icon)
    tray.setToolTip("Screen Translator")

    menu = QtWidgets.QMenu()
    translate_action = menu.addAction("Translate (Ctrl+Shift+T)")
    translate_action.triggered.connect(on_translate)

    settings_action = menu.addAction("Settings...")
    settings_action.triggered.connect(on_settings)

    quit_action = menu.addAction("Quit")
    quit_action.triggered.connect(on_quit)

    tray.setContextMenu(menu)
    tray.show()
    return tray

