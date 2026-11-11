from shape import Shape


class LineShape(Shape):
    NAME = "Лінія"
    ICON = "line"

    def show(self, canvas, rubber=False):
        canvas.create_line(self._x1, self._y1, self._x2, self._y2,
                           fill=self.COLOR, **self._look(rubber))
