import http.client
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

QUI = Path(__file__).resolve().parent / sys.argv[1]
filo, chiave = {"conn": None}, threading.Lock()
PROVE = QUI / "prove" / time.strftime("%Y-%m-%d_%H%M%S.jsonl")


def scrivi(riga: dict):
    PROVE.parent.mkdir(exist_ok=True)
    with PROVE.open("a") as f:
        f.write(json.dumps({"ora": time.strftime("%H:%M:%S"), **riga}, ensure_ascii=False) + "\n")


def alla_testa(dati: bytes) -> tuple:
    for prova in (1, 2):
        try:
            if filo["conn"] is None:
                filo["conn"] = http.client.HTTPConnection(os.environ["FLEET_HEAD"], 8766, timeout=10)
            filo["conn"].request("POST", "/", dati, {"Content-Length": str(len(dati))})
            r = filo["conn"].getresponse()
            corpo, numeri = r.read(), r.getheader("X-Numeri")
            scrivi(json.loads(numeri))
            return corpo, numeri
        except Exception as e:
            print(time.strftime("%H:%M:%S"), f"tentativo {prova}", type(e).__name__, e, flush=True)
            filo["conn"].close()
            filo["conn"] = None
            if prova == 2:
                raise


class Pagina(BaseHTTPRequestHandler):
    def do_GET(self):
        self.rispondi((QUI / "index.html").read_bytes(), "text/html; charset=utf-8")

    def do_POST(self):
        dati = self.rfile.read(int(self.headers["Content-Length"]))
        if self.path == "/nota":
            scrivi({"nota": dati.decode(errors="replace")})
            return self.rispondi(b"", "text/plain")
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
