import json
import os
import sys
import threading
from collections import deque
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
chiave, stato = threading.Lock(), {"fotogrammi": 0, "config": None, "codice": None, "sorgente": None}
ricordo, medie = {}, {k: deque(maxlen=50) for k in ("configurazione", "identita", "dove")}


def simile(a: tuple, b: tuple) -> float:
    return 100 * float(a[0] @ b[0]) / (float(np.linalg.norm(a[0]) * np.linalg.norm(b[0])) + 1e-30)


def misura(config: tuple, codice: tuple):
    if stato["config"] and config != stato["config"]:
        ricordo[stato["config"]] = stato["codice"]
    altri = [(k, v) for k, v in ricordo.items() if k != config]
    for nome, conto, scelti in (("configurazione", simile, [v for k, v in ricordo.items() if k == config]), ("identita", simile, [v for k, v in altri if k[0] == config[0]]),
                                ("dove", simile, [v for k, v in altri if k[0] != config[0] and k[1:] == config[1:]])):
        if scelti:
            medie[nome].append(sum(conto(codice, v) for v in scelti) / len(scelti))
    stato["config"], stato["codice"] = config, codice


def giro(F: np.ndarray, config: tuple | None) -> tuple:
    with chiave:
        sorgente = "forme" if config else "webcam"
        if stato["sorgente"] not in (None, sorgente):
            for c in corpi:
                c.send(("nasci",))
            ricordo.clear()
            [v.clear() for v in medie.values()]
            stato.update(fotogrammi=0, config=None, codice=None)
        stato["sorgente"] = sorgente
        F = F.reshape(H, W)
        foglie = albero(F, 8 * B)
        for k, c in enumerate(corpi):
            c.send(("vedi", np.stack([f[4] for f in foglie[k::B]]).astype(np.float32)))
        generata, vista, righe, pezzi, codice = np.zeros((H, W)), np.zeros((H, W), np.uint8), [], [], []
        for k, c in enumerate(corpi):
            g, cosa, numeri, m, tasselli = c.recv()
            sbagli = []
            for (_, y, x, s, _), gj, mj in zip(foglie[k::B], g, m):
                qui = (slice(y, y + 30 * s), slice(x, x + 40 * s))
                generata[qui], vista[qui] = np.repeat(np.repeat(gj.clip(0, 255), s, 0), s, 1), np.repeat(np.repeat(mj, s, 0), s, 1)
                vista[y, x:x + 40 * s], vista[y:y + 30 * s, x] = 255, 255
                sbagli.append(np.abs(F[qui] - generata[qui]).ravel())
            numeri.update(matrici=len(sbagli), errore=round(float(np.concatenate(sbagli).mean()), 2))
            pezzi.append(tasselli)
            codice.append(cosa)
            righe.append([nomi[k][-6:], len(numeri["accesi"]), numeri])
        if config and config[1]:
            misura(config, (np.concatenate(codice),))
        stato["fotogrammi"] += 1
        return generata.astype(np.uint8).tobytes() + vista.tobytes() + np.concatenate(pezzi).tobytes(), {"sorgente": sorgente, "fotogrammi": stato["fotogrammi"], "errore": round(float(np.abs(F - generata).mean()), 2), "corpi": righe,
                "matrici": [sum(f[3] == s for f in foglie) for s in (8, 4, 2, 1)],
                **{k: round(sum(v) / len(v)) if v else None for k, v in medie.items()}}


class Pagina(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_POST(self):
        dati = self.rfile.read(int(self.headers["Content-Length"]))
        extra = tuple(dati[W * H:W * H + 3])
        corpo, numeri = giro(np.frombuffer(dati[:W * H], np.uint8), extra if len(extra) == 3 and extra[0] else None)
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
