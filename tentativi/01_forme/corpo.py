import os
import sys
from multiprocessing.connection import Client

import numpy as np

from scheda import Scheda

conn = Client((sys.argv[1], int(sys.argv[2])), authkey=os.environ["FLEET_KEY"].encode())
conn.send(os.uname().nodename)
k, L, S = conn.recv()
forme, visti, prima, R, t = np.zeros((0, L * L), np.float32), np.zeros(0, np.float32), None, None, 0
legami, spazio, ultima, scheda = {}, {}, None, Scheda()
while (msg := conn.recv())[0] != "fine":
    w = msg[1].astype(np.float32).reshape(-1, L + 2 * S, L + 2 * S)
    q, vic = w[:, S:S + L, S:S + L].reshape(-1, L * L), msg[2]
    if prima is not None:
        t += 1
        cambio = np.abs(q - prima).max(1)
        R = cambio if R is None else R + (cambio - R) / t
    prima = q
    scelta, i, sposta = np.full(len(q), -1), np.zeros(len(q), np.int64), np.zeros(len(q), np.int64)
    if len(forme) and R is not None:
        for a0, b0, d, sp in scheda.distanze(w.reshape(len(w), -1), forme, L, S):
            i[a0:b0] = d.argmin(1)
            for j in range(a0, b0):
                cand = np.flatnonzero(d[j - a0] <= R[j])
                if len(cand):
                    l = legami.get(int(ultima[j]), {}) if ultima is not None else {}
                    accanto = [spazio.get(int(v), {}) for v in vic[j] if v >= 0]
                    punti = np.array([l.get(int(c), 0) + sum(a.get(int(c), 0) for a in accanto) for c in cand])
                    migliori = cand[punti == punti.max()]
                    scelta[j] = migliori[d[j - a0, migliori].argmin()]
                    sposta[j] = sp[j - a0, scelta[j]]
    vince = scelta >= 0
    fuori = forme[np.where(vince, scelta, i)] if len(forme) else np.full_like(q, 8)
    for j in np.flatnonzero(vince):
        visti[scelta[j]] += 1
        dy, dx = divmod(int(sposta[j]), 2 * S + 1)
        forme[scelta[j]] += (w[j, dy:dy + L, dx:dx + L].ravel() - forme[scelta[j]]) / visti[scelta[j]]
    scelta[~vince] = len(forme) + np.arange(int((~vince).sum()))
    forme, visti = np.vstack([forme, q[~vince]]), np.append(visti, np.ones(int((~vince).sum()), np.float32))
    if ultima is not None:
        for j in range(len(q)):
            l = legami.setdefault(int(ultima[j]), {})
            l[int(scelta[j])] = l.get(int(scelta[j]), 0) + 1
    for j in range(len(q)):
        for v in vic[j]:
            if v >= 0:
                a = spazio.setdefault(int(v), {})
                a[int(scelta[j])] = a.get(int(scelta[j]), 0) + 1
    ultima = scelta
    conn.send((fuori.astype(np.uint8), len(forme), round(100 * float(vince.mean()), 1), 0.0 if R is None else float(R.mean()), scelta))
