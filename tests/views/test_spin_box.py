from pyqttoolkit.properties import bind, unbind
from pyqttoolkit.views import BindableSpinBox


def test_current_value_tracks_native_value_and_range(qtbot):
    box = BindableSpinBox()
    qtbot.addWidget(box)
    changes = []
    box.currentValueChanged.connect(changes.append)

    box.setRange(-5, 5)
    box.currentValue = 10
    assert box.value() == box.currentValue == 5
    box.setValue(5)
    box.setValue(-2)
    assert box.currentValue == -2
    assert changes == [5, -2]


def test_current_value_supports_two_way_binding(qtbot):
    first = BindableSpinBox()
    second = BindableSpinBox()
    qtbot.addWidget(first)
    qtbot.addWidget(second)

    first.setValue(3)
    bind(first, second, 'currentValue')
    assert second.value() == 3
    second.stepUp()
    assert first.value() == 4
    first.currentValue = 0
    assert second.value() == 0

    unbind(first, second, 'currentValue')
    second.setValue(2)
    assert first.value() == 0
