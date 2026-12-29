from types import SimpleNamespace

import pytest
from matplotlib.backend_bases import MouseEvent

from pyqttoolkit.views.plot.matplotlib.base import MatPlotLibBase


@pytest.fixture
def plot(qtbot):
    widget = MatPlotLibBase(None, None)
    qtbot.addWidget(widget)
    widget.data = SimpleNamespace()
    widget.axes.set_xlim(1, 1000)
    widget.axes.set_ylim(1, 1000)
    return widget


@pytest.mark.parametrize('axis', ['x', 'y'])
@pytest.mark.parametrize('direction', ['up', 'down'])
@pytest.mark.parametrize('scale', ['linear', 'log'])
def test_scroll_keeps_value_under_cursor(plot, axis, direction, scale):
    axes = plot.axes
    getattr(axes, 'set_' + axis + 'scale')(scale)
    canvas = axes.figure.canvas
    canvas.draw()

    # Scroll over the axis, outside the plot area.
    x, y = axes.transAxes.transform((0.25, -0.05) if axis == 'x' else (-0.05, 0.75))
    event = MouseEvent('scroll_event', canvas, x, y, button=direction)
    cursor = event.x, event.y
    before = axes.transData.inverted().transform(cursor)

    plot._on_scroll(event)

    assert axes.transData.inverted().transform(cursor) == pytest.approx(before)
    changed, unchanged = axes.get_xlim(), axes.get_ylim()
    if axis == 'y':
        changed, unchanged = unchanged, changed
    assert unchanged == pytest.approx((1, 1000))
    if direction == 'up':
        assert changed[0] > 1
    else:
        assert changed[0] < 1


@pytest.mark.parametrize('axis', ['x', 'y'])
def test_scroll_secondary_log_axis(plot, axis):
    plot._xy_extents = plot._get_actual_xy_extents()
    secondary = plot.axes.twiny() if axis == 'x' else plot.axes.twinx()
    plot._set_secondary_axes(secondary)
    setattr(plot.data, 'get_secondary_' + axis + '_extent', lambda: (1, 1000))
    getattr(secondary, 'set_' + axis + 'scale')('log')
    getattr(secondary, 'set_' + axis + 'lim')(1, 1000)
    canvas = secondary.figure.canvas
    canvas.draw()

    x, y = plot.axes.transAxes.transform((0.5, 1.05) if axis == 'x' else (1.05, 0.5))
    event = MouseEvent('scroll_event', canvas, x, y, button='up')
    cursor = event.x, event.y
    before = secondary.transData.inverted().transform(cursor)

    plot._on_scroll(event)

    assert secondary.transData.inverted().transform(cursor) == pytest.approx(before)
    assert getattr(secondary, 'get_' + axis + 'lim')()[0] > 1


@pytest.mark.parametrize('secondary', [False, True])
@pytest.mark.parametrize('skew', [0.5, 0.95], ids=['overflow', 'underflow'])
def test_log_zoom_out_keeps_visible_limits_outside_float_range(plot, secondary, skew):
    axes = plot.axes.twinx() if secondary else plot.axes
    axes.set_yscale('log')
    visible = (1e-300, 1e300)
    axes.set_ylim(*visible)

    # The data extent may differ from the current view on a secondary axis.
    limits = (1, 1000) if secondary else visible
    assert plot._zoom_axis(axes.yaxis, limits, skew, 'down') == visible
