from shape import Shape


class EllipseShape(Shape):
    NAME = "Еліпс"
    ICON = "ellipse"
    FILL = "gray"

    def show(self, canvas, rubber=False):
        dx = self._x2 - self._x1
        dy = self._y2 - self._y1
        canvas.create_oval(self._x1 - dx, self._y1 - dy, self._x1 + dx, self._y1 + dy,
                           outline=self.COLOR, fill="" if rubber else self.FILL,
                           **self._look(rubber))
