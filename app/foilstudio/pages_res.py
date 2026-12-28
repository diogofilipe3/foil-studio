# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Resultados: as curvas do XFOIL e do JavaFoil para o mesmo caso, nos mesmos gráficos e na mesma tabela.

Tudo o que se mostra passa por curves(): uma lista de curvas já filtrada pelos simuladores escolhidos na coluna. Um gráfico novo
é uma linha em PLOTS; uma ferramenta nova é um método que lê curves() e um separador em TOOLS."""
import hashlib
import html
import json
import os
import re

import numpy as np
from PySide6.QtCore import QBuffer, QIODevice, Qt, QTimer
from PySide6.QtGui import QColor, QIcon, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QApplication, QCheckBox, QColorDialog, QComboBox, QMenu, QFileDialog, QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel, QListWidget,
                               QListWidgetItem, QProgressBar, QScrollArea, QTabWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from . import assembly as A
from . import engine as E
from .pages import button, hrow, muted
from .pages_alt import HeightPanel
from .pages_for import ForcePanel
from .plots import DASHES, Plot
from .widgets import Num, TableTools, Task, fmt_re
from .idioma import _t

# origem: (nome, cor, traço)
XF, JF = 1, 2                            # cor de cada origem, sempre a mesma
SIMS = {"xf": ("XFOIL", XF, 0), "xt": (_t("XFOIL, todo turbulento"), XF, 2), "jf": ("JavaFoil", JF, 1)}
FORMATS = dict(alpha="{:.4g}", cl="{:.4f}", cd="{:.5f}", ld="{:.1f}", cm="{:.4f}", sep="{:.1f}", xcp="{:.3f}")
AXES = dict(alpha="α (°)", cl="CL", cd="CD", ld="CL/CD", cm="CM", sep=_t("Separação (% da corda)"), xcp=_t("Centro de pressão (x/c)"))
WEAK = .1                                              # força normal abaixo da qual o centro de pressão foge para longe
# eixo x, eixo y, nomes, e lugar na grelha: linha, coluna, largura
PLOTS = [("alpha", "cl", "α (°)", "CL", (0, 0, 2)), ("alpha", "cd", "α (°)", "CD", (0, 2, 2)), ("alpha", "ld", "α (°)", "CL/CD", (0, 4, 2)),
         ("alpha", "cm", "α (°)", "CM", (1, 0, 3)), ("cd", "cl", "CD", "CL", (1, 3, 3))]
SET_DASH = {"xf": 0, "xt": 2, "jf": 1}       # a comparar montagens, a cor é a da montagem e o traço é o do simulador
HUES = [f"m{i}" for i in range(6)]                     # as cores das montagens, por ordem; a seguir a estas, fazem-se outras
KEEP = ("sep", "cdp")                                  # colunas que podem faltar


def line_mark(slot, dash, theme, zoom=1):
    """Uma amostra da linha, para as listas e para o relatório."""
    im = QImage(30 * zoom, 14 * zoom, QImage.Format_ARGB32_Premultiplied)
    im.setDevicePixelRatio(zoom)
    im.fill(Qt.transparent)
    q = QPainter(im)
    c = slot if str(slot)[0] == "#" else theme[slot] if slot in theme else theme["sets"][int(slot[1:])] if isinstance(slot, str) else theme["series"][slot]
    pen = QPen(QColor(c), 3, DASHES[dash])
    pen.setCapStyle(Qt.FlatCap)
    q.setPen(pen)
    q.drawLine(0, 7, 30, 7)
    q.end()
    return im


def hue(p):
    """A cor de uma montagem guardada: a escolhida à mão ou a que lhe calhou."""
    return p.get("color") or p["slot"]


def new_hue(used, first=0):
    """Uma cor que não está em used: as seis da aplicação e, quando acabam, outras espalhadas pelo círculo das cores."""
    for m in HUES[first:] + HUES[:first]:
        if m not in used:
            return m
    i = 0
    while True:
        m = QColor.fromHsvF((.76 + i * .618034) % 1, .8 if i % 2 else .55, .6 if i % 3 else .8).name()
        if m not in used:
            return m
        i += 1


def _js(o):
    return json.dumps(o, sort_keys=True)


def _signature(k, c, j):
    """As opções que mudam o resultado de cada simulador, além da montagem, do Reynolds e do Mach."""
    if k == "jf":
        return [j[0], j[1], j[2], c["xtr_top"], c["xtr_bot"]]
    return [c["ncrit"], bool(c["damp"]), c["xcm"], c["ycm"]] + ([c["xtr_top"], c["xtr_bot"]] if k == "xf" else [])


def pressure_centre(q, ref=(.25, 0.)):
    """Onde a força atravessa a corda (y = 0), a partir do CM em torno de ref. Sem valor quando quase não há força."""
    a = np.radians(q["alpha"])
    cn, ca = q["cl"] * np.cos(a) + q["cd"] * np.sin(a), q["cd"] * np.cos(a) - q["cl"] * np.sin(a)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(np.abs(cn) >= WEAK, ref[0] - (q["cm"] + ref[1] * ca) / cn, np.nan)


def summary(q):
    """Os valores que importam numa curva, só com pontos calculados e convergidos. Cada um é (valor, ângulo, na ponta do intervalo)."""
    i = np.flatnonzero(q["good"] & np.isfinite(q["cl"]) & np.isfinite(q["cd"]))
    a, cl, cd = (q[n][i] for n in ("alpha", "cl", "cd"))
    n = len(a)
    if not n:
        return {}
    a = a + 0.                                         # o JavaFoil escreve -0
    at = lambda v, k: (float(v[k]), float(a[k]), k in (0, n - 1))
    hi, lo = int(np.argmax(cl)), int(np.argmin(cl))
    r = dict(n=n, a0=float(a[0]), a1=float(a[-1]), clmax=at(cl, hi), clmin=at(cl, lo))
    if (cd > 0).any():
        r["cdmin"] = at(cd, int(np.argmin(np.where(cd > 0, cd, np.inf))))
        ld = np.where(cd > 0, cl / np.where(cd > 0, cd, 1), 0)
        r["ld"] = at(ld, int(np.argmax(np.abs(ld))))
    zero = [float(a[k]) for k in np.flatnonzero(cl == 0)]
    zero += [float(a[k] - cl[k] * (a[k + 1] - a[k]) / (cl[k + 1] - cl[k])) for k in np.flatnonzero(cl[:-1] * cl[1:] < 0)]
    if zero:
        r["zero"] = min(zero, key=abs)
    # há perda se, para lá do máximo, a força desce mesmo: 1 % não chega a ser ruído do cálculo
    if cl[hi] > 0 and (cl[hi + 1:] < .99 * cl[hi]).any():
        r["stall"] = float(a[hi])
    if cl[lo] < 0 and (cl[:lo] > .99 * cl[lo]).any():
        r["stall_neg"] = float(a[lo])
    return r


class ResultsPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.sweeps = {}                               # (montagem, Re, Mach) -> origem -> pontos calculados aqui
        self.tasks, self.fails, self.turn = [], {}, 0
        self.pins = []                                 # montagens guardadas para comparar, com os pontos que tinham
        self.sub = QTabWidget()
        self.sub.setDocumentMode(True)
        TOOLS = ((_t("Gráficos"), self._charts), (_t("Mais gráficos"), self._more), (_t("Resumo"), self._summary), (_t("Forças"), self._force), (_t("Alturas ao chão"), self._height), (_t("Tabela"), self._table))
        for n, f in TOOLS:
            w = QWidget()
            l = QVBoxLayout(w)
            l.setContentsMargins(0, 8, 0, 0)
            f(l)
            self.sub.addTab(w, n)
        self.b_left = button("", self._toggle_left, tip=_t("A coluna do perfil e das condições. Só se esconde neste separador."))
        self.b_side = button("", self._toggle, tip=_t("A coluna onde escolhes os simuladores"))
        h = hrow(self.b_left, self.b_side, stretch=False)
        h.setContentsMargins(0, 0, 0, 0)
        corner = QWidget()
        corner.setLayout(h)
        self.sub.setCornerWidget(corner)
        self.title, self.note = QLabel(), muted()
        self.title.setObjectName("h")
        self.title.setWordWrap(True)
        left = QVBoxLayout()
        left.addWidget(self.title)
        left.addWidget(self.sub, 1)
        self.key = QLabel()                            # legenda das montagens a comparar
        self.key.setWordWrap(True)
        self.key.hide()
        left.addWidget(self.key)
        left.addWidget(self.note)
        lay = QHBoxLayout(self)
        lay.setSpacing(12)
        lay.addLayout(left, 1)
        lay.addWidget(self._column())
        self._open(str(win.st.value("results/column", "1")) != "0")
        self._open_left(str(win.st.value("results/left", "1")) != "0")
        self._busy()

    # -- montagem do ecrã ----------------------------------------------------------------------------
    def _charts(self, lay):
        g = QGridLayout()
        g.setContentsMargins(0, 0, 0, 0)
        g.setSpacing(8)
        self.plots = []
        for i, (x, y, xl, yl, (r, c, n)) in enumerate(PLOTS):
            p = Plot(xl, yl, legend=x == "cd", fmt=(FORMATS[x], FORMATS[y]))
            p.setMinimumSize(170, 130)
            g.addWidget(p, r, c, 1, n)
            self.plots.append(p)
        for c in range(6):
            g.setColumnStretch(c, 1)
        lay.addLayout(g, 1)

    def _more(self, lay):
        g = QGridLayout()
        g.setContentsMargins(0, 0, 0, 0)
        g.setSpacing(8)
        plot = lambda y: Plot(AXES["alpha"], AXES[y], fmt=(FORMATS["alpha"], FORMATS[y]))
        self.p_sep, self.p_xcp, self.p_free = plot("sep"), plot("xcp"), plot("cl")
        for i, (p, t) in enumerate(((self.p_sep, _t("Parte da corda com o ar a andar para trás, no lado pior. O XFOIL não a dá quando calcula vários ângulos.")),
                                    (self.p_xcp, _t("Onde a força atua: 0 é o nariz, 1 é o bordo de fuga. Sem ponto quando quase não há força.")))):
            p.setMinimumSize(170, 130)
            g.addWidget(p, 0, i)
            g.addWidget(muted(t), 1, i)
            g.setColumnStretch(i, 1)
        self.ax = {}
        row = [QLabel(_t("Gráfico livre"))]
        row[0].setObjectName("h")
        for k, t, first in (("x", _t("Horizontal"), "cd"), ("y", _t("Vertical"), "ld")):
            b = self.ax[k] = QComboBox()
            for n, s in AXES.items():
                b.addItem(s, n)
            b.setCurrentIndex(max(0, b.findData(str(self.win.st.value("results/axis_" + k, first)))))
            b.activated.connect(lambda *_, k=k: self._axis(k))
            a = QLabel(t)
            a.setBuddy(b)
            row += [a, b]
        self.p_free.setMinimumSize(170, 130)
        g.addLayout(hrow(*row), 2, 0, 1, 2)
        g.addWidget(self.p_free, 3, 0, 1, 2)
        for i in (0, 3):                               # os de cima e o livre com a mesma altura
            g.setRowStretch(i, 1)
            g.setRowMinimumHeight(i, 130)
        lay.addLayout(g, 1)

    def _axis(self, k):
        self.win.st.setValue("results/axis_" + k, self.ax[k].currentData())
        self.draw()

    def _summary(self, lay):
        self.brief = SummaryTable()
        lay.addWidget(self.brief)

    def _force(self, lay):
        self.force = ForcePanel(self)
        lay.addWidget(self.force)

    def _height(self, lay):
        self.high = HeightPanel(self)
        lay.addWidget(self.high)

    def _table(self, lay):
        self.table = PointTable()
        lay.addWidget(self.table)

    def _column(self):
        body = QWidget()
        l = QVBoxLayout(body)
        l.setContentsMargins(4, 0, 12, 0)
        l.setSpacing(6)

        def head(t):
            a = QLabel(t)
            a.setObjectName("h")
            l.addWidget(a)
        head(_t("Simuladores"))
        self.boxes, self.marks, self.says = {}, {}, {}
        for k, (n, _, _) in SIMS.items():
            b = self.boxes[k] = QCheckBox(n)
            b.setChecked(str(self.win.st.value("results/" + k, "1")) != "0")
            b.toggled.connect(lambda on, k=k: self._choose(k, on))
            m = self.marks[k] = QLabel()
            h = hrow(b, stretch=True)
            h.addWidget(m)
            l.addLayout(h)
            t = self.says[k] = muted()
            t.setContentsMargins(0, 0, 0, 6)
            l.addWidget(t)
        self.boxes["xt"].setToolTip(_t("O XFOIL com a camada limite turbulenta desde o nariz. Serve para um perfil sujo ou rugoso, ou para comparar com um cálculo todo turbulento."))
        l.addSpacing(4)
        head(_t("Comparar montagens"))
        self.pinned = QListWidget()
        self.pinned.setAccessibleName(_t("Comparar montagens"))
        self.pinned.setToolTip(_t("O visto mostra ou esconde a montagem. Dois cliques, ou F2, mudam o nome."))
        self.pinned.itemChanged.connect(self._pin_edited)
        self.pinned.currentRowChanged.connect(lambda *_: self._pin_buttons())
        l.addWidget(self.pinned)
        self.pin_say = muted()
        l.addWidget(self.pin_say)
        self.b_pin = button(_t("Juntar"), self.pin, tip=_t("Guarda a montagem que está à vista, para a comparar com outras"))
        self.b_unpin = button(_t("Tirar"), self.unpin, tip=_t("Tira da lista a montagem escolhida. Os cálculos ficam."))
        self.b_hue = button(_t("Cor…"), self._colour_menu, tip=_t("Muda a cor da montagem escolhida na lista. Se outra já tiver essa cor, trocam."))
        l.addLayout(hrow(self.b_pin, self.b_unpin, self.b_hue))
        l.addSpacing(8)
        head(_t("Calcular ângulos"))
        self.a0, self.a1, self.da = Num(-6, -40, 40, 1, 3), Num(16, -40, 40, 1, 3), Num(1, .05, 10, .5, 3)
        g = QGridLayout()
        g.setHorizontalSpacing(8)
        for i, (t, w) in enumerate(((_t("De"), self.a0), (_t("Até"), self.a1), (_t("Passo"), self.da))):
            a = QLabel(t)
            a.setBuddy(w)
            g.addWidget(a, 0, i)
            g.addWidget(w, 1, i)
        l.addLayout(g)
        self.b_go = button(_t("Calcular"), self.run, True, _t("Calcula o XFOIL e o JavaFoil, os que estiverem escolhidos, nestes ângulos"))
        self.b_stop = button(_t("Cancelar"), self.cancel)
        l.addLayout(hrow(self.b_go, self.b_stop))
        self.bar = QProgressBar()
        self.bar.setFixedHeight(6)
        self.bar.setTextVisible(False)
        self.bar.setRange(0, 0)
        l.addWidget(self.bar)
        self.msg = QLabel()
        self.msg.setObjectName("warn")
        self.msg.setWordWrap(True)
        self.msg.hide()
        l.addWidget(self.msg)
        l.addSpacing(8)
        head(_t("Entregar"))
        self.b_pdf = button(_t("Relatório em PDF…"), self.report, tip=_t("Um ficheiro com o que está escolhido aqui: gráficos, resumo, forças e tabela"))
        l.addLayout(hrow(self.b_pdf))
        l.addStretch()
        sc = QScrollArea()
        sc.setWidget(body)
        sc.setWidgetResizable(True)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sc.setFrameShape(QFrame.NoFrame)
        sc.setFixedWidth(258)
        self.column = sc
        return sc

    def _open(self, on):
        self.column.setVisible(on)
        self.b_side.setText(_t("Esconder direita") if on else _t("Mostrar direita"))

    def _toggle(self):
        on = self.column.isHidden()
        self._open(on)
        self.win.st.setValue("results/column", "1" if on else "0")

    def _open_left(self, on):
        self.left = on
        self.b_left.setText(_t("Esconder esquerda") if on else _t("Mostrar esquerda"))

    def _toggle_left(self):
        self._open_left(not self.left)
        self.win.st.setValue("results/left", "1" if self.left else "0")
        self.win.show_side()

    def _choose(self, k, on):
        self.win.st.setValue("results/" + k, "1" if on else "0")
        if not self.tasks:
            self._say("")                              # o aviso era sobre a escolha anterior
        self.refresh()

    @staticmethod
    def sim_name(k):
        return SIMS[k][0]

    def shows(self, k):
        return self.boxes[k].isChecked()

    # -- caso à vista ----------------------------------------------------------------------------------
    def _geo(self):
        w = self.win
        return tuple(xy.tobytes() for _, xy in w.placed()), w.surface, tuple(w.pivot)

    def case(self):
        """O que se está a ver: a montagem de agora, com o Reynolds e o Mach das Condições."""
        now, re_ = self._geo(), self.win.re_f.value()
        return dict(geo=now, re=re_, mach=self.win.mach.value()) if now[0] and re_ is not None else None

    @staticmethod
    def ident(c):
        return hashlib.sha1(repr(c["geo"]).encode()).hexdigest(), float(c["re"]), float(c["mach"])

    def _only(self):
        """O único perfil visível, com o seu índice."""
        i = self.win.placed()[0][0]
        return i, self.win.els[i]

    def refusal(self, k, c):
        """Porque é que um simulador não serve para este caso, ou vazio."""
        n, ground = len(c["geo"][0]), c["geo"][1]
        if k in ("xf", "xt"):
            return _t("não calcula com solo") if ground else _t("só calcula um perfil de cada vez") if n > 1 else ""
        if k == "jf":
            return _t("o modo de água dá velocidades impossíveis") if ground == 2 else ""
        return ""

    # -- de onde vêm os pontos ---------------------------------------------------------------------------
    def _now(self, k):
        w = self.win
        o = w.jf_options()
        c = dict(ncrit=w.ncrit.value(), damp=w.damp.isChecked(), xcm=w.xcm.value(), ycm=w.ycm.value(), xtr_top=w.xt.value(), xtr_bot=w.xb.value())
        return _signature(k, c, [o.stall, o.transition, o.rough])

    @staticmethod
    def _scaled(cols, s, plain, whole=False):
        """Coeficientes de um perfil isolado, passados à corda unitária da montagem. O CM só se compara se o perfil não foi mexido."""
        q = {n: np.asarray(cols[n], float) for n in ("alpha", "cl", "cd", "cm") if n in cols}
        q["cl"], q["cd"] = q["cl"] * s, q["cd"] * s
        if not plain or "cm" not in q:
            q["cm"] = np.full(len(q["alpha"]), np.nan)
        if "cdp" in cols:                              # só o XFOIL separa a pressão do atrito
            q["cdp"] = np.asarray(cols["cdp"], float) * s
        if whole and "xsep_top" in cols:               # o JavaFoil diz onde o ar se separa, de cada lado
            q["sep"] = 100 * (1 - np.clip(np.minimum(cols["xsep_top"], cols["xsep_bot"]), 0, 1))
        return q

    def _whole(self):
        """Um só perfil, com a corda no lugar: só aí o x da separação que o JavaFoil dá é a fração da corda."""
        on = self.win.placed()
        e = self.win.els[on[0][0]] if len(on) == 1 else None
        return bool(e) and e.scale == 1 and e.rot == 0 and e.x == 0

    def _from_polars(self, k, c):
        """Uma polar já calculada no separador Polares, se for exatamente deste caso."""
        w = self.win
        one = len(c["geo"][0]) == 1 and not c["geo"][1]
        i, e = self._only()
        place, shown = [bool(e.flip), float(e.rot), float(e.scale)], _js([q.to_dict() for q in w.els if q.shown])
        for p in reversed(w.p_pol.polars):
            q, jf = p.get("cond") or {}, bool(p.get("jf"))
            if jf != (k == "jf") or "place" not in p and "jfo" not in p or not p["cols"].get("alpha") or not {"cl", "cd"} <= set(p["cols"]):
                continue
            if q.get("re") != c["re"] or q.get("mach") != c["mach"] or not jf and (q.get("type") != 1 or not q.get("viscous")):
                continue
            o = p.get("jfo") or [0] * 5
            if o[3] or o[4] or p.get("part") or _signature(k, q, o) != self._now(k):
                continue
            if p.get("els"):
                if _js([x for x in p["els"] if x["shown"]]) == shown and p["surface"] == w.surface and tuple(p["pivot"]) == tuple(w.pivot):
                    return self._scaled(p["cols"], 1., True, jf and self._whole())
            elif one and p.get("place") == place and _js(p["design"]) == _js(e.design.to_dict()) and (not jf or e.plain):
                return self._scaled(p["cols"], e.scale, e.plain, jf and self._whole())
        return None

    def points(self, k, c):
        """(pontos, de onde vêm, aviso) de uma origem. pontos é None se não houver."""
        no = self.refusal(k, c)
        if no:
            return None, _t("Não se aplica: {0}.").format(no), ""
        r = self.sweeps.get(self.ident(c), {}).get(k)
        if r:
            t = "" if r["sig"] == self._now(k) else _t("As condições mudaram desde este cálculo. Calcula outra vez.")
            if r["missing"]:
                t = (t + " " + _t("Sem convergir em {0}°.").format(", ".join(f"{a:g}" for a in r["missing"][:8]) + ("…" if len(r["missing"]) > 8 else ""))).strip()
            q = {n: np.asarray(v, float) for n, v in r["cols"].items()}
            if k != "jf":
                q["ref"] = r["sig"][2:4]
            if not len(q["alpha"]):
                return None, _t("Nenhum ponto convergiu."), t if r["sig"] != self._now(k) else ""
            return q, _t("{0} pontos, de {1:g} a {2:g}°.").format(len(q["alpha"]), q["alpha"][0], q["alpha"][-1]), t
        q = self._from_polars(k, c) if k != "xt" else None
        if q:
            return q, _t("{0} pontos, do separador Polares.").format(len(q["alpha"])), ""
        if k == "jf" and not self.win.jf.ready:
            return None, _t("O JavaFoil não está ligado. Vê o separador JavaFoil."), ""
        return None, _t("Ainda sem pontos."), ""

    def _own(self, c, every=False):
        """As curvas do caso à vista: dos simuladores escolhidos, ou de todos."""
        out = []
        for k in SIMS if c else ():
            if not every and not self.shows(k):
                continue
            q = self.points(k, c)[0]
            if q is None:
                continue
            with np.errstate(divide="ignore", invalid="ignore"):
                q["ld"] = np.where(q["cd"] > 0, q["cl"] / q["cd"], np.nan)
            q.setdefault("good", np.ones(len(q["alpha"]), bool))
            q.setdefault("sep", np.full(len(q["alpha"]), np.nan))
            q["xcp"] = pressure_centre(q, q.get("ref") or ((self.win.xcm.value(), self.win.ycm.value()) if k in ("xf", "xt") else (.25, 0.)))
            out.append(dict(sim=k, name=SIMS[k][0], slot=SIMS[k][1], dash=SIMS[k][2], cols=q, pin=None))
        return out

    def curves(self, c=None):
        """O que todos os gráficos e tabelas mostram: o caso à vista e, se houver, as montagens a comparar."""
        c = c or self.case()
        out, more = self._own(c), self.compared(c)
        if not more:
            return out
        me = self.shown_sets(c)[0] if c else None
        for q in out:
            q.update(name=f"{me['name']}, {q['name']}", slot=me["slot"], dash=SET_DASH[q["sim"]])
        for p in more:
            for k in SIMS:
                if self.shows(k) and k in p["sims"]:
                    out.append(dict(sim=k, name=f"{p['name']}, {SIMS[k][0]}", slot=hue(p), dash=SET_DASH[k], cols=p["sims"][k], pin=p))
        return out

    # -- comparar montagens -----------------------------------------------------------------------------------
    def _sigs(self, c):
        """As opções com que foi feita cada curva calculada aqui: a mesma montagem com outro Ncrit é outro caso."""
        return {k: list(r["sig"]) for k, r in self.sweeps.get(self.ident(c), {}).items()}

    def _pin_of(self, c):
        """A montagem guardada que é este mesmo caso, ou None."""
        if not c or not self.pins:
            return None
        i, s = list(self.ident(c)), self._sigs(c)
        return next((p for p in self.pins if p["id"] == i and all(p["sigs"][k] == s[k] for k in s if k in p["sigs"])), None)

    def compared(self, c):
        """As montagens com visto que não são a que está à vista."""
        me = self._pin_of(c)
        return [p for p in self.pins if p["on"] and p is not me]

    def _name(self, c):
        return " + ".join(self.win.els[i].name for i, _ in self.win.placed()) or _t("Montagem")

    def _about(self, c):
        """O que se diz de um caso: condições e contornos."""
        xy = [q for _, q in self.win.placed()]
        thin = [np.asarray(q)[::max(1, len(q) // 200)] for q in xy]
        return dict(re=float(c["re"]), mach=float(c["mach"]), ground=bool(c["geo"][1]), cfd="",
                    shape=[[np.round(np.r_[q[:, i], q[0, i]], 5).tolist() for i in (0, 1)] for q in thin])

    def shown_sets(self, c):
        """As montagens dos gráficos, a começar pela que está à vista: nome, cor, condições e contornos."""
        me, out = self._pin_of(c), []
        if c:
            n = me["name"] if me else self._name(c)
            if not me and any(p["name"] == n for p in self.pins):
                n += _t(" (à vista)")
            out.append(dict(self._about(c), name=n, slot=hue(me) if me else self._free()))
        return out + [dict(p, slot=hue(p)) for p in self.compared(c)]

    def _free(self):
        """A primeira cor que nenhuma montagem da lista usa."""
        return new_hue({hue(p) for p in self.pins})

    def _points_of(self, c):
        """Os pontos de todos os simuladores, para guardar."""
        out = {q["sim"]: dict(q["cols"]) for q in self._own(c, True)}
        for q in out.values():
            q.pop("ref", None)
        return out

    def pin(self):
        c = self.case()
        new = self._points_of(c) if c else {}
        if not new:
            return self._say(_t("Ainda não há pontos para juntar. Carrega em «Calcular»."))
        if self._pin_of(c):
            return self._say(_t("Esta montagem já está na lista. Fica sempre com os últimos pontos."))
        n = base = self._name(c)
        i = 1
        while any(p["name"] == n for p in self.pins):
            i += 1
            n = f"{base} ({i})"
        used = {p["slot"] for p in self.pins}
        slot = next(f"m{i}" for i in range(1, len(self.pins) + 2) if f"m{i}" not in used)
        self.pins.append(dict(self._about(c), name=n, on=True, slot=slot, color=new_hue({hue(p) for p in self.pins}, 1),
                              id=list(self.ident(c)), key="", sigs=self._sigs(c), sims=new))
        self.win.dirty = True
        self._say("")
        self.refresh()

    def unpin(self):
        i = self.pinned.currentRow()
        if 0 <= i < len(self.pins):
            del self.pins[i]
            self.win.dirty = True
            self.refresh()

    def _colours(self):
        """O menu do botão «Cor…»: as seis cores da aplicação, ou outra qualquer."""
        i = self.pinned.currentRow()
        if not 0 <= i < len(self.pins):
            return None
        m = QMenu(self)
        last = _t("Preto") if Plot.theme["sets"][5] == "#1b2126" else _t("Amarelo")
        for h, n in zip(HUES, (_t("Azul"), _t("Laranja"), _t("Verde"), _t("Vermelho"), _t("Rosa"), last)):
            a = m.addAction(QIcon(QPixmap.fromImage(line_mark(h, 0, Plot.theme))), n, lambda h=h: self.paint_pin(i, h))
            a.setCheckable(True)
            a.setChecked(hue(self.pins[i]) == h)
        m.addSeparator()
        m.addAction(_t("Outra cor…"), lambda: self._other_colour(i))
        return m

    def _colour_menu(self):
        m = self._colours()
        if m:
            m.exec(self.b_hue.mapToGlobal(self.b_hue.rect().bottomLeft()))
            m.deleteLater()

    def _other_colour(self, i):
        h = hue(self.pins[i])
        c = QColorDialog.getColor(QColor(h if h[0] == "#" else Plot.theme["sets"][int(h[1:])]), self, _t("Cor da montagem"))
        if c.isValid():
            self.paint_pin(i, c.name())

    def paint_pin(self, i, h):
        """Muda a cor de uma montagem. Se outra já a tiver, trocam."""
        p = self.pins[i]
        for q in self.pins:
            if q is not p and hue(q) == h:
                q["color"] = hue(p)
        p["color"] = h
        self.win.dirty = True
        self.refresh()

    def _pin_edited(self, it):
        p = self.pins[self.pinned.row(it)]
        p["name"], p["on"] = it.text().strip() or p["name"], it.checkState() == Qt.Checked
        self.win.dirty = True
        QTimer.singleShot(0, self.refresh)             # a lista não se refaz a meio da sua própria edição

    def _pin_buttons(self):
        for b in (self.b_unpin, self.b_hue):
            b.setEnabled(0 <= self.pinned.currentRow() < len(self.pins))

    def _pin_list(self, c):
        """Refaz a lista. A montagem à vista fica a negrito, e a cópia guardada dela apanha os pontos novos."""
        me, row, more = self._pin_of(c), self.pinned.currentRow(), self.compared(c)
        if me:
            new = self._points_of(c)
            me["sims"].update(new)
            me["sigs"].update(self._sigs(c))
        self.pinned.blockSignals(True)
        self.pinned.clear()
        for p in self.pins:
            it = QListWidgetItem(QIcon(QPixmap.fromImage(line_mark(hue(p), 0, Plot.theme))), p["name"])
            it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsUserCheckable | Qt.ItemIsEditable)
            it.setCheckState(Qt.Checked if p["on"] else Qt.Unchecked)
            it.setToolTip(", ".join([p["name"], f"Re {fmt_re(p['re'])}"] + ([f"Mach {p['mach']:g}"] if p["mach"] else [])))
            f = it.font()
            f.setBold(p is me)
            it.setFont(f)
            self.pinned.addItem(it)
        self.pinned.setCurrentRow(min(row, len(self.pins) - 1))
        self.pinned.setFixedHeight(min(8, max(1, len(self.pins))) * max(self.pinned.sizeHintForRow(0), 16) + 10)
        self.pinned.blockSignals(False)
        self.pinned.setVisible(bool(self.pins))
        self.pin_say.setText(_t("Junta a montagem à vista, muda o flap ou o perfil, calcula, e vês as duas nos mesmos gráficos.") if not self.pins else
                             _t("A cor é a da montagem e o traço é o do simulador.") if more else "")
        self.pin_say.setVisible(bool(self.pin_say.text()))
        self._pin_buttons()

    # -- relatório --------------------------------------------------------------------------------------------
    def report(self):
        """Pergunta onde e grava o PDF."""
        c = self.case()
        if not self.curves(c):
            return self._say(_t("Ainda não há pontos para o relatório. Carrega em «Calcular»."))
        from .main import VERSION
        from .report import build
        name = os.path.splitext(os.path.basename(self.win.path))[0] if self.win.path else self._name(c) if c else ""
        p, _ = QFileDialog.getSaveFileName(self, _t("Guardar relatório"), "".join("-" if x in '<>:"/\\|?*' else x for x in name) + ".pdf", "PDF (*.pdf)")
        if not p:
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            data = build(self, VERSION)
            with open(p, "wb") as f:
                f.write(data)
        except OSError as ex:                          # por exemplo, o ficheiro aberto noutro programa
            return self._say(_t("Não consegui gravar o relatório. Se o PDF estiver aberto, fecha-o e tenta outra vez.") + f" {ex}")
        finally:
            QApplication.restoreOverrideCursor()
        self._say("")
        self.win.status(_t("Relatório gravado em {0}").format(p))

    # -- cálculo --------------------------------------------------------------------------------------------
    def _say(self, t):
        self.msg.setText(t)
        self.msg.setVisible(bool(t))

    def _busy(self):
        b = bool(self.tasks)
        self.b_stop.setEnabled(b)
        self.b_go.setEnabled(not b)
        self.bar.setVisible(b)

    def run(self):
        w = self.win
        c0 = w.conditions()
        if self.tasks or c0 is None or not w.design_ok or w.gtask:
            return
        c = self.case()
        if not c:
            return self._say(_t("Não há perfis visíveis na montagem."))
        want = [k for k in ("xf", "xt", "jf") if self.shows(k)]
        if not want:
            return self._say(_t("Escolhe o XFOIL ou o JavaFoil."))
        no = {k: self.refusal(k, c) for k in want}
        if "jf" in want and not no["jf"] and not w.jf.ready:
            no["jf"] = _t("não está ligado")
        do = [k for k in want if not no[k]]
        why = " ".join(f"{SIMS[k][0]}: {no[k]}." for k in want if no[k] and not (k == "xt" and "xf" in want))
        if not do:
            return self._say(why)
        for q in (self.a0, self.a1, self.da):
            q.interpretText()
        lo, hi, da = min(self.a0.value(), self.a1.value()), max(self.a0.value(), self.a1.value()), self.da.value()
        if not w.check_assembly():
            return
        c0.viscous, c0.mach, c0.type, c0.re = True, c["mach"], 1, c["re"]
        ident = self.ident(c)
        self.fails = {}
        said = [why] if why else []
        if "jf" in do:
            els, o, a, b = w.jf_elements(), w.jf_options(), lo, hi
            o.aspect = o.sweep = 0
            if o.surface:                              # inclinar aproxima uma ponta do chão
                al = E.Engine.sweep_values(lo, hi, da)
                ok = [q for q in al if A.clearance([e.xy for e in els], 1, q, o.pivot) > 0]
                if ok:
                    a, b = ok[0], ok[-1]
                    if len(ok) < len(al):
                        said.append(_t("Só calculo de {0:g} a {1:g}°: fora desse intervalo, a montagem inclinada bate no chão.").format(a, b))
                else:
                    do.remove("jf")
                    said.append(_t("Em nenhum destes ângulos a montagem fica acima do chão. Sobe-a no separador Montagem."))
        self._say(" ".join(said))
        if "xf" in do or "xt" in do:
            i, e = self._only()
            d = w.xfoil_design(i)
            for k in ("xf", "xt"):
                if k in do:
                    cx = E.Conditions(**E.asdict(c0))
                    cx.re *= e.scale
                    if k == "xt":
                        cx.xtr_top = cx.xtr_bot = .02

                    def xfoil(job, _, cx=cx):
                        _, cols, missing = w.engine.polar(d, cx, lo, hi, da, job=job)
                        return cols, missing
                    self._start(k, ident, xfoil, lambda cols, s=e.scale, p=e.plain: self._scaled(cols, s, p))
        if "jf" in do:
            xt = [max(0., v) for v in (c0.xtr_top, c0.xtr_bot)]

            def javafoil(job, _):
                cols = w.jf.polar(els, o, c0.mach, [c0.re], a, b, da, *xt, job=job)[0]
                for i in range(len(els)) if len(els) > 1 else ():          # a parte de cada perfil, com os outros no sítio
                    q = w.jf.polar(els, o, c0.mach, [c0.re], a, b, da, *xt, sel=[i], job=job)[0]
                    if len(q["alpha"]) == len(cols["alpha"]):
                        cols[f"cl#{i}"], cols[f"cd#{i}"] = q["cl"], q["cd"]
                return cols, []

            def fix(cols, s=self._whole()):
                return self._scaled(cols, 1., True, s) | {n: v for n, v in cols.items() if "#" in n}
            self._start("jf", ident, javafoil, fix)
        self._busy()

    def _start(self, k, ident, work, fix):
        turn, sig = self.turn, self._now(k)

        def end():
            if t in self.tasks:
                self.tasks.remove(t)
            if turn != self.turn:
                return
            if not self.tasks and self.fails:
                self._say(" ".join(f"{SIMS[q][0]}: {m}" for q, m in self.fails.items()))
            self._busy()
            self.refresh()

        def done(r):
            if turn == self.turn:
                cols, missing = r
                q = fix(cols) if len(cols.get("alpha", [])) else dict(alpha=[], cl=[], cd=[], cm=[])
                self.sweeps.setdefault(ident, {})[k] = dict(cols={n: [float(x) for x in v] for n, v in q.items()}, missing=[float(x) for x in missing], sig=sig)
                while len(self.sweeps) > 40:
                    self.sweeps.pop(next(iter(self.sweeps)))
                self.win.dirty = True
            end()

        def fail(m):
            if m:
                self.fails[k] = m
            end()
        t = Task(work, done, fail)
        self.tasks.append(t)

    def cancel(self):
        for t in self.tasks:
            t.cancel()

    # -- guardar com o projeto ----------------------------------------------------------------------------------
    def clear(self):
        self.high.clear()
        self.cancel()
        self.turn += 1                                 # o que ainda chegar é do projeto anterior
        self.tasks, self.sweeps, self.fails, self.pins = [], {}, {}, []
        self._say("")
        self._busy()

    def dump(self):
        num = lambda q: {n: [bool(x) for x in v] if n == "good" else [float(x) if np.isfinite(x) else None for x in v] for n, v in q.items()}
        # a 1.8 e as anteriores saltam as entradas «pin» e abrem o resto do projeto
        return [dict(case=list(i), sims=s) for i, s in self.sweeps.items()] + [dict(pin=dict(p, sims={k: num(q) for k, q in p["sims"].items()})) for p in self.pins] + self.high.dump()

    def load(self, data):
        """Repõe os pontos guardados. O que não estiver completo fica de fora."""
        for x in data if isinstance(data, list) else ():
            try:
                if "heights" in x:
                    self.high.load(x["heights"])
                    continue
                if "pin" in x:
                    self._load_pin(x["pin"])
                    continue
                h, re_, m = x["case"]
                sims = {}
                for k, r in x["sims"].items():
                    cols = {n: [float(v) for v in r["cols"][n]] for n in ["alpha", "cl", "cd", "cm"] + [n for n in r["cols"] if n in ("sep", "cdp") or n[:3] in ("cl#", "cd#")]}
                    if k in ("xf", "xt", "jf") and len({len(v) for v in cols.values()}) == 1:
                        sims[k] = dict(cols=cols, missing=[float(v) for v in r["missing"]], sig=list(r["sig"]))
                self.sweeps[str(h), float(re_), float(m)] = sims
            except (KeyError, TypeError, ValueError, AttributeError):
                continue

    def _load_pin(self, p):
        sims = {}
        for k, q in p["sims"].items():
            cols = {n: np.array([np.nan if v is None else float(v) for v in q[n]]) for n in ["alpha", "cl", "cd", "cm", "ld", "xcp"] + [n for n in q if n in KEEP or n[:3] in ("cl#", "cd#")]}
            cols["good"] = np.array([bool(v) for v in q["good"]])
            if k in SIMS and len(cols["alpha"]) and len({len(v) for v in cols.values()}) == 1 and np.isfinite(cols["alpha"]).all():
                sims[k] = cols
        h, re_, m = p["id"]
        shape = [[[float(v) for v in a] for a in q] for q in p["shape"]]
        slot, h0 = str(p["slot"]), str(p.get("color") or "")
        h0 = h0 if h0 in HUES or re.fullmatch("#[0-9a-f]{6}", h0) else None
        if h0 is None and slot not in HUES:               # sem a cor escrita, só se sabe a das primeiras
            return
        if sims and re.fullmatch("m[1-9][0-9]*", slot) and slot not in {q["slot"] for q in self.pins} and all(len(q) == 2 and len(q[0]) == len(q[1]) for q in shape):
            self.pins.append(dict(name=str(p["name"]), on=bool(p["on"]), slot=slot, color=h0, id=[str(h), float(re_), float(m)], key=str(p["key"]),
                                  sigs={str(k): list(v) for k, v in p["sigs"].items()}, re=float(p["re"]), mach=float(p["mach"]), ground=bool(p["ground"]),
                                  cfd=str(p["cfd"]), shape=shape, sims=sims))

    # -- desenho -------------------------------------------------------------------------------------------------
    def shown(self):
        self.refresh()

    def invalidate(self):
        """Mudou a montagem ou as condições."""
        if not self.tasks:
            self._say("")
        self.refresh()

    def refresh(self):
        if self.isVisible():
            self.draw()

    def _mark(self, k, sets):
        self.marks[k].setPixmap(QPixmap.fromImage(line_mark("ink", SET_DASH[k], Plot.theme) if sets else line_mark(SIMS[k][1], SIMS[k][2], Plot.theme)))

    def _legend(self, c, cs):
        """A legenda, por baixo dos gráficos para não os tapar: cores das montagens e traços dos simuladores."""
        def one(slot, dash, name):
            b = QBuffer()
            b.open(QIODevice.WriteOnly)
            line_mark(slot, dash, Plot.theme, 3).save(b, "PNG")
            return f'<img src="data:image/png;base64,{bytes(b.data().toBase64()).decode()}" width="30" height="14">&nbsp;{html.escape(name).replace(" ", "&nbsp;")}'
        on = any(q["pin"] for q in cs)
        self.key.setVisible(on)
        if on:
            sims = [k for k in SIMS if any(q["sim"] == k for q in cs)]
            have = {q["slot"] for q in cs}
            self.key.setText(" &nbsp; &nbsp;".join(one(s["slot"], 0, s["name"]) for s in self.shown_sets(c) if s["slot"] in have) + "<br>"
                             + " &nbsp; &nbsp;".join(one("ink", SET_DASH[k], SIMS[k][0]) for k in sims))

    def draw(self):
        c = self.case()
        self._pin_list(c)
        for k in SIMS:
            self._mark(k, self.compared(c))
            _, t, more = self.points(k, c) if c else (None, _t("Não há perfis visíveis na montagem."), "")
            self.says[k].setText((t + " " + more).strip())
        cs = self.curves(c)
        self._head(c, cs)
        self._legend(c, cs)
        for p, (x, y, *_) in zip(self.plots, PLOTS):
            p.set_data(self._series(cs, x, y), empty=self._nothing(cs))
        x, y = self.ax["x"].currentData(), self.ax["y"].currentData()
        self.p_free.fmt = FORMATS[x], FORMATS[y]
        self.p_free.set_labels(AXES[x], AXES[y])
        for p, u, v in ((self.p_sep, "alpha", "sep"), (self.p_xcp, "alpha", "xcp"), (self.p_free, x, y)):
            p.set_data(self._series(cs, u, v), empty=self._nothing(cs))
        self.brief.fill(cs)
        self.force.fill(c, [q for q in cs if not q["pin"]], [q for q in cs if q["pin"]])
        self.b_pdf.setEnabled(bool(cs))
        self.table.fill(cs)
        self.high.draw()

    @staticmethod
    def _series(cs, x, y):
        """As curvas de y em função de x. Os pontos que não convergiram ficam à parte."""
        ser, many = [], any(q["pin"] for q in cs)      # a comparar, a legenda está por baixo dos gráficos
        for q in cs:
            v, ok = q["cols"], q["cols"]["good"]
            for good in (True, False):
                all_ = np.flatnonzero(ok == good)
                fin = np.isfinite(v[x][all_]) & np.isfinite(v[y][all_])
                i = all_[fin]
                if not len(i):
                    continue
                one = dict(name=q["name"], slot=q["slot"], dash=q["dash"], symbol=5 if len(i) <= 15 else None, width=1.8)
                if not good:
                    one.update(name=q["name"] + _t(", não convergiu"), symbol=8, open=True, noline=True)
                # o centro de pressão foge para o infinito quando a força se anula: não se liga um lado ao outro
                cut = np.flatnonzero(np.diff(np.flatnonzero(fin)) > 1) + 1 if "xcp" in (x, y) else []
                for n, j in enumerate(np.split(i, cut)):
                    ser.append(dict(x=v[x][j], y=v[y][j], legend=not n and not many, extra=None if x == "alpha" else [f"α = {a:g}°" for a in v["alpha"][j]], **one))
        return ser

    def _nothing(self, cs):
        if cs:
            return _t("Sem valores para este gráfico")
        return _t("Escolhe um simulador") if not any(self.shows(k) for k in SIMS) else _t("Ainda não há resultado")

    def _head(self, c, cs):
        if not c:
            self.title.setText("")
            return self.note.setText("")
        n = (", ".join([" + ".join(self.win.els[i].name for i, _ in self.win.placed()), f"Re {fmt_re(c['re'])}"] + ([f"Mach {c['mach']:g}"] if c["mach"] else [])))
        self.title.setText(n)
        t, got, sets = [], {q["sim"]: q["cols"] for q in cs if not q["pin"]}, self.shown_sets(c)
        if any(not q["cols"]["good"].all() for q in cs):
            t.append(_t("Quadrados vazios: o cálculo não convergiu nesse ponto."))
        if any(k in got and not np.isfinite(got[k]["cm"]).any() for k in ("xf", "xt")):
            t.append(_t("O CM do XFOIL não se compara porque o perfil está deslocado ou rodado na montagem."))
        if len({(s["re"], s["mach"]) for s in sets}) > 1:
            t.append(_t("Atenção: as montagens não têm todas o mesmo Reynolds e Mach."))
        self.note.setText(" ".join(t))


class SummaryTable(TableTools, QWidget):
    """O resumo: uma linha por grandeza e uma coluna por simulador."""

    def __init__(self):
        super().__init__()
        self.heads = [_t("Grandeza")]
        self.t = QTableWidget(0, 1)
        self.t.setEditTriggers(QTableWidget.NoEditTriggers)
        self.t.setSelectionBehavior(QTableWidget.SelectRows)
        self.t.verticalHeader().hide()
        self.t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.empty = muted(_t("Ainda não há resultado"))
        self.foot = muted(_t("Conta só os ângulos calculados e convergidos: um passo mais pequeno dá valores mais certos. O ângulo de CL zero é lido entre "
                             "dois ângulos vizinhos. «Na ponta» quer dizer que o valor está no primeiro ou no último ângulo: fora dali pode haver outro maior ou menor."))
        self.b = [button(_t("Copiar tudo"), self.copy), button(_t("Guardar CSV…"), self.save)]
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.empty)
        lay.addWidget(self.t, 1)
        lay.addWidget(self.foot)
        lay.addLayout(hrow(*self.b))

    @staticmethod
    def cells(r):
        """Os textos de uma coluna, pela ordem das linhas."""
        def at(k, f):
            return "–" if k not in r else _t("{0} a {1:g}°").format(f.format(r[k][0]), r[k][1]) + (_t(", na ponta") if r[k][2] else "")
        if not r:
            return ["–"] * 8
        return [at("clmax", FORMATS["cl"]), at("clmin", FORMATS["cl"]), at("ld", FORMATS["ld"]), at("cdmin", FORMATS["cd"]),
                f"{r['zero']:.2f}°" if "zero" in r else "–",
                f"{r['stall']:g}°" if "stall" in r else _t("não aparece até {0:g}°").format(r["a1"]),
                f"{r['stall_neg']:g}°" if "stall_neg" in r else _t("não aparece até {0:g}°").format(r["a0"]),
                _t("{0}, de {1:g} a {2:g}°").format(r["n"], r["a0"], r["a1"]) if r["n"] > 1 else f"1, {r['a0']:g}°"]

    @staticmethod
    def rows():
        return [_t("CL máximo"), _t("CL mínimo"), _t("Melhor CL/CD"), _t("CD mínimo"), _t("Ângulo de CL zero"), _t("Perda, a subir o nariz"),
                _t("Perda, a descer o nariz"), _t("Ângulos usados")]

    def fill(self, curves):
        rows = self.rows()
        self.heads = [_t("Grandeza")] + [q["name"] for q in curves]
        self.t.setColumnCount(len(self.heads))
        self.t.setHorizontalHeaderLabels(self.heads)
        # com montagens a comparar, os títulos são compridos: as colunas ficam do tamanho do texto e a tabela desliza
        self.t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents if any(q["pin"] for q in curves) else QHeaderView.Stretch)
        self.t.setRowCount(len(rows) if curves else 0)
        for j, col in enumerate([rows] + [self.cells(summary(q["cols"])) for q in curves] if curves else []):
            for i, s in enumerate(col):
                it = QTableWidgetItem(s)
                it.setToolTip(s)
                it.setTextAlignment((Qt.AlignRight if j else Qt.AlignLeft) | Qt.AlignVCenter)
                self.t.setItem(i, j, it)
        self.empty.setVisible(not curves)
        for b in self.b:
            b.setEnabled(bool(curves))


class PointTable(TableTools, QWidget):
    """Todos os pontos à vista, um por linha."""

    def __init__(self):
        super().__init__()
        self.heads = ["α (°)", _t("Simulador"), "CL", "CD", "CL/CD", "CM", _t("Separação (%)"), _t("Centro (x/c)"), _t("Convergiu")]
        self.t = QTableWidget(0, len(self.heads))
        self.t.setHorizontalHeaderLabels(self.heads)
        self.t.setEditTriggers(QTableWidget.NoEditTriggers)
        self.t.setSelectionBehavior(QTableWidget.SelectRows)
        self.t.verticalHeader().hide()
        self.t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.empty = muted(_t("Ainda não há resultado"))
        self.b = [button(_t("Copiar tudo"), self.copy), button(_t("Guardar CSV…"), self.save)]
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.empty)
        lay.addWidget(self.t, 1)
        lay.addLayout(hrow(*self.b))

    def fill(self, curves):
        order = list(SIMS)
        rows = sorted(((float(q["cols"]["alpha"][i]), order.index(q["sim"]), q, i) for q in curves for i in range(len(q["cols"]["alpha"]))),
                      key=lambda r: (round(r[0], 3), r[1]))
        self.t.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents if any(q["pin"] for q in curves) else QHeaderView.Stretch)
        self.t.setRowCount(len(rows))
        for r, (a, _, q, i) in enumerate(rows):
            v = [FORMATS[k].format(q["cols"][k][i]) if np.isfinite(q["cols"][k][i]) else "–" for k in ("cl", "cd", "ld", "cm", "sep", "xcp")]
            for j, t in enumerate([f"{a + 0.:.4g}", q["name"], *v, _t("sim") if q["cols"]["good"][i] else _t("não")]):
                it = QTableWidgetItem(t)
                it.setTextAlignment((Qt.AlignLeft if j == 1 else Qt.AlignRight) | Qt.AlignVCenter)
                self.t.setItem(r, j, it)
        self.empty.setVisible(not rows)
        for b in self.b:
            b.setEnabled(bool(rows))
