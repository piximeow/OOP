from abc import ABC, abstractmethod


class Shape(ABC):
    NAME = ""
    ICON = ""
    COLOR = "black"

    registry = {}
    _counter = 0

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        Shape.registry[cls.__name__] = cls

    def __init__(self, x, y):
        Shape._counter += 1
        self.tag = f"shape{Shape._counter}"
        self.set(x, y, x, y)

    def set(self, x1, y1, x2, y2):
        self._x1, self._y1, self._x2, self._y2 = x1, y1, x2, y2

    def set_end(self, x, y):
        self._x2, self._y2 = x, y

    def coords(self):
        return self._x1, self._y1, self._x2, self._y2

    def _look(self, rubber):
        if rubber:
            return {"width": 1, "dash": (4, 4), "tags": "rubber"}
        return {"width": 2, "tags": ("shape", self.tag)}

    @abstractmethod
    def show(self, canvas, rubber=False):
        pass
