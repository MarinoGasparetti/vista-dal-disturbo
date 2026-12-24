import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as finestre

import programmi


def sulla_scheda(s, bordo: np.ndarray, pesi: np.ndarray, B: int, H: int, W: int, C: int, S: int) -> tuple:
    quanti = B * (H // S) * (W // S) * C
    if B not in s.pronti:
        testa = programmi.TESTA % (B, H, W, C, S)
        s.pronti[B] = (s.programma(testa + programmi.STRATO), s.programma(testa + programmi.VINCE), s.blocco(bordo), s.blocco(pesi), s.blocco(np.zeros(B * H * W * C)), s.blocco(np.zeros(2 * quanti)))
    strato, vince, a, p, z, vinti = s.pronti[B]
    s.dai(a, bordo)
    s.dai(p, pesi)
    s.gira(strato, [a, p, z], -(-B * H * W // 64))
    s.gira(vince, [z, vinti], -(-quanti // 64))
    esito = s.prendi(vinti, 2 * quanti).reshape(B, H // S, W // S, C, 2)
    return esito[..., 0], esito[..., 1].astype(np.int64)


class Rete:
    def __init__(self, mappe: int, filtro: int, zona: int, passo: float, rng):
        self.C, self.F, self.S, self.passo, self.t = mappe, filtro, zona, passo, 0
        caso = lambda lato, *forma: rng.uniform(-lato, lato, forma).astype(np.float32)
        self.p = [caso(1 / 5, 25, 16), caso(1 / 5, 16), caso(1 / 20, 400, mappe), caso(1 / 20, mappe), caso(1 / filtro, mappe, filtro * filtro), caso(1 / filtro, 1)]
        self.m, self.v, self.f2 = [np.zeros_like(q) for q in self.p], [np.zeros_like(q) for q in self.p], {}

    def impara(self, x: np.ndarray, vero: np.ndarray | None = None, scheda=None) -> tuple:
        W1, b1, W2, b2, D, bd = self.p
        (B, H, W), C, F, S, m = x.shape, self.C, self.F, self.S, self.F // 2
        f1 = finestre(np.pad(x, ((0, 0), (2, 2), (2, 2))), (5, 5), (1, 2)).reshape(-1, 25)
        h1 = np.maximum(f1 @ W1 + b1, 0)
        bordo = np.pad(h1.reshape(B, H, W, 16), ((0, 0), (2, 2), (2, 2), (0, 0))).reshape(B, H + 4, -1)
        vista = finestre(bordo, 80, 2)[:, :, ::16]
        if scheda:
            v, j = sulla_scheda(scheda, bordo, np.concatenate([W2.ravel(), b2]), B, H, W, C, S)
        else:
            if B not in self.f2:
                self.f2[B] = np.empty((B * H * W, 400), np.float32)
            for dy in range(5):
                self.f2[B].reshape(B, H, W, 400)[..., 80 * dy:80 * dy + 80] = vista[:, dy:dy + H]
            z = np.maximum(self.f2[B] @ W2 + b2, 0).reshape(B, H // S, S, W // S, S, C).transpose(0, 1, 3, 5, 2, 4).reshape(B, H // S, W // S, C, S * S)
            j = z.argmax(4)
            v = np.take_along_axis(z, j[..., None], 4)[..., 0]
        iy, ix = np.arange(H // S)[:, None, None] * S + j // S, np.arange(W // S)[:, None] * S + j % S
        b, _, _, c = vivi = np.nonzero(v)
        forza, y, x0, uno = v[vivi], iy[vivi], ix[vivi], np.zeros((len(c), C), np.float32)
        uno[np.arange(len(c)), c] = 1
        dove = (b * (H + 2 * m) * (W + 2 * m) + y * (W + 2 * m) + x0)[:, None] + (np.arange(F)[:, None] * (W + 2 * m) + np.arange(F)).ravel()
        g = np.bincount(dove.ravel(), (forza[:, None] * D[c]).ravel(), B * (H + 2 * m) * (W + 2 * m)).reshape(B, H + 2 * m, W + 2 * m)[:, m:-m, m:-m].astype(np.float32) + bd
        if vero is None:
            return g, v, iy, ix
        dg = np.pad(2 * (g - vero) / g.size, ((0, 0), (m, m), (m, m)))
        resto = dg.ravel()[dove]
        dv = (resto * D[c]).sum(1)
        qui = (b * (H + 4) * (W + 4) * 16 + (y * (W + 4) + x0) * 16)[:, None] + ((np.arange(5)[:, None] * (W + 4) + np.arange(5)).ravel()[:, None] * 16 + np.arange(16)).ravel()
        dh = np.bincount(qui.ravel(), (dv[:, None] * W2[:, c].T).ravel(), B * (H + 4) * (W + 4) * 16).reshape(B, H + 4, W + 4, 16)
        da = (dh[:, 2:-2, 2:-2].reshape(-1, 16) * (h1 > 0)).astype(np.float32)
        self.aggiorna([f1.T @ da, da.sum(0), np.concatenate([vista[b, y + dy, x0] for dy in range(5)], 1).T @ (uno * dv[:, None]), uno.T @ dv, (uno * forza[:, None]).T @ resto, dg.sum(keepdims=True).ravel()])
        return g, v, iy, ix

    def aggiorna(self, pendenze: list):
        self.t += 1
        for q, d, m, v in zip(self.p, pendenze, self.m, self.v):
            m += (d - m) * 0.1
            v += (d * d - v) * 0.001
            q -= self.passo * (m / (1 - 0.9 ** self.t)) / (np.sqrt(v / (1 - 0.999 ** self.t)) + 1e-8)
