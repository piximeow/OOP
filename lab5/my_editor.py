import functools

from shape import Shape

MAX_SHAPES = 124


class MyEditor:
    def __init__(self):
        self._pcshape = []
        self._shape_class = None
        self._rubber = None
        self._canvas = None
        self._selected = None
        self._listeners = []

    @staticmethod
    @functools.cache
    def instance():
        return MyEditor()

    def attach(self, canvas):
        self._canvas = canvas

    def subscribe(self, listener):
        self._listeners.append(listener)

    def _notify(self):
        for listener in self._listeners:
            listener()

    def start(self, shape_class):
        self._shape_class = shape_class
        self._rubber = None

    @property
    def current(self):
        return self._shape_class

    def is_full(self):
        return len(self._pcshape) >= MAX_SHAPES

    def rows(self):
        return [(s.NAME, *s.coords()) for s in self._pcshape]

    def on_lb_down(self, event):
        if self._shape_class is None or self.is_full():
            return
        self._rubber = self._shape_class(event.x, event.y)

    def on_mouse_move(self, event):
        if self._rubber is None:
            return
        self._rubber.set_end(event.x, event.y)
        self._canvas.delete("rubber")
        self._rubber.show(self._canvas, rubber=True)

    def on_lb_up(self, event):
        if self._rubber is None:
            return
        shape, self._rubber = self._rubber, None
        shape.set_end(event.x, event.y)
        self._canvas.delete("rubber")
        self._pcshape.append(shape)
        shape.show(self._canvas)
        self._selected = None
        self._show_selection()
        self._notify()

    def on_paint(self, _event=None):
        self._canvas.delete("shape")
        for shape in self._pcshape:
            shape.show(self._canvas)
        self._show_selection()

    def select(self, index):
        self._selected = index
        self._show_selection()

    def _show_selection(self):
        self._canvas.delete("highlight")
        if self._selected is None:
            return
        box = self._canvas.bbox(self._pcshape[self._selected].tag)
        if box:
            x1, y1, x2, y2 = box
            self._canvas.create_rectangle(x1 - 5, y1 - 5, x2 + 5, y2 + 5, outline="red",
                                          width=2, dash=(6, 3), tags="highlight")

    def delete(self, index):
        del self._pcshape[index]
        self._selected = None
        self.on_paint()
        self._notify()

    def clear(self):
        self._pcshape.clear()
        self._rubber = None
        self._selected = None
        self._canvas.delete("all")
        self._notify()

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write("# Lab5: множина об’єктів (клас x1 y1 x2 y2)\n")
            for shape in self._pcshape:
                f.write(type(shape).__name__ + " " + " ".join(map(str, shape.coords())) + "\n")

    def load(self, path):
        shapes = []
        with open(path, encoding="utf-8") as f:
            for number, line in enumerate(f, start=1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split()
                cls = Shape.registry.get(parts[0])
                if cls is None or len(parts) != 5:
                    raise ValueError(f"Рядок {number}: невідомий формат «{line}»")
                try:
                    x1, y1, x2, y2 = map(int, parts[1:])
                except ValueError:
                    raise ValueError(f"Рядок {number}: координати мають бути цілими числами «{line}»")
                shape = cls(x1, y1)
                shape.set(x1, y1, x2, y2)
                shapes.append(shape)
        if len(shapes) > MAX_SHAPES:
            raise ValueError(f"У файлі більше {MAX_SHAPES} об’єктів")
        self._pcshape = shapes
        self._rubber = None
        self._selected = None
        self.on_paint()
        self._notify()
