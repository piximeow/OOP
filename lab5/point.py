from shape import Shape


class PointShape(Shape):
    NAME = "Крапка"
    ICON = "point"
    RADIUS = 3

    def show(self, canvas, rubber=False):
        r = self.RADIUS
        canvas.create_oval(self._x1 - r, self._y1 - r, self._x1 + r, self._y1 + r,
                           outline=self.COLOR, fill="" if rubber else self.COLOR,
                           **self._look(rubber))
