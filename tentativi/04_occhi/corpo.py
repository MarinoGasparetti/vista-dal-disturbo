import os
import sys
from multiprocessing.connection import Client

import numpy as np

import programmi
from scheda import Scheda

conn = Client((sys.argv[1], int(sys.argv[2])), authkey=os.environ["FLEET_KEY"].encode())
conn.send(os.uname().nodename)
W, H = conn.recv()
N, scheda = W * H, Scheda()
scegli = scheda.programma(programmi.SCEGLI % (W, H, N))
blocchi, posti = [scheda.blocco(np.zeros(4 * N)), scheda.blocco(np.zeros(8))], 1


def vicini(f: np.ndarray) -> np.ndarray:
    p = np.pad(f.reshape(H, W), 1)
    return np.stack([p[1 + dy:1 + dy + H, 1 + dx:1 + dx + W].ravel() for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx])


def nasce() -> tuple:
    return np.full((1, 8), 1 / 8), True, None


L, usato, prima = nasce()
while (msg := conn.recv())[0] != "fine":
    if msg[0] == "nasci":
        L, usato, prima = nasce()
        continue
    x = (msg[1].astype(np.float64) + 0.5) / 256
    banda = 1 / 512 if prima is None else min(0.49, max(1 / 512, float(np.median(np.abs(x - prima))) / 0.6745 * np.sqrt(2 * np.log(N))))
    prima, K = x, len(L)
    if K > posti:
        blocchi[1], posti = scheda.blocco(np.zeros(16 * K)), 2 * K
    scheda.dai(blocchi[0], x)
    scheda.dai(blocchi[1], L)
    scheda.gira(scegli, blocchi, -(-N // 64), {"n": K}, {"k": banda})
    g, k, e = scheda.prendi(blocchi[0], 3 * N, N).astype(np.float64).reshape(3, N)
    k, uv = k.astype(np.int64), vicini(np.log(x / (1 - x)))
    auv = np.abs(uv)
    peso = auv * auv.sum(0) / 4
    L += np.array([np.bincount(k, e * uv[c], K) / (np.bincount(k, peso[c], K) + 1e-300) for c in range(8)]).T
    accesi, fuori = np.unique(k), e != 0
    if K - 1 in k[~fuori]:
        usato = True
    if fuori.any():
        p = int(np.abs(e).argmax())
        nuovo = L[k[p]] + 4 * e[p] * np.sign(uv[:, p]) / (auv[:, p].sum() + 1e-300)
        if usato:
            L, usato = np.vstack([L, nuovo]), False
        else:
            L[-1] = nuovo
    numeri = {"tipi": K, "fuori": round(100 * float(fuori.mean()), 2), "banda": round(256 * banda, 1), "accesi": accesi.tolist()}
    disegni = np.insert(L[:K] / np.abs(L[:K]).max(1, keepdims=True), 4, 0, 1)
    conn.send((g * 256 - 0.5, accesi, numeri, np.concatenate([np.where(k == 0, 0, 40 + k * 37 % 216), (128 + 127 * disegni).ravel()]).astype(np.uint8)))
