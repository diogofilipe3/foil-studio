# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Medir o ar no mapa do Escoamento, sem interface: ao longo de uma linha, junto à parede, na esteira, nas fendas e perto do chão.

Tudo sai da solução (flow.Flow ou viscous.Viscous) e não da imagem: os valores não mudam com o zoom. As posições são as do mapa à vista."""
import numpy as np

trapz = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
LOST = .05                                              # energia que o ar já perdeu para se dizer que está travado


def outside(f, p, surf=0):
    """Pontos onde não há ar: dentro de um perfil ou do outro lado da superfície."""
    return f.mask(p) | (p[:, 1] < 0 if surf == 1 else p[:, 1] > 0 if surf == 2 else False)


def read(f, a, p, surf=0):
    """Velocidade, pressão e energia perdida nos pontos p. NaN onde não há ar."""
    p = np.asarray(p, float).reshape(-1, 2)
    v, e = f.both(p) if hasattr(f, "both") else (f.velocity(p, a),) * 2
    q, qe = np.hypot(*v.T), np.hypot(*e.T)
    o = dict(u=v[:, 0].copy(), v=v[:, 1].copy(), q=q, qe=qe, cp=1 - qe ** 2, loss=np.clip(qe ** 2 - q ** 2, 0, None))
    no = outside(f, p, surf)
    for k in o:
        o[k] = np.where(no, np.nan, o[k])
    return o


def cut(f, a, p, q, surf=0, n=600):
    """Os valores ao longo de uma linha de p a q. s: distância a partir de p."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    at = lambda t: p + t[:, None] * (q - p)
    air = lambda t: ~outside(f, at(t), surf)
    t = np.linspace(0, 1, n)
    ok, more = air(t), []
    for k in np.flatnonzero(ok[1:] != ok[:-1])[:12]:       # onde a linha entra num perfil: procura a parede e junta pontos até lá
        x, y = (t[k], t[k + 1]) if ok[k] else (t[k + 1], t[k])       # x no ar, y dentro
        for _ in range(3):
            z = np.linspace(x, y, 60)
            j = max(1, int(np.argmin(np.r_[air(z), False])))
            x, y = z[j - 1], z[min(j, 59)]
        d = (t[k] if ok[k] else t[k + 1]) - x
        more.append(x + d * np.r_[0., np.geomspace(1e-3, 1, 24)])
    if more:
        t = np.unique(np.r_[t, np.concatenate(more)])
    o = read(f, a, at(t), surf)
    o.update(xy=at(t), s=t * float(np.hypot(*(q - p))))
    return o


# -- superfície ------------------------------------------------------------------------------------
def chordwise(e):
    """Posição de cada ponto ao longo da corda do seu perfil, de 0 a 1, e o índice do nariz."""
    te = .5 * (e[0] + e[-1])
    k = int(np.argmax(np.hypot(*(e - te).T)))
    c = te - e[k]
    return np.clip((e - e[k]) @ c / (c @ c), 0, 1), k


def sides(e):
    """[(índices do extradorso), (do intradorso)], do nariz para trás. O extradorso é o lado que está por cima no mapa."""
    x, k = chordwise(e)
    a, b = np.arange(k + 1)[::-1], np.arange(k, len(e))
    top = lambda i: np.interp(np.linspace(.1, .9, 9), np.maximum.accumulate(x[i]), e[i, 1]).mean()
    return (a, b) if top(a) >= top(b) else (b, a)


def foot(e, side, x):
    """Ponto da superfície à fração x da corda: (ponto, normal para fora, tangente do nariz para trás, índice, fração até ao seguinte)."""
    q = sides(e)[side]
    X, _ = chordwise(e)
    X, P = np.maximum.accumulate(X[q]), e[q]
    x = float(np.clip(x, X[0], X[-1]))
    j = int(np.clip(np.searchsorted(X, x), 1, len(X) - 1))
    w = (x - X[j - 1]) / (X[j] - X[j - 1]) if X[j] > X[j - 1] else 0.
    t = P[j] - P[j - 1]
    t = t / max(np.hypot(*t), 1e-300)
    n = np.array([-t[1], t[0]])
    z = np.roll(e, -1, 0)
    ccw = (e[:, 0] * z[:, 1] - z[:, 0] * e[:, 1]).sum() > 0
    return P[j - 1] * (1 - w) + P[j] * w, n * (-1 if ccw == (q[1] > q[0]) else 1), t, (q[j - 1], q[j]), w


def nearest_foot(els, p):
    """(perfil, lado, x) do ponto da superfície mais perto de p."""
    best = None
    for i, e in enumerate(els):
        X, _ = chordwise(e)
        for side, q in enumerate(sides(e)):
            d = np.hypot(*(e[q] - p).T)
            k = int(np.argmin(d))
            if best is None or d[k] < best[0]:
                best = (float(d[k]), i, side, float(X[q[k]]))
    return best[1:]


# -- camada limite, com a solução do XFOIL ---------------------------------------------------------------
def layer(f, side, x, n=400):
    """O perfil de velocidades na perpendicular à parede, e as espessuras que o XFOIL calculou nesse ponto, no comprimento do mapa.

    delta: altura onde o ar já vai a 99 % da velocidade exterior."""
    e, b = f.els[0], getattr(f, "base", f)
    p, nrm, t, (i, j), w = foot(e, side, x)
    mix = lambda v: float(v[i] * (1 - w) + v[j] * w)
    d1, H = mix(b.ds) * b.scale, mix(b.H)
    edge = mix(b.D) * b.scale
    h = np.r_[0., np.geomspace(1e-6 * b.scale, 1.8 * edge, n - 1)]
    v, out = f.both(p + (h + 1e-9)[:, None] * nrm)
    u, ue = v @ t, out @ t
    ratio = u / np.where(np.abs(ue) > 1e-6, ue, np.nan)
    k = np.flatnonzero(ratio >= .99)
    delta = np.nan
    if len(k) and k[0] > 0:
        a, c = ratio[k[0] - 1], ratio[k[0]]
        delta = float(h[k[0] - 1] + (.99 - a) / (c - a) * (h[k[0]] - h[k[0] - 1]))
    return dict(p=p, n=nrm, t=t, s=h, u=u, ue=ue, chord=b.scale, delta=delta, d1=d1, d2=d1 / H, H=H, cf=mix(b.cf), turb=bool(b.turb[i] or b.turb[j]), edge=edge)


# -- esteira ----------------------------------------------------------------------------------------------
def tail(els, wind):
    q = np.vstack(els)
    return q[int(np.argmax(q @ wind))]


def wake(f, a, wind, back=.5, span=1., n=1600):
    """Atravessa a esteira na perpendicular ao vento, a uma distância atrás do bordo de fuga."""
    up = np.array([-wind[1], wind[0]])
    c = tail(f.els, wind) + back * wind
    out = dict(centre=c, up=up, found=False)
    s = np.linspace(-span, span, n)
    for _ in range(2):                                     # à segunda, só à volta da esteira
        o = read(f, a, c + s[:, None] * up)
        loss = np.nan_to_num(o["loss"])
        out.update(o, s=s)
        k = int(np.argmax(loss))
        if loss[k] < .01:
            return out
        i = np.flatnonzero(loss > min(LOST, .5 * loss[k]))
        lo, hi = float(s[i[0]]), float(s[i[-1]])
        m = .75 * (hi - lo) + .02
        s = np.linspace(lo - m, hi + m, n)
    out.update(found=True, a=lo, b=hi, width=hi - lo, mid=float(out["s"][k]), low=float(np.nanmin(out["q"][i[0]:i[-1] + 1])))
    return out


# -- fendas e chão --------------------------------------------------------------------------------------------
def narrow(a, b):
    """O sítio mais apertado entre dois contornos: (ponto em a, ponto em b), medido até às arestas e não só aos vértices."""
    def to_edges(p, q):
        z = np.roll(q, -1, 0) - q
        L = np.maximum((z ** 2).sum(1), 1e-300)
        t = np.clip(((p[:, None] - q[None]) * z[None]).sum(2) / L, 0, 1)
        e = q[None] + t[..., None] * z[None]
        d = np.hypot(*(p[:, None] - e).transpose(2, 0, 1))
        i, j = np.unravel_index(int(np.argmin(d)), d.shape)
        return float(d[i, j]), p[i], e[i, j]
    d1, p1, q1 = to_edges(a, b)
    d2, q2, p2 = to_edges(b, a)
    return (p1, q1) if d1 <= d2 else (p2, q2)


def places(els, surf=0):
    """Onde o ar passa apertado: [(chave, ponto, ponto)]. A chave é (i, j), ou (i, None) para o chão."""
    out = []
    for i in range(len(els)):
        for j in range(i + 1, len(els)):
            p, q = narrow(els[i], els[j])
            if np.hypot(*(p - q)) < 1:
                out.append(((i, j), p, q))
    if surf == 1:
        for i, e in enumerate(els):
            p = e[int(np.argmin(e[:, 1]))]
            out.append(((i, None), p, np.array([p[0], 0.])))
    return out


def slot(f, a, p, q, surf=0, n=500):
    """O ar que passa entre p e q. flow: caudal em velocidades do vento vezes cordas."""
    o = cut(f, a, p, q, surf, n)
    d = (np.asarray(q) - p) / max(np.hypot(*(np.asarray(q) - p)), 1e-300)
    un, s = o["u"] * d[1] - o["v"] * d[0], o["s"]
    un = un * (np.sign(np.nansum(un)) or 1.)
    good, size = np.isfinite(un), float(s[-1])
    if good.sum() < 5:
        return dict(o, size=size, flow=np.nan, mean=np.nan, top=np.nan, low=np.nan)
    fl = float(trapz(np.interp(s, s[good], un[good]), s))
    return dict(o, size=size, flow=fl, mean=fl / size, top=float(np.nanmax(o["q"])), low=float(np.nanmin(o["cp"])))
