import os
import tkinter as tk
from tkinter import filedialog, messagebox

from shapes import shape_types
from my_editor import MyEditor, MAX_SHAPES
from my_table import MyTable
from toolbar import Toolbar

VARIANT = 23
COLUMNS = ("Тип", "x1", "y1", "x2", "y2")
FILE_TYPES = [("Текстові файли", "*.txt"), ("Усі файли", "*.*")]


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("800x500")
        self._types = shape_types()
        self._classes = {cls.NAME: cls for cls in self._types}
        self._file_name = None

        self._type_var = tk.StringVar()
        self._table_var = tk.BooleanVar(value=False)

        self._create_menu()
        toolbar = Toolbar(self, [(c.NAME, c.ICON, c.NAME) for c in self._types], self._select)
        toolbar.pack(side="top", fill="x")

        self._canvas = tk.Canvas(self, bg="white", highlightthickness=0)
        self._canvas.pack(fill="both", expand=True)

        editor = MyEditor.instance()
        editor.attach(self._canvas)
        editor.subscribe(self._on_editor_changed)
        self._select(self._types[0].NAME)

        self._table = MyTable(self, COLUMNS, "Таблиця об’єктів",
                              on_select=self._on_table_select,
                              on_delete=self._on_table_delete,
                              on_close=self._on_table_closed)

        self._canvas.bind("<ButtonPress-1>", self._on_lb_down)
        self._canvas.bind("<B1-Motion>", editor.on_mouse_move)
        self._canvas.bind("<ButtonRelease-1>", editor.on_lb_up)
        self._canvas.bind("<Configure>", editor.on_paint)
        self.protocol("WM_DELETE_WINDOW", self._exit)
        self._update_title()

    def _create_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Новий", command=self._new)
        file_menu.add_command(label="Відкрити…", command=self._open)
        file_menu.add_command(label="Зберегти як…", command=self._save)
        file_menu.add_separator()
        file_menu.add_command(label="Вихід", command=self._exit)
        menubar.add_cascade(label="Файл", menu=file_menu)

        obj_menu = tk.Menu(menubar, tearoff=0, postcommand=self._on_init_menu_popup)
        for cls in self._types:
            obj_menu.add_radiobutton(label=cls.NAME, variable=self._type_var, value=cls.NAME,
                                     command=lambda n=cls.NAME: self._select(n))
        menubar.add_cascade(label="Об’єкти", menu=obj_menu)

        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_checkbutton(label="Таблиця об’єктів", variable=self._table_var,
                                  command=self._toggle_table)
        menubar.add_cascade(label="Вигляд", menu=view_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Про програму", command=self._about)
        menubar.add_cascade(label="Довідка", menu=help_menu)

        self.config(menu=menubar)

    def _update_title(self):
        name = os.path.basename(self._file_name) if self._file_name else "без назви"
        self.title(f"Lab5 – {name}")

    def _on_init_menu_popup(self):
        self._type_var.set(MyEditor.instance().current.NAME)

    def _select(self, name):
        MyEditor.instance().start(self._classes[name])

    def _on_lb_down(self, event):
        editor = MyEditor.instance()
        if editor.is_full():
            messagebox.showwarning("Увага", f"Масив заповнено ({MAX_SHAPES} об’єктів).")
            return
        editor.on_lb_down(event)

    def _on_editor_changed(self):
        self._table.set_rows(MyEditor.instance().rows())

    def _toggle_table(self):
        if self._table_var.get():
            self._table.show()
        else:
            self._table.hide()

    def _on_table_select(self, index):
        MyEditor.instance().select(index)

    def _on_table_delete(self, index):
        MyEditor.instance().delete(index)

    def _on_table_closed(self):
        self._table_var.set(False)

    def _new(self):
        MyEditor.instance().clear()
        self._file_name = None
        self._update_title()

    def _open(self):
        path = filedialog.askopenfilename(parent=self, filetypes=FILE_TYPES)
        if not path:
            return
        try:
            MyEditor.instance().load(path)
        except (OSError, ValueError) as error:
            messagebox.showerror("Помилка", f"Не вдалося відкрити файл:\n{error}")
            return
        self._file_name = path
        self._update_title()

    def _save(self):
        path = filedialog.asksaveasfilename(parent=self, filetypes=FILE_TYPES,
                                            defaultextension=".txt")
        if not path:
            return
        try:
            MyEditor.instance().save(path)
        except OSError as error:
            messagebox.showerror("Помилка", f"Не вдалося зберегти файл:\n{error}")
            return
        self._file_name = path
        self._update_title()

    def _about(self):
        messagebox.showinfo(
            "Довідка",
            "Lab5 – багатовіконний графічний редактор об’єктів\n"
            "Виконала: Поліщук Анна Валентинівна, ІМ-55\n"
            f"Варіант: {VARIANT}")

    def _exit(self):
        self._table.destroy()
        self.destroy()


if __name__ == "__main__":
    MainWindow().mainloop()
