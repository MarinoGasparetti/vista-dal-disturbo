import http.client
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

QUI = Path(__file__).resolve().parent
filo, chiave = {"conn": None}, threading.Lock()


def alla_testa(dati: bytes) -> tuple:
    for prova in (1, 2):
        try:
            if filo["conn"] is None:
                filo["conn"] = http.client.HTTPConnection(os.environ["FLEET_HEAD"], 8766, timeout=10)
            filo["conn"].request("POST", "/", dati, {"Content-Length": str(len(dati))})
            r = filo["conn"].getresponse()
            return r.read(), r.getheader("X-Numeri")
        except Exception:
            filo["conn"].close()
            filo["conn"] = None
            if prova == 2:
                raise


class Pagina(BaseHTTPRequestHandler):
    def do_GET(self):
        self.rispondi((QUI / "index.html").read_bytes(), "text/html; charset=utf-8")

    def do_POST(self):
        dati = self.rfile.read(int(self.headers["Content-Length"]))
        try:
            with chiave:
                corpo, numeri = alla_testa(dati)
            self.rispondi(corpo, "application/octet-stream", numeri)
        except Exception as e:
            self.rispondi(b"", "text/plain", "", 502, f"{type(e).__name__}: {e}"[:200])

    def rispondi(self, corpo: bytes, tipo: str, numeri: str = "", stato: int = 200, errore: str = ""):
        self.send_response(stato)
        self.send_header("X-Errore", errore.encode("ascii", "replace").decode())
        self.send_header("Content-Type", tipo)
        self.send_header("X-Numeri", numeri)
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("127.0.0.1", 8765), Pagina).serve_forever()
