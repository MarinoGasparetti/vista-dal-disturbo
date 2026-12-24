import os
import sys
from multiprocessing.connection import Client

import numpy as np

conn = Client((sys.argv[1], int(sys.argv[2])), authkey=os.environ["FLEET_KEY"].encode())
conn.send(os.uname().nodename)
W, H = conn.recv()


def nasce() -> tuple:
    return [], [], None, np.zeros((H, W), np.float32), None, 0


def dove(r: np.ndarray, d: np.ndarray, K: np.ndarray) -> tuple:
    h, w = d.shape
    g = 2 * np.fft.irfft2(np.fft.rfft2(r) * K, (H, W))[:H - h + 1, :W - w + 1] - float((d * d).sum())
    y, x = np.unravel_index(int(g.argmax()), g.shape)
    return float(g[y, x]), int(y), int(x)


def piccolo(d: np.ndarray) -> np.ndarray:
    s, p = np.zeros((H // 4, W // 4), np.float32), d[::4, ::4]
    y, x = (s.shape[0] - p.shape[0]) // 2, (s.shape[1] - p.shape[1]) // 2
    s[y:y + p.shape[0], x:x + p.shape[1]] = p / max(float(np.abs(p).max()), 1e-9)
    return (128 + 127 * s).astype(np.uint8)


D, volte, giovane, rumore, prima, t = nasce()
while (msg := conn.recv())[0] != "fine":
    if msg[0] == "nasci":
        D, volte, giovane, rumore, prima, t = nasce()
        continue
    if msg[0] == "togli":
        if msg[1] < len(D):
            D.pop(msg[1])
            volte.pop(msg[1])
            if giovane is not None:
                giovane = None if giovane == msg[1] else giovane - (giovane > msg[1])
        continue
    x = msg[1].astype(np.float32).reshape(H, W) / 255
    if prima is not None:
        t += 1
        rumore += ((x - prima) ** 2 / 2 - rumore) / t
    prima = x
    r, limite, presi = x.copy(), float(rumore.sum()), []
    K = [np.conj(np.fft.rfft2(d, (H, W))) for d in D]
    while D and float((r * r).sum()) > limite:
        g, y, px, k = max((*dove(r, d, Kk), k) for k, (d, Kk) in enumerate(zip(D, K)))
        if g <= 0 and presi:
            break
        h, w = D[k].shape
        r[y:y + h, px:px + w] -= D[k]
        presi.append((k, y, px))
    accesi = sorted({k for k, _, _ in presi})
    striscia = np.array([piccolo(d) for d in D[-32:]], np.uint8).reshape(-1, H // 4, W // 4)
    conn.send(((x - r).ravel() * 255, np.array(accesi, np.int64), len(D), len(D) - (giovane is not None), striscia))
    if float((r * r).sum()) <= limite:
        if giovane in accesi:
            giovane = None
    elif giovane is None:
        m = np.argwhere(r * r > rumore)
        (y0, x0), (y1, x1) = m.min(0), m.max(0) + 1
        D.append(r[y0:y1, x0:x1].copy())
        volte.append(1)
        giovane = len(D) - 1
    else:
        pesi = [np.zeros((H, W), np.float32) for _ in presi]
        for p, (k, y, px) in zip(pesi, presi):
            p[y:y + D[k].shape[0], px:px + D[k].shape[1]] = np.abs(D[k]) + 1e-12
        somma = sum(pesi) + 1e-30
        for p, (k, y, px) in zip(pesi, presi):
            h, w = D[k].shape
            delta = (r * p / somma)[y:y + h, px:px + w]
            volte[k] += 1
            D[k] += delta / volte[k]
            if k == giovane and float((delta * delta).sum()) / volte[k] ** 2 <= float((rumore * p / somma)[y:y + h, px:px + w].sum()):
                giovane = None
