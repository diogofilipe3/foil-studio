# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""O que se lê na superfície de um perfil: maior sucção, estagnação e troços com o ar separado.

Uma superfície é dict(xy, cp, cf), em volta a partir do bordo de fuga, do lado de cima. O sinal do atrito segue essa volta."""
import numpy as np


def from_xfoil(p, xy=None, scale=1., offset=(0., 0.)):
    """A superfície de um resultado de Engine.point com viscosidade. xy: os mesmos nós com mais casas decimais, se existirem."""
    n = len(p["cp"])
    bl = np.asarray(p["bl"], float)[:n]
    q = bl[:, 1:3]
    if xy is not None and len(xy) == n and np.abs(np.asarray(xy) - q).max() < 2e-4:
        q = np.asarray(xy, float)
    up = bl[:, 3] >= 0                                    # o XFOIL dá o atrito positivo para trás, dos dois lados
    return dict(xy=q * scale + np.asarray(offset, float), cp=np.asarray(p["cp"], float)[:, -1], cf=np.where(up, -1., 1.) * bl[:, 6])


def sides(s):
    """Parte a superfície no ponto de estagnação: [(índices do extradorso), (índices do intradorso)], do nariz para trás."""
    xy, cp = s["xy"], s["cp"]
    n = len(xy)
    r = np.r_[np.arange(n), 0]                            # os contornos começam no bordo de fuga, do lado de cima
    far = np.hypot(*(xy - xy[0]).T)
    st = int(np.argmax(np.where(far > .5 * far.max(), cp, -9)))
    a, b = r[:st + 1][::-1], r[st:]
    return (a, b) if xy[a, 1].mean() >= xy[b, 1].mean() else (b, a)


def friction(s):
    """[(índices, atrito com sinal)] por lado, do nariz para trás: negativo onde o ar anda para trás."""
    n, out = len(s["xy"]), []
    for q in sides(s):
        out.append((q, s["cf"][q] * (1. if len(q) < 2 or (q[1] - q[0]) % n == 1 else -1.)))
    return out


def marks(s):
    """Os pontos de uma superfície, com x medido na corda do perfil: maior sucção, estagnação e troços separados de cada lado."""
    xy, cp = s["xy"], s["cp"]
    far = np.hypot(*(xy - xy[0]).T)
    nose, tail = xy[int(np.argmax(far))], (xy[0] + xy[np.argmax(np.where(np.arange(len(xy)) > len(xy) // 2, -far, -9))]) / 2
    c = tail - nose
    x = np.clip((xy - nose) @ c / (c @ c), 0, 1)
    ss = sides(s)
    side = lambda k: 0 if k in ss[0] else 1
    p = int(np.argmin(np.where(x < .97, cp, 9)))            # a aresta do bordo de fuga dá picos que não são do perfil
    st = int(ss[0][0])
    back = []
    for q, cf in friction(s):
        arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy[q], axis=0).T))])
        rev = (cf < 0) & (arc > .03 * arc[-1]) & (arc < .995 * arc[-1])
        e = np.flatnonzero(np.diff(np.r_[0, rev.astype(int), 0]))
        back.append([dict(a=float(x[q[i]]), b=float(x[q[j - 1]]), i=q[i:j]) for i, j in zip(e[::2], e[1::2]) if arc[j - 1] - arc[i] > .01 * arc[-1]])
    return dict(peak=(float(cp[p]), float(x[p]), side(p), p), stag=(float(x[st]), 1 if xy[st, 1] < nose[1] else 0, st), back=back)
