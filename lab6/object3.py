import math
import os
import sys
import tkinter as tk

from ipc import MessageServer, geometry_from_fractions, PORT_OBJECT3


def nice_ticks(low, high, count=6):
    if low == high:
        low, high = low - 1, high + 1
    raw = (high - low) / count
    power = 10 ** math.floor(math.log10(raw))
    step = min((m * power for m in (1, 2, 5, 10) if m * power >= raw))
    first = math.floor(low / step) * step
    last = math.ceil(high / step) * step
    ticks = []
    value = first
    while value <= last + step / 2:
        ticks.append(round(value, 10))
        value += step
    return ticks


class GraphView(tk.Canvas):
    LEFT, RIGHT, TOP, BOTTOM = 70, 25, 25, 45

    def __init__(self, master):
        super().__init__(master, bg="white", highlightthickness=0)
        self._values = []
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_values(self, values):
        self._values = list(values)
        self.redraw()

    def redraw(self):
        self.delete("all")
        if not self._values:
            self.create_text(self.winfo_width() / 2, self.winfo_height() / 2,
                             text="Немає даних", fill="gray")
            return
        w, h = self.winfo_width(), self.winfo_height()
        n = len(self._values)
        x_ticks = nice_ticks(0, max(n - 1, 1), min(10, max(n - 1, 1)))
        x_ticks = [t for t in x_ticks if t == int(t)]
        y_ticks = nice_ticks(min(self._values + [0]), max(self._values + [0]))
        x_lo, x_hi = x_ticks[0], x_ticks[-1]
        y_lo, y_hi = y_ticks[0], y_ticks[-1]

        def sx(x):
            return self.LEFT + (x - x_lo) / (x_hi - x_lo) * (w - self.LEFT - self.RIGHT)

        def sy(y):
            return h - self.BOTTOM - (y - y_lo) / (y_hi - y_lo) * (h - self.TOP - self.BOTTOM)

        for t in y_ticks:
            self.create_line(sx(x_lo), sy(t), sx(x_hi), sy(t), fill="#e6e6e6")
            self.create_text(sx(x_lo) - 8, sy(t), text=f"{t:g}", anchor="e")
        for t in x_ticks:
            self.create_line(sx(t), sy(y_lo), sx(t), sy(y_hi), fill="#e6e6e6")
            self.create_text(sx(t), sy(y_lo) + 6, text=f"{int(t)}", anchor="n")

        self.create_line(sx(x_lo), sy(0), sx(x_hi) + 15, sy(0), arrow="last", width=2)
        self.create_line(sx(x_lo), sy(y_lo), sx(x_lo), sy(y_hi) - 15, arrow="last", width=2)
        self.create_text(sx(x_hi) + 15, sy(0) - 10, text="x", anchor="e",
                         font=("Arial", 11, "italic"))
        self.create_text(sx(x_lo) + 10, sy(y_hi) - 10, text="y", anchor="w",
                         font=("Arial", 11, "italic"))

        points = [(sx(i), sy(v)) for i, v in enumerate(self._values)]
        if len(points) > 1:
            self.create_line(*[c for p in points for c in p], fill="#0050a0", width=2)
        for x, y in points:
            self.create_oval(x - 3, y - 3, x + 3, y + 3, fill="#0050a0", outline="")


class Object3Window(tk.Tk):
    STATES = {
        "waiting": "очікування команди",
        "reading": "читання даних із Clipboard",
        "drawn": "графік побудовано",
    }

    def __init__(self):
        super().__init__()
        self.title("Object3")
        self.geometry("520x360")
        self._state = None

        self._graph = GraphView(self)
        self._graph.pack(fill="both", expand=True)
        self._status = tk.Label(self, anchor="w", relief="sunken", padx=6)
        self._status.pack(fill="x", side="bottom")

        self._server = MessageServer(self, PORT_OBJECT3, self._on_message)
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
        if command == "plot":
            return self._plot_clipboard()
        if command == "exit":
            self.after(100, self._exit)
            return {"status": "ok"}
        return {"status": "error", "text": f"Невідома команда {command}"}

    def _plot_clipboard(self):
        self._set_state("reading")
        try:
            text = self.clipboard_get()
            values = [float(line) for line in text.split() if line.strip()]
        except (tk.TclError, ValueError):
            self._set_state("waiting")
            return {"status": "error", "text": "У Clipboard немає вектора чисел"}
        self._graph.set_values(values)
        self._set_state("drawn")
        return {"status": "ok", "count": len(values)}

    def _exit(self):
        self._server.close()
        self.destroy()


if __name__ == "__main__":
    try:
        app = Object3Window()
    except OSError:
        sys.exit(0)
    app.mainloop()
