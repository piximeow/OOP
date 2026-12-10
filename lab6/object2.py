import os
import random
import sys
import tkinter as tk

from ipc import MessageServer, geometry_from_fractions, PORT_OBJECT2

COLUMNS = 5


class Object2Window(tk.Tk):
    STATES = {
        "waiting": "очікування команди",
        "generating": "генерування вектора",
        "done": "дані записано в Clipboard",
    }

    def __init__(self):
        super().__init__()
        self.title("Object2")
        self.geometry("520x320")
        self._state = None
        self._values = []

        self._text = tk.Text(self, font=("Consolas", 11), wrap="none", state="disabled",
                             padx=8, pady=6)
        self._text.pack(fill="both", expand=True)
        self._status = tk.Label(self, anchor="w", relief="sunken", padx=6)
        self._status.pack(fill="x", side="bottom")

        self._server = MessageServer(self, PORT_OBJECT2, self._on_message)
        self.protocol("WM_DELETE_WINDOW", self._exit)
        self._set_state("waiting")

    def _set_state(self, state):
        self._state = state
        self._status.config(text=f"Стан: {self.STATES[state]}")

    def _on_message(self, message):
        command = message.get("cmd")
        if command == "hello":
            return {"status": "ok", "pid": os.getpid(), "state": self.STATES[self._state]}
        if command == "place":
            self.geometry(geometry_from_fractions(self, message["frame"]))
            self.deiconify()
            self.lift()
            return {"status": "ok"}
        if command == "generate":
            return self._generate(int(message["n"]), float(message["min"]), float(message["max"]))
        if command == "exit":
            self.after(100, self._exit)
            return {"status": "ok"}
        return {"status": "error", "text": f"Невідома команда {command}"}

    def _generate(self, n, low, high):
        self._set_state("generating")
        self._values = [random.uniform(low, high) for _ in range(n)]
        self._show_values()
        self.clipboard_clear()
        self.clipboard_append("\n".join(f"{v:.4f}" for v in self._values))
        self.update()
        self._set_state("done")
        return {"status": "ok", "count": n}

    def _show_values(self):
        lines = [f"Вектор із {len(self._values)} чисел типу double:", ""]
        for start in range(0, len(self._values), COLUMNS):
            row = self._values[start:start + COLUMNS]
            lines.append("".join(f"[{start + i:3}] {v:9.3f}   " for i, v in enumerate(row)))
        self._text.config(state="normal")
        self._text.delete("1.0", "end")
        self._text.insert("1.0", "\n".join(lines))
        self._text.config(state="disabled")

    def _exit(self):
        self._server.close()
        self.destroy()


if __name__ == "__main__":
    try:
        app = Object2Window()
    except OSError:
        sys.exit(0)
    app.mainloop()
