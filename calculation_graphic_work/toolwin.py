import tkinter as tk
from abc import ABC, abstractmethod


class MyToolWinClass(ABC):
    def __init__(self, master, title="ToolWin"):
        self._master = master
        self._title = title
        self._window = None
        self._buttons = []
        self._images = []
        self._hints = []
        self._fixed = set()
        self._checked = None
        self._position = None
        self._normal_bg = None
        self._nx = 1
        self._cell = 0

    def set_images(self, images):
        self._images = list(images)

    def set_hints(self, hints):
        self._hints = list(hints)

    def set_fixed(self, indexes):
        self._fixed = set(indexes)

    def create(self, nx, ny, buttonsize, x=None, y=None):
        if nx < 1 or ny < 1 or buttonsize < 8:
            raise ValueError("Неправильні розміри вікна ToolWin")
        if nx * ny < len(self._images):
            raise ValueError(f"У сітці {nx}×{ny} не вміщається {len(self._images)} кнопок")
        self.close(notify=False)
        if x is not None and y is not None:
            self._position = (x, y)
        if self._position is None:
            self._position = (self._master.winfo_rootx() + 12, self._master.winfo_rooty() + 12)

        self._window = tk.Toplevel(self._master)
        self._window.title(self._title)
        self._window.resizable(True, True)
        self._window.transient(self._master)
        try:
            self._window.attributes("-toolwindow", True)
        except tk.TclError:
            pass
        self._window.geometry(f"+{self._position[0]}+{self._position[1]}")
        self._window.protocol("WM_DELETE_WINDOW", self.close)

        self._buttons = []
        for index, image in enumerate(self._images):
            button = tk.Button(self._window, image=image, width=buttonsize, height=buttonsize,
                               bd=2, relief="raised", highlightthickness=0,
                               command=lambda n=index: self._on_click(n))
            button.bind("<Enter>", lambda _e, n=index: self._show_hint(n))
            button.bind("<Leave>", lambda _e: self._show_hint(None))
            self._buttons.append(button)
        self._place(nx)
        if self._buttons:
            self._normal_bg = self._buttons[0].cget("bg")
            self._cell = self._buttons[0].winfo_reqwidth()
            self._window.minsize(self._cell, self._cell)
        self._window.bind("<Configure>", self._on_resize)
        if self._checked is not None:
            self.check(self._checked)

    def close(self, notify=True):
        if self._window is None:
            return
        self._position = (self._window.winfo_x(), self._window.winfo_y())
        self._window.destroy()
        self._window = None
        self._buttons = []
        if notify:
            self.on_close()

    def is_open(self):
        return self._window is not None

    def check(self, index):
        self._checked = index
        for i, button in enumerate(self._buttons):
            if i in self._fixed:
                button.config(relief="sunken" if i == index else "raised",
                              bg="#cfe3f7" if i == index else self._normal_bg)

    def _place(self, nx):
        self._nx = nx
        for index, button in enumerate(self._buttons):
            button.grid(row=index // nx, column=index % nx)

    def _on_resize(self, event):
        if event.widget is not self._window or not self._cell:
            return
        nx = max(1, min(len(self._buttons), event.width // self._cell))
        if nx != self._nx:
            self._place(nx)

    def _on_click(self, index):
        if index in self._fixed:
            self.check(index)
        self.on_button(index)

    def _show_hint(self, index):
        if self._window is None:
            return
        if index is not None and index < len(self._hints):
            self._window.title(self._hints[index])
        else:
            self._window.title(self._title)

    @abstractmethod
    def on_button(self, index):
        pass

    def on_close(self):
        pass
