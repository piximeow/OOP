import tkinter as tk
from tkinter import messagebox

from point import PointShape
from line import LineShape
from rect import RectShape
from ellipse import EllipseShape
from line_oo import LineOOShape
from cube import CubeShape
from my_editor import MyEditor
from toolbar import Toolbar

VARIANT = 23
N = 124

TYPES = [PointShape, LineShape, RectShape, EllipseShape, LineOOShape, CubeShape]
CLASSES = {cls.NAME: cls for cls in TYPES}

editor = MyEditor(N)


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lab4")
        self.geometry("800x500")

        self._type_var = tk.StringVar()

        self._create_menu()
        toolbar = Toolbar(self, [(c.NAME, c.ICON, c.NAME) for c in TYPES], self._select)
        toolbar.pack(side="top", fill="x")

        self._canvas = tk.Canvas(self, bg="white", highlightthickness=0)
        self._canvas.pack(fill="both", expand=True)

        editor.attach(self._canvas)
        self._select(TYPES[0].NAME)

        self._canvas.bind("<ButtonPress-1>", editor.on_lb_down)
        self._canvas.bind("<B1-Motion>", editor.on_mouse_move)
        self._canvas.bind("<ButtonRelease-1>", editor.on_lb_up)
        self._canvas.bind("<Configure>", editor.on_paint)

    def _create_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Очистити", command=editor.clear)
        file_menu.add_separator()
        file_menu.add_command(label="Вихід", command=self.destroy)
        menubar.add_cascade(label="Файл", menu=file_menu)

        obj_menu = tk.Menu(menubar, tearoff=0, postcommand=self._on_init_menu_popup)
        for cls in TYPES:
            obj_menu.add_radiobutton(label=cls.NAME, variable=self._type_var, value=cls.NAME,
                                     command=lambda n=cls.NAME: self._select(n))
        menubar.add_cascade(label="Об’єкти", menu=obj_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Про програму", command=self._about)
        menubar.add_cascade(label="Довідка", menu=help_menu)

        self.config(menu=menubar)

    def _on_init_menu_popup(self):
        self._type_var.set(editor.current.NAME)

    def _select(self, name):
        editor.start(CLASSES[name])

    def _about(self):
        messagebox.showinfo(
            "Довідка",
            "Lab4 – графічний редактор об’єктів\n"
            "Виконала: Поліщук Анна Валентинівна, ІМ-55\n"
            f"Варіант: {VARIANT}")


if __name__ == "__main__":
    MainWindow().mainloop()
