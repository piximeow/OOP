from shape import Shape


class RectShape(Shape):
    NAME = "Прямокутник"
    ICON = "rect"

    def show(self, canvas, rubber=False):
        canvas.create_rectangle(self._x1, self._y1, self._x2, self._y2,
                                outline=self.COLOR, **self._look(rubber))
