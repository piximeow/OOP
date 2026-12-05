import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox

from editor import Editor
from icons import create_icons
from toolwin import MyToolWinClass

VARIANT = 1
TOOLS = [
    ("pencil", "Олівець – малювання від руки", True),
    ("line", "Лінія", True),
    ("rect", "Прямокутник", True),
    ("ellipse", "Еліпс", True),
    ("fill", "Заливка об’єкта поточним кольором", True),
    ("move", "Пересування об’єкта", True),
    ("eraser", "Гумка – видалення об’єктів", True),
    ("hand", "Пересування позиції огляду", True),
    ("zoom_in", "Збільшити малюнок", False),
    ("zoom_out", "Зменшити малюнок", False),
    ("color", "Вибрати колір", False),
    ("width", "Змінити товщину лінії", False),
    ("undo", "Скасувати останній об’єкт", False),
    ("clear", "Очистити малюнок", False),
]
CONFIGS = {"2×7": (2, 7), "1×14": (1, 14), "14×1": (14, 1), "7×2": (7, 2)}
SIZES = {"Маленькі кнопки": 24, "Великі кнопки": 32}
FILE_TYPES = [("Малюнки (*.json)", "*.json"), ("Усі файли", "*.*")]


class EditorToolWin(MyToolWinClass):
    def __init__(self, main_window, editor):
        super().__init__(main_window, "ToolWin")
        self._main = main_window
        self._editor = editor
        self._actions = {
            "zoom_in": lambda: editor.zoom(1.25),
            "zoom_out": lambda: editor.zoom(0.8),
            "color": main_window.choose_color,
            "width": editor.next_width,
            "undo": editor.undo,
            "clear": editor.clear,
        }

    def on_button(self, index):
        key, _hint, fixed = TOOLS[index]
        if fixed:
            self._editor.set_mode(key)
        else:
            self._actions[key]()
        self._main.update_status()

    def on_close(self):
        self._main.on_toolwin_closed()


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Програма")
        self.geometry("820x540")

        self._toolwin_var = tk.BooleanVar(value=False)
        self._config_var = tk.StringVar(value="2×7")
        self._size_var = tk.StringVar(value="Великі кнопки")
        self._images = {}

        self._create_menu()
        self._status = tk.Label(self, anchor="w", bd=1, relief="sunken", padx=6)
        self._status.pack(side="bottom", fill="x")
        self._canvas = tk.Canvas(self, bg="white", highlightthickness=0)
        self._canvas.pack(fill="both", expand=True)

        self._editor = Editor(self._canvas)
        self._toolwin = EditorToolWin(self, self._editor)
        self._toolwin.set_hints([hint for _key, hint, _fixed in TOOLS])
        self._toolwin.set_fixed([i for i, tool in enumerate(TOOLS) if tool[2]])
        self._toolwin.check(0)

        self.protocol("WM_DELETE_WINDOW", self._exit)
        self.update_status()

    def _create_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Новий", command=self._new)
        file_menu.add_command(label="Відкрити…", command=self._open)
        file_menu.add_command(label="Зберегти як…", command=self._save)
        file_menu.add_separator()
        file_menu.add_command(label="Вихід", command=self._exit)
        menubar.add_cascade(label="Файл", menu=file_menu)

        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_checkbutton(label="Вікно ToolWin", variable=self._toolwin_var,
                                   command=self._toggle_toolwin)
        tools_menu.add_separator()
        for name in CONFIGS:
            tools_menu.add_radiobutton(label=f"Конфігурація {name}", variable=self._config_var,
                                       value=name, command=self._rebuild_toolwin)
        tools_menu.add_separator()
        for name in SIZES:
            tools_menu.add_radiobutton(label=name, variable=self._size_var,
                                       value=name, command=self._rebuild_toolwin)
        menubar.add_cascade(label="Засоби", menu=tools_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Про програму", command=self._about)
        menubar.add_cascade(label="Довідка", menu=help_menu)

        self.config(menu=menubar)

    def _open_toolwin(self):
        size = SIZES[self._size_var.get()]
        if size not in self._images:
            self._images[size] = create_icons(self, [key for key, _h, _f in TOOLS], size)
        self._toolwin.set_images(self._images[size])
        nx, ny = CONFIGS[self._config_var.get()]
        self._toolwin.create(nx, ny, size)
        self._toolwin_var.set(True)

    def _toggle_toolwin(self):
        if self._toolwin_var.get():
            self._open_toolwin()
        else:
            self._toolwin.close()

    def _rebuild_toolwin(self):
        if self._toolwin.is_open():
            self._open_toolwin()

    def on_toolwin_closed(self):
        self._toolwin_var.set(False)

    def choose_color(self):
        color = colorchooser.askcolor(self._editor.color, parent=self, title="Колір")[1]
        if color:
            self._editor.color = color

    def update_status(self):
        names = {key: hint for key, hint, _fixed in TOOLS}
        self._status.config(text=f"Режим: {names[self._editor.mode]}    "
                                 f"Колір: {self._editor.color}    "
                                 f"Товщина: {self._editor.width}")

    def _new(self):
        self._editor.clear()

    def _open(self):
        path = filedialog.askopenfilename(parent=self, filetypes=FILE_TYPES)
        if not path:
            return
        try:
            self._editor.load(path)
        except (OSError, ValueError, TypeError, tk.TclError) as error:
            messagebox.showerror("Помилка", f"Не вдалося відкрити файл:\n{error}", parent=self)

    def _save(self):
        path = filedialog.asksaveasfilename(parent=self, filetypes=FILE_TYPES,
                                            defaultextension=".json")
        if not path:
            return
        try:
            self._editor.save(path)
        except OSError as error:
            messagebox.showerror("Помилка", f"Не вдалося зберегти файл:\n{error}", parent=self)

    def _about(self):
        messagebox.showinfo(
            "Довідка",
            "РГР – модуль ToolWin\n"
            "Виконала: Поліщук Анна Валентинівна, ІМ-55\n"
            f"Варіант: {VARIANT}", parent=self)

    def _exit(self):
        self._toolwin.close(notify=False)
        self.destroy()


if __name__ == "__main__":
    MainWindow().mainloop()
