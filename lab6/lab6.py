import os
import queue
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox

from ipc import send_message, is_running, PORT_OBJECT2, PORT_OBJECT3

VARIANT = 23 % 4
HERE = os.path.dirname(os.path.abspath(__file__))


class ObjectProxy:
    def __init__(self, name, port, script):
        self.name = name
        self._port = port
        self._script = os.path.join(HERE, script)

    def ensure_running(self, log):
        if is_running(self._port):
            log(f"{self.name} вже запущена")
        else:
            log(f"{self.name} не знайдено – запуск програми")
            python = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
            if not os.path.exists(python):
                python = sys.executable
            subprocess.Popen([python, self._script], cwd=HERE,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            deadline = time.time() + 10
            while not is_running(self._port):
                if time.time() > deadline:
                    raise TimeoutError(f"{self.name} не відповідає")
                time.sleep(0.1)
        reply = self.send({"cmd": "hello"}, log)
        log(f"{self.name}: PID = {reply['pid']}, стан – {reply['state']}")

    def send(self, message, log):
        log(f"Lab6 → {self.name}: {message['cmd']}")
        reply = send_message(self._port, message)
        if reply.get("status") != "ok":
            raise RuntimeError(f"{self.name}: {reply.get('text', 'помилка')}")
        log(f"{self.name} → Lab6: ok")
        return reply

    def stop(self):
        if is_running(self._port):
            try:
                send_message(self._port, {"cmd": "exit"}, timeout=2)
            except OSError:
                pass


class ParamsDialog(tk.Toplevel):
    def __init__(self, master, on_execute):
        super().__init__(master)
        self.title("Параметри")
        self.resizable(False, False)
        self.transient(master)
        self._on_execute = on_execute
        self._vars = {}
        for row, (key, label, default) in enumerate([
            ("n", "Кількість чисел n:", "20"),
            ("min", "Мінімум Min:", "-10"),
            ("max", "Максимум Max:", "10"),
        ]):
            tk.Label(self, text=label).grid(row=row, column=0, sticky="w", padx=10, pady=5)
            var = tk.StringVar(value=default)
            tk.Entry(self, textvariable=var, width=12).grid(row=row, column=1, padx=10, pady=5)
            self._vars[key] = var
        buttons = tk.Frame(self)
        buttons.grid(row=3, column=0, columnspan=2, pady=10)
        self.execute_button = tk.Button(buttons, text="Виконати", width=12, command=self._ok)
        self.execute_button.pack(side="left", padx=5)
        tk.Button(buttons, text="Скасувати", width=12, command=self.destroy).pack(side="left", padx=5)
        self.bind("<Return>", lambda _e: self._ok())
        self.grab_set()

    def set_values(self, n, low, high):
        self._vars["n"].set(str(n))
        self._vars["min"].set(str(low))
        self._vars["max"].set(str(high))

    def _ok(self):
        try:
            n = int(self._vars["n"].get())
            low = float(self._vars["min"].get())
            high = float(self._vars["max"].get())
        except ValueError:
            messagebox.showerror("Помилка", "Введіть числові значення.", parent=self)
            return
        if not 2 <= n <= 1000 or low >= high:
            messagebox.showerror("Помилка", "Потрібно 2 ≤ n ≤ 1000 та Min < Max.", parent=self)
            return
        self.destroy()
        self._on_execute(n, low, high)


class Lab6Window(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lab6")
        self.geometry("440x420+20+20")
        self._object2 = ObjectProxy("Object2", PORT_OBJECT2, "object2.py")
        self._object3 = ObjectProxy("Object3", PORT_OBJECT3, "object3.py")
        self._log_queue = queue.Queue()
        self._busy = False

        menubar = tk.Menu(self)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Вихід", command=self._exit)
        menubar.add_cascade(label="Файл", menu=file_menu)
        self._task_menu = tk.Menu(menubar, tearoff=0)
        self._task_menu.add_command(label="Виконати…", command=self.open_dialog)
        menubar.add_cascade(label="Завдання", menu=self._task_menu)
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Про програму", command=self._about)
        menubar.add_cascade(label="Довідка", menu=help_menu)
        self.config(menu=menubar)

        tk.Label(self, text="Журнал повідомлень:", anchor="w").pack(fill="x", padx=8, pady=(6, 0))
        self._log = tk.Listbox(self, font=("Consolas", 10))
        self._log.pack(fill="both", expand=True, padx=8, pady=6)

        self.protocol("WM_DELETE_WINDOW", self._exit)
        self.after(50, self._poll_log)

    def open_dialog(self):
        if self._busy:
            return None
        return ParamsDialog(self, self._start)

    def _start(self, n, low, high):
        self._busy = True
        self._task_menu.entryconfig(0, state="disabled")
        self._log.delete(0, "end")
        frames = self._layout()
        threading.Thread(target=self._run, args=(n, low, high, frames), daemon=True).start()

    def _layout(self):
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        x, top, gap, bottom = 480, 20, 50, 110
        w = sw - x - 30
        h = (sh - top - gap - bottom) // 2
        frame2 = (x / sw, top / sh, w / sw, h / sh)
        frame3 = (x / sw, (top + h + gap) / sh, w / sw, h / sh)
        return frame2, frame3

    def _run(self, n, low, high, frames):
        log = self._log_queue.put
        try:
            log(f"Параметри: n = {n}, Min = {low:g}, Max = {high:g}")
            self._object2.ensure_running(log)
            self._object3.ensure_running(log)
            self._object2.send({"cmd": "place", "frame": frames[0]}, log)
            self._object3.send({"cmd": "place", "frame": frames[1]}, log)
            self._object2.send({"cmd": "generate", "n": n, "min": low, "max": high}, log)
            log("Object2 записала вектор у Clipboard")
            self._object3.send({"cmd": "plot"}, log)
            log("Готово: Object3 побудувала графік")
        except Exception as error:
            log(f"ПОМИЛКА: {error}")
        log(None)

    def _poll_log(self):
        while not self._log_queue.empty():
            line = self._log_queue.get()
            if line is None:
                self._busy = False
                self._task_menu.entryconfig(0, state="normal")
            else:
                self._log.insert("end", line)
                self._log.see("end")
        self.after(50, self._poll_log)

    def _about(self):
        messagebox.showinfo(
            "Довідка",
            "Lab6 – менеджер програм Object2 та Object3\n"
            "Виконала: Поліщук Анна Валентинівна, ІМ-55\n"
            f"Варіант: 23 mod 4 = {VARIANT}")

    def _exit(self):
        self._object2.stop()
        self._object3.stop()
        self.destroy()


if __name__ == "__main__":
    Lab6Window().mainloop()
