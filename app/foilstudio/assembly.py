# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Vários perfis numa só geometria: cada um guarda a sua forma (Design) e a sua colocação."""
from dataclasses import dataclass, field

import numpy as np

from . import engine as E
from .flow import inside, rotate
from .idioma import _t


@dataclass
class Elem:
    design: E.Design = field(default_factory=E.Design)
    scale: float = 1.0          # corda
    rot: float = 0.0            # graus, positivo levanta o bordo de ataque (como α)
    flip: bool = False          # espelhado na vertical antes de rodar
    x: float = 0.0              # posição do bordo de ataque
    y: float = 0.0
    shown: bool = True

    @property
    def name(self):
        return self.design.source.name

    def to_dict(self):
        return dict(design=self.design.to_dict(), scale=self.scale, rot=self.rot, flip=self.flip, x=self.x, y=self.y, shown=self.shown)

    @staticmethod
    def from_dict(d):
        d = dict(d)
        return Elem(E.Design.from_dict(d.pop("design")), **d)

    @property
    def plain(self):
        return self.scale == 1 and self.rot == 0 and not self.flip and self.x == 0 and self.y == 0

    def place(self, xy, unit=False):
        """Coordenadas na montagem, a começar no bordo de fuga de cima. unit: só espelho e rotação."""
        p = np.asarray(xy, float)
        if self.flip:
            p = (p * [1, -1])[::-1]
        p = rotate(p, -self.rot)
        return p if unit else p * self.scale + [self.x, self.y]

    # -- transformações em torno de um ponto ------------------------------------
    def move(self, dx, dy):
        self.x += dx
        self.y += dy

    def turn(self, deg, pivot):
        self.x, self.y = map(float, rotate([self.x, self.y], -deg, pivot))
        self.rot = wrap(self.rot + deg)

    def zoom(self, f, pivot):
        self.scale *= f
        self.x = pivot[0] + f * (self.x - pivot[0])
        self.y = pivot[1] + f * (self.y - pivot[1])

    def mirror_v(self, pivot):
        """Cima com baixo."""
        self.flip = not self.flip
        self.rot = wrap(-self.rot)
        self.y = 2 * pivot[1] - self.y

    def mirror_h(self, pivot):
        """Esquerda com direita: espelho vertical seguido de meia volta."""
        self.mirror_v(pivot)
        self.turn(180, pivot)


def wrap(a):
    a = (a + 180) % 360 - 180
    a = 180. if a == -180 else a
    return round(a, 9) + 0.


def gap(a, b):
    """Menor distância entre os contornos de dois perfis e os pontos onde acontece."""
    best = (np.inf, None, None)
    for p, q, sw in ((a, b, False), (b, a, True)):
        s, d = q[:-1], np.diff(q, axis=0)
        L2 = np.maximum((d ** 2).sum(1), 1e-18)
        t = np.clip(((p[:, None] - s) * d).sum(2) / L2, 0, 1)
        c = s + t[..., None] * d
        r = np.hypot(*np.moveaxis(p[:, None] - c, 2, 0))
        i, j = np.unravel_index(np.argmin(r), r.shape)
        if r[i, j] < best[0]:
            best = (float(r[i, j]), *((c[i, j], p[i]) if sw else (p[i], c[i, j])))
    return best


def overlap(a, b):
    if inside(a, b).any() or inside(b, a).any():
        return True
    p, r = a[:-1], np.diff(a, axis=0)          # cruzamento sem nós lá dentro
    q, s = b[:-1], np.diff(b, axis=0)
    X = lambda u, v: u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]
    den = X(r[:, None], s[None])
    w = q[None] - p[:, None]
    with np.errstate(divide="ignore", invalid="ignore"):
        t, u = X(w, s[None]) / den, X(w, r[:, None]) / den
    return bool(((t > 0) & (t < 1) & (u > 0) & (u < 1)).any())


def clearance(els, surface, alpha=0., pivot=(.25, 0.)):
    """Distância à superfície com a montagem inclinada α em torno do pivô. els: [coordenadas]"""
    y = np.concatenate([rotate(e, -alpha, pivot)[:, 1] for e in els])
    return float(y.min() if surface == 1 else -y.max())


def problems(els, surface, alpha=None, pivot=(.25, 0.)):
    """Avisos que impedem um cálculo com sentido: [(texto)]. els: [(número, coordenadas)]"""
    if alpha and surface and not problems(els, surface):
        d = [n for n, a in els if clearance([a], surface, alpha, pivot) <= 0]
        where = _t("bate no chão") if surface == 1 else _t("sai da água")
        return [_t("Com α = {0:g}°, o perfil {1} {2}.").format(alpha, n, where) for n in d]
    out = []
    for i, (n, a) in enumerate(els):
        for m, b in els[i + 1:]:
            if overlap(a, b):
                out.append(_t("Os perfis {0} e {1} sobrepõem-se.").format(n, m))
        if surface == 1 and a[:, 1].min() <= 0:
            out.append(_t("O perfil {0} toca no solo (y = 0).").format(n))
        if surface == 2 and a[:, 1].max() >= 0:
            out.append(_t("O perfil {0} não está todo debaixo de água (y < 0).").format(n))
    return out


# --------------------------------------------------------------------------
# Geradores do JavaFoil: (nome, nota, [(posição do parâmetro, rótulo, valor, mín, máx, passo)])
# --------------------------------------------------------------------------
_T = (0, _t("Espessura t/c (%)"), 12, .1, 60, .5)
_F = (2, _t("Flecha f/c (%)"), 2, -20, 20, .5)
_CL = (2, _t("CL de projeto"), .3, -2, 2, .1)
_XT = lambda v, lo=5, hi=95: (1, _t("Posição da espessura (%)"), v, lo, hi, 5)
_XF = lambda v: (3, _t("Posição da flecha (%)"), v, 1, 99, 5)
_TE = lambda i, v: (i, _t("Ângulo do bordo de fuga (°)"), v, 0, 60, 1)
GENERATORS = [
    (_t("NACA 4 dígitos"), _t("Por exemplo 2412."), [_T, _F, _XF(40)]),
    (_t("NACA 4 dígitos modificado"), _t("Por exemplo 0012-74. O raio normal é 1,1019·(t/c)²."), [_T, _XT(40), _F, _XF(40), (4, _t("Raio do bordo de ataque (%)"), 1.6, 0, 20, .1)]),
    (_t("NACA 5 dígitos"), _t("Por exemplo 23012."), [_T, _CL, _XF(15)]),
    (_t("NACA 5 dígitos refletido"), _t("Por exemplo 23112: linha média com ponta levantada, CM perto de zero."), [_T, _CL, _XF(15)]),
    (_t("NACA série 07"), "", [_T, _CL]),
    (_t("NACA série 16"), "", [_T, _CL]),
    (_t("NACA série 6"), _t("Por exemplo 64-212: espessura em 40 %."), [_T, (1, _t("Posição da pressão mínima (30 a 70 %)"), 40, 30, 70, 10), _CL, (3, _t("a da linha média (0 a 1)"), 1, 0, 1, .1),
                                                             (4, _t("Modificação A (0 ou 1)"), 0, 0, 1, 1)]),
    (_t("TsAGI série B"), "", [_T]),
    (_t("NPL EQ e EQH"), "", [_T, (1, _t("Posição da espessura (40, 50, 60 %)"), 40, 40, 60, 10), _F, _XF(50), (4, _t("Modificação H (0 ou 1)"), 0, 0, 1, 1)]),
    (_t("NPL EC e ECH"), "", [_T, (1, _t("Posição da espessura (40, 50, 60 %)"), 40, 40, 60, 10), _F, _XF(50), (4, _t("Modificação H (0 ou 1)"), 0, 0, 1, 1)]),
    (_t("Biconvexo"), _t("Dois arcos, para regime supersónico."), [_T, _XT(50)]),
    (_t("Cunha dupla"), _t("Para regime supersónico."), [_T, _XT(50), (2, _t("Raio de curvatura (%)"), 0, 0, 100, 5)]),
    (_t("Placa curva"), _t("Placa fina com linha média da série NACA de 4 dígitos."), [(0, _t("Espessura t/c (%)"), 3, .1, 20, .5), (1, _t("Flecha f/c (%)"), 5, -20, 20, .5), (2, _t("Posição da flecha (%)"), 40, 1, 99, 5)]),
    ("Van de Vooren", _t("Simétrico, por transformação conforme."), [_T, _TE(1, 10)]),
    ("Newman", _t("Nariz circular e lados retos."), [_T]),
    ("Joukowsky", _t("Por transformação conforme."), [_T, _F]),
    ("Helmbold-Keune", "", [_T, _XT(40), _TE(2, 15), (3, _t("Raio de curvatura (%)"), 100, 10, 500, 10), (4, _t("Raio do bordo de ataque (%)"), 1.6, 0, 20, .1)]),
    (_t("Parsec, 11 parâmetros"), "", [_T, _XT(40), _TE(2, 15), (3, _t("Controlo de curvatura"), 1, -10, 10, .1), (4, _t("Raio do bordo de ataque (%)"), 1.6, 0, 20, .1)]),
    (_t("Roßner, 4 parâmetros"), "", [_T, _XT(40), _TE(2, 15), (4, _t("Raio do bordo de ataque (%)"), 1.6, 0, 20, .1)]),
    (_t("Irmãos Horten"), _t("Usado em asas voadoras."), [_T, _F]),
    (_t("Cunha suave"), "", [_T, _XT(40)]),
    (_t("DHMTU, efeito de solo"), _t("Base quase plana, para veículos de efeito de solo."),
     [(0, _t("Altura do ponto U (%)"), 10, 0, 40, .5), (1, _t("Posição do ponto U (%)"), 40, 5, 95, 5), (2, _t("Altura do ponto L1 (%)"), 2, 0, 20, .5), (3, _t("Posição do ponto L1 (%)"), 10, 1, 60, 5),
      (4, _t("Altura do ponto L2 (%)"), 1, 0, 20, 1), (5, _t("Inclinação no bordo de fuga (0 a 1)"), .2, 0, 1, .05), (6, _t("Fator do raio do nariz (0 a 1)"), .5, 0, 1, .05)]),
]


def generator_params(kind, values):
    p = [0.] * 8
    for (i, *_), v in zip(GENERATORS[kind][2], values):
        p[i + (i > 3)] = float(v)       # o quinto número do CreateAirfoil não é usado pela versão 2.25
    return p
