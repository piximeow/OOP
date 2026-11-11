from tkinter import messagebox


class MyEditor:
    def __init__(self, size):
        self._size = size
        self._pcshape = []
        self._shape_class = None
        self._rubber = None
        self._canvas = None

    def attach(self, canvas):
        self._canvas = canvas

    def start(self, shape_class):
        self._shape_class = shape_class
        self._rubber = None

    @property
    def current(self):
        return self._shape_class

    def on_lb_down(self, event):
        if self._shape_class is None:
            return
        if len(self._pcshape) >= self._size:
            messagebox.showwarning("Увага", f"Масив заповнено ({self._size} об’єктів).")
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

    def on_paint(self, _event=None):
        self._canvas.delete("shape")
        for shape in self._pcshape:
            shape.show(self._canvas)

    def clear(self):
        self._pcshape.clear()
        self._rubber = None
        self._canvas.delete("all")
