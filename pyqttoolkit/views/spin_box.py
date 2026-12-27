# pyqttoolkit
# Copyright (C) 2018-2019, Simmovation Ltd.
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software Foundation,
# Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301  USA
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QSpinBox

from pyqttoolkit.properties import auto_property
from pyqttoolkit.views.styleable import make_styleable


class BindableSpinBox(QSpinBox):
    """Expose the spin box's integer value as a bindable currentValue property."""

    def __init__(self, parent=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.valueChanged[int].connect(self.currentValueChanged)

    currentValueChanged = pyqtSignal(int)

    @auto_property(int)
    def currentValue(self):
        return self.value()

    @currentValue.setter
    def currentValue(self, value):
        self.setValue(value)


BindableSpinBox = make_styleable(BindableSpinBox)
