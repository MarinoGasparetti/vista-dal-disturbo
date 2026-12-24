import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from multiprocessing.connection import Listener

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

B, CORPI, WEB, W, H = int(sys.argv[1]), 8899, 8766, 320, 240
ascolta = Listener(("0.0.0.0", CORPI), authkey=os.environ["FLEET_KEY"].encode())
corpi = [ascolta.accept() for _ in range(B)]
nomi = [c.recv() for c in corpi]
L, S = 8, 0
for k, c in enumerate(corpi):
    c.send((k, L, S))
print("corpi:", nomi, flush=True)
chiave, stato = threading.Lock(), {"fotogrammi": 0, "chiavi": np.full((H // L) * (W // L), -1, np.int64)}
g = np.pad(np.arange((H // L) * (W // L)).reshape(H // L, W // L), 1, constant_values=-1)
vicini = np.stack([g[:-2, 1:-1], g[2:, 1:-1], g[1:-1, :-2], g[1:-1, 2:]], -1).reshape(-1, 4)


def giro(F: np.ndarray) -> tuple:
    with chiave:
        T = sliding_window_view(np.pad(F // 16, S, mode="edge"), (L + 2 * S, L + 2 * S))[::L, ::L].reshape(-1, (L + 2 * S) ** 2).astype(np.uint8)
        nv = np.where(vicini >= 0, stato["chiavi"][vicini], -1)
        for k, c in enumerate(corpi):
            c.send(("vedi", T[k::B], nv[k::B]))
        fuori, righe = np.zeros((len(T), L * L), np.uint8), []
        for k, c in enumerate(corpi):
            f, forme, riconosce, rumore, scelta = c.recv()
            fuori[k::B] = f
            stato["chiavi"][k::B] = k * 2**40 + scelta
            righe.append([nomi[k][-6:], forme, riconosce])
        costruita = (fuori.astype(np.int16) * 16 + 8).reshape(H // L, W // L, L, L).transpose(0, 2, 1, 3).reshape(H, W)
        stato["fotogrammi"] += 1
        return costruita.clip(0, 255).astype(np.uint8).tobytes(), {"fotogrammi": stato["fotogrammi"], "errore": round(float(np.abs(F - costruita).mean()), 1), "corpi": righe}


class Pagina(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_POST(self):
        F = np.frombuffer(self.rfile.read(W * H), np.uint8).reshape(H, W).astype(np.int16)
        corpo, numeri = giro(F)
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("X-Numeri", json.dumps(numeri))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("0.0.0.0", WEB), Pagina)
threading.Thread(target=server.serve_forever, daemon=True).start()
print("testa pronta su", WEB, flush=True)
threading.Event().wait()
