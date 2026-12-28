# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Resultados, Forças: um ângulo de cada vez, com a força de cada perfil, a resistência dividida, newtons e os pontos da superfície."""
import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QAbstractItemView, QComboBox, QGridLayout, QHBoxLayout, QHeaderView, QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from . import superficie as S
from .idioma import _t
from .pages import button, hrow, muted
from .plots import Plot
from .widgets import Num, TableTools, Task, fmt_re

MU, SOUND = 1.789e-5, 340.3                            # ar a 15 °C, ao nível do mar


def newtons(cl, cd, chord, span, speed, rho):
    """Força para cima e a travar, em newtons, de coeficientes referidos a uma corda unitária."""
    q = .5 * rho * speed ** 2 * chord * span
    return cl * q, cd * q


def _grid(heads, whole):
    """whole: quantas colunas, a contar da esquerda, têm sempre o texto inteiro."""
    t = QTableWidget(0, len(heads))
    t.setHorizontalHeaderLabels(heads)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.verticalHeader().hide()
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    for j in range(whole):
        t.horizontalHeader().setSectionResizeMode(j, QHeaderView.ResizeToContents)
    for j, h in enumerate(heads):
        t.horizontalHeaderItem(j).setToolTip(h)
    return t


def _put(t, rows, left):
    t.setRowCount(len(rows))
    for i, r in enumerate(rows):
        for j, s in enumerate(r):
            it = QTableWidgetItem(s)
            it.setToolTip(s)
            it.setTextAlignment((Qt.AlignLeft if j < left else Qt.AlignRight) | Qt.AlignVCenter)
            t.setItem(i, j, it)


class ForcePanel(TableTools, QWidget):
    def __init__(self, page):
        super().__init__()
        self.page, self.win, self.want = page, page.win, None
        self.cache, self.task = {}, None               # a superfície calculada pelo XFOIL: (caso, opções, ângulo) -> pontos ou aviso
        self.pick = QComboBox()
        self.pick.activated.connect(self._picked)
        val = lambda k, d: self._stored(k, d)
        self.chord = Num(val("chord", 300), 1, 1e5, 10, 1, _t("Comprimento real da corda unitária da montagem: a do perfil com escala 1"), " mm")
        self.span = Num(val("span", 1), .001, 1000, .1, 3, _t("Comprimento da asa, de ponta a ponta"), " m")
        self.speed = Num(val("speed", 30), .1, 400, 1, 2, "", " m/s")
        self.rho = Num(val("rho", 1.225), .001, 2000, .01, 4, _t("1,225 é o ar ao nível do mar, a 15 °C"), " kg/m³")
        top = QGridLayout()
        top.setHorizontalSpacing(8)
        for i, (t, w) in enumerate(((_t("Ângulo"), self.pick), (_t("Corda"), self.chord), (_t("Envergadura"), self.span), (_t("Velocidade"), self.speed),
                                    (_t("Densidade do ar"), self.rho))):
            a = QLabel(t)
            a.setBuddy(w)
            top.addWidget(a, 0, i)
            top.addWidget(w, 1, i)
            top.setColumnStretch(i, 1)
        for k in ("chord", "span", "speed", "rho"):
            getattr(self, k).valueChanged.connect(lambda v, k=k: self._typed(k, v))
        self.heads = [_t("Simulador"), _t("Perfil"), "CL", _t("Parte do CL"), "CD", _t("CD pressão"), _t("CD atrito"), _t("Para cima (N)"), _t("A travar (N)")]
        self.t = _grid(self.heads, 2)
        for j in (7, 8):                               # os títulos mais compridos ficavam cortados
            self.t.horizontalHeader().setSectionResizeMode(j, QHeaderView.ResizeToContents)
        self.t.setMinimumHeight(110)
        self.say = QLabel()
        self.say.setWordWrap(True)
        self.b = [button(_t("Copiar tudo"), self.copy), button(_t("Guardar CSV…"), self.save)]
        self.head = QLabel(_t("Pontos na superfície, no XFOIL"))
        self.head.setObjectName("h")
        self.plot = Plot("x", "y", aspect=True, legend=False)
        self.plot.setMinimumSize(170, 120)
        self.marks = _grid([_t("Perfil"), _t("Maior sucção (Cp)"), _t("Estagnação"), _t("Separado em cima"), _t("Separado em baixo")], 4)
        self.marks.setMinimumHeight(70)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addLayout(top)
        lay.addWidget(self.t, 3)
        lay.addWidget(self.say)
        lay.addLayout(hrow(*self.b))
        lay.addWidget(self.head)
        low = QHBoxLayout()
        low.setSpacing(8)
        low.addWidget(self.plot, 2)
        low.addWidget(self.marks, 5)
        lay.addLayout(low, 3)
        self.foot = muted(_t("No desenho: o ponto cheio é a maior sucção, o quadrado vazio é a estagnação e o traço grosso é ar separado. "
                             "As posições medem-se na corda de cada perfil: 0 é o nariz, 1 é o bordo de fuga."))
        lay.addWidget(self.foot)

    def _stored(self, k, d):
        try:
            return float(self.win.st.value("results/" + k, d))
        except (TypeError, ValueError):
            return d

    def _typed(self, k, v):
        self.win.st.setValue("results/" + k, v)
        self.page.draw()

    def _picked(self, *_):
        self.want = self.pick.currentData()
        self.page.draw()

    def _angles(self, cs):
        """Os ângulos que há, e o escolhido: o último pedido, ou o que tem mais simuladores."""
        al = {}
        for q in cs:
            for a in q["cols"]["alpha"]:
                al[round(float(a), 3) + 0.] = al.get(round(float(a), 3) + 0., 0) + 1
        ks = sorted(al)
        at = self.want if self.want in al else max(ks, key=lambda a: (al[a], -abs(a - 4)), default=None)
        self.pick.clear()
        for a in ks:
            self.pick.addItem(f"{a:g}°", a)
        self.pick.setCurrentIndex(ks.index(at) if ks else -1)
        self.pick.setEnabled(bool(ks))
        return at

    def names(self, c):
        """Os nomes dos perfis do caso, numerados quando são vários."""
        w = self.win
        n = [w.els[i].name for i, _ in w.placed()]
        k = len(c["geo"][0])
        n = n if len(n) == k else [_t("Perfil")] * k
        return [f"{i + 1}. {x}" for i, x in enumerate(n)] if k > 1 else n

    def _key(self, c, at):
        return repr((self.page.ident(c), self.page._now("xf"), at))

    def surface(self, c, at):
        """A superfície calculada neste ângulo, ou None."""
        s = self.cache.get(self._key(c, at)) if c and at is not None else None
        return s if isinstance(s, dict) else None

    def _ask(self, c, at):
        """Pede ao XFOIL a pressão e o atrito na superfície, em segundo plano."""
        w, key = self.win, self._key(c, at)
        cond = w.conditions()
        if self.task or cond is None or not w.design_ok:
            return
        i, e = self.page._only()
        d, xy = w.xfoil_design(i), e.place(w.shape(i), unit=True)
        cond.viscous, cond.mach, cond.type, cond.re = True, c["mach"], 1, c["re"] * e.scale

        def done(p):
            self.task = None
            while len(self.cache) > 80:
                self.cache.pop(next(iter(self.cache)))
            self.cache[key] = S.from_xfoil(p, xy, e.scale, (e.x, e.y)) if p["converged"] else _t("O XFOIL não convergiu neste ângulo")
            self.page.refresh()

        def fail(m):
            self.task = None
            self.cache[key] = m or _t("Cálculo cancelado.")
            self.page.refresh()
        self.task = Task(lambda job, _: w.engine.point(d, cond, "ALFA", at, job=job, light=True), done, fail)

    def forces(self, c, cs, at):
        """Uma linha por perfil e simulador: (simulador, perfil ou None no total, CL, CD, CD de atrito, convergiu)."""
        out, k = [], len(c["geo"][0])
        for q in cs:
            v = q["cols"]
            i = np.flatnonzero(np.abs(v["alpha"] - at) < 1e-3)
            if not len(i):
                continue
            i, ok = int(i[0]), True
            fr, each = np.nan, []
            if "cdp" in v:
                fr = v["cd"][i] - v["cdp"][i]
            each = [(v[f"cl#{j}"][i], v[f"cd#{j}"][i], np.nan) for j in range(k) if f"cl#{j}" in v]
            if k > 1:
                out += [(q["name"], j, *x, ok) for j, x in enumerate(each)]
            out.append((q["name"], None if k > 1 else 0, float(v["cl"][i]), float(v["cd"][i]), fr, ok))
        return out

    def fill(self, c, cs, others=()):
        """cs: as curvas do caso à vista. others: as das montagens a comparar, que só entram com o total."""
        at = self._angles(cs)
        rows = self.forces(c, cs, at) if c and at is not None else []
        n = self.names(c) if rows else []
        size = self.chord.value() / 1000, self.span.value(), self.speed.value(), self.rho.value()
        num = lambda f, v: f.format(v + 0.) if np.isfinite(v) else "–"
        total = {r[0]: r[2] for r in rows if r[1] is None}
        txt = []
        sims, n = {q["name"]: q["sim"] for q in cs}, n + [q["pin"]["name"] for q in others]
        me = self.page.shown_sets(c)[0]["name"] if others and c else ""
        own = len(rows)
        if own:                                        # a mesma corda, envergadura e velocidade para todas
            for m, q in enumerate(others):
                v = q["cols"]
                i = np.flatnonzero(np.abs(v["alpha"] - at) < 1e-3)
                if len(i):
                    i = int(i[0])
                    rows.append((q["name"], len(n) - len(others) + m, float(v["cl"][i]), float(v["cd"][i]), v["cd"][i] - v["cdp"][i] if "cdp" in v else np.nan, bool(v["good"][i])))
                    sims[q["name"]] = q["sim"]
        for sim, j, cl, cd, fr, ok in rows:
            up, back = newtons(cl, cd, *size)
            part = 100 * cl / total[sim] if j is not None and abs(total.get(sim, 0)) > .02 else np.nan
            txt.append([self.page.sim_name(sims[sim]) + ("" if ok else _t("  (não convergiu)")), (_t("Total") + (f", {me}" if me else "")) if j is None else n[j], num("{:.4f}", cl), num("{:.0f} %", part), num("{:.5f}", cd),
                        num("{:.5f}", cd - fr), num("{:.5f}", fr), num("{:.4g}", up), num("{:.4g}", back)])
        _put(self.t, txt, 2)
        self.say.setText(self._words(c, rows[:own], size))
        for b in self.b:
            b.setEnabled(bool(rows))
        self._points(c, cs, at, n)

    def _words(self, c, rows, size):
        if not rows:
            return _t("Ainda não há resultado")
        sim, _, cl, cd, _, ok = next(r for r in rows if r[1] is None or len(c["geo"][0]) == 1)
        up, back = newtons(cl, cd, *size)
        t = [(_t("{0}: {1:.3g} N para baixo, como o peso de {2:.3g} kg, e {3:.3g} N a travar.") if up < 0 else
              _t("{0}: {1:.3g} N para cima, como o peso de {2:.3g} kg, e {3:.3g} N a travar.")).format(sim, abs(up), abs(up) / 9.80665, back)]
        if not ok:
            t.append(_t("Este ângulo não convergiu: não uses estes números."))
        re_ = size[3] * size[2] * size[0] / MU
        if abs(re_ / c["re"] - 1) > .1:
            t.append(_t("Com esta corda e esta velocidade o Re é {0}, e o caso foi calculado a {1}: muda o Reynolds e calcula outra vez para teres a força certa.").format(fmt_re(re_), fmt_re(c["re"])))
        if size[2] / SOUND > max(.3, c["mach"] + .1):
            t.append(_t("A esta velocidade o Mach é {0:.2f}: calcula também com esse Mach.").format(size[2] / SOUND))
        t.append(_t("É uma estimativa 2D: numa asa real a força é menor, por causa das pontas."))
        return " ".join(t)

    def _points(self, c, cs, at, names):
        no = self.page.refusal("xf", c) if c else ""
        hit = self.cache.get(self._key(c, at)) if c and at is not None and not no else None
        why = _t("Ainda não há resultado") if at is None or not c else _t("O XFOIL {0}").format(no) if no else hit if isinstance(hit, str) else _t("A calcular…") if hit is None else ""
        if why:
            _put(self.marks, [], 1)
            self.plot.set_data([], empty=why)
            if hit is None and at is not None and c and not no and self.isVisible():
                self._ask(c, at)
            return
        rows, ser, peak, stag = [], [], [], []
        side = {0: _t("em cima"), 1: _t("em baixo")}
        for i, s in enumerate([hit]):
            m, xy = S.marks(s), s["xy"]
            ser.append(dict(x=np.r_[xy[:, 0], xy[0, 0]], y=np.r_[xy[:, 1], xy[0, 1]], slot="ink", width=1.6))
            for q in m["back"]:
                for z in q:
                    ser.append(dict(name=_t("Ar separado"), x=xy[z["i"], 0], y=xy[z["i"], 1], slot=7, width=4))
            peak.append(xy[m["peak"][3]])
            stag.append(xy[m["stag"][2]])
            say = lambda q: ", ".join(_t("de {0:.2f} ao fim").format(z["a"]) if z["b"] > .97 else _t("de {0:.2f} a {1:.2f}").format(z["a"], z["b"]) for z in q) or _t("não há")
            rows.append([names[i], _t("{0:.2f} a {1:.3f}").format(*m["peak"][:2]),
                         _t("{0:.3f}, {1}").format(m["stag"][0], side[m["stag"][1]]), say(m["back"][0]), say(m["back"][1])])
        for p, slot, n, o in ((stag, 6, _t("Estagnação"), True), (peak, 3, _t("Maior sucção"), False)):
            p = np.array(p)
            ser.append(dict(name=n, x=p[:, 0], y=p[:, 1], slot=slot, symbol=10, noline=True, open=o))
        _put(self.marks, rows, 1)
        self.plot.set_data(ser)
