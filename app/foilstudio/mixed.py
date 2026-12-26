# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Projeto inverso misto: muda-se a velocidade num troço e o resto do perfil fica igual.

É o método da rotina MIXED do XFOIL (menu QDES, Drela). No XFOIL o troço e a velocidade marcam-se com o rato na janela
dele, por isso não se consegue comandar a partir daqui: a aplicação resolve as mesmas equações.
Fora do troço conhece-se a forma e procura-se a velocidade; dentro do troço é ao contrário. Para o troço encaixar nas
pontas, a velocidade pedida leva uma correção linear (e, com smooth, mais dois termos que acertam a curvatura dela).
"""
import numpy as np

from . import flow as F
from .idioma import _t


class MixedError(ValueError):
    pass


def _system(e):
    f = F.Flow.__new__(F.Flow)
    f.ground, f.img, f.els = 0, 0., [e]
    return f._system()


def _normals(e):
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(e, axis=0).T))])
    t = np.gradient(e, s, axis=0)
    t /= np.hypot(*t.T)[:, None]
    return s, np.stack([t[:, 1], -t[:, 0]], 1)


def _moved(p, k, g, w):
    """Parte do resíduo que depende da posição do nó k: os dois painéis dele em todos os pontos, e a linha do próprio nó."""
    n = len(p)
    out = np.zeros(n + 1)
    A, B = F.psi_matrix(p, p[k - 1:k + 1], p[k:k + 2])
    out[:n] = A @ g[k - 1:k + 1] + B @ g[k:k + 2]
    o = np.r_[np.arange(k - 1), np.arange(k + 1, n - 1)]
    A, B = F.psi_matrix(p[k:k + 1], p[o], p[o + 1])
    out[k] += (A @ g[o] + B @ g[o + 1])[0] + p[k, 1] * w[0] - p[k, 0] * w[1]
    f = F.Flow.__new__(F.Flow)
    f.ground, f.img = 0, 0.
    te = f._te(p)
    if te:
        out[k] += f._te_psi(p, *te, [(p, 0)], p)[k] * (g[0] - g[-1])
    else:
        out[n - 1] = 0                                      # com o bordo de fuga fechado, esta linha só extrapola γ
    return out


def crossed(xy):
    """O extradorso passa abaixo do intradorso em algum ponto."""
    i = int(np.argmin(xy[:, 0]))
    up, lo = xy[i::-1], xy[i:]
    x = np.linspace(xy[i, 0] + .005, min(up[-1, 0], lo[-1, 0]) - .005, 200)
    d = np.interp(x, up[:, 0], up[:, 1]) - np.interp(x, lo[:, 0], lo[:, 1])
    return bool((np.sign(np.median(d)) * d < 1e-4).any())


def speed(xy, alpha):
    """Velocidade na superfície nos nós, com sinal: positiva no extradorso."""
    return F.Flow([xy]).gamma(alpha)[0]


def segment(xy, q, upper, x0, x1):
    """Primeiro e último nó do troço de x/c entre x0 e x1, num dos lados. Não pode incluir a estagnação nem o bordo de fuga."""
    te = .5 * (xy[0] + xy[-1])
    le = xy[int(np.argmax(np.hypot(*(xy - te).T)))]
    x = (xy - le) @ (te - le) / ((te - le) @ (te - le))
    n = len(xy)
    k = np.arange(n)
    side = (q > 0) if upper else (q < 0)
    stag = int(np.flatnonzero(q < 0)[0]) if (q < 0).any() else n
    side &= (k < stag - 1) if upper else (k > stag)
    ok = np.flatnonzero(side & (x >= min(x0, x1) - 1e-9) & (x <= max(x0, x1) + 1e-9) & (k >= 2) & (k <= n - 3))
    # junto ao nariz o x volta para trás: fica só o maior bocado seguido
    runs = np.split(ok, np.flatnonzero(np.diff(ok) != 1) + 1) if len(ok) else [ok]
    r = max(runs, key=len)
    if len(r) < 6:
        raise MixedError(_t("O troço é demasiado curto. Afasta os limites."))
    return int(r[0]), int(r[-1])


def solve(xy, alpha, i1, i2, q, smooth=False, iters=14, job=None):
    """Devolve (coordenadas novas, velocidade obtida nos nós, correções). q: velocidade pedida em todos os nós."""
    e = np.array(xy, float)
    n, m = len(e), i2 - i1 + 1
    seg, out = np.arange(i1, i2 + 1), np.r_[np.arange(i1), np.arange(i2 + 1, n)]
    a = np.radians(alpha)
    w = np.array([np.cos(a), np.sin(a)])
    M, R = _system(e)
    full = np.linalg.solve(M, R @ w)
    g, psi = full[:n].copy(), full[n]
    s, _ = _normals(e)
    fs = (s[seg] - s[i1]) / (s[i2] - s[i1])
    shape = [1 - fs, fs] + ([np.exp(-5 * fs), np.exp(-5 * (1 - fs))] if smooth else [])
    S = np.stack(shape, 1)
    dof = np.zeros(S.shape[1])
    size = np.ptp(e[:, 0])
    limit, prev = .25 * np.ptp(e[:, 1]), np.inf
    for it in range(iters):
        if job is not None and job.cancelled:
            return None
        g[seg] = q[seg] + S @ dof
        M, R = _system(e)
        z = np.r_[g, psi]
        res = M @ z - R @ w
        _, nn = _normals(e)
        J = np.zeros((n + 1 + S.shape[1],) * 2)
        J[:n + 1, out] = M[:, out]
        h = 1e-6 * size

        def column(k):
            c = []
            for sg in (h, -h):
                p = e.copy()
                p[k] += sg * nn[k]
                c.append(_moved(p, k, g, w))
            return (c[0] - c[1]) / (2 * h)
        J[:n + 1, seg] = np.stack(list(F.POOL.map(column, seg)), 1)
        J[:n + 1, n] = M[:, n]
        J[:n + 1, n + 1:] = M[:, seg] @ S
        r = np.zeros(len(J))
        r[:n + 1] = -res
        J[n + 1, i1] = J[n + 2, i2] = 1                          # as pontas do troço não se mexem
        if smooth:                                              # segunda derivada da velocidade igual à pedida nas pontas
            for row, k in ((n + 3, i1), (n + 4, i2)):
                for i, c in ((k - 1, 1.), (k, -2.), (k + 1, 1.)):
                    if i1 <= i <= i2:
                        J[row, n + 1:] += c * S[i - i1]
                    else:
                        J[row, i] = c
                    r[row] -= c * (g[i] - q[i])
        try:
            d = np.linalg.solve(J, r)
        except np.linalg.LinAlgError:
            raise MixedError(_t("Não há solução para este pedido. Faz uma alteração menor.")) from None
        dn = d[seg]
        big = np.abs(dn).max()
        if not np.isfinite(big) or big > 4 * limit:
            raise MixedError(_t("O cálculo divergiu. Pede uma alteração menor ou um troço maior."))
        g[out] += d[out]
        e[seg] += dn[:, None] * nn[seg]
        psi += d[n]
        dof += d[n + 1:]
        if big < 1e-8 * size:
            break
        prev = big
    else:
        if prev > 1e-5 * size:
            raise MixedError(_t("O cálculo não convergiu. Pede uma alteração menor ou um troço maior."))
    g[seg] = q[seg] + S @ dof
    return e, g, dof
