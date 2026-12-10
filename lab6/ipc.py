import json
import queue
import socket
import threading

HOST = "127.0.0.1"
PORT_OBJECT2 = 50602
PORT_OBJECT3 = 50603


def send_message(port, message, timeout=10.0):
    with socket.create_connection((HOST, port), timeout=timeout) as sock:
        sock.sendall((json.dumps(message) + "\n").encode("utf-8"))
        with sock.makefile(encoding="utf-8") as stream:
            line = stream.readline()
    if not line:
        raise ConnectionError("Немає відповіді від програми")
    return json.loads(line)


def geometry_from_fractions(window, frame):
    sw, sh = window.winfo_screenwidth(), window.winfo_screenheight()
    x, y, w, h = frame
    return f"{int(w * sw)}x{int(h * sh)}+{int(x * sw)}+{int(y * sh)}"


def is_running(port):
    try:
        with socket.create_connection((HOST, port), timeout=0.3):
            return True
    except OSError:
        return False


class MessageServer:
    def __init__(self, root, port, handler):
        self._root = root
        self._handler = handler
        self._queue = queue.Queue()
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.bind((HOST, port))
        self._sock.listen()
        threading.Thread(target=self._accept_loop, daemon=True).start()
        self._root.after(50, self._poll)

    def _accept_loop(self):
        while True:
            try:
                conn, _addr = self._sock.accept()
            except OSError:
                return
            threading.Thread(target=self._read, args=(conn,), daemon=True).start()

    def _read(self, conn):
        try:
            with conn.makefile(encoding="utf-8") as stream:
                line = stream.readline()
        except OSError:
            line = ""
        if line:
            self._queue.put((json.loads(line), conn))
        else:
            conn.close()

    def _poll(self):
        while not self._queue.empty():
            message, conn = self._queue.get()
            try:
                reply = self._handler(message)
            except Exception as error:
                reply = {"status": "error", "text": str(error)}
            try:
                conn.sendall((json.dumps(reply) + "\n").encode("utf-8"))
            except OSError:
                pass
            conn.close()
        self._root.after(50, self._poll)

    def close(self):
        self._sock.close()
