# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Escoamento com viscosidade em torno de um perfil, reconstruído a partir da solução do XFOIL.

O XFOIL resolve em conjunto o escoamento exterior e a camada limite. O que ele calcula na superfície e na esteira
(velocidade exterior Ue, δ*, θ, H e Cf) define o campo todo:
  - fora da camada limite: vórtices de intensidade Ue na superfície e fontes de intensidade d(Ue·δ*)/ds na superfície
    e na esteira. São as mesmas do XFOIL e representam o ar empurrado para fora pela camada limite;
  - dentro da camada limite: perfil de velocidade com o δ* e o H do XFOIL. Laminar: família de Falkner-Skan.
    Turbulento: perfil de Swafford, que admite escoamento invertido. As duas famílias servem de base às fórmulas do XFOIL;
  - na esteira: perfil em cosseno com o δ* e o H do XFOIL. Ele só guarda totais, por isso a forma do perfil é um modelo.
A pressão considera-se constante através da camada limite, como no XFOIL.
"""
import threading

import numpy as np

from . import flow as F
from .engine import effective

NZ = 64
ZETA = np.linspace(0, 1, NZ) ** 1.6         # n/δe, com mais pontos junto à parede
TAIL = 8.                                   # prolongamento da esteira, em cordas
_fs, _lock = None, threading.Lock()


def _falkner_skan():
    """Perfis u(y/δ*) para H crescente, da estagnação à separação com escoamento invertido.
    Impõe-se δ* e resolve-se o gradiente de pressão β, por isso os dois ramos saem de seguida."""
    n = 81
    x = np.linspace(0, 1, n) ** 1.3
    H, U = [], []
    f = u = s = None
    beta = 1.
    for d1 in np.concatenate([np.linspace(.62, 1.2, 7), np.linspace(1.3, 3.2, 14), np.linspace(3.5, 7.4, 11)]):
        eta = x * (d1 + 5.5)
        h = np.diff(eta)
        if f is None:
            u = np.tanh(eta * 1.2)
            s = np.gradient(u, eta)
        f = np.concatenate([[0], np.cumsum(.5 * h * (u[1:] + u[:-1]))])
        for _ in range(40):
            i = np.arange(n - 1)
            A, r = np.zeros((3 * n + 1, 3 * n + 1)), np.zeros(3 * n + 1)
            fm, um, sm = (.5 * (v[1:] + v[:-1]) for v in (f, u, s))
            r[3 * i] = f[1:] - f[:-1] - h * um
            r[3 * i + 1] = u[1:] - u[:-1] - h * sm
            r[3 * i + 2] = s[1:] - s[:-1] + h * (fm * sm + beta * (1 - um * um))
            for k, sg in ((0, -1.), (3, 1.)):
                A[3 * i, 3 * i + k], A[3 * i, 3 * i + 1 + k] = sg, -.5 * h
                A[3 * i + 1, 3 * i + 1 + k], A[3 * i + 1, 3 * i + 2 + k] = sg, -.5 * h
                A[3 * i + 2, 3 * i + 2 + k], A[3 * i + 2, 3 * i + k] = sg + .5 * h * fm, .5 * h * sm
                A[3 * i + 2, 3 * i + 1 + k] = -h * beta * um
            A[3 * i + 2, -1] = h * (1 - um * um)
            m = 3 * (n - 1)
            A[m, 0], r[m] = 1, f[0]
            A[m + 1, 1], r[m + 1] = 1, u[0]
            A[m + 2, 3 * n - 2], r[m + 2] = 1, u[-1] - 1
            A[m + 3, 3 * n - 3], r[m + 3] = 1, f[-1] - (eta[-1] - d1)
            d = np.linalg.solve(A, -r)
            k = min(1., .5 / max(np.abs(d).max(), 1e-12))
            f, u, s, beta = f + k * d[:-1:3], u + k * d[1:-1:3], s + k * d[2::3], beta + k * d[-1]
            if np.abs(d).max() < 1e-7:
                break
        th = np.sum(.5 * np.diff(eta) * ((u * (1 - u))[1:] + (u * (1 - u))[:-1]))
        H.append(d1 / th)
        U.append(np.interp(Y_LAM, eta / d1, u, right=1.))
    return np.array(H), np.array(U)


Y_LAM = np.linspace(0, 1, 160) ** 1.4 * 12          # y/δ*


def laminar(H):
    """(y/δ*, u/Ue) para um fator de forma."""
    global _fs
    with _lock:
        if _fs is None:
            _fs = _falkner_skan()
    h, U = _fs
    H = np.clip(H, h[0], h[-1])
    j = int(np.clip(np.searchsorted(h, H) - 1, 0, len(h) - 2))
    t = (H - h[j]) / (h[j + 1] - h[j])
    return Y_LAM, (1 - t) * U[j] + t * U[j + 1]


Y_TUR = np.concatenate([[0], np.geomspace(1e-3, 60, 220)])      # y/θ


def _shape(y, u):
    g = lambda f: np.sum(.5 * np.diff(y) * (f[1:] + f[:-1]))
    return g(1 - u) / max(g(u * (1 - u)), 1e-9)


def turbulent(H, re_th, cf):
    """(y/δ*, u/Ue) pela fórmula de Swafford (AIAA J., 1983). O H que lhe é dado acerta-se por tentativas até o
    perfil ter, integrado, o H do XFOIL (a fórmula sozinha desvia-se quando há separação)."""
    a, b = 1.08, 14.
    best = None
    for _ in range(16):
        m = np.sqrt(a * b)
        u = _swafford(m, re_th, cf)
        h = _shape(Y_TUR, u)
        if best is None or abs(h - H) < best[0]:
            best = abs(h - H), u
        if abs(h - H) < .002 * H:
            break
        a, b = (m, b) if h < H else (a, m)
    u = best[1]
    return Y_TUR / np.sum(.5 * np.diff(Y_TUR) * (2 - u[1:] - u[:-1])), u


def _swafford(H, re_th, cf):
    s = 1. if cf >= 0 else -1.
    ue = np.sqrt(2 / max(abs(cf), 1e-7))                    # Ue em unidades da parede
    yp = Y_TUR * max(re_th, 50.) / ue
    wall = lambda y: s / (.09 * ue) * np.arctan(.09 * y)
    top = 1 - s * np.pi / (.18 * ue)
    u2 = (np.arctanh((8.5 - H) / 7.5) - .364) / 1.95
    u5 = .155 + .795 / np.cosh(.51 * (H - 1.95))
    k = max(re_th, 50.) / ue
    g = [np.arctanh(np.clip((u - wall(y * k)) / top, .02, .9995) ** 2) for u, y in ((u2, 2.), (u5, 5.))]
    b = max(np.log(g[1] / g[0]) / np.log(2.5), .2)
    a = g[0] / 2 ** b
    return wall(yp) + top * np.sqrt(np.tanh(a * Y_TUR ** b))


def _table(y, u):
    """Acerta a escala para que o défice de caudal seja exatamente δ*. Devolve (δe/δ*, 1 − f, R/δ*) em ZETA,
    com R(n) = ∫ₙ^∞ (1 − f) dn."""
    k = np.flatnonzero(np.abs(1 - u) > .01)
    e = min(int(k[-1]) + 2 if len(k) else 2, len(y) - 1)
    de = y[e]
    z = ZETA * de
    g = 1 - np.interp(z, y, u)
    g -= g[-1] * ZETA ** 4                                   # termina em zero
    return (de, *_close(g, de))


def _close(g, de):
    c = np.concatenate([[0], np.cumsum(.5 * np.diff(ZETA) * (g[1:] + g[:-1]))]) * de
    return g, c[-1] - c, c[-1]


class Viscous(F.Flow):
    """Mesmo uso que Flow, para um só ângulo. Referencial do perfil com corda 1, colocado com escala e deslocamento."""

    def __init__(self, res, re, mach=0., xy=None, scale=1., offset=(0., 0.)):
        """res: resultado de Engine.point com viscosidade. xy: os mesmos nós com mais casas decimais, se existirem."""
        bl = np.asarray(res["bl"], float)
        n = len(res["cp"])
        self.ground, self.alpha, self.img = 0, res["alpha"], 0.
        self.scale, self.off = float(scale), np.asarray(offset, float)
        self.cl, self.cd, self.cm = res["cl"], res["cd"], res["cm"]
        e = bl[:n, 1:3].copy()
        if xy is not None and len(xy) == n and np.abs(xy - e).max() < 2e-4:
            e = np.asarray(xy, float).copy()
        self.e, self.els = e, [e * self.scale + self.off]
        lam = mach ** 2 / (1 + np.sqrt(1 - mach ** 2)) ** 2
        uc = bl[:, 3]                                       # o XFOIL escreve Ue com a correção de Mach: volta-se ao valor de base
        ue = uc if lam < 1e-9 else 2 * uc / ((1 - lam) + np.sqrt((1 - lam) ** 2 + 4 * lam * uc ** 2))
        self.g, ds, th, cf, H = ue[:n], bl[:, 4], np.maximum(bl[:, 5], 1e-9), bl[:, 6], bl[:, 7]
        self.sol = self.g[:, None]
        w = np.vstack([bl[n:, 1:3]])
        t = w[-1] - w[-2]
        self.w = np.vstack([w, w[-1] + t / np.hypot(*t) * np.array([[.5], [TAIL]])])
        far = lambda v: np.concatenate([v[n:], v[-1:], v[-1:]])
        self.uw, dw, Hw = far(ue), far(ds), np.maximum(far(ds / th), 1.005)

        # fontes: σ = d(Ue δ*)/ds no sentido do escoamento
        self.L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(e, axis=0).T))])
        self.Lw = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(self.w, axis=0).T))])
        self.sig, self.sigw = -_ddx(self.L, self.g * ds[:n]), _ddx(self.Lw, self.uw * dw)

        # perfis de velocidade em cada nó da superfície
        xc, up = _chordwise(e), self.g >= 0
        self.xtr = {k: res.get(k, 1.) for k in ("xtr_top", "xtr_bot")}
        self.turb = xc > np.where(up, res.get("xtr_top", 1.), res.get("xtr_bot", 1.))
        self.xc, self.up, self.cf, self.ds, self.H = xc, up, cf[:n], ds[:n], H[:n]
        G, R, D = [], [], []
        for k in range(n):
            u = max(abs(self.g[k]), 1e-3)
            y, f = turbulent(H[k], u * th[k] * re, cf[k] / u ** 2) if self.turb[k] else laminar(H[k])
            de, gg, r, tot = _table(y, f)
            G.append(gg)
            R.append(r / tot * ds[k])
            D.append(de * ds[k] / tot)
        self.G, self.R, self.D = np.array(G), np.array(R), np.maximum(np.array(D), 1e-9)

        # esteira: 1 − f = d·(1 + cos πζ)/2, com δ* e θ do XFOIL. A repartição entre cima e baixo começa na do bordo de fuga
        # e tende para metade. O XFOIL deixa a esteira na posição sem viscosidade; aqui segue o ar, para as linhas não a cruzarem.
        self.tn = _tangents(e)
        for _ in range(3):
            vm = self._across()
            shift = np.concatenate([[0], np.cumsum(.5 * np.diff(self.Lw) * ((vm / self.uw)[1:] + (vm / self.uw)[:-1]))])
            shift[-1] = shift[-2]
            self.w = self.w + shift[:, None] * self.nw
            self.Lw = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(self.w, axis=0).T))])
            self.sigw = _ddx(self.Lw, self.uw * dw)
        d = (1 - 1 / Hw) * 4 / 3
        gap = .5 * abs(self._te(e)[0] if self._te(e) else 0.) * np.hypot(*(e[0] - e[-1])) * 2
        tot = max(ds[0] + ds[n - 1] + gap, 1e-9)
        fu = .5 + ((ds[0] + .5 * gap) / tot - .5) * np.exp(-self.Lw / (20 * tot))
        m = self.uw * dw                                    # drift: o que atravessa a linha acompanha a direção do ar exterior
        self.drift = self._across() + .5 * self.sigw - _ddx(self.Lw, m * fu)
        self.dw = dw
        # logo atrás do bordo de fuga o perfil ainda é o da superfície; passa ao da esteira em poucas espessuras
        self.split, mix = fu, np.exp(-self.Lw / (5 * tot))
        self.Dw, self.Gw, self.Rw = {}, {}, {}
        for sd, share, k in ((1, fu, 0), (-1, 1 - fu, n - 1)):
            dd = np.maximum(dw * share, 1e-9)                # δ* deste lado
            Dc, Dt = 2 * dd / d, self.D[k] / max(ds[k], 1e-9) * dd
            D = np.where(mix > .01, np.maximum(Dc, Dt), Dc)
            G, R = [], []
            for a, dc, dt, m, q, da in zip(D, Dc, Dt, mix, dd, d):
                y = np.minimum(ZETA * a / dc, 1)
                g, r = da * .5 * (1 + np.cos(np.pi * y)), q * (1 - y - np.sin(np.pi * y) / np.pi)
                if m > .01:
                    y = ZETA * a / dt
                    g = (1 - m) * g + m * np.interp(y, ZETA, self.G[k], right=0.)
                    r = (1 - m) * r + m * np.interp(y, ZETA, self.R[k], right=0.) * q / max(ds[k], 1e-9)
                G.append(g)
                R.append(r)
            self.Dw[sd], self.Gw[sd], self.Rw[sd] = D, np.array(G), np.array(R)

    def _across(self):
        """Velocidade média através da linha da esteira."""
        self.tw = _tangents(self.w)
        self.nw = np.stack([-self.tw[:, 1], self.tw[:, 0]], 1)
        q = self.w + self.tw * 1e-6
        vm = .5 * ((self.outer(q + 1e-6 * self.nw) + self.outer(q - 1e-6 * self.nw)) * self.nw).sum(1)
        vm[0], vm[-1] = vm[1], 0.
        return vm

    # -- interface de Flow -----------------------------------------------------------
    def _w(self, alpha=None):
        return np.ones(1)

    def gamma(self, alpha=None):
        return [self.g]

    def forces(self, alpha=None, ref=None):
        return [(self.cl, self.cm)]

    def basis(self, p, chunk=1000):
        return self.both(p, chunk)[0][:, :, None]

    def both(self, p, chunk=1000, cell=0.):
        """(velocidade real, velocidade exterior equivalente) nos pontos p. A segunda dá a pressão: Cp = 1 − q².
        cell: passo da malha do desenho. Uma camada mais fina do que ele apareceria aos bocados, por isso não se desenha."""
        p = (np.asarray(p, float).reshape(-1, 2) - self.off) / self.scale
        real, ext = np.zeros_like(p), np.zeros_like(p)

        def part(i):
            q = p[i:i + chunk]
            v = self.outer(q)
            ext[i:i + chunk] = v
            real[i:i + chunk] = v + self._layer(q, v, cell / self.scale)

        starts = range(0, len(p), chunk)
        if len(starts) > 1:
            list(F.POOL.map(part, starts))
        elif len(p):
            part(0)
        return real, ext

    # -- escoamento exterior equivalente -----------------------------------------------
    def outer(self, q):
        a = np.radians(self.alpha)
        o = np.tile([np.cos(a), np.sin(a)], (len(q), 1))
        jobs = [(self.e, self.g, self.sig), (self.w, None, self.sigw)]
        te = self._te(self.e)
        if te:                                              # painel do bordo de fuga, como em Flow._induced
            dg = np.full(2, .5 * (self.g[0] - self.g[-1]))
            jobs.append((self.e[[-1, 0]], -te[1] * dg, te[0] * dg))
        for nodes, vort, src in jobs:
            m = F.vel_matrix(q, nodes[:-1], nodes[1:])
            uv = lambda s: (m[0] @ s[:-1] + m[2] @ s[1:], m[1] @ s[:-1] + m[3] @ s[1:])
            if vort is not None:
                o += np.stack(uv(vort), 1)
            u, v = uv(src)
            o += np.stack([-v, u], 1)
        return o

    def near(self, p, d):
        """Pontos a menos de d do perfil ou da esteira."""
        q = (p - self.off) / self.scale
        c = np.concatenate([self.e[::3], self.w[:-1]])
        far = max(self.D.max(), *(x.max() for x in self.Dw.values())) + .04
        out = np.zeros(len(q), bool)
        for i in range(0, len(q), 4000):
            r = q[i:i + 4000, None] - c[None]
            out[i:i + 4000] = (r ** 2).sum(-1).min(1) < max(far, d / self.scale) ** 2
        return out

    # -- camada limite e esteira ---------------------------------------------------------
    def _foot(self, q, nodes, start=False):
        """Ponto mais próximo da linha: (painel, fração, distância com sinal, distância). Fora das pontas não conta,
        a não ser no princípio com start: é a cunha entre as normais do perfil e as da esteira, no bordo de fuga."""
        a, d = nodes[:-1], np.diff(nodes, axis=0)
        L2 = (d ** 2).sum(1)
        r = q[:, None] - a[None]
        t = (r * d[None]).sum(-1) / L2
        out = np.zeros_like(t, bool)
        out[:, 0], out[:, -1] = (t[:, 0] < 0) & (not start), t[:, -1] > 1
        t = np.clip(t, 0, 1)
        w = r - t[..., None] * d[None]
        d2 = np.where(out, np.inf, (w ** 2).sum(-1))
        j = np.argmin(d2, 1)
        k = np.arange(len(q))
        side = d[j, 0] * r[k, j, 1] - d[j, 1] * r[k, j, 0]
        return j, t[k, j], np.where(side >= 0, 1, -1), np.sqrt(d2[k, j])

    def _layer(self, q, v, cell=0.):
        out = np.zeros_like(q)
        far = max(self.D.max(), *(x.max() for x in self.Dw.values()))
        lo, hi = np.minimum(self.e.min(0), self.w.min(0)) - far, np.maximum(self.e.max(0), self.w.max(0)) + far
        near = np.flatnonzero(((q > lo) & (q < hi)).all(1))
        if not len(near):
            return out
        q, v = q[near], v[near]
        ja, ta, sa, da = self._foot(q, self.e)
        jw, tw, sw, dw = self._foot(q, self.w, True)
        res = np.zeros_like(q)
        m = (da <= dw) & (sa < 0) & np.isfinite(da)                 # sa > 0: interior do perfil
        if m.any():
            res[m] = self._defect(ja[m], ta[m], da[m], v[m], self.tn, -1., self.L, -self.g, self.D, self.G, self.R, None, cell)
        for sd in (1, -1):
            m = (dw < da) & (sw == sd)
            if m.any():
                res[m] = self._defect(jw[m], tw[m], dw[m], v[m], self.tw, float(sd), self.Lw, self.uw, self.Dw[sd], self.Gw[sd], self.Rw[sd], self.drift * sd, cell)
                if cell:                                      # esteira inteira mais fina do que a malha: não se desenha
                    res[m] *= np.clip((self.Dw[1] + self.Dw[-1])[jw[m]] / cell - 1, 0, 1)[:, None]
        out[near] = res
        return out

    @staticmethod
    def _defect(j, t, n, v, tan, sd, L, U, D, G, R, drift, cell):
        """Correção à velocidade exterior: défice ao longo da parede e a componente normal que conserva o caudal."""
        look = lambda T, k: _interp_rows(T, k, n / D[k])
        if cell and drift is not None:                       # esteira: um lado mais fino do que a malha alarga-se até ela, sem degraus
            D = np.maximum(D, 1.5 * cell)
        g = (1 - t) * look(G, j) + t * look(G, j + 1)
        N = len(L) - 1
        ks = [np.clip(j + i, 0, N) for i in (-1, 0, 1, 2)]
        W = [U[k] * look(R, k) for k in ks]
        slope = [(W[i + 1] - W[i]) / np.maximum(L[ks[i + 1]] - L[ks[i]], 1e-12) for i in range(3)]
        h = [L[ks[i + 1]] - L[ks[i]] for i in range(3)]
        # mesma derivada nos nós que _ddx, para o ar não atravessar a parede
        d0 = (h[1] * slope[0] + h[0] * slope[1]) / (h[0] + h[1])
        d1 = (h[2] * slope[1] + h[1] * slope[2]) / (h[1] + h[2])
        dv = -((1 - t) * d0 + t * d1)
        if drift is not None:
            dv -= g * ((1 - t) * drift[j] + t * drift[j + 1])
        T = (1 - t)[:, None] * tan[j] + t[:, None] * tan[j + 1]
        T /= np.hypot(*T.T)[:, None]
        Nn = sd * np.stack([-T[:, 1], T[:, 0]], 1)
        o = -(g * (v * T).sum(1))[:, None] * T + dv[:, None] * Nn
        return o * np.clip(((1 - t) * D[j] + t * D[j + 1]) / cell - 1, 0, 1)[:, None] if cell and drift is None else o

    # -- resumo para o ecrã ----------------------------------------------------------------
    def layer_lines(self):
        """Contorno da espessura de deslocamento, na superfície e nos dois lados da esteira (coordenadas do mapa)."""
        n = np.stack([self.tn[:, 1], -self.tn[:, 0]], 1)
        k = len(self.w) - 2
        m = np.stack([-self.tw[:, 1], self.tw[:, 0]], 1)[:k]
        fu = self.split[:k, None]
        i = int(np.searchsorted(self.Lw, .5 * self.dw[0]))     # o início da esteira cruza-se com o contorno do perfil
        s = [self.e + n * self.ds[:, None], (self.w[:k] + m * self.dw[:k, None] * fu)[i:], (self.w[:k] - m * self.dw[:k, None] * (1 - fu))[i:]]
        return [x * self.scale + self.off for x in s]

    def events(self):
        """(pontos de transição, pontos onde começa a separação turbulenta, maior fração da corda separada)."""
        s = _separation(self.e, self.g, self.cf, self.xtr)
        at = lambda k: [self.els[0][q[k]] for q in s if q[k] is not None]
        return at(2), at(1), max(1 - q[0] for q in s)

    def profiles(self, size):
        """Perfis de velocidade para desenhar: size é o comprimento de V no mapa. Pares de linhas separados por NaN."""
        out, gap = [], np.full((1, 2), np.nan)

        def add(p, n, t, D, G, u):
            y = p + n * (ZETA * D)[:, None]
            y = y * self.scale + self.off
            out.extend([y, gap, y + t * (u * (1 - G))[:, None] * size, gap])
        for up in (True, False):
            i = np.flatnonzero(self.up == up)
            for x in np.arange(.1, 1.01, .1):
                k = i[np.argmin(np.abs(self.xc[i] - x))]
                t = self.tn[k]
                add(self.e[k], np.array([t[1], -t[0]]), -t, self.D[k], self.G[k], self.g[k])
        for x in np.arange(.1, .9, .2):
            k = int(np.argmin(np.abs(self.Lw - x)))
            for sd in (1, -1):
                add(self.w[k], sd * self.nw[k], self.tw[k], self.Dw[sd][k], self.Gw[sd][k], self.uw[k])
        return np.concatenate(out)


def build(p, c, xy, scale=1., offset=(0., 0.)):
    """Campo a partir do resultado p de Engine.point nas condições c."""
    return Viscous(p, *effective(c, p["cl"]), xy, scale, offset)


def separated(res):
    """Maior fração da corda com separação turbulenta até ao bordo de fuga, num resultado de Engine.point."""
    n = len(res["cp"])
    bl = np.asarray(res["bl"])[:n]
    return max(1 - s[0] for s in _separation(bl[:, 1:3], bl[:, 3], bl[:, 6], res)) if n else 0.


def _chordwise(e):
    te = .5 * (e[0] + e[-1])
    le = e[int(np.argmax(np.hypot(*(e - te).T)))]
    c = te - le
    return (e - le) @ c / (c @ c)


def _separation(e, g, cf, res):
    """Por lado (cima, baixo): (x/c onde começa a separação, ou 1, e o nó; nó da transição ou None)."""
    xc, out = _chordwise(e), []
    for up, xt in ((True, res.get("xtr_top", 1.)), (False, res.get("xtr_bot", 1.))):
        i = np.flatnonzero((g >= 0) == up)
        i = i[np.argsort(xc[i])]
        turb = xc[i] > xt
        k = np.flatnonzero(turb)
        j = len(i)
        while j > 0 and turb[j - 1] and cf[i[j - 1]] < 0:
            j -= 1
        sep = j < len(i) - 1
        out.append((float(xc[i[j]]) if sep else 1., i[j] if sep else None, i[k[0]] if len(k) and k[0] else None))
    return out


def _ddx(x, f):
    """Derivada nos nós, para malha irregular; nas pontas, a do primeiro intervalo."""
    h = np.diff(x)
    s = np.diff(f) / np.maximum(h, 1e-12)
    d = np.empty_like(f)
    d[1:-1] = (h[1:] * s[:-1] + h[:-1] * s[1:]) / (h[1:] + h[:-1])
    d[0], d[-1] = s[0], s[-1]
    return d


def _tangents(e):
    d = np.diff(e, axis=0)
    d /= np.hypot(*d.T)[:, None]
    t = np.vstack([d[:1], d[:-1] + d[1:], d[-1:]])
    return t / np.hypot(*t.T)[:, None]


def _interp_rows(T, k, z):
    """T[k, z] com interpolação linear em ZETA; zero para z ≥ 1."""
    x = np.clip(z, 0, 1) ** (1 / 1.6) * (NZ - 1)
    i = np.minimum(x.astype(int), NZ - 2)
    a = (np.clip(z, 0, 1) - ZETA[i]) / (ZETA[i + 1] - ZETA[i])
    return np.where(z >= 1, 0., (1 - a) * T[k, i] + a * T[k, i + 1])
