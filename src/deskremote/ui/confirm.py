"""Rückfrage vor dem Entfernen von Teufel-Favoriten (wirkt auch in der Teufel-App)."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox, QWidget

from ..i18n import tr
from .theme import STYLESHEET, app_icon


def confirm_anlage_removal(parent: QWidget | None, names: list[str]) -> bool:
    box = QMessageBox(QMessageBox.Question, tr("Teufel-Favoriten"),
                      tr("Diese Favoriten werden auf der Anlage entfernt – auch in der Teufel-App:\n\n{names}",
                         names="\n".join(names)), parent=parent)
    box.setTextFormat(Qt.PlainText)  # Sendernamen kommen von TuneIn – nie als HTML auswerten
    box.setWindowIcon(app_icon())
    box.setStyleSheet(STYLESHEET)
    ok = box.addButton(tr("Entfernen"), QMessageBox.AcceptRole)
    box.addButton(tr("Abbrechen"), QMessageBox.RejectRole)
    box.exec()
    return box.clickedButton() is ok
