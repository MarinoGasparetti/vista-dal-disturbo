import json
import os
import sys
import threading
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from multiprocessing.connection import Listener

import numpy as np

B, CORPI, WEB, W, H = int(sys.argv[1]), 8899, 8766, 320, 240
ascolta = Listener(("0.0.0.0", CORPI), authkey=os.environ["FLEET_KEY"].encode())
corpi = [ascolta.accept() for _ in range(B)]
nomi = [c.recv() for c in corpi]
for c in corpi:
    c.send((W, H))
print("corpi:", nomi, flush=True)
chiave, stato = threading.Lock(), {"fotogrammi": 0, "config": None, "codice": set(), "sorgente": None}
ricordo, medie = {}, {k: deque(maxlen=50) for k in ("configurazione", "identita", "dove")}


def simile(a: set, b: set) -> float:
    return len(a & b) / max(len(a | b), 1)


def misura(config: tuple, codice: set):
    if stato["config"] and config != stato["config"]:
        ricordo[stato["config"]] = stato["codice"]
    if config in ricordo:
        medie["configurazione"].append(simile(codice, ricordo[config]))
    altrove = [v for k, v in ricordo.items() if k[0] == config[0] and k != config]
    qui = [v for k, v in ricordo.items() if k[0] != config[0] and k[1:] == config[1:]]
    for nome, scelti in (("identita", altrove), ("dove", qui)):
        if scelti:
            medie[nome].append(sum(simile(codice, v) for v in scelti) / len(scelti))
    stato["config"], stato["codice"] = config, codice


def giro(F: np.ndarray, config: tuple | None) -> tuple:
    with chiave:
        sorgente = "forme" if config else "webcam"
        if stato["sorgente"] not in (None, sorgente):
            for c in corpi:
                c.send(("nasci",))
            ricordo.clear()
            [v.clear() for v in medie.values()]
            stato.update(fotogrammi=0, config=None, codice=set())
        stato["sorgente"] = sorgente
        for c in corpi:
            c.send(("vedi", F))
        generata, righe, strisce, codice, luci, fila = np.zeros(W * H), [], [], set(), [], 0
        for k, c in enumerate(corpi):
            g, accesi, nati, sedimentati, s = c.recv()
            generata += g
            strisce.append(s)
            luci += [fila + int(a) - nati + len(s) for a in accesi if a >= nati - len(s)]
            fila += len(s)
            codice |= set((accesi + (k << 32)).tolist())
            righe.append([nomi[k][-6:], len(accesi), nati, sedimentati])
        if config and config[1]:
            misura(config, codice)
        generata = generata.clip(0, 255)
        stato["fotogrammi"] += 1
        return generata.astype(np.uint8).tobytes() + np.concatenate(strisce).tobytes(), {"sorgente": sorgente, "fotogrammi": stato["fotogrammi"], "errore": round(float(np.abs(F - generata).mean()), 1), "corpi": righe, "luci": luci,
                **{k: round(100 * sum(v) / len(v)) if v else None for k, v in medie.items()}}


class Pagina(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        with chiave:
            for c in corpi:
                c.send(("togli", int(self.path.rsplit("/", 1)[1])))
            ricordo.clear()
            [v.clear() for v in medie.values()]
            stato.update(config=None, codice=set())
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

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
