from PySide6.QtCore import QPoint, Qt

from aipet.pet_window import PetWindow


def test_drag_does_not_emit_click(qtbot):
    window = PetWindow(pet_height=160)
    qtbot.addWidget(window)
    window.show()
    with qtbot.assertNotEmitted(window.clicked):
        qtbot.mousePress(window, Qt.LeftButton, pos=QPoint(20, 20))
        qtbot.mouseMove(window, QPoint(60, 60))
        qtbot.mouseRelease(window, Qt.LeftButton, pos=QPoint(60, 60))


def test_short_press_emits_click(qtbot):
    window = PetWindow(pet_height=160)
    qtbot.addWidget(window)
    window.show()
    with qtbot.waitSignal(window.clicked, timeout=500):
        qtbot.mouseClick(window, Qt.LeftButton, pos=QPoint(20, 20))

