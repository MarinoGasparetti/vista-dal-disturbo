import numpy as np


def entropia(m: np.ndarray) -> float:
    p = np.bincount(m.astype(np.uint8).ravel(), minlength=256) / m.size
    return float(-(p[p > 0] * np.log2(p[p > 0])).sum())


def albero(F: np.ndarray, quante: int) -> list:
    foglia = lambda y, x, s: [(entropia(m), y, x, s, m) for m in [F[y:y + 30 * s, x:x + 40 * s].reshape(30, s, 40, s).mean((1, 3))]][0]
    foglie = [foglia(0, 0, 8)]
    while len(foglie) + 3 <= quante and any(f[3] > 1 for f in foglie):
        _, y, x, s, _ = ricca = max((f for f in foglie if f[3] > 1), key=lambda f: f[0])
        foglie = [f for f in foglie if f is not ricca] + [foglia(v, u, s // 2) for v in (y, y + 15 * s) for u in (x, x + 20 * s)]
    return sorted(foglie, key=lambda f: -f[0])
