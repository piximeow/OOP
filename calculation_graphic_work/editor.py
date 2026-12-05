import json

WIDTHS = (1, 3, 5)
SHAPES = ("line", "rect", "ellipse")
CURSORS = {"pencil": "pencil", "line": "crosshair", "rect": "crosshair", "ellipse": "crosshair",
           "fill": "spraycan", "move": "fleur", "eraser": "dotbox", "hand": "hand2"}

OPTIONS = {"line": ("fill", "width", "smooth", "capstyle", "joinstyle"),
           "rectangle": ("outline", "fill", "width"),
           "oval": ("outline", "fill", "width")}


class Editor:
    def __init__(self, canvas):
        self._canvas = canvas
        self.mode = "pencil"
        self.color = "#000000"
        self.width = 3
        self._items = []
        self._current = None
        self._start = None
        self._last = None
        canvas.bind("<ButtonPress-1>", self.on_press)
        canvas.bind("<B1-Motion>", self.on_drag)
        canvas.bind("<ButtonRelease-1>", self.on_release)
        self.set_mode(self.mode)

    def set_mode(self, mode):
        self.mode = mode
        self._canvas.config(cursor=CURSORS.get(mode, ""))

    def next_width(self):
        index = WIDTHS.index(self.width) if self.width in WIDTHS else 0
        self.width = WIDTHS[(index + 1) % len(WIDTHS)]

    def count(self):
        return len(self._items)

    def _item_at(self, x, y):
        found = self._canvas.find_overlapping(x - 3, y - 3, x + 3, y + 3)
        if found:
            return found[-1]
        for item in reversed(self._items):
            x1, y1, x2, y2 = self._canvas.bbox(item)
            if x1 <= x <= x2 and y1 <= y <= y2:
                return item
        return None

    def _add(self, item):
        self._items.append(item)
        return item

    def _erase(self, x, y):
        item = self._item_at(x, y)
        if item is not None:
            self._canvas.delete(item)
            self._items.remove(item)

    def on_press(self, event):
        x, y = event.x, event.y
        self._start = self._last = (x, y)
        self._current = None
        if self.mode == "pencil":
            self._current = self._add(self._canvas.create_line(
                x, y, x + 1, y, fill=self.color, width=self.width, smooth=True,
                splinesteps=24, capstyle="round", joinstyle="round"))
        elif self.mode == "line":
            self._current = self._canvas.create_line(
                x, y, x, y, fill=self.color, width=1, dash=(6, 4))
        elif self.mode in ("rect", "ellipse"):
            create = self._canvas.create_rectangle if self.mode == "rect" else self._canvas.create_oval
            self._current = create(x, y, x, y, outline=self.color, width=1, dash=(6, 4))
        elif self.mode == "fill":
            item = self._item_at(x, y)
            if item is not None:
                self._canvas.itemconfig(item, fill=self.color)
        elif self.mode == "move":
            self._current = self._item_at(x, y)
        elif self.mode == "eraser":
            self._erase(x, y)

    def on_drag(self, event):
        x, y = event.x, event.y
        dx, dy = x - self._last[0], y - self._last[1]
        if self.mode == "pencil" and self._current is not None:
            self._canvas.coords(self._current, *self._canvas.coords(self._current), x, y)
        elif self.mode in SHAPES and self._current is not None:
            self._canvas.coords(self._current, *self._start, x, y)
        elif self.mode == "move" and self._current is not None:
            self._canvas.move(self._current, dx, dy)
        elif self.mode == "hand":
            self._canvas.move("all", dx, dy)
        elif self.mode == "eraser":
            self._erase(x, y)
        self._last = (x, y)

    def on_release(self, event):
        if self.mode in SHAPES and self._current is not None:
            self._canvas.delete(self._current)
            x1, y1 = self._start
            if abs(event.x - x1) > 2 or abs(event.y - y1) > 2:
                self._add(self._create_shape(x1, y1, event.x, event.y))
        self._current = None

    def _create_shape(self, x1, y1, x2, y2):
        if self.mode == "line":
            return self._canvas.create_line(x1, y1, x2, y2, fill=self.color, width=self.width,
                                            capstyle="round")
        if self.mode == "rect":
            return self._canvas.create_rectangle(x1, y1, x2, y2, outline=self.color,
                                                 width=self.width)
        return self._canvas.create_oval(x1, y1, x2, y2, outline=self.color, width=self.width)

    def zoom(self, factor):
        x = self._canvas.winfo_width() / 2
        y = self._canvas.winfo_height() / 2
        self._canvas.scale("all", x, y, factor, factor)

    def undo(self):
        if self._items:
            self._canvas.delete(self._items.pop())

    def clear(self):
        self._canvas.delete("all")
        self._items.clear()

    def save(self, path):
        shapes = []
        for item in self._items:
            kind = self._canvas.type(item)
            options = {name: self._canvas.itemcget(item, name) for name in OPTIONS[kind]}
            shapes.append({"type": kind, "coords": self._canvas.coords(item), "options": options})
        with open(path, "w", encoding="utf-8") as f:
            json.dump(shapes, f, ensure_ascii=False, indent=1)

    def load(self, path):
        with open(path, encoding="utf-8") as f:
            shapes = json.load(f)
        if not isinstance(shapes, list) or not all(isinstance(s, dict) for s in shapes):
            raise ValueError("Файл не містить списку об’єктів")
        for shape in shapes:
            if shape.get("type") not in OPTIONS or len(shape.get("coords", [])) < 4:
                raise ValueError(f"Невідомий об’єкт у файлі: {shape}")
        create = {"line": self._canvas.create_line, "rectangle": self._canvas.create_rectangle,
                  "oval": self._canvas.create_oval}
        old, self._items = self._items, []
        try:
            for shape in shapes:
                self._add(create[shape["type"]](*shape["coords"], **shape.get("options", {})))
        except Exception:
            for item in self._items:
                self._canvas.delete(item)
            self._items = old
            raise ValueError("Файл містить пошкоджений об’єкт")
        for item in old:
            self._canvas.delete(item)
