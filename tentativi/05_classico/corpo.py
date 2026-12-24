import os
import sys
import threading
from multiprocessing.connection import Client

import numpy as np

from rete import Rete
from scheda import Scheda

conn = Client((sys.argv[1], int(sys.argv[2])), authkey=os.environ["FLEET_KEY"].encode())
conn.send(os.uname().nodename)
w, h, IO = conn.recv()
MAPPE, FILTRO, ZONA, LOTTO, MEMORIA, PASSO = 32, 25, 10, 8, 256, 1e-3
caso, sveglia = np.random.default_rng(1 + IO), threading.Event()


def nasce() -> tuple:
    return Rete(MAPPE, FILTRO, ZONA, PASSO, caso), [], {"visti": 0, "passi": 0, "ripassi": 0, "ricordi": None, "ultimo": None, "disturbo": 1.0}


def studia():
    sorte, scheda = np.random.default_rng(100 + IO), Scheda()
    scheda.pronti = {}
    while sveglia.wait():
        r, ricordi, s = rete, memoria, stato
        if s["ripassi"] <= 0 or s["ultimo"] is None:
            sveglia.clear()
            continue
        lotto = np.stack([s["ultimo"][sorte.integers(len(s["ultimo"]))]] + [ricordi[j] for j in sorte.integers(0, len(ricordi), LOTTO - 1)])
        g = r.impara(lotto + sorte.normal(0, s["disturbo"], lotto.shape).astype(np.float32), lotto, scheda)[0]
        s["disturbo"], s["ricordi"] = float(np.median(np.abs(g - lotto))) / 0.6745, round(255 * float(np.abs(g[1:] - lotto[1:]).mean()), 2)
        s["passi"], s["ripassi"] = s["passi"] + 1, s["ripassi"] - 1


rete, memoria, stato = nasce()
threading.Thread(target=studia, daemon=True).start()
while (msg := conn.recv())[0] != "fine":
    if msg[0] == "nasci":
        rete, memoria, stato = nasce()
        continue
    x = msg[1] / 255
    for matrice in x:
        stato["visti"] += 1
        posto = len(memoria) if len(memoria) < MEMORIA else int(caso.integers(MEMORIA)) if caso.random() < MEMORIA / stato["visti"] else None
        if posto is not None:
            memoria[posto:posto + 1] = [matrice]
    visto = x + caso.normal(0, stato["disturbo"], x.shape).astype(np.float32)
    g, v, iy, ix = rete.impara(visto)
    stato["ultimo"], stato["ripassi"] = x, len(memoria) // LOTTO + 1
    sveglia.set()
    cosa, quale, segni = v.max((0, 1, 2)), np.broadcast_to(np.arange(len(x))[:, None, None, None], v.shape), np.zeros((len(x), h + 2, w + 2), np.float32)
    for dy in range(3):
        for dx in range(3):
            np.maximum.at(segni, (quale.ravel(), (iy + dy).ravel(), (ix + dx).ravel()), (v / (cosa.max() + 1e-30)).ravel())
    numeri = {"mappe": MAPPE, "filtro": FILTRO, "codice": 3 * v.size, "passi": stato["passi"], "ricordi": stato["ricordi"], "disturbo": round(255 * stato["disturbo"], 1), "accesi": np.flatnonzero(cosa).tolist()}
    pezzi = rete.p[4] / (np.abs(rete.p[4]).max(1, keepdims=True) + 1e-30)
    conn.send((255 * g, cosa, numeri, (255 * np.maximum(0.3 * visto.clip(0, 1), segni[:, 1:-1, 1:-1])).astype(np.uint8), (128 + 127 * pezzi).astype(np.uint8)))
