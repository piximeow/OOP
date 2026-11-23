import tkinter as tk
from tkinter import ttk


class MyTable:
    def __init__(self, master, columns, title="Таблиця",
                 on_select=None, on_delete=None, on_close=None):
        self._on_select = on_select
        self._on_delete = on_delete
        self._on_close = on_close

        self._window = tk.Toplevel(master)
        self._window.title(title)
        self._window.geometry("520x300")
        self._window.transient(master)
        self._window.protocol("WM_DELETE_WINDOW", self._on_window_close)

        frame = tk.Frame(self._window)
        frame.pack(fill="both", expand=True, padx=6, pady=6)
        self._tree = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
        for name in columns:
            self._tree.heading(name, text=name)
            self._tree.column(name, width=70, anchor="center")
        self._tree.column(columns[0], width=170, anchor="w")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=scroll.set)
        self._tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        tk.Button(self._window, text="Видалити виділений об’єкт",
                  command=self._on_delete_click).pack(pady=(0, 6))

        self._tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self._window.withdraw()

    def show(self):
        self._window.deiconify()
        self._window.lift()

    def hide(self):
        self._window.withdraw()

    def set_rows(self, rows):
        self._tree.delete(*self._tree.get_children())
        for i, row in enumerate(rows):
            self._tree.insert("", "end", iid=str(i), values=row)

    def destroy(self):
        self._window.destroy()

    def _selected_index(self):
        selection = self._tree.selection()
        return int(selection[0]) if selection else None

    def _on_tree_select(self, _event):
        if self._on_select:
            self._on_select(self._selected_index())

    def _on_delete_click(self):
        index = self._selected_index()
        if index is not None and self._on_delete:
            self._on_delete(index)

    def _on_window_close(self):
        self.hide()
        if self._on_close:
            self._on_close()
