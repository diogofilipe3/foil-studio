# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Escoamento potencial em torno de um ou vários perfis, para o mapa interativo.

Método de painéis com vorticidade linear e função de corrente constante em cada perfil, o mesmo tipo de método
do XFOIL (sem camada limite) e do JavaFoil. O solo é representado por uma imagem espelhada em y = 0.
A vorticidade é positiva no sentido horário, por isso γ é a velocidade na superfície (V = 1 ao longe).
"""
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np

POOL = ThreadPoolExecutor(max(2, min(12, (os.cpu_count() or 4) - 1)))       # o NumPy liberta o GIL nestas contas
SHARP = 1e-4        # abaixo disto o bordo de fuga conta como fechado


def _local(p, a, b):
    """Coordenadas dos pontos p no referencial de cada painel a→b."""
    d = b - a
    L = np.hypot(d[:, 0], d[:, 1])
    t = d / L[:, None]
    rx, ry = p[:, None, 0] - a[None, :, 0], p[:, None, 1] - a[None, :, 1]
    X = rx * t[:, 0] + ry * t[:, 1]
    Y = -rx * t[:, 1] + ry * t[:, 0]
    ra = X * X + Y * Y
    rb = (X - L) ** 2 + Y * Y
    T = np.arctan2(Y * L, Y * Y + X * (X - L))
    return L, t, X, Y, ra, rb, T


def _half_log(r2):
    return .5 * np.log(np.maximum(r2, 1e-24))


def psi_matrix(p, a, b):
    """ψ nos pontos p por unidade de γ no início e no fim de cada painel."""
    L, _, X, Y, ra, rb, T = _local(p, a, b)
    la, lb = _half_log(ra), _half_log(rb)
    I0 = X * la - (X - L) * lb - L + Y * T
    J1 = .5 * (ra * la - rb * lb) - .25 * (ra - rb)
    I1 = (X * I0 - J1) / L
    k = 1 / (2 * np.pi)
    return k * (I0 - I1), k * I1


def vel_matrix(p, a, b):
    """(u1, v1, u2, v2) nos pontos p por unidade de γ no início e no fim de cada painel."""
    L, t, X, Y, ra, rb, T = _local(p, a, b)
    A = _half_log(ra) - _half_log(rb)
    k = 1 / (2 * np.pi)
    U2, W2 = k * (X * T - Y * A) / L, -k * (X * A - L + Y * T) / L
    U1, W1 = k * T - U2, -k * A - W2
    g = lambda U, W: (U * t[:, 0] - W * t[:, 1], U * t[:, 1] + W * t[:, 0])
    return (*g(U1, W1), *g(U2, W2))


def inside(p, poly):
    """Pontos dentro do contorno fechado."""
    x, y = p[:, 0], p[:, 1]
    x0, y0 = poly[:, 0].min(), poly[:, 1].min()
    x1, y1 = poly[:, 0].max(), poly[:, 1].max()
    r = np.zeros(len(p), bool)
    box = np.flatnonzero((x >= x0) & (x <= x1) & (y >= y0) & (y <= y1))
    if not len(box):
        return r
    a, b = poly, np.roll(poly, -1, 0)
    px, py = x[box, None], y[box, None]
    c = (a[:, 1] > py) != (b[:, 1] > py)
    with np.errstate(divide="ignore", invalid="ignore"):
        xi = a[:, 0] + (py - a[:, 1]) * (b[:, 0] - a[:, 0]) / (b[:, 1] - a[:, 1])
    r[box] = (np.sum(c & (px < xi), 1) % 2) == 1
    return r


def repanel(xy, n=140):
    """Distribui n pontos com mais densidade nos bordos, por spline cúbica do contorno."""
    d = np.hypot(*np.diff(xy, axis=0).T)
    xy = xy[np.concatenate([[True], d > 1e-9])]
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
    te = .5 * (xy[0] + xy[-1])
    i = int(np.argmax(np.hypot(*(xy - te).T)))
    if not 2 < i < len(xy) - 3:
        return xy
    m = n // 2
    c = .5 * (1 - np.cos(np.linspace(0, np.pi, m + 1)))
    c = .85 * c + .15 * np.linspace(0, 1, m + 1)
    q = np.concatenate([s[i] * c, s[i] + (s[-1] - s[i]) * c[1:]])
    return np.stack([_spline(s, xy[:, k], q) for k in (0, 1)], 1)


def _spline(s, f, q):
    n = len(s)
    h = np.diff(s)
    A = np.zeros((n, n))
    r = np.zeros(n)
    k = np.arange(1, n - 1)
    A[k, k - 1], A[k, k], A[k, k + 1] = h[:-1], 2 * (h[:-1] + h[1:]), h[1:]
    df = np.diff(f) / h
    r[1:-1] = 6 * np.diff(df)
    A[0, 0] = A[-1, -1] = 1
    m = np.linalg.solve(A, r)
    j = np.clip(np.searchsorted(s, q) - 1, 0, n - 2)
    a, b = s[j + 1] - q, q - s[j]
    H = h[j]
    return (m[j] * a ** 3 + m[j + 1] * b ** 3) / (6 * H) + (f[j] / H - m[j] * H / 6) * a + (f[j + 1] / H - m[j + 1] * H / 6) * b


def curvature(xy):
    """Curvatura nos nós, com a mesma spline do XFOIL (comando CPLO): positiva onde o contorno é convexo."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
    n, h = len(s), np.diff(s)
    A, r = np.zeros((n, n)), np.zeros((n, 2))
    k, dq = np.arange(1, n - 1), np.diff(xy, axis=0) / h[:, None]
    A[k, k - 1], A[k, k], A[k, k + 1] = h[:-1], 2 * (h[:-1] + h[1:]), h[1:]
    r[1:-1] = 6 * np.diff(dq, axis=0)
    A[0, :2] = A[-1, -2:] = 1, -1                          # terceira derivada nula nas pontas
    m = np.linalg.solve(A, r)                               # segundas derivadas
    d = np.vstack([dq - h[:, None] * (2 * m[:-1] + m[1:]) / 6, dq[-1:] + h[-1] * (m[-2:-1] + 2 * m[-1:]) / 6])
    x, y = xy.T
    turn = np.sign(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)))
    return turn * (d[:, 0] * m[:, 1] - d[:, 1] * m[:, 0]) / np.hypot(*d.T) ** 3


class Flow:
    """Solução para uma geometria. Sem solo guarda α = 0 e 90°, por isso mudar o ângulo é imediato."""

    def __init__(self, elements, ground=0, alpha=0.0, pivot=(.25, 0.)):
        """ground: 0 livre, 1 solo (v = 0 em y = 0), 2 superfície livre a Froude alto (u' = 0 em y = 0)."""
        self.ground, self.alpha = int(ground), alpha
        self.img = {0: 0., 1: -1., 2: 1.}[self.ground]        # sentido do vórtice imagem
        els = [np.asarray(e, float) for e in elements]
        if ground:                                  # com solo, roda-se a geometria e o vento fica horizontal
            els = [rotate(e, -alpha, pivot) for e in els]
        self.els = els
        self.sol = self._solve()

    # -- sistema ----------------------------------------------------------------
    def _bodies(self):
        """Por perfil: painéis (a, b) e índice do primeiro nó."""
        k, out = 0, []
        for e in self.els:
            out.append((e, k))
            k += len(e)
        return out, k

    def _te(self, e):
        """(meia projeção normal, projeção tangencial) do bordo de fuga aberto, como no XFOIL; None se fechado."""
        d = e[0] - e[-1]
        g = np.hypot(*d)
        ch = np.ptp(e, axis=0).max()
        if g < SHARP * ch:
            return None
        t1, t2 = e[0] - e[1], e[-1] - e[-2]
        s = t1 / np.hypot(*t1) + t2 / np.hypot(*t2)
        s /= np.hypot(*s)
        return (s[0] * d[1] - s[1] * d[0]) / g, (s @ d) / g

    def _solve(self):
        M, R = self._system()
        return np.linalg.solve(M, R)[:sum(map(len, self.els))]

    def _system(self):
        """Matriz e segundo membro: ψ constante em cada perfil e condição de Kutta."""
        bodies, n = self._bodies()
        P = np.concatenate(self.els)
        nb = len(bodies)
        M = np.zeros((n + nb, n + nb))
        R = np.zeros((n + nb, 2))
        R[:n, 0], R[:n, 1] = -P[:, 1], P[:, 0]            # ψ∞ = y cos α − x sen α
        for e, k in bodies:
            m = len(e)
            a, b = e[:-1], e[1:]
            A1, A2 = psi_matrix(P, a, b)
            if self.ground:
                f = np.array([1., -1.])
                B1, B2 = psi_matrix(P, a * f, b * f)
                A1, A2 = A1 + self.img * B1, A2 + self.img * B2
            M[:n, k:k + m - 1] += A1
            M[:n, k + 1:k + m] += A2
            te = self._te(e)
            if te:
                cs, ds = te
                c = self._te_psi(e, cs, ds, bodies, P)
                M[:n, k] += c
                M[:n, k + m - 1] -= c
        for j, (e, k) in enumerate(bodies):
            m = len(e)
            M[k:k + m, n + j] = -1.
            M[n + j, k] = M[n + j, k + m - 1] = 1.          # Kutta
            if self._te(e) is None:                        # nós coincidentes: extrapola γ até ao bordo de fuga
                r = k + m - 1
                M[r] = 0
                R[r] = 0
                M[r, [k, k + 1, k + 2]] = 1, -2, 1
                M[r, [r, r - 1, r - 2]] = -1, 2, -1
        return M, R

    def _te_psi(self, e, cs, ds, bodies, P):
        """ψ do painel do bordo de fuga por unidade de (γ1 − γN)/1."""
        a, b = e[-1:], e[:1]
        imgs = [(a, b, 1.)] + ([(a * [1, -1], b * [1, -1], self.img)] if self.ground else [])
        out = np.zeros(len(P))
        gx, gw = np.polynomial.legendre.leggauss(6)
        L = np.hypot(*(b - a)[0])
        mid = .5 * (e[0] + e[-1])
        for q, (A, B, s) in enumerate(imgs):
            c1, c2 = psi_matrix(P, A, B)
            out += s * (-.5 * ds) * (c1 + c2)[:, 0]
            z = A + (B - A) * (.5 + .5 * gx)[:, None]        # fonte: ângulo contínuo em cada perfil
            mm = mid * ([1, -1] if q else [1, 1])
            for f, k in bodies:
                ref = f.mean(0) - mm
                ref = ref / np.hypot(*ref)
                pts = P[k:k + len(f)]
                dx, dy = pts[:, None, 0] - z[None, :, 0], pts[:, None, 1] - z[None, :, 1]
                th = np.arctan2(ref[0] * dy - ref[1] * dx, ref[0] * dx + ref[1] * dy)
                out[k:k + len(f)] += (-s if q else 1.) * .5 * cs * L / (2 * np.pi) * (th @ (.5 * gw))
        return out

    # -- resultados ---------------------------------------------------------------
    def _w(self, alpha=None):
        a = 0. if self.ground else np.radians(self.alpha if alpha is None else alpha)
        return np.array([np.cos(a), np.sin(a)])

    def gamma(self, alpha=None):
        """Velocidade tangencial na superfície, por perfil."""
        g = self.sol @ self._w(alpha)
        return [g[k:k + len(e)] for e, k in self._bodies()[0]]

    def basis(self, p, chunk=1200):
        """Velocidade nos pontos p para as duas soluções de base: (n, 2 componentes, 2)."""
        p = np.asarray(p, float).reshape(-1, 2)
        out = np.zeros((len(p), 2, 2))
        out[:, 0, 0] = out[:, 1, 1] = 1.
        if self.ground:
            out[:, 1, 1] = 0.
        bodies = self._bodies()[0]

        def part(i):
            q = p[i:i + chunk]
            for e, k in bodies:
                g = self.sol[k:k + len(e)]
                out[i:i + chunk] += self._induced(q, e, g, 1.)
                if self.ground:
                    out[i:i + chunk] += self._induced(q, e * [1, -1], g, self.img, self._te(e))

        starts = range(0, len(p), chunk)
        if len(starts) > 1:
            list(POOL.map(part, starts))
        elif len(p):
            part(0)
        return out

    def _induced(self, q, e, g, s, te=None):
        """te só é dado na imagem: a fonte da imagem tem o sinal contrário ao do vórtice."""
        u1, v1, u2, v2 = vel_matrix(q, e[:-1], e[1:])
        o = np.stack([u1 @ g[:-1] + u2 @ g[1:], v1 @ g[:-1] + v2 @ g[1:]], 1) * s
        src = -s if te else 1.
        te = te or self._te(e)
        if te:
            cs, ds = te
            dg = .5 * (g[0] - g[-1])
            u1, v1, u2, v2 = vel_matrix(q, e[-1:], e[:1])
            u, v = u1 + u2, v1 + v2
            o += s * -ds * np.stack([u @ dg[None], v @ dg[None]], 1)
            # painel de fontes: a velocidade de uma fonte é a de um vórtice rodada de 90°
            o += src * cs * np.stack([-(v @ dg[None]), u @ dg[None]], 1)
        return o

    def velocity(self, p, alpha=None):
        return self.basis(p) @ self._w(alpha)

    def forces(self, alpha=None, ref=(.25, 0.)):
        """(CL, CM) por integração da pressão, com corda de referência 1. Um par por perfil."""
        a = 0. if self.ground else np.radians(self.alpha if alpha is None else alpha)
        out = []
        for e, g in zip(self.els, self.gamma(alpha)):
            c = np.vstack([e, e[:1]])
            cp = 1 - np.append(g, g[0]) ** 2
            d = np.diff(c, axis=0)
            pm = .5 * (cp[1:] + cp[:-1])
            m = .5 * (c[1:] + c[:-1]) - ref
            fx, fy = -pm * d[:, 1], pm * d[:, 0]
            out.append((float(fy.sum() * np.cos(a) - fx.sum() * np.sin(a)), float(np.sum(m[:, 1] * fx - m[:, 0] * fy))))
        return out

    def mask(self, p):
        r = np.zeros(len(p), bool)
        for e in self.els:
            r |= inside(p, e)
        if self.ground:                            # sobre o solo ou dentro de água
            r |= p[:, 1] < 0 if self.ground == 1 else p[:, 1] > 0
        return r


class Turned:
    """A mesma solução com o vento na horizontal: o desenho todo roda −α em torno do pivô. Os números não mudam."""
    ground = 0

    def __new__(cls, base, *a):
        return object.__new__(TurnedViscous if hasattr(base, "both") else cls)

    def __init__(self, base, alpha, pivot):
        self.base, self.alpha, self.pivot = base, alpha, pivot
        self.els = [self._out(e) for e in base.els]

    def _in(self, p):
        return rotate(p, self.alpha, self.pivot)

    def _out(self, p):
        return rotate(p, -self.alpha, self.pivot)

    def _dir(self, v):
        return rotate(v, -self.alpha)

    def _w(self, alpha=None):
        return self.base._w(self.alpha)

    def gamma(self, alpha=None):
        return self.base.gamma(self.alpha)

    def forces(self, alpha=None):
        return self.base.forces(self.alpha)

    def mask(self, p):
        return self.base.mask(self._in(p))

    def velocity(self, p, alpha=None):
        return self._dir(self.base.velocity(self._in(p), self.alpha))

    def basis(self, p):
        b = self.base.basis(self._in(p))
        return np.stack([self._dir(b[..., k]) for k in (0, 1)], -1)


class TurnedViscous(Turned):
    """O mesmo para a solução com camada limite e esteira."""

    def __getattr__(self, k):                       # cl, cd, cm, scale…: não dependem da vista
        if k in ("base", "cl", "cd", "cm", "scale") and "base" in self.__dict__:
            return getattr(self.base, k)
        raise AttributeError(k)

    def both(self, p, **k):
        return tuple(self._dir(v) for v in self.base.both(self._in(p), **k))

    def near(self, p, d):
        return self.base.near(self._in(p), d)

    def events(self):
        tr, sep, x = self.base.events()
        return [self._out(q) for q in tr], [self._out(q) for q in sep], x

    def layer_lines(self):
        return [self._out(l) for l in self.base.layer_lines()]

    def profiles(self, size):
        return self._out(self.base.profiles(size))


def rotate(xy, deg, about=(0., 0.)):
    """Rotação no sentido anti-horário."""
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    o = np.asarray(about, float)
    return (np.asarray(xy, float) - o) @ np.array([[c, s], [-s, c]]) + o


class Grid:
    """Campo numa malha regular, com interpolação bilinear para partículas e linhas de corrente."""

    def __init__(self, flow, x0, x1, y0, y1, nx, ny):
        self.flow = flow
        self.x, self.y = np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)
        g = np.stack(np.meshgrid(self.x, self.y), -1).reshape(-1, 2)
        self.solid = flow.mask(g).reshape(ny, nx)
        if hasattr(flow, "both"):                  # com viscosidade a pressão não sai da velocidade local
            self.v, e = self._refine(flow, g, nx, ny)
            self.p = 1 - (e ** 2).sum(-1)
        else:
            self.v, self.b = None, flow.basis(g).reshape(ny, nx, 2, 2)
        self.box = x0, x1, y0, y1

    def _refine(self, flow, g, nx, ny, k=3):
        """Longe do perfil o campo é suave: calcula-se um ponto em cada k e interpola-se. Perto, calculam-se todos."""
        near = flow.near(g, 2 * k * (self.x[1] - self.x[0])).reshape(ny, nx)
        i, j = (np.unique(np.append(np.arange(0, n, k), n - 1)) for n in (nx, ny))
        p = np.stack(np.meshgrid(self.x[i], self.y[j]), -1).reshape(-1, 2)
        cell = self.x[1] - self.x[0]
        real, ext = (a.reshape(len(j), len(i), 2) for a in flow.both(p, cell=cell))
        up = lambda a: np.stack([_grow(_grow(a[..., c], i, nx).T, j, ny).T for c in (0, 1)], -1)
        real, ext = up(real), up(ext)
        real[near], ext[near] = flow.both(g[near.ravel()], cell=cell)
        return real, ext

    def field(self, alpha=None):
        return self.v if self.v is not None else self.b @ self.flow._w(alpha)

    def cp(self, alpha=None):
        return self.p if self.v is not None else 1 - (self.field(alpha) ** 2).sum(-1)

    def sample(self, f, p):
        x0, x1, y0, y1 = self.box
        ny, nx = f.shape[:2]
        u = np.clip((p[:, 0] - x0) / (x1 - x0) * (nx - 1), 0, nx - 1.001)
        v = np.clip((p[:, 1] - y0) / (y1 - y0) * (ny - 1), 0, ny - 1.001)
        i, j = u.astype(int), v.astype(int)
        a, b = (u - i)[:, None], (v - j)[:, None]
        return (f[j, i] * (1 - a) + f[j, i + 1] * a) * (1 - b) + (f[j + 1, i] * (1 - a) + f[j + 1, i + 1] * a) * b


def _grow(a, i, n):
    """Interpola as colunas a (nas posições i) para todas as n."""
    x = np.arange(n)
    k = np.clip(np.searchsorted(i, x, "right") - 1, 0, len(i) - 2)
    t = (x - i[k]) / (i[k + 1] - i[k])
    return a[:, k] * (1 - t) + a[:, k + 1] * t


def streamlines(vel, seeds, step, n, box, stop=None):
    """Integra (Runge-Kutta 2) todas as linhas ao mesmo tempo, com passo de comprimento constante.
    Devolve posições (n+1, m, 2), com NaN depois de sair, e o tempo decorrido."""
    x0, x1, y0, y1 = box
    p = np.array(seeds, float)
    out = np.full((n + 1, len(p), 2), np.nan)
    tm = np.full((n + 1, len(p)), np.nan)
    out[0], tm[0] = p, 0.
    live = np.arange(len(p)) if stop is None else np.flatnonzero(~stop(p))
    t = np.zeros(len(p))
    for k in range(1, n + 1):
        q = p[live]
        v = vel(q)
        s = np.maximum(np.hypot(*v.T), 1e-3)
        w = vel(q + .5 * step * v / s[:, None])
        s2 = np.maximum(np.hypot(*w.T), 1e-3)
        q = q + step * w / s2[:, None]
        t[live] += step / s2
        ok = (q[:, 0] > x0) & (q[:, 0] < x1) & (q[:, 1] > y0) & (q[:, 1] < y1)
        if stop is not None:
            ok &= ~stop(q)
        p[live] = q
        live = live[ok]
        if not len(live):
            break
        out[k, live], tm[k, live] = p[live], t[live]
    return out, tm
