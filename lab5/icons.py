import math
import tkinter as tk
from abc import ABC, abstractmethod

ICON_SIZE = 24
ICON_COLOR = "#000000"
PEN = 2


class Icon(ABC):
    KEY = ""
    registry = {}

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if cls.KEY:
            Icon.registry[cls.KEY] = cls

    def __init__(self, master=None):
        self.image = tk.PhotoImage(master=master, width=ICON_SIZE, height=ICON_SIZE)
        self.draw()

    @abstractmethod
    def draw(self):
        pass

    def pixel(self, x, y, size=PEN):
        x, y = int(round(x)), int(round(y))
        x2 = min(x + size, ICON_SIZE)
        y2 = min(y + size, ICON_SIZE)
        if 0 <= x < x2 and 0 <= y < y2:
            self.image.put(ICON_COLOR, to=(x, y, x2, y2))

    def line(self, x1, y1, x2, y2):
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        for i in range(steps + 1):
            t = i / steps
            self.pixel(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t)

    def rect(self, x1, y1, x2, y2):
        self.line(x1, y1, x2, y1)
        self.line(x1, y2, x2, y2)
        self.line(x1, y1, x1, y2)
        self.line(x2, y1, x2, y2)

    def ellipse(self, cx, cy, a, b, steps=120):
        for i in range(steps):
            angle = 2 * math.pi * i / steps
            self.pixel(cx + a * math.cos(angle), cy + b * math.sin(angle))


class PointIcon(Icon):
    KEY = "point"

    def draw(self):
        self.pixel(10, 10, size=4)


class LineIcon(Icon):
    KEY = "line"

    def draw(self):
        self.line(3, 19, 19, 3)


class RectIcon(Icon):
    KEY = "rect"

    def draw(self):
        self.rect(3, 6, 19, 16)


class EllipseIcon(Icon):
    KEY = "ellipse"

    def draw(self):
        self.ellipse(11, 11, 8, 5)


class LineOOIcon(Icon):
    KEY = "lineoo"

    def draw(self):
        self.line(7, 15, 15, 7)
        self.ellipse(5, 17, 3, 3, steps=40)
        self.ellipse(17, 5, 3, 3, steps=40)


class CubeIcon(Icon):
    KEY = "cube"

    def draw(self):
        front = (2, 8, 14, 20)
        back = (8, 2, 20, 14)
        self.rect(*front)
        self.rect(*back)
        self.line(2, 8, 8, 2)
        self.line(14, 8, 20, 2)
        self.line(14, 20, 20, 14)
        self.line(2, 20, 8, 14)


def create_icon(name, master=None):
    return Icon.registry[name](master).image
