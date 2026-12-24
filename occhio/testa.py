import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from multiprocessing.connection import Listener

import numpy as np

from albero import albero

B, CORPI, WEB, W, H = int(sys.argv[1]), 8899, 8766, 320, 240
ascolta = Listener(("0.0.0.0", CORPI), authkey=os.environ["FLEET_KEY"].encode())
corpi = [ascolta.accept() for _ in range(B)]
nomi = [c.recv() for c in corpi]
for k, c in enumerate(corpi):
    c.send((40, 30, k))
print("corpi:", nomi, flush=True)
chiave, visti = threading.Lock(), [0]


def giro(F: np.ndarray) -> tuple:
    with chiave:
        foglie = albero(F, 8 * B)
        for k, c in enumerate(corpi):
            c.send(np.stack([f[4] for f in foglie[k::B]]).astype(np.float32))
        generata, vista, righe, pezzi = np.zeros((H, W)), np.zeros((H, W), np.uint8), [], []
        for k, c in enumerate(corpi):
            g, numeri, m, tasselli = c.recv()
            sbagli = []
            for (_, y, x, s, _), gj, mj in zip(foglie[k::B], g, m):
                qui = (slice(y, y + 30 * s), slice(x, x + 40 * s))
                generata[qui], vista[qui] = np.repeat(np.repeat(gj.clip(0, 255), s, 0), s, 1), np.repeat(np.repeat(mj, s, 0), s, 1)
                sbagli.append(np.abs(F[qui] - generata[qui]).ravel())
            numeri.update(matrici=len(sbagli), errore=round(float(np.concatenate(sbagli).mean()), 2))
            pezzi.append(tasselli)
            righe.append([nomi[k][-6:], len(numeri["accesi"]), numeri])
        visti[0] += 1
        return generata.astype(np.uint8).tobytes() + vista.tobytes() + np.concatenate(pezzi).tobytes(), {"fotogrammi": visti[0], "errore": round(float(np.abs(F - generata).mean()), 2), "corpi": righe,
                "matrici": [sum(f[3] == s for f in foglie) for s in (8, 4, 2, 1)]}


class Pagina(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_POST(self):
        corpo, numeri = giro(np.frombuffer(self.rfile.read(int(self.headers["Content-Length"]))[:W * H], np.uint8).reshape(H, W))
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
