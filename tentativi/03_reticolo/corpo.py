import os
import sys
from multiprocessing.connection import Client

import numpy as np

import programmi
from scheda import Scheda

conn = Client((sys.argv[1], int(sys.argv[2])), authkey=os.environ["FLEET_KEY"].encode())
conn.send(os.uname().nodename)
W, H = conn.recv()
N, LN2, scheda = W * H, float(np.log(2)), Scheda()
P = {nome: scheda.programma(programmi.TESTA % (W, H, N) + getattr(programmi, nome)) for nome in ("BANDA", "GENERA", "STATO", "IMPARA", "SCALA")}
blocchi = [scheda.blocco(np.zeros(q * N)) for q in (2, 7, 1, 8)]


def gira(nome: str, **numeri):
    scheda.gira(P[nome], blocchi, -(-N // 64), {k: v for k, v in numeri.items() if k == "n"}, {k: v for k, v in numeri.items() if k == "k"})


def nasce():
    for blocco, q, valore in zip(blocchi, (2, 7, 1, 8), (0, 0, 0, 1 / 8)):
        scheda.dai(blocco, np.full(q * N, valore))


prima = nasce()
while (msg := conn.recv())[0] != "fine":
    if msg[0] == "nasci":
        prima = nasce()
        continue
    x = (msg[1].astype(np.float32) + 0.5) / 256
    banda = 1 / 512 if prima is None else min(0.49, max(1 / 512, float(np.median(np.abs(x - prima))) / 0.6745 * np.sqrt(2 * np.log(N))))
    scheda.dai(blocchi[0], x)
    gira("BANDA", k=banda)
    prima, vecchia, passi = x, None, 0
    while True:
        gira("GENERA")
        gira("STATO")
        g, passi = scheda.prendi(blocchi[0], N, N), passi + 1
        if vecchia is not None and float(np.abs(g - vecchia).max()) < 1 / 512:
            break
        vecchia = g
    gira("GENERA")
    gira("IMPARA")
    u, prezzo = scheda.prendi(blocchi[2], N).astype(np.float64), scheda.prendi(blocchi[1], N, 6 * N)
    attivo = 1 / (1 + np.exp(-u))
    entropia = float((np.logaddexp(0, u) - u * attivo).mean())
    gira("SCALA", k=float(np.exp((entropia - LN2 / 2) / LN2)))
    numeri = {"passi": passi, "fuori": round(100 * float((prezzo > 0).mean()), 1), "entropia": round(entropia / LN2, 3), "prezzo": round(float(prezzo.mean()), 2), "stato": round(float(np.abs(u).max()), 1)}
    conn.send((g * 256 - 0.5, np.flatnonzero(u > 0), numeri, np.concatenate([255 * attivo, 255 * prezzo / (1 + prezzo)]).astype(np.uint8)))
