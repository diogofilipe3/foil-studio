# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Forma, Ponto, Polares, Projeto inverso e Consola: o XFOIL, com o JavaFoil ao lado para comparar."""
import os
import re
import threading
from dataclasses import replace

import numpy as np
from PySide6.QtCore import QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap, QTextCursor
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QFileDialog, QFormLayout, QGridLayout,
                               QHBoxLayout, QHeaderView, QInputDialog, QLabel, QLineEdit, QListWidget,
                               QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QScrollArea, QSlider,
                               QSplitter, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from . import assembly as A
from . import engine as E
from . import javafoil as J
from . import mixed as X
from .dialogs import LibraryDialog
from .plots import Plot
from .flow import curvature, rotate
from .viscous import separated
from .widgets import Field, Num, Readout, TableDialog, Task, fmt_re, positive, re_list
from .idioma import _t


def button(text, slot, primary=False, tip=""):
    b = QPushButton(text)
    b.clicked.connect(lambda *_: slot())
    if primary:
        b.setObjectName("primary")
    b.setToolTip(tip)
    return b


def hrow(*ws, stretch=True):
    h = QHBoxLayout()
    h.setSpacing(8)
    for w in ws:
        h.addWidget(w) if isinstance(w, QWidget) else h.addSpacing(w)
    if stretch:
        h.addStretch()
    return h


def muted(text=""):
    l = QLabel(text)
    l.setObjectName("muted")
    l.setWordWrap(True)
    return l


# ==========================================================================
# Geometria
# ==========================================================================

# tipo: (nome, descrição, [(chave, rótulo, valor, mín, máx, passo, decimais, sufixo, fator)])
OPS = {
    "tset": (_t("Espessura e flecha máximas"), _t("Define os novos máximos, em % da corda."),
             [("t", _t("Espessura"), 12, 0.1, 60, .5, 3, " %", .01), ("c", _t("Flecha"), 0, -20, 20, .25, 3, " %", .01)]),
    "tfac": (_t("Escalar espessura e flecha"), _t("Multiplica os valores atuais."),
             [("t", _t("Fator de espessura"), 1, .01, 10, .05, 3, " ×", 1), ("c", _t("Fator de flecha"), 1, -10, 10, .05, 3, " ×", 1)]),
    "high": (_t("Posição dos máximos"), _t("Desloca os pontos de espessura e flecha máximas ao longo da corda."),
             [("t", _t("x/c da espessura"), .3, .01, .99, .01, 3, "", 1), ("c", _t("x/c da flecha"), .4, .01, .99, .01, 3, "", 1)]),
    "lera": (_t("Raio do bordo de ataque"), _t("Fator aproximado entre o raio novo e o atual."),
             [("f", _t("Raio novo / atual"), 1, .01, 20, .1, 3, " ×", 1), ("d", _t("Distância de transição"), 0.2, .001, 1, .05, 3, " c", 1)]),
    "tgap": (_t("Espessura do bordo de fuga"), _t("Abre ou fecha o bordo de fuga."),
             [("gap", _t("Abertura"), 0.2, 0, 20, .05, 3, " %", .01), ("d", _t("Distância de transição"), 0.5, 0, 1, .05, 3, " c", 1)]),
    "flap": ("Flap", _t("Deflexão positiva para baixo. O momento de charneira aparece em Ponto e Polares."),
             [("x", _t("Charneira x/c"), .75, .01, .99, .01, 3, "", 1), ("yt", _t("Altura na espessura (0 a 1)"), .5, -1, 2, .1, 3, "", 1),
              ("deg", _t("Deflexão"), 10, -60, 60, 1, 2, " °", 1)]),
    "cadd": (_t("Suavizar cantos"), _t("Acrescenta pontos onde o contorno faz ângulos grandes. Recomendado para perfis Eppler e Selig."),
             [("angle", _t("Ângulo limite"), 10, .5, 90, 1, 2, " °", 1), ("spline", _t("Spline (1 uniforme, 2 arco)"), 1, 1, 2, 1, 0, "", 1)]),
    "camber": (_t("Somar linha de flecha"), _t("Um par x/c  y/c por linha, de 0 a 1."), "0 0\n0.4 0.02\n1 0"),
    "loading": (_t("Somar carga ΔCp"), _t("Um par x/c  ΔCp por linha. Repete um x/c para criar uma quebra."), "0 0.5\n0.8 0.5\n0.8 0.5\n1 0"),
    "blend": (_t("Misturar com outro perfil"), _t("0 mantém o atual, 1 passa a ser o outro. Fora de 0 a 1 extrapola."),
              [("frac", _t("Fração"), .5, -2, 3, .05, 3, "", 1)]),
    "lins": (_t("Escala vertical linear"), _t("Escala y que varia linearmente entre duas posições."),
             [("x1", "x/c 1", 0, -1, 2, .05, 3, "", 1), ("f1", _t("Escala 1"), 1, -10, 10, .05, 3, " ×", 1),
              ("x2", "x/c 2", 1, -1, 2, .05, 3, "", 1), ("f2", _t("Escala 2"), 1, -10, 10, .05, 3, " ×", 1)]),
    "scal": (_t("Escalar x e y"), _t("Atenção: Re e os coeficientes do XFOIL referem-se a uma corda unitária."),
             [("x", _t("Fator x"), 1, -100, 100, .05, 4, " ×", 1), ("y", _t("Fator y"), 1, -100, 100, .05, 4, " ×", 1)]),
    "tran": (_t("Transladar"), "", [("dx", "Δx", 0, -10, 10, .01, 4, "", 1), ("dy", "Δy", 0, -10, 10, .01, 4, "", 1)]),
    "adeg": (_t("Rodar"), _t("Roda em torno da origem."), [("deg", _t("Ângulo"), 0, -180, 180, .5, 3, " °", 1)]),
    "dero": (_t("Nivelar a corda"), _t("Roda o perfil até a corda ficar horizontal."), []),
    "unit": (_t("Normalizar a corda"), _t("Corda unitária com o bordo de ataque na origem."), []),
}


# Comandos do cartão Modify do JavaFoil que mudam a forma; os argumentos seguem a ordem dos campos.
JF_OPS = {
    "Flap": (_t("JavaFoil: flap simples"), _t("Deflexão positiva para baixo, com charneira a meio da espessura."),
             [("a", _t("Corda do flap"), 25, 1, 90, 1, 2, " %", 1), ("b", _t("Deflexão"), 10, -60, 60, 1, 2, " °", 1)]),
    "Thickness": (_t("JavaFoil: espessura"), _t("Escala o perfil até esta espessura máxima."), [("a", _t("Espessura"), 12, .1, 60, .5, 3, " %", 1)]),
    "Camber": (_t("JavaFoil: flecha"), _t("Escala a linha média até esta flecha."), [("a", _t("Flecha"), 2, -20, 20, .25, 3, " %", 1)]),
    "TEThickness": (_t("JavaFoil: bordo de fuga"), _t("Abre ou fecha o bordo de fuga."), [("a", _t("Abertura"), .2, 0, 20, .1, 3, " %", 1)]),
    "Smooth": (_t("JavaFoil: suavizar"), _t("Positivo aplica uma spline (0,1 é razoável). Negativo filtra ondulações."),
               [("a", _t("Fator"), .1, -1, 10, .05, 3, "", 1)]),
}

INVERT = {"type": "scal", "x": 1.0, "y": -1.0}


def describe(op):
    t = op["type"]
    if op == INVERT:
        return _t("Perfil invertido")
    if t == "coords":
        return op.get("label") or _t("Contorno editado com o rato")
    if t == "inverse":
        return _t("Projeto inverso (α = {0:g}°)").format(op['alpha'])
    name, _, fields = OPS[t]
    if t == "blend":
        return _t("Mistura {0:g} com {1}").format(op['frac'], op.get('name', _t("outro perfil")))
    if isinstance(fields, str) or not fields:
        return name
    vals = ", ".join(f"{op[k] / f:.4g}{suf}" for k, _, _, _, _, _, _, suf, f in fields)
    return f"{name}: {vals}"


class GeometryPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.plot = Plot("x/c", "y/c", aspect=True)
        self.plot.getViewBox().editor = None
        self.nodes = QCheckBox(_t("Mostrar painéis"))
        self.camb = QCheckBox(_t("Linha média"))
        self.camb.setChecked(True)
        self.orig = QCheckBox(_t("Perfil original"))
        self.orig.setChecked(True)
        self.curv = QCheckBox(_t("Curvatura"))
        self.curv.setToolTip(_t("Gráfico de quanto o contorno curva em cada ponto. Serve para apanhar defeitos que não se veem na forma"))
        self.cplot = Plot("x/c", "κ · c", _t("Curvatura do contorno: positiva onde é convexo, negativa onde é côncavo"))
        self.cplot.hide()
        for c in (self.nodes, self.camb, self.orig, self.curv):
            c.toggled.connect(self.redraw)
        self.edit = QPushButton(_t("Editar contorno com o rato"), checkable=True)
        self.edit.toggled.connect(self._toggle_edit)
        self.radius = QSlider(Qt.Horizontal, minimum=2, maximum=50, value=15)
        self.radius.setFixedWidth(130)
        self.radius.setToolTip(_t("Extensão da zona arrastada, em % da corda"))
        self.rad_lb = muted(_t("Zona 15 %"))
        self.radius.valueChanged.connect(lambda v: self.rad_lb.setText(_t("Zona {0} %").format(v)))
        self.props = QTableWidget(0, 2)
        self.props.horizontalHeader().hide()
        self.props.verticalHeader().hide()
        self.props.setShowGrid(False)
        self.props.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.props.setSelectionMode(QAbstractItemView.NoSelection)
        self.props.setFocusPolicy(Qt.NoFocus)
        self.props.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.props.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.props.verticalHeader().setDefaultSectionSize(23)

        left = QWidget()
        l = QVBoxLayout(left)
        l.setContentsMargins(0, 0, 0, 0)
        l.addLayout(hrow(self.edit, self.radius, self.rad_lb))
        l.addLayout(hrow(self.nodes, self.camb, self.orig, self.curv))
        self.split = QSplitter(Qt.Vertical)
        self.split.addWidget(self.plot)
        self.split.addWidget(self.cplot)
        self.split.setSizes([460, 300])
        l.addWidget(self.split, 1)

        # Painel de modificações
        self.kind = QComboBox()
        self.kind.setMaxVisibleItems(20)
        for k, v in OPS.items():
            self.kind.addItem(v[0], k)
        self.kind.insertSeparator(self.kind.count())
        for k, v in JF_OPS.items():
            self.kind.addItem(v[0], "jf:" + k)
        self.kind.currentIndexChanged.connect(self._build_form)
        self.desc = muted()
        self.form_host = QWidget()
        self.form = QFormLayout(self.form_host)
        self.form.setContentsMargins(0, 0, 0, 0)
        self.hist = QListWidget()
        self.hist.setMinimumHeight(70)
        self.hist.setToolTip(_t("O XFOIL repete estas operações por ordem, a partir do perfil original"))
        right = QWidget()
        right.setFixedWidth(300)
        r = QVBoxLayout(right)
        r.setContentsMargins(12, 0, 0, 0)
        h1 = QLabel(_t("Modificar"))
        h1.setObjectName("h")
        r.addWidget(h1)
        r.addWidget(self.kind)
        r.addWidget(self.desc)
        r.addWidget(self.form_host)
        r.addWidget(button(_t("Aplicar"), self.apply, True))
        self.inv_b = button(_t("Inverter perfil"), self.invert,
                            tip=_t("Vira o perfil de cabeça para baixo, para força para baixo (asa de carro). Carrega outra vez para o repor"))
        r.addWidget(self.inv_b)
        h2 = QLabel(_t("Modificações aplicadas"))
        h2.setObjectName("h")
        r.addSpacing(10)
        r.addWidget(h2)
        r.addWidget(self.hist, 1)
        r.addLayout(hrow(button(_t("Remover"), self.remove_op), button(_t("Remover todas"), self.clear_ops)))
        h3 = QLabel(_t("Propriedades"))
        h3.setObjectName("h")
        r.addSpacing(10)
        r.addWidget(h3)
        r.addWidget(self.props, 3)
        lay = QHBoxLayout(self)
        lay.addWidget(left, 1)
        lay.addWidget(right)
        self.fields, self._other, self._drag, self._typed = {}, None, None, {}
        self._build_form()

    def _build_form(self):
        while self.form.rowCount():
            self.form.removeRow(0)
        self.fields = {}
        k = self.kind.currentData()
        if k is None:
            return
        name, desc, fields = JF_OPS[k[3:]] if k.startswith("jf:") else OPS[k]
        self.desc.setText(desc)
        self.desc.setVisible(bool(desc))
        if isinstance(fields, str):
            t = QPlainTextEdit(fields)
            t.setObjectName("mono")
            t.setFixedHeight(96)
            self.form.addRow(t)
            self.fields["points"] = t
            return
        cur = {}
        if self.win.geo:
            p = self.win.geo["params"]
            cur = {"tset": dict(t=p["thickness"], c=p["camber"]), "tgap": dict(gap=p["te_gap"]),
                   "high": dict(t=p["x_thickness"], c=p["x_camber"]), "jf:Thickness": dict(a=p["thickness"] * 100),
                   "jf:Camber": dict(a=p["camber"] * 100), "jf:TEThickness": dict(a=p["te_gap"] * 100)}.get(k, {})
        for key, lb, v, lo, hi, st, dec, suf, f in fields:
            v = self._typed.get((k, key), v)
            w = Num(cur[key] / f if key in cur else v, lo, hi, st, dec, suffix=suf)
            self.fields[key] = (w, f)
            self.form.addRow(lb, w)
        if k == "blend":
            self._other = None
            self.other_btn = button(_t("Escolher perfil…"), self._pick_other)
            self.form.addRow(_t("Outro perfil"), self.other_btn)

    def _pick_other(self):
        d = LibraryDialog(self, self.win.library, _t("Escolher o outro perfil"), _t("Escolher"))
        if d.exec() and d.result_airfoil:
            self._other = d.result_airfoil
            self.win.set_library(d.folder)
            self.other_btn.setText(self._other[0][:26])

    def apply(self):
        k = self.kind.currentData()
        if "points" not in self.fields:                      # depois de aplicar, os campos ficam com o que lá estava
            for key, (w, _) in self.fields.items():
                w.interpretText()
                self._typed[k, key] = w.value()
        if k.startswith("jf:"):
            return self.apply_jf(k[3:])
        op = {"type": k}
        if "points" in self.fields:
            pts = [E._floats(l) for l in self.fields["points"].toPlainText().splitlines() if l.strip()]
            if len(pts) < 2 or any(p is None or len(p) != 2 for p in pts):
                return self.win.warn(_t("Escreve um par de números por linha, por exemplo: 0.4 0.02"))
            op["points"] = pts
        else:
            for key, (w, f) in self.fields.items():
                w.interpretText()
                op[key] = w.value() * f
        if k == "blend":
            if not self._other:
                return self.win.warn(_t("Escolhe primeiro o outro perfil."))
            op["name"], op["coords"] = self._other[0], self._other[1].tolist()
        self.win.push_op(op)

    def apply_jf(self, k):
        if not self.win.need_jf() or not self.win.geo:
            return
        vals, txt = [], []
        for w, _ in self.fields.values():
            w.interpretText()
            vals.append(w.value())
            txt.append(w.text().strip())
        xy, name = self.win.geo["xy"], self.win.design.source.name

        def done(b):
            self.win.push_op({"type": "coords", "coords": b[0].tolist(), "label": f"{JF_OPS[k][0]}, " + ", ".join(txt)})

        Task(lambda job, _: self.win.jf.modify([J.Element(name, xy)], [0], [(k, *vals)], job=job), done,
             lambda m: m and self.win.warn(m))

    def invert(self):
        ops = list(self.win.design.ops)
        if ops and ops[-1] == INVERT:
            self.win.set_ops(ops[:-1])
            return
        self.win.push_op(dict(INVERT))
        self.win.status(_t("Perfil invertido. A força para baixo é o CL negativo: nas Polares, varre por exemplo de -16 a 6."))

    def remove_op(self):
        i = self.hist.currentRow()
        if i >= 0:
            ops = list(self.win.design.ops)
            del ops[i]
            self.win.set_ops(ops)

    def clear_ops(self):
        if self.win.design.ops:
            self.win.set_ops([])

    # -- edição direta -------------------------------------------------------
    def _toggle_edit(self, on):
        self.plot.getViewBox().editor = self._on_drag if on else None
        self.plot.setCursor(Qt.CrossCursor if on else Qt.ArrowCursor)
        if on:
            self.win.status(_t("Arrasta o contorno para o deformar. Ctrl+Z desfaz."))

    def _on_drag(self, stage, x0, y0, x, y):
        if not self.win.geo:
            return
        xy = self.win.geo["xy"]
        if stage == "start":
            d = np.hypot(*(xy - [x0, y0]).T)
            i = int(np.argmin(d))
            c = self.win.geo["params"]["chord"]
            if d[i] > 0.06 * c:
                self._drag = None
                return self.win.status(_t("Começa a arrastar mais perto do contorno."))
            s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
            u = np.clip(np.abs(s - s[i]) / (self.radius.value() / 100 * c), 0, 1)
            self._drag = (np.cos(u * np.pi / 2) ** 2)[:, None]
        if self._drag is None:
            return
        new = xy + self._drag * [x - x0, y - y0]
        if stage == "end":
            self._drag = None
            self.win.push_op({"type": "coords", "coords": new.tolist()})
        else:
            self.redraw(preview=new)

    # -- desenho ---------------------------------------------------------------
    def redraw(self, *_, preview=None):
        g = self.win.geo
        if not g:
            return
        xy, p = g["xy"], g["params"]
        ser = []
        o = self.win.geo0
        if self.orig.isChecked() and o is not None and self.win.design.ops:
            ser.append(dict(name="Original", x=o[:, 0], y=o[:, 1], slot="muted", dash=1, width=1.2, hover=False))
        ser.append(dict(name=_t("Perfil atual"), x=xy[:, 0], y=xy[:, 1], slot=0, fill=True,
                        symbol=5 if self.nodes.isChecked() else None))
        if self.camb.isChecked():
            te = 0.5 * (xy[0] + xy[-1])
            e = (te - p["le"])
            n = np.array([-e[1], e[0]])
            pts = p["le"] + np.outer(p["xs"], e) + np.outer(p["camber_line"], n)
            ser.append(dict(name=_t("Linha média"), x=pts[:, 0], y=pts[:, 1], slot=1, width=1.5))
        if preview is not None:
            ser.append(dict(name=_t("Nova forma"), x=preview[:, 0], y=preview[:, 1], slot=1))
        self.plot.set_data(ser, keep_view=preview is not None or self.edit.isChecked())
        self.cplot.setVisible(self.curv.isChecked())
        if self.curv.isChecked():
            self._curvature(xy if preview is None else preview, o if self.orig.isChecked() and self.win.design.ops else None)

    def _curvature(self, xy, old):
        ser, top = [], []
        for c, new in ((old, False), (xy, True)):
            if c is None or len(c) < 8:
                continue
            i = int(np.argmin(c[:, 0]))
            ch = np.ptp(c[:, 0])
            k, x = curvature(c) * ch, (c[:, 0] - c[i, 0]) / ch
            m = (x > .08) & (x < .97)
            top += [k[m].min(), k[m].max()] if m.any() else []
            if new:
                ser += [dict(name=_t("Extradorso"), x=x[:i + 1], y=k[:i + 1], slot=0, symbol=4 if self.nodes.isChecked() else None),
                        dict(name=_t("Intradorso"), x=x[i:], y=k[i:], slot=1, symbol=4 if self.nodes.isChecked() else None)]
            else:
                ser.append(dict(name="Original", x=x, y=k, slot="muted", dash=1, width=1.2, hover=False))
        self.cplot.set_data(ser, hlines=[(0, "")])
        lo, hi = min(top + [0.]), max(top + [0.])
        r = max(hi - lo, .5)
        # o nariz tem uma curvatura dezenas de vezes maior: a vista fica no resto do contorno e o duplo clique mostra tudo
        self.cplot.setRange(xRange=(0, 1), yRange=(lo - .12 * r, hi + .25 * r), padding=.02)

    def refresh(self):
        self.redraw()
        self._build_form()
        self.hist.clear()
        for op in self.win.design.ops:
            self.hist.addItem(describe(op))
        if not self.win.design.ops:
            self.hist.setToolTip(_t("Ainda sem modificações"))
        g = self.win.geo
        if not g:
            return
        p, b = g["params"], g["bend"]
        rows = [(_t("Espessura máxima"), _t("{0:.3f} % em {1:.3f}").format(p['thickness']*100, p['x_thickness'])),
                (_t("Flecha máxima"), _t("{0:.3f} % em {1:.3f}").format(p['camber']*100, p['x_camber'])),
                (_t("Raio do bordo de ataque / c"), f"{1 / max(np.abs(curvature(g['xy'])).max() * p['chord'], 1e-9):.4f}"),
                (_t("Bordo de fuga"), f"{p['te_gap']*100:.3f} %"), (_t("Corda"), f"{p['chord']:.4f}"),
                (_t("Nós de painel"), f"{p['n']}")]
        for k, n in (("area", _t("Área / c²")), ("perimeter", _t("Perímetro / c")), ("xc", _t("Centroide x")), ("yc", _t("Centroide y")),
                     ("ixx", _t("Ixx sólido / c⁴")), ("iyy", _t("Iyy sólido / c⁴")), ("j", _t("J sólido / c⁴")),
                     ("wx", _t("Módulo de flexão sólido / c³")), ("ixx_t", _t("Ixx casca / (t c³)")),
                     ("iyy_t", _t("Iyy casca / (t c³)")), ("j_t", _t("J casca / (t c³)")),
                     ("wx_t", _t("Módulo de flexão casca / (t c²)"))):
            if k in b:
                rows.append((n, f"{b[k]:.5g}"))
        self.props.setRowCount(len(rows))
        for i, (a, v) in enumerate(rows):
            self.props.setItem(i, 0, QTableWidgetItem(a))
            it = QTableWidgetItem(v)
            it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.props.setItem(i, 1, it)


# ==========================================================================
# Ponto de análise
# ==========================================================================

BL_PLOTS = [("H", _t("Fator de forma H"), "H"), ("CF", _t("Atrito superficial Cf"), "Cf"),
            ("N", _t("Amplificação N (transição)"), "N"), ("DS", _t("Espessura de deslocamento δ*"), "δ*"),
            ("TH", _t("Espessura de quantidade de movimento θ"), "θ"), ("UE", _t("Velocidade na fronteira Ue/V"), "Ue/V"),
            ("CD", _t("Dissipação CD′"), "CD′"), ("CT", _t("Tensão de corte máxima √Cτ"), "√Cτ"), ("RT", _t("Reynolds local Reθ"), "Reθ")]


def sonic_cp(m):
    if m <= 0:
        return None
    return 2 / (1.4 * m * m) * (((1 + .2 * m * m) / 1.2) ** 3.5 - 1)


def alpha_line(le, alpha):
    """Direção do vento pelo bordo de ataque; o XFOIL mede α a partir do eixo x."""
    a = np.radians(alpha)
    p = le + np.outer([-.12, .7], [np.cos(a), np.sin(a)])
    return dict(x=p[:, 0], y=p[:, 1], slot=7, hover=False)


class PointPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.res, self.pins, self.ref = win, None, [], None
        self.task, self.stale = None, False
        self.mode = QComboBox()
        for t, k in ((_t("Ângulo α"), "ALFA"), ("CL", "CL"), (_t("CL invíscido"), "CLI")):
            self.mode.addItem(t, k)
        self.mode.setToolTip(_t("Grandeza que queres impor"))
        self.val = Num(4, -40, 40, .5, 3, suffix=" °")
        self.val.setFixedWidth(96)
        self.jf_c = QCheckBox(_t("Comparar com o JavaFoil"))
        self.jf_c.setToolTip(_t("Junta a pressão e a camada limite do JavaFoil, a tracejado, para o mesmo perfil e as mesmas condições.\n"
                                "A pressão do JavaFoil não conta com a camada limite: compara-a com a curva «Invíscido»."))
        self.jf_c.setChecked(str(win.st.value("compare_jf", "")) == "1" and win.jf.ready)
        self.jf_c.toggled.connect(self._jf_toggle)
        self.jres, self.jtask = None, None
        self.jf_lb = QLabel()
        self.jf_lb.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.jf_lb.hide()
        self.auto = QCheckBox(_t("Recalcular ao mudar"))
        self.auto.setChecked(True)
        self.go = button(_t("Calcular"), self.run, True)
        self.pin_b = button(_t("Fixar curva"), self.pin, tip=_t("Mantém este resultado no gráfico para comparar com o próximo"))
        self.unpin_b = button(_t("Limpar fixadas"), self.unpin)
        self.ref_b = button(_t("Cp de referência…"), self.load_ref, tip=_t("Ficheiro de texto com duas colunas: x/c e Cp"))
        self.tab_b = button(_t("Tabela…"), self.table)
        self.mode.currentIndexChanged.connect(self._mode)
        self.val.valueChanged.connect(lambda *_: self.auto.isChecked() and self.run())
        self.timer = QTimer(singleShot=True, interval=350)
        self.timer.timeout.connect(self.run)

        self.out = {}
        row = QHBoxLayout()
        for k, lb, tip in (("alpha", "α", _t("Ângulo de ataque")), ("cl", "CL", _t("Coeficiente de sustentação")),
                           ("cd", "CD", _t("Coeficiente de resistência total")), ("ld", "CL/CD", _t("Eficiência aerodinâmica")),
                           ("cm", "CM", _t("Momento em torno do ponto definido em Condições (0,25 por omissão)")),
                           ("cdf", _t("CD atrito"), _t("Parcela de atrito")), ("cdp", _t("CD pressão"), _t("Parcela de pressão")),
                           ("xtr_top", _t("Transição sup."), _t("x/c onde o extradorso passa a turbulento")),
                           ("xtr_bot", _t("Transição inf."), _t("x/c onde o intradorso passa a turbulento")),
                           ("cpmin", _t("Cp mínimo"), _t("Pico de sucção")), ("hinge_m", _t("Charneira"), _t("Momento de charneira / (½ρV²c²)"))):
            self.out[k] = Readout(lb, tip)
            row.addWidget(self.out[k])
        row.addStretch()
        self.msg = QLabel()
        self.msg.setObjectName("warn")
        self.msg.setWordWrap(True)
        self.msg.hide()

        self.cp = Plot("x/c", "Cp", _t("Distribuição de pressão"), invert_y=True)
        self.body = Plot("x/c", "y/c", _t("Perfil e camada limite (δ*)"), aspect=True, legend=False)
        self.bl = Plot("x/c", "H")
        self.bl_kind = QComboBox()
        for k, t, _ in BL_PLOTS:
            self.bl_kind.addItem(t, k)
        self.bl_kind.currentIndexChanged.connect(self.draw_bl)
        self.wake = QCheckBox(_t("Incluir esteira"))
        self.wake.toggled.connect(self.draw_bl)
        self.logy = QCheckBox(_t("Escala log"))
        self.logy.toggled.connect(self.draw_bl)
        self.px, self.py = Num(.5, -10, 10, .05, 3), Num(.2, -10, 10, .05, 3)
        self.probe_lb = QLabel("")
        self.probe_lb.setTextInteractionFlags(Qt.TextSelectableByMouse)
        rw = QWidget()
        rl = QVBoxLayout(rw)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.addLayout(hrow(self.bl_kind, self.wake, self.logy))
        rl.addWidget(self.bl, 1)
        rl.addLayout(hrow(QLabel(_t("Velocidade no ponto  x")), self.px, QLabel("y"), self.py,
                          button(_t("Ler"), self.probe, tip=_t("Comando VELS. Com viscosidade, o XFOIL não conta aqui com o ar empurrado pela camada limite nem com a "
                                                           "esteira.\n"
                                                           "O mapa do Escoamento conta: passa lá o rato para leres o valor completo."))))
        rl.addWidget(self.probe_lb)
        lw = QSplitter(Qt.Vertical)
        lw.addWidget(self.cp)
        lw.addWidget(self.body)
        lw.setSizes([460, 190])
        sp = QSplitter()
        sp.addWidget(lw)
        sp.addWidget(rw)
        sp.setSizes([640, 440])
        lay = QVBoxLayout(self)
        lay.addLayout(hrow(self.mode, self.val, self.go, self.auto, 12, self.pin_b, self.unpin_b, self.ref_b, self.tab_b))
        lay.addLayout(row)
        lay.addLayout(hrow(self.jf_c, 12, self.jf_lb))
        lay.addWidget(self.msg)
        lay.addWidget(sp, 1)
        self._buttons()

    def _mode(self):
        a = self.mode.currentData() == "ALFA"
        self.val.blockSignals(True)
        self.val.setSuffix(" °" if a else "")
        self.val.setSingleStep(.5 if a else .1)
        if self.res and self.res["converged"]:
            self.val.setValue(self.res["alpha" if a else "cl"])
        self.val.blockSignals(False)

    def _buttons(self):
        ok = bool(self.res and self.res["converged"])
        self.pin_b.setEnabled(ok)
        self.tab_b.setEnabled(ok)
        self.unpin_b.setEnabled(bool(self.pins))

    def invalidate(self):
        """O perfil ou as condições mudaram."""
        self.stale = True
        if self.auto.isChecked() and self.win.tabs.currentWidget() is self:
            self.timer.start()
        elif self.res:
            self._note(_t("O perfil ou as condições mudaram desde este cálculo. Carrega em Calcular para atualizar."))

    def shown(self):
        if self.stale and self.auto.isChecked():
            self.timer.start(0)

    def _note(self, t):
        self.msg.setText(t)
        self.msg.setVisible(bool(t))

    def run(self, probes=()):
        self.timer.stop()
        c = self.win.xfoil_conditions()
        if c is None or not self.win.design_ok:
            return
        self.val.interpretText()
        if self.task:
            self.task.cancel()
        d, mode, v = self.win.xfoil_design(), self.mode.currentData(), self.val.value()
        self.stale = False
        self.go.setText(_t("A calcular…"))
        self.cond = c

        def done(r):
            if self.task is not t:
                return
            self.task = None
            self.go.setText(_t("Calcular"))
            self.show_result(r, c, mode, v)

        def fail(m):
            if self.task is t:
                self.task = None
                self.go.setText(_t("Calcular"))
                if m:
                    self._note(m)

        t = self.task = Task(lambda job, _: self.win.engine.point(d, c, mode, v, probes, job), done, fail)

    def show_result(self, r, c, mode, v):
        lab = f"α = {v:g}°" if mode == "ALFA" else f"CL = {v:g}"
        if not r["converged"]:
            self._note(self.win.tilt_note() + _t("Não convergiu para {0}, nem com aproximação gradual. Costuma indicar perda ou muita separação. Experimenta um "
                                                 "ângulo menor, mais iterações ou mais painéis.").format(lab) +
                       (_t(" O gráfico mostra o último resultado válido.") if self.res else ""))
            return
        self.res = r
        r["label"] = f"{self.win.design.source.name}, α = {r['alpha']:.2f}°, " + (f"Re = {fmt_re(c.re)}" if c.viscous else _t("invíscido"))
        r["re"], r["mach"] = E.effective(c, r["cl"])
        notes = []
        if len(self.win.placed()) > 1:
            notes.append(_t("Só o perfil ativo, isolado: o XFOIL não conta com os outros. Para a montagem inteira usa a Superfície ou as "
                            "Polares, com o JavaFoil."))
        if c.viscous:
            s = separated(r)
            if s > .1:
                notes.append(_t("O ar está separado em {0:.0f} % da corda. Perto da perda e depois dela, o XFOIL costuma dar CL a mais e estes "
                                "valores são só aproximados.").format(100 * s))
        if r["ramped"]:
            notes.append(_t("Este ponto só convergiu com aproximação gradual do ângulo."))
        cs = sonic_cp(r["mach"])
        if cs is not None and r["cpmin"] < cs:
            notes.append(_t("Há escoamento supersónico local (Cp abaixo do valor crítico). Se for extenso, o resultado deixa de ser fiável."))
        self._note(" ".join(notes))
        visc = r["viscous"]
        S = lambda k, f: self.out[k].set(f.format(r[k]) if k in r and r[k] is not None else "–")
        S("alpha", "{:.3f}°"), S("cl", "{:.4f}"), S("cm", "{:.4f}"), S("cpmin", "{:.3f}")
        for k, f in (("cd", "{:.5f}"), ("cdp", "{:.5f}"), ("xtr_top", "{:.3f}"), ("xtr_bot", "{:.3f}")):
            S(k, f) if visc else self.out[k].set("–")
        self.out["cdf"].set(f"{r['cd'] - r['cdp']:.5f}" if visc else "–")
        self.out["ld"].set(f"{r['cl'] / r['cd']:.1f}" if visc and r["cd"] > 0 else "–")
        self.out["hinge_m"].setVisible(r.get("hinge_m") is not None)
        S("hinge_m", "{:.6f}")
        if r.get("probes"):
            u, w, q, cp = r["probes"][0]
            self.probe_lb.setText(f"u/V = {u:.4f}    v/V = {w:.4f}    |q|/V = {q:.4f}    Cp = {cp:.4f}")
        else:
            self.probe_lb.setText("")
        self._buttons()
        self.jres = None
        self.draw()
        self.run_jf()

    # -- JavaFoil ------------------------------------------------------------
    def _jf_toggle(self, on):
        if on and not self.win.need_jf():
            self.jf_c.setChecked(False)
            return
        self.win.st.setValue("compare_jf", "1" if on else "")
        self.jres = None
        self.jf_lb.setVisible(on)
        self.jf_lb.setText("")
        self.draw()
        self.run_jf()

    def run_jf(self):
        if self.jtask:
            self.jtask.cancel()
            self.jtask = None
        if not self.jf_c.isChecked() or not self.res:
            return
        c, a = self.cond, self.res["alpha"]
        o = replace(self.win.jf_options(), surface=0, aspect=0, sweep=0.0)      # o XFOIL só calcula o perfil isolado
        els, m = self.win.jf_elements("active"), self.res["mach"]
        re_ = self.res["re"]
        xt = [max(0., v) for v in (c.xtr_top, c.xtr_bot)]

        def work(job, _):
            j = self.win.jf
            r = dict(cp=j.velocity(els, o, m, a, a, 1, 1, job)["elements"][0])
            r["pol"] = {k: float(v[0]) for k, v in j.polar(els, o, m, [re_], a, a, 1, *xt, job=job)[0].items()}
            if c.viscous:
                r["bl"] = j.boundary(els, o, m, a, re_, *xt, job=job)[0]
            return r

        def done(r):
            if self.jtask is not t:
                return
            self.jtask, self.jres = None, r
            p = r["pol"]
            self.jf_lb.setText(f"JavaFoil:   CL {p['cl']:.3f}" + (f"     CD {p['cd']:.5f}     CL/CD {p['cl'] / p['cd']:.1f}" if c.viscous and p["cd"] > 0 else "") +
                               f"     CM {p['cm']:.3f}" + (_t("     Transição sup. {0:.3f}, inf. {1:.3f}").format(p['xtr_top'], p['xtr_bot']) if c.viscous else ""))
            self.draw()

        def fail(m_):
            if self.jtask is t:
                self.jtask = None
                self.jf_lb.setText(m_)

        t = self.jtask = Task(work, done, fail)

    def draw(self):
        r = self.res
        if not r:
            self.cp.set_data([], empty=_t("Carrega em Calcular para ver a pressão"))
            return
        x, cp = r["cp"][:, 0], r["cp"][:, 2]
        i = int(np.argmin(x))
        ser = [dict(name=_t("Extradorso"), x=x[:i + 1], y=cp[:i + 1], slot=0), dict(name=_t("Intradorso"), x=x[i:], y=cp[i:], slot=1)]
        if r.get("cp_inv") is not None:
            ser.append(dict(name=_t("Invíscido"), x=r["cp_inv"][:, 0], y=r["cp_inv"][:, 2], slot="muted", dash=1, width=1.2))
        if self.jres:
            v = self.jres["cp"]
            n = int(np.argmin(v[:, 0]))
            ser += [dict(name=_t("JavaFoil, extradorso"), x=v[:n + 1, 0], y=v[:n + 1, 2], slot=0, dash=1, width=1.6),
                    dict(name=_t("JavaFoil, intradorso"), x=v[n:, 0], y=v[n:, 2], slot=1, dash=1, width=1.6)]
        for k, p in enumerate(self.pins):
            ser.append(dict(name=p["label"], x=p["cp"][:, 0], y=p["cp"][:, 2], slot=2 + k % 6, width=1.5))
        if self.ref is not None:
            ser.append(dict(name=_t("Referência"), x=self.ref[:, 0], y=self.ref[:, 1], slot="ink", symbol=6, noline=True))
        cs = sonic_cp(r["mach"])
        lo = min(s["y"].min() for s in ser)
        self.cp.set_data(ser, hlines=[(cs, _t("Cp crítico {0:.2f}").format(cs))] if cs is not None and cs > 1.6 * lo else [])
        xy = r["cp"][:, :2]
        b = [dict(name=_t("Perfil"), x=xy[:, 0], y=xy[:, 1], slot=0, fill=True, hover=False)]
        if r["viscous"]:
            n = len(xy)
            t = np.gradient(xy, axis=0)
            t /= np.hypot(*t.T)[:, None]
            nrm = np.stack([t[:, 1], -t[:, 0]], 1)
            ds = r["bl"][:n, 4]
            e = xy + nrm * ds[:, None]
            b.append(dict(name=_t("Corpo efetivo (δ*)"), x=e[:, 0], y=e[:, 1], slot=1, width=1.5,
                          extra=[f"δ* = {v:.5f}" for v in ds]))
        b.append(alpha_line(xy[i], r["alpha"]))
        turn = self.win.turn                                  # mesma escolha do Escoamento: inclina-se o perfil ou o vento
        if turn:
            for s in b:
                s["x"], s["y"] = rotate(np.stack([s["x"], s["y"]], 1), -r["alpha"], (.25, 0.)).T
        self.body.set_labels(_t("x, ao longo do vento") if turn else "x/c", "y" if turn else "y/c")
        self.body.set_data(b)
        self.draw_bl()

    def _bl_data(self, r, k):
        """[(x, y) extradorso, (x, y) intradorso]"""
        if k in ("DS", "TH"):
            n = len(r["cp"])
            j = {"DS": 4, "TH": 5}[k]
            t = r["bl"]
            ue = t[:n, 3]
            i = int(np.argmax(ue < 0)) if (ue < 0).any() else int(np.argmin(t[:n, 1]))
            w = t[n:]
            top = np.vstack([t[:i][::-1], w]) if self.wake.isChecked() else t[:i][::-1]
            bot = np.vstack([t[i:n], w]) if self.wake.isChecked() else t[i:n]
            return [(top[:, 1], top[:, j]), (bot[:, 1], bot[:, j])]
        secs = r.get("vplo", {}).get(k, [])[:2]
        out = []
        for s in secs:
            has_wake = s[-1, 0] > r["cp"][:, 0].max() + .3
            if has_wake and not self.wake.isChecked():
                s = s[:len(s) - (len(r["bl"]) - len(r["cp"]))]
            if len(s):
                out.append((s[:, 0], s[:, 1]))
        return out

    def draw_bl(self):
        k = self.bl_kind.currentData()
        _, title, yl = next(b for b in BL_PLOTS if b[0] == k)
        self.bl.set_labels("x/c", yl, title)
        r = self.res
        if not r or not r["viscous"]:
            self.bl.setLogMode(y=False)
            return self.bl.set_data([], empty=_t("A camada limite só existe no modo viscoso") if r else "")
        ser, hl = [], []
        for (x, y), n, sl in zip(self._bl_data(r, k), (_t("Extradorso"), _t("Intradorso")), (0, 1)):
            if self.logy.isChecked():
                y = np.log10(np.where(y > 0, y, np.nan))
            ser.append(dict(name=n, x=x, y=y, slot=sl))
        jk = {"DS": "d1", "TH": "d2", "CF": "cf", "H": "h12", "UE": "v", "RT": "re2"}.get(k)
        if jk and self.jres and "bl" in self.jres:
            b = self.jres["bl"]
            i = int(np.argmin(b["v"][3:-3])) + 3
            for sl, n, a, z in ((0, _t("JavaFoil, extradorso"), 1, i), (1, _t("JavaFoil, intradorso"), i + 1, len(b["x"]) - 1)):
                y = b[jk][a:z].copy()
                if k == "H":
                    y[y <= 0] = np.nan
                if self.logy.isChecked():
                    y = np.log10(np.where(y > 0, y, np.nan))
                ser.append(dict(name=n, x=b["x"][a:z], y=y, slot=sl, dash=1, width=1.6))
        for p_i, p in enumerate(self.pins):
            if p["viscous"]:
                for (x, y), side, dash in zip(self._bl_data(p, k), (_t("sup."), _t("inf.")), (0, 1)):
                    if self.logy.isChecked():
                        y = np.log10(np.where(y > 0, y, np.nan))
                    ser.append(dict(name=f"{p['label']} {side}", x=x, y=y, slot=2 + p_i % 6, dash=dash, width=1.3))
        if self.logy.isChecked():
            self.bl.set_labels("x/c", f"log₁₀ {yl}")
        elif k == "N":
            hl = [(self.cond.ncrit, f"Ncrit {self.cond.ncrit:g}")]
        elif k == "CF":
            hl = [(0, "")]
        self.bl.set_data(ser, hlines=hl)

    def pin(self):
        if len(self.pins) >= 6:
            return self.win.warn(_t("Já há 6 curvas fixadas. Limpa-as para fixar outras."))
        self.pins.append(self.res)
        self._buttons()
        self.draw()

    def unpin(self):
        self.pins = []
        self.ref = None
        self._buttons()
        self.draw()

    def load_ref(self):
        p, _ = QFileDialog.getOpenFileName(self, _t("Cp de referência (x, Cp)"), "", _t("Texto (*.txt *.dat *.csv *.cp);;Todos (*)"))
        if not p:
            return
        rows = []
        with open(p, encoding="latin-1") as f:
            for l in f:
                v = E._floats(l)
                if v and len(v) >= 2:
                    rows.append((v[0], v[2] if len(v) >= 3 else v[1]))
        if len(rows) < 2:
            return self.win.warn(_t("O ficheiro precisa de duas colunas de números: x/c e Cp."))
        self.ref = np.array(rows)
        self.unpin_b.setEnabled(True)
        self.draw()

    def probe(self):
        self.px.interpretText(), self.py.interpretText()
        self.run(probes=[(self.px.value(), self.py.value())])

    def table(self):
        r = self.res
        heads, rows = ["x/c", "y/c", "Cp"], r["cp"]
        fm = ["{:.5f}"] * 3
        if r["viscous"]:
            n = len(rows)
            heads += ["Ue/V", "δ*", "θ", "Cf", "H"]
            rows = np.hstack([rows, r["bl"][:n, 3:8]])
            fm += ["{:.5f}", "{:.6f}", "{:.6f}", "{:.6f}", "{:.3f}"]
        TableDialog(self, r["label"], heads, rows, fm).exec()


# ==========================================================================
# Polares
# ==========================================================================

AXES = [("alpha", "cl", "α (°)", "CL"), ("cd", "cl", "CD", "CL"), ("alpha", "cm", "α (°)", "CM"),
        ("alpha", "ld", "α (°)", "CL/CD"), ("cl", "ld", "CL", "CL/CD"), ("alpha", "cd", "α (°)", "CD"),
        ("cl", "pf", "CL", "CL^1.5/CD"), ("xtr_top", "cl", _t("Transição extradorso (x/c)"), "CL"),
        ("xtr_bot", "cl", _t("Transição intradorso (x/c)"), "CL"), ("alpha", "cpmin", "α (°)", _t("Cp mínimo")),
        ("alpha", "chinge", "α (°)", _t("Momento de charneira")), ("cl", "cdp", "CL", _t("CD pressão"))]


def polar_col(p, k):
    c = p["cols"]
    if k in c:
        return np.asarray(c[k], float)
    cl, cd = np.asarray(c.get("cl", []), float), np.asarray(c.get("cd", []), float)
    if k in ("ld", "pf") and len(cd) and len(cd) == len(cl):
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(cd > 0, cl / cd if k == "ld" else np.where(cl > 0, np.abs(cl) ** 1.5, np.nan) / cd, np.nan)
    return None


def polar_text(p):
    """Mesmo formato que o PWRT do XFOIL, para o PGET e o PPLOT o lerem."""
    h, c = p["head"], p["cols"]
    ty = {1: (1, 1), 2: (2, 2), 3: (3, 1)}[int(h.get("type", 1))]
    rl = {1: "Reynolds number fixed       ", 2: "Reynolds number ~ 1/sqrt(CL)", 3: "Reynolds number ~ 1/CL      "}[ty[0]]
    ml = {1: "Mach number fixed      ", 2: "Mach number ~ 1/sqrt(CL)"}[ty[1]]
    ex = [(k, n) for k, n in (("cpmin", "Cpmin"), ("xcpmin", "XCpmin"), ("chinge", "Chinge")) if k in c]
    out = ["  ", _t("       JavaFoil      no formato do XFOIL") if p.get("jf") else "       XFOIL         Version 6.99", "  ", f" Calculated polar for: {p['name'][:48]:<48}", "  ",
           f" {ty[0]} {ty[1]} {rl}  {ml}", "  ",
           f" xtrf ={h.get('xtr_top', 1):8.3f} (top)    {h.get('xtr_bot', 1):8.3f} (bottom)  ",
           f" Mach ={h.get('mach', 0):8.3f}     Re ={h.get('re', 0) / 1e6:10.3f} e 6     Ncrit ={h.get('ncrit', 9):8.3f}", "  ",
           "  alpha     CL        CD       CDp       CM   " + "".join(f"{n:>9}" for _, n in ex) + "  Top Xtr  Bot Xtr",
           " ------ -------- --------- --------- --------" + " --------" * len(ex) + " -------- --------"]
    for i in range(len(c["alpha"])):
        g = lambda k: float(c[k][i]) if k in c else 0.0
        out.append(f"{g('alpha'):7.3f} {g('cl'):8.4f} {g('cd'):9.5f} {g('cdp'):9.5f} {g('cm'):8.4f}" +
                   "".join(f" {g(k):8.{5 if k == 'chinge' else 4}f}" for k, _ in ex) + f" {g('xtr_top'):8.4f} {g('xtr_bot'):8.4f}")
    return "\n".join(out) + "\n"


class PolarPage(QWidget):
    HEADS = ["Polar", "Re", "Ncrit", _t("CL máx (α)"), _t("CL/CD máx (α)"), _t("CL mín (α)"), _t("CL/CD mín (α)"),
             _t("CD mín"), "α CL=0", "dCL/dα", _t("Pontos")]
    DOWN = 5, 6     # colunas da força para baixo

    def __init__(self, win):
        super().__init__()
        self.win, self.polars, self.tasks, self.live, self._seq = win, [], [], {}, 0
        self.eng = QComboBox()
        for t, v in ((_t("XFOIL, perfil ativo"), "x"), (_t("XFOIL e JavaFoil, perfil ativo"), "xj"), (_t("JavaFoil, montagem completa"), "a"),
                     (_t("JavaFoil, seleção dentro da montagem"), "s")):
            self.eng.addItem(t, v)
        self.eng.setToolTip(_t("O XFOIL calcula um perfil isolado. Para vários perfis, solo e asa finita usa-se o JavaFoil.\n"
                               "Na seleção, o escoamento inclui todos os perfis mas os coeficientes só somam os selecionados na Montagem."))
        self.var = QComboBox()
        self.var.addItem("α (°)", "ALFA")
        self.var.addItem("CL", "CL")
        self.var.currentIndexChanged.connect(self._var)
        self.a0, self.a1, self.da = Num(-6, -40, 40, 1, 3), Num(16, -40, 40, 1, 3), Num(.5, .01, 10, .1, 3)
        for w in (self.a0, self.a1, self.da):
            w.setFixedWidth(76)
        self.res_f = Field("", lambda t: [] if not t.strip() else re_list(t),
                           _t("Vazio usa o Re das Condições. Para uma família, separa por espaços: 100k 200k 500k"))
        self.res_f.setPlaceholderText(_t("o das Condições, ou p. ex. 100k 200k 500k"))
        self.res_f.setMinimumWidth(230)
        self.retry = QCheckBox(_t("Repetir pontos falhados"))
        self.retry.setChecked(True)
        self.retry.setToolTip(_t("Volta a tentar cada ponto não convergido a partir do vizinho mais próximo, com passos de um quarto"))
        self.go = button(_t("Calcular polar"), self.run, True)
        self.stop = button(_t("Cancelar"), self.cancel)
        self.bar = QProgressBar()
        self.bar.setFixedHeight(6)
        self.bar.setTextVisible(False)
        self.msg = QLabel()
        self.msg.setObjectName("warn")
        self.msg.setWordWrap(True)
        self.msg.hide()

        self.plots, self.axis = [], []
        grid = QGridLayout()
        grid.setSpacing(8)
        for i in range(4):
            pl = Plot(legend=i == 0)
            cb = QComboBox()
            for a in AXES:
                cb.addItem(f"{a[3].split(' (')[0]}  vs  {a[2].split(' (')[0]}")
            cb.setCurrentIndex(i)
            cb.currentIndexChanged.connect(self.draw)
            cell = QVBoxLayout()
            cell.setSpacing(2)
            cell.addWidget(cb)
            cell.addWidget(pl, 1)
            grid.addLayout(cell, i // 2, i % 2)
            self.plots.append(pl)
            self.axis.append(cb)
        gw = QWidget()
        gw.setLayout(grid)
        grid.setContentsMargins(0, 0, 0, 0)

        self.t = QTableWidget(0, len(self.HEADS))
        self.t.setHorizontalHeaderLabels(self.HEADS)
        for j, tip in zip(self.DOWN, (_t("Força para baixo máxima: o CL mais negativo da polar, e o seu ângulo"),
                                      _t("Melhor relação entre força para baixo e resistência, e o seu ângulo"))):
            self.t.horizontalHeaderItem(j).setText(_t("Força para baixo\n") + self.HEADS[j])
            self.t.horizontalHeaderItem(j).setToolTip(tip)
        self.t.verticalHeader().hide()
        self.t.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.t.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.t.setIconSize(QSize(30, 14))
        self.t.itemChanged.connect(self._item)
        self.t.itemDoubleClicked.connect(lambda *_: self.points())
        self.empty = muted(_t("Ainda não há polares. Define o intervalo em cima e carrega em Calcular polar."))
        bw = QWidget()
        bl = QVBoxLayout(bw)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.addWidget(self.empty)
        bl.addWidget(self.t, 1)
        self.sel_btns = [button(_t("Ver pontos…"), self.points), button(_t("Mudar nome…"), self.rename),
                         button(_t("Usar esta geometria"), self.use_airfoil, tip=_t("Repõe a geometria e as condições desta polar")),
                         button(_t("Exportar…"), self.export), button(_t("Apagar"), self.delete)]
        bl.addLayout(hrow(*self.sel_btns, 16, button(_t("Importar polar…"), self.import_)))
        self.t.itemSelectionChanged.connect(self._sel)
        sp = QSplitter(Qt.Vertical)
        sp.addWidget(gw)
        sp.addWidget(bw)
        sp.setSizes([560, 190])
        lay = QVBoxLayout(self)
        lay.addLayout(hrow(QLabel(_t("Calcular com")), self.eng, 12, self.go, self.stop, self.retry))
        lay.addLayout(hrow(QLabel(_t("Varrer")), self.var, QLabel(_t("de")), self.a0, QLabel(_t("a")), self.a1, QLabel(_t("passo")), self.da,
                           12, QLabel("Re"), self.res_f))
        lay.addWidget(self.bar)
        lay.addWidget(self.msg)
        lay.addWidget(sp, 1)
        self._busy()
        self.refresh()

    def _var(self):
        cl = self.var.currentData() == "CL"
        for w, v in zip((self.a0, self.a1, self.da), (0, 1.2, .05) if cl else (-6, 16, .5)):
            w.setValue(v)

    def _busy(self):
        b = bool(self.tasks)
        self.stop.setEnabled(b)
        self.go.setEnabled(not b)
        self.bar.setVisible(b)

    def _note(self, t):
        self.msg.setText(t)
        self.msg.setVisible(bool(t))

    def _slot(self):
        used = {p["slot"] for p in self.polars} | {l["slot"] for l in self.live.values()} | {x for t in self.tasks for x in getattr(t, "slots", ())}
        return next(i for i in range(10 ** 6) if i not in used)

    def run(self):
        c0 = self.win.conditions()
        if c0 is None or not self.win.design_ok or self.tasks:
            return
        res = self.res_f.value()
        if res is None:
            return self._note(_t("Não percebi a lista de Re. Exemplo: 100k 200k 500k"))
        if not c0.viscous:
            res = [c0.re]
        for w in (self.a0, self.a1, self.da):
            w.interpretText()
        a0, a1, da, var, retry = self.a0.value(), self.a1.value(), self.da.value(), self.var.currentData(), self.retry.isChecked()
        if a0 == a1:
            return self._note(_t("O início e o fim do intervalo são iguais."))
        eng = self.eng.currentData()
        if eng != "x":
            if not self.win.need_jf():
                return
            if var == "CL":
                return self._note(_t("O JavaFoil só varre o ângulo α. Muda «Varrer» para α ou calcula só com o XFOIL."))
        if eng in ("a", "s"):
            return self._run_jf(eng, c0, res or [c0.re], a0, a1, da)
        k = self.win.els[self.win.active].scale
        self._note("")
        self.fails = []
        d = self.win.xfoil_design()
        raw = self.win.snapshot()
        ddict = raw.to_dict()
        self.total = len(E.Engine.sweep_values(min(a0, a1), max(a0, a1), da)) * len(res or [1])
        self.bar.setRange(0, self.total)
        self.bar.setValue(0)
        for re_ in res or [c0.re]:
            c = E.Conditions(**{**E.asdict(c0), "re": re_ * k})      # Re da corda deste perfil
            self._seq += 1
            key = self._seq
            name = self._foil_name(raw)
            self.live[key] = dict(name=name + ", XFOIL", slot=self._slot(), visible=True, cols={}, n=0,
                                  head=dict(name=name, re=c.re if c.viscous else 0, mach=c.mach, ncrit=c.ncrit, type=c.type,
                                            xtr_top=c.xtr_top, xtr_bot=c.xtr_bot), design=ddict, place=self._place(),
                                  cond=E.asdict(E.Conditions(**{**E.asdict(c), "re": re_})), missing=[])
            self._start(key, d, c, a0, a1, da, var, retry)
        if eng == "xj":
            if c0.type != 1:
                self._note(_t("O JavaFoil usa Re e Mach fixos, mas o XFOIL está a variá-los com o CL (tipo escolhido nas Condições). As "
                              "curvas dos dois não são para as mesmas condições."))
            self._run_jf(eng, c0, res or [c0.re], a0, a1, da, [self.live[q]["slot"] for q in sorted(self.live)], k)
        self._busy()

    def _place(self):
        """Espelho, rotação e corda do perfil ativo: com a forma, dizem de que caso é a polar."""
        e = self.win.els[self.win.active]
        return [bool(e.flip), float(e.rot), float(e.scale)]

    def _foil_name(self, d):
        inv = d.ops.count(INVERT)
        mods = len(d.ops) - inv
        return d.source.name + (_t(" invertido") if (inv + self.win.els[self.win.active].flip) % 2 else "") + (f" +{mods} mod." if mods else "")

    def _run_jf(self, eng, c, res, a0, a1, da, slots=None, k=1.0):
        """Polares do JavaFoil: do perfil ativo (para comparar), da montagem ou dos perfis selecionados dentro dela."""
        w, o = self.win, self.win.jf_options()
        if eng == "xj":
            els, sel = w.jf_elements("active"), None
            o = replace(o, surface=0)
            name = self._foil_name(w.snapshot())
        else:
            if o.surface == 2:
                return self._note(_t("O modo de água do JavaFoil 2.25 dá velocidades impossíveis, por isso não faço polares com ele. O efeito da "
                                     "água está no separador Escoamento."))
            if not w.check_assembly():
                return
            els, idx = w.jf_elements(), [i for i, _ in w.placed()]
            hit = ""
            if o.surface:                                      # inclinar aproxima uma ponta do chão: só servem os ângulos em que não lhe toca
                al = E.Engine.sweep_values(min(a0, a1), max(a0, a1), da)
                ok = [a for a in al if A.clearance([e.xy for e in els], 1, a, o.pivot) > 0]
                if not ok:
                    return self._note(_t("Em nenhum destes ângulos a montagem fica acima do chão. Sobe-a no separador Montagem."))
                if len(ok) < len(al):
                    hit = _t("Só calculo de {0:g} a {1:g}°: fora desse intervalo, a montagem inclinada bate no chão.").format(ok[0], ok[-1])
                a0, a1 = ok[0], ok[-1]
            sel = None
            name = _t("Montagem: ") + " + ".join(e.name for e in els) if len(els) > 1 else els[0].name
            if eng == "s":
                sel = [idx.index(i) for i in w.p_asm.sel() if i in idx]
                if not sel:
                    return self._note(_t("Seleciona na Montagem os perfis a contar nos coeficientes."))
                name = _t("Na montagem: ") + " + ".join(els[i].name for i in sel)
            name += _t(", com solo") if o.surface else ""
            self._note(hit)
            self.fails = []
            self.total = len(res)
            self.bar.setRange(0, 0)
        if o.aspect:
            name += f", Λ = {o.aspect}"
        els_d = None if eng == "xj" else [e.to_dict() for e in w.els]
        ddict, cond = w.snapshot().to_dict() if eng == "xj" else None, E.asdict(c)
        xt = [max(0., v) for v in (c.xtr_top, c.xtr_bot)]
        who = dict(place=self._place()) if eng == "xj" else {}
        slots = slots or [self._slot_after(i) for i in range(len(res))]

        def end():
            self.tasks.remove(t)
            if not self.tasks and self.fails:
                self._note("  ".join(self.fails))
            self._busy()
            self.refresh()

        def done(r):
            for re_, cols, sl in zip(res, r, slots):
                self.polars.append(dict(name=name + ", JavaFoil", slot=sl, visible=True, missing=[], jf=True, design=ddict, els=els_d, **who,
                                        jfo=[o.stall, o.transition, o.rough, o.aspect, o.sweep], part=sel is not None,
                                        surface=o.surface, pivot=list(o.pivot), cond={**cond, "re": re_},
                                        cols={q: [float(x) for x in v] for q, v in cols.items()},
                                        head=dict(name=name, re=re_ * k, mach=c.mach, type=1, xtr_top=c.xtr_top, xtr_bot=c.xtr_bot,
                                                  model=_t("Perda: {0}. Transição: {1}. Acabamento: {2}.").format(J.STALL[o.stall], J.TRANSITION[o.transition], J.ROUGH[o.rough].lower()))))
            self.win.dirty = True
            end()

        def fail(m):
            if m:
                self.fails.append(m)
            end()

        lo, hi = min(a0, a1), max(a0, a1)
        t = Task(lambda job, _: w.jf.polar(els, o, c.mach, [r * k for r in res], lo, hi, da, *xt, sel=sel, job=job), done, fail)
        t.slots = slots
        self.tasks.append(t)
        self._busy()

    def _slot_after(self, i):
        used = {p["slot"] for p in self.polars}
        return [q for q in range(len(used) + i + 1) if q not in used][i]

    def _start(self, key, d, c, a0, a1, da, var, retry):
        def work(job, prog):
            return self.win.engine.polar(d, c, a0, a1, da, var, retry, lambda pts, n: prog((pts, n)), job)

        def progress(x):
            pts, _ = x
            if key in self.live and pts:
                ks = sorted(pts)
                self.live[key]["cols"] = {n: [pts[k][n] for k in ks] for n in pts[ks[0]]}
                self.live[key]["n"] = len(pts)
                self.bar.setValue(sum(l["n"] for l in self.live.values()))
                self.draw()

        def finish(cols, missing):
            p = self.live.pop(key)
            p.pop("n")
            if cols and len(cols.get("alpha", [])):
                p["cols"] = {k: [float(x) for x in v] for k, v in cols.items()}
                p["missing"] = missing
                self.polars.append(p)
                self.win.dirty = True
                if missing:
                    un = "°" if var == "ALFA" else ""
                    self.fails.append(f"Re {fmt_re(c.re)}: " + ", ".join(f"{m:g}{un}" for m in missing[:12]) +
                                      (_t(" e mais {0}").format(len(missing) - 12) if len(missing) > 12 else ""))
            else:
                self.fails.append(_t("Re {0}: nenhum ponto convergiu").format(fmt_re(c.re)))
            self.tasks.remove(t)
            if not self.tasks and self.fails:
                self._note(self.win.tilt_note() + _t("Pontos sem convergência, que ficaram fora da polar (habitual na perda). ") + ";  ".join(self.fails) + ".")
            self._busy()
            self.refresh()

        def done(r):
            finish(r[1], r[2])

        def fail(m):
            if m:
                self.fails.append(m)
            finish(self.live[key]["cols"], [])        # cancelada: guarda o que já foi calculado

        t = Task(work, done, fail, progress)
        self.tasks.append(t)

    def cancel(self):
        for t in self.tasks:
            t.cancel()

    # -- tabela ------------------------------------------------------------
    def refresh(self):
        self.polars.sort(key=self._order)
        self.t.blockSignals(True)
        self.t.setRowCount(len(self.polars))
        for i, p in enumerate(self.polars):
            s = E.polar_summary({k: np.asarray(v, float) for k, v in p["cols"].items()})
            pm = self._swatch(p)
            it = QTableWidgetItem(QIcon(pm), self.label(p))
            it.setToolTip(self.label(p) + ("\n" + p["head"]["model"] if p["head"].get("model") else ""))
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Checked if p["visible"] else Qt.Unchecked)
            self.t.setItem(i, 0, it)
            F = lambda k, f: f.format(s[k]) if k in s else "–"
            re_ = p["head"].get("re", 0)
            at = lambda t, k: f"{t} ({s[k]:.2f}°)" if k in s else t
            typ = {2: "/√CL", 3: "/CL"}.get(p["head"].get("type"), "")
            clm = F("clmax", "{:.4f}")
            if s.get("clmax_edge"):
                clm = "≥ " + clm
            cln = F("clmin", "{:.4f}")
            if s.get("clmin_edge"):
                cln = "≤ " + cln
            vals = [fmt_re(re_) + typ if re_ else _t("invíscido"), "–" if p.get("jf") else f"{p['head'].get('ncrit', 9):g}",
                    at(clm, "a_clmax"), at(F("ldmax", "{:.1f}"), "a_ldmax"),
                    at(cln, "a_clmin"), at(F("ldmin", "{:.1f}"), "a_ldmin"), F("cdmin", "{:.5f}"), F("alpha0", "{:.2f}°"),
                    F("cla", "{:.4f}/°"), str(len(p["cols"]["alpha"])) + (_t(" (faltam {0})").format(len(p['missing'])) if p["missing"] else "")]
            for j, v in enumerate(vals, 1):
                c = QTableWidgetItem(v)
                c.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                if j == 3 and s.get("clmax_edge"):
                    c.setToolTip(_t("O máximo está no fim do intervalo varrido: o CL máximo real pode ser maior"))
                if j == self.DOWN[0] and s.get("clmin_edge"):
                    c.setToolTip(_t("O mínimo está no fim do intervalo varrido: a força para baixo máxima real pode ser maior"))
                self.t.setItem(i, j, c)
        self.t.blockSignals(False)
        self.empty.setVisible(not self.polars)
        self.t.setVisible(bool(self.polars))
        self._sel()
        self.draw()

    @staticmethod
    def _base(p):
        return p["name"].removesuffix(", JavaFoil").removesuffix(", XFOIL")

    @classmethod
    def label(cls, p):
        """Nome com o motor à frente; numa polar importada só se sabe o motor se o ficheiro o disser."""
        own = p.get("design") or p.get("els") or p["name"].endswith(", XFOIL")
        return ("JavaFoil: " if p.get("jf") else "XFOIL: " if own else "") + cls._base(p)

    @classmethod
    def _order(cls, p):
        """O mesmo perfil junto, por Re, com o XFOIL antes do JavaFoil."""
        return cls._base(p), p["head"].get("re", 0), bool(p.get("jf"))

    def _swatch(self, p):
        """O traço da polar na tabela, igual ao dos gráficos: cheio no XFOIL, tracejado no JavaFoil."""
        pm = QPixmap(30, 14)
        pm.fill(Qt.transparent)
        q = QPainter(pm)
        pen = QPen(self.plots[0].color(p["slot"]), 3)
        pen.setCapStyle(Qt.FlatCap)
        if p.get("jf"):
            pen.setDashPattern([2.4, 1.4])
        q.setPen(pen)
        q.drawLine(0, 7, 30, 7)
        q.end()
        return pm

    def _item(self, it):
        if it.column() == 0:
            self.polars[it.row()]["visible"] = it.checkState() == Qt.Checked
            self.draw()

    def sel(self):
        return sorted({i.row() for i in self.t.selectedIndexes()})

    def _sel(self):
        n = len(self.sel())
        for b, need in zip(self.sel_btns, (n == 1, n == 1, n == 1, n > 0, n > 0)):
            b.setEnabled(need)
        self.sel_btns[2].setEnabled(n == 1 and bool(self.polars[self.sel()[0]].get("design") or self.polars[self.sel()[0]].get("els")))

    def draw(self):
        ps = sorted((p for p in self.polars + list(self.live.values()) if p["visible"]), key=self._order)
        for pl, cb in zip(self.plots, self.axis):
            xk, yk, xl, yl = AXES[cb.currentIndex()]
            pl.set_labels(xl, yl)
            ser = []
            for p in ps:
                x, y = polar_col(p, xk), polar_col(p, yk)
                if x is None or y is None or not np.any(np.isfinite(x) & np.isfinite(y)):
                    continue
                re_ = p["head"].get("re", 0)
                al = polar_col(p, "alpha")
                ser.append(dict(name=self.label(p) + ", " + (f"Re {fmt_re(re_)}" if re_ else _t("invíscido")) +
                                     (f", N {p['head']['ncrit']:g}" if p["head"].get("ncrit", 9) != 9 else ""),
                                x=x, y=y, slot=p["slot"] % 8, dash=p["slot"] // 8 * 2 + bool(p.get("jf")), symbol=4, open=bool(p.get("jf")),
                                extra=None if "alpha" in (xk, yk) or len(al) != len(x) else [f"α = {a:g}°" for a in al]))
            pl.set_data(ser, empty="" if not ps else _t("Esta grandeza não existe nestas polares"))

    # -- ações ---------------------------------------------------------------
    def points(self):
        s = self.sel()
        if len(s) != 1:
            return
        p = self.polars[s[0]]
        names = dict(alpha="α (°)", cl="CL", cd="CD", cdp="CDp", cm="CM", cpmin=_t("Cp mín"), xcpmin=_t("x Cp mín"),
                     chinge=_t("C charneira"), xtr_top=_t("Transição sup."), xtr_bot=_t("Transição inf."))
        ks = [k for k in names if k in p["cols"]]
        rows = list(zip(*[p["cols"][k] for k in ks]))
        fm = ["{:.5f}" if k in ("cd", "cdp", "chinge") else "{:.3f}" if k == "alpha" else "{:.4f}" for k in ks]
        rows = [list(r) + [l] for r, l in zip(rows, polar_col(p, "ld"))]

        def dele(idx):
            for k in p["cols"]:
                p["cols"][k] = [v for i, v in enumerate(p["cols"][k]) if i not in idx]
            self.win.dirty = True

        TableDialog(self, f"{p['name']}, Re {fmt_re(p['head'].get('re', 0))}", [names[k] for k in ks] + ["CL/CD"], rows,
                    fm + ["{:.2f}"], dele).exec()
        if not p["cols"]["alpha"]:
            self.polars.remove(p)
        self.refresh()

    def rename(self):
        p = self.polars[self.sel()[0]]
        n, ok = QInputDialog.getText(self, _t("Mudar nome"), _t("Nome da polar"), text=p["name"])
        if ok and n.strip():
            p["name"] = n.strip()
            self.win.dirty = True
            self.refresh()

    def use_airfoil(self):
        p = self.polars[self.sel()[0]]
        if p.get("els"):
            self.win._push()
            self.win.surface, self.win.pivot = p["surface"], tuple(p["pivot"])
            self.win.set_conditions(E.Conditions(**p["cond"]))
            self.win.add_elements([A.Elem.from_dict(e) for e in p["els"]], replace=True)
            self.win.undo_s.pop()                   # o add_elements também guardou um estado, já a meio da mudança
            return
        self.win.set_design(E.Design.from_dict(p["design"]), E.Conditions(**p["cond"]))

    def delete(self):
        for i in reversed(self.sel()):
            del self.polars[i]
        self.win.dirty = True
        self.refresh()

    def export(self):
        s = [self.polars[i] for i in self.sel()]
        if len(s) == 1:
            safe = re.sub(r'[\\/:*?"<>|]', "_", f"{s[0]['name']} Re{fmt_re(s[0]['head'].get('re', 0))}")
            path, flt = QFileDialog.getSaveFileName(self, _t("Exportar polar"), safe, _t("Polar XFOIL (*.pol *.txt);;CSV (*.csv)"))
            files = [(s[0], path)] if path else []
        else:
            fold = QFileDialog.getExistingDirectory(self, _t("Pasta para as polares"))
            files = []
            for k, p in enumerate(s if fold else []):
                safe = re.sub(r'[\\/:*?"<>|]', "_", f"{p['name']} Re{fmt_re(p['head'].get('re', 0))} N{p['head'].get('ncrit', 9):g}")
                path = os.path.join(fold, safe + ".pol")
                files.append((p, path if not os.path.exists(path) else os.path.join(fold, f"{safe} ({k + 1}).pol")))
        for p, path in files:
            if path.lower().endswith(".csv"):
                ks = list(p["cols"])
                txt = ",".join(ks) + "\n" + "\n".join(",".join(f"{v:g}" for v in r) for r in zip(*p["cols"].values())) + "\n"
            else:
                txt = polar_text(p)
            with open(path, "w", encoding="ascii", errors="replace") as f:
                f.write(txt)
        if files:
            self.win.status(_t("{0} polar(es) exportada(s).").format(len(files)))

    def import_(self):
        ps, _ = QFileDialog.getOpenFileNames(self, _t("Importar polares"), "", _t("Polares (*.pol *.txt *.dat *.plr);;Todos (*)"))
        for path in ps:
            try:
                self.add_file(path)
            except (ValueError, OSError) as ex:
                self.win.warn(f"{os.path.basename(path)}: {ex}")
        self.refresh()

    def add_file(self, path):
        with open(path, encoding="latin-1") as f:
            txt = f.read()
        base = os.path.splitext(os.path.basename(path))[0]
        try:
            h, cols = E.parse_polar(txt)
            if not len(cols.get("alpha", [])):
                raise ValueError(_t("A polar não tem pontos."))
            self.polars.append(dict(name=h.get("name") or base, slot=self._slot(), visible=True, head=h, missing=[],
                                    cols={k: [float(x) for x in v] for k, v in cols.items()}))
            if any(q in txt[:200] for q in ("no formato do XFOIL", "in XFOIL format")):           # exportada daqui, com valores do JavaFoil
                self.polars[-1]["jf"] = True
        except ValueError:
            # Referência no formato do PPLOT: blocos CD-CL, α-CL, α-CM, Xtr-CL separados por 999
            blocks, cur = [], []
            for l in txt.splitlines():
                v = E._floats(l)
                if v and len(v) >= 2:
                    if v[0] == 999.0:
                        blocks.append(np.array(cur).reshape(-1, 2))
                        cur = []
                    else:
                        cur.append(v[:2])
            if len(blocks) < 2 or len(blocks[1]) < 2:
                raise ValueError(_t("Não é uma polar do XFOIL nem um ficheiro de referência do PPLOT."))
            a = blocks[1][np.argsort(blocks[1][:, 0])]
            cols = dict(alpha=a[:, 0].tolist(), cl=a[:, 1].tolist())
            if len(blocks[0]) > 1:
                b = blocks[0][np.argsort(blocks[0][:, 1])]
                # CD medido em função de CL: interpola para os mesmos pontos, sem extrapolar
                cols["cd"] = np.interp(a[:, 1], b[:, 1], b[:, 0], left=np.nan, right=np.nan).tolist()
            if len(blocks) > 2 and len(blocks[2]) > 1:
                b = blocks[2][np.argsort(blocks[2][:, 0])]
                cols["cm"] = np.interp(a[:, 0], b[:, 0], b[:, 1], left=np.nan, right=np.nan).tolist()
            self.polars.append(dict(name=_t("{0} (referência)").format(base), slot=self._slot(), visible=True, head={}, missing=[], cols=cols))
        self.win.dirty = True


# ==========================================================================
# Projeto inverso
# ==========================================================================

def _angles(text):
    """Lista de ângulos separados por espaços; vazia se não houver texto, None se algum não servir."""
    try:
        v = [float(t.replace(",", ".").rstrip("°")) for t in re.split(r"[;\s]+", text.strip()) if t]
    except ValueError:
        return None
    return v if len(v) <= 3 and all(-20 <= a <= 20 for a in v) else None


def _arc(xy):
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
    return s / s[-1]


def _speed_at(q, s):
    """Velocidade da curva q (posição no contorno, velocidade) nas posições s."""
    o = np.argsort(q[:, 0])
    return np.interp(s, q[o, 0], q[o, 1])


class InversePage(QWidget):
    INTRO = {"x": _t("Desenhas a velocidade que queres em todo o perfil e o XFOIL encontra a forma que a produz. Com vários "
                     "ângulos, arrasta a curva de qualquer um: as outras acompanham, porque a forma é a mesma."),
             "m": _t("Só o troço entre as linhas tracejadas muda de forma; o resto do perfil fica igual. É o método do QDES do "
                     "XFOIL, resolvido pela aplicação e conferido no fim pelo XFOIL."),
             "j": _t("Desenhas a velocidade que queres e o JavaFoil aproxima-se dela por iterações, mexendo só na altura dos pontos.")}

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.alphas, self.q0s, self.qs, self.xs, self.k = [], [], [], [], 0      # uma curva por ângulo; k é a última editada
        self.preview, self.seg = None, None
        self.undo_, self._drag, self.task, self.gtask = [], None, None, None
        self.eng = QComboBox()
        self.eng.addItem(_t("XFOIL, perfil todo (MDES)"), "x")
        self.eng.addItem(_t("XFOIL, só um troço (QDES)"), "m")
        self.eng.addItem("JavaFoil (Design)", "j")
        self.eng.setToolTip(_t("Perfil todo: o XFOIL resolve a forma de uma vez e ajusta a curva para o perfil fechar.\n"
                               "Só um troço: o resto do perfil não se mexe.\n"
                               "JavaFoil: aproxima-se por iterações e mexe só na altura dos pontos."))
        self.eng.activated.connect(self._engine)
        self.steps = Num(200, 5, 1000, 25, 0, _t("Iterações do JavaFoil. Quanto mais, mais perto do pretendido."))
        self.relax = Num(.25, .01, 1, .05, 3, _t("Fator de relaxação. Valores altos podem divergir."))
        self.alpha = Num(4, -20, 20, .5, 2, _t("Ângulo a que a velocidade é especificada"), " °")
        self.more = Field("", _angles, _t("Até mais três ângulos, separados por espaços. Por exemplo: 0 8"))
        self.more.setPlaceholderText(_t("ex.: 0 8"))
        self.more.setFixedWidth(90)
        self.more_lb = QLabel(_t("e também a"))
        self.sm = QSlider(Qt.Horizontal, minimum=2, maximum=50, value=12)
        self.sm.setFixedWidth(130)
        self.sm.setToolTip(_t("Largura da zona que se mexe quando arrastas, em % do contorno"))
        self.sm_lb = muted(_t("Zona 12 %"))
        self.sm_lb.setWordWrap(False)
        self.sm.valueChanged.connect(lambda v: self.sm_lb.setText(_t("Zona {0} %").format(v)))
        self.filt = Num(0, 0, 20, 1, 0, _t("Quantas vezes aplicar o filtro de Hanning (FILT) antes de gerar"))
        self.symm = QCheckBox(_t("Forçar simetria"))
        self.symm.setToolTip(_t("Comando SYMM: anula a flecha das alterações"))
        self.side = QComboBox()
        self.side.addItems([_t("Extradorso (cima)"), _t("Intradorso (baixo)")])
        self.side.setToolTip(_t("O lado do perfil onde fica o troço. Num perfil invertido, conta o lado que está em cima"))
        self.sx0 = Num(.2, 0, 1, .05, 3, _t("Início do troço, em x/c"))
        self.sx1 = Num(.7, 0, 1, .05, 3, _t("Fim do troço, em x/c"))
        self.cpxx = QCheckBox(_t("Encaixe suave"))
        self.cpxx.setToolTip(_t("Opção CPXX do QDES: evita um bico na velocidade nas pontas do troço, à custa de afastar mais a curva obtida "
                                "da pedida"))
        for w in (self.sx0, self.sx1):
            w.setFixedWidth(78)
            w.valueChanged.connect(self._segment)
        self.side.currentIndexChanged.connect(self._segment)
        self.plot = Plot("x/c", "|q|/V", _t("Velocidade na superfície: arrasta as curvas para a forma desejada"))
        self.plot.getViewBox().editor = self._on_drag
        self.plot.setCursor(Qt.CrossCursor)
        self.shape = Plot("x/c", "y/c", _t("Perfil resultante"), aspect=True)
        self.info, self.intro = muted(), muted(self.INTRO["x"])
        self.apply_b = button(_t("Aplicar ao perfil"), self.apply)
        sp = QSplitter(Qt.Vertical)
        sp.addWidget(self.plot)
        sp.addWidget(self.shape)
        sp.setSizes([460, 260])
        lay = QVBoxLayout(self)
        lay.addWidget(self.intro)
        lay.addLayout(hrow(QLabel(_t("Motor")), self.eng, 12, QLabel("α"), self.alpha, self.more_lb, self.more, button(_t("Ler velocidade atual"), self.load)))
        self.x_opts, self.j_opts, self.m_opts = QWidget(), QWidget(), QWidget()
        self.x_opts.setLayout(hrow(QLabel(_t("Suavizar")), self.filt, self.symm))
        self.j_opts.setLayout(hrow(QLabel(_t("Iterações")), self.steps, QLabel(_t("Relaxação")), self.relax))
        self.m_opts.setLayout(hrow(QLabel(_t("Troço")), self.side, QLabel(_t("de x/c")), self.sx0, QLabel(_t("a")), self.sx1, self.cpxx))
        for w in (self.x_opts, self.j_opts, self.m_opts):
            w.layout().setContentsMargins(0, 0, 0, 0)
        self.j_opts.hide()
        self.m_opts.hide()
        lay.addWidget(self.m_opts)                       # numa linha só, a janela não cabia em ecrãs de 1440 pontos
        lay.addLayout(hrow(self.x_opts, self.j_opts, 12, self.sm, self.sm_lb,
                           button(_t("Desfazer"), self.undo), button(_t("Repor"), self.reset),
                           button(_t("Gerar perfil"), self.generate, True), self.apply_b))
        lay.addWidget(self.info)
        lay.addWidget(sp, 1)
        self.alpha.valueChanged.connect(self.load)
        self.more.editingFinished.connect(self._more)
        self.stale = True

    # a curva em edição
    q = property(lambda s: s.qs[s.k] if s.qs else None)
    q0 = property(lambda s: s.q0s[s.k] if s.qs else None)
    x = property(lambda s: s.xs[s.k] if s.qs else None)

    @property
    def mode(self):
        return self.eng.currentData()

    def _engine(self):
        if self.mode == "j" and not self.win.need_jf():
            self.eng.setCurrentIndex(0)
        m = self.mode
        for w, k in ((self.x_opts, "x"), (self.j_opts, "j"), (self.m_opts, "m"), (self.more, "x"), (self.more_lb, "x")):
            w.setVisible(m == k)
        self.intro.setText(self.INTRO[m])
        self.load()

    def _more(self):
        if self.more.value() is None:
            return self.info.setText(_t("Escreve até três ângulos entre -20 e 20, separados por espaços. Por exemplo: 0 8"))
        if self._wanted() != self.alphas:
            self.load()

    def _wanted(self):
        a = [self.alpha.value()]
        for b in (self.more.value() or []) if self.mode == "x" else []:
            if b not in a:
                a.append(b)
        return a

    @staticmethod
    def _q(xy, cp):
        """Velocidade com sinal, no formato do XFOIL, a partir do Cp do JavaFoil."""
        v = np.sqrt(np.maximum(1 - cp, 0))
        i = int(np.argmin(v[4:-4])) + 4
        return np.stack([1 - _arc(xy), np.where(np.arange(len(v)) <= i, v, -v)], 1)

    @staticmethod
    def _at(q, xy):
        """x/c de cada ponto da curva q."""
        return np.interp(1 - q[:, 0], _arc(xy), xy[:, 0])

    def shown(self):
        if self.stale:
            self.load()

    def invalidate(self):
        self.stale = True
        if self.win.tabs.currentWidget() is self:
            self.load()

    def load(self, *_):
        if not self.win.design_ok or not self.win.geo:
            return
        self.stale = False
        d, al, xy, mode = self.win.snapshot(), self._wanted(), self.win.geo["xy"], self.mode
        for t in (self.task, self.gtask):
            if t:
                t.cancel()
        self.gtask = None

        def done(qs):
            if self.task is not t:
                return
            self.task, self._drag = None, None
            self.alphas, self.k, self.q0s, self.qs = al, 0, qs, [q.copy() for q in qs]
            self.undo_, self.preview = [], None
            self.xs = [self._at(q, xy) for q in qs]
            self.info.setText("")
            self._segment()

        if mode == "j":
            fn = lambda job, _: [self._q(xy, self.win.jf.inverse(J.Element(_t("Perfil"), xy), None, al[0], job=job)[1])]
        elif mode == "m":
            fn = lambda job, _: [np.stack([1 - _arc(xy), X.speed(xy, al[0])], 1)]
        else:
            fn = lambda job, _: self.win.engine.qspecs(d, al, job)
        t = self.task = Task(fn, done, lambda m: self._fail(m, t))

    def _fail(self, m, t=None):
        if t is not None and self.task is t:
            self.task = None
        if m:
            self.info.setText(m)

    def _segment(self, *_):
        """Limites do troço, em nós do perfil."""
        self.seg = None
        if self.mode == "m" and self.qs:
            try:
                self.seg = X.segment(self.win.geo["xy"], self.q[:, 1], self.side.currentIndex() == 0, self.sx0.value(), self.sx1.value())
                if self.preview is None:
                    self.info.setText("")
            except X.MixedError as e:
                self.info.setText(str(e))
        if self.qs:
            self.draw()

    def draw(self):
        ser, many = [], len(self.qs) > 1
        for i, (a, q0, q, x) in enumerate(zip(self.alphas, self.q0s, self.qs, self.xs)):
            sg = np.sign(q0[:, 1])
            sg[0], sg[-1] = sg[1], sg[-2]          # no bordo de fuga a velocidade pode ser zero
            up, lo, v = sg >= 0, sg < 0, np.abs(q[:, 1])
            ser.append(dict(name="Original", x=x, y=np.abs(q0[:, 1]), slot="muted", dash=1, width=1.2, hover=False, legend=not i))
            if many:
                ser += [dict(name=f"α = {a:g}°", x=x[up], y=v[up], slot=i), dict(name=_t("α = {0:g}°, intradorso").format(a), x=x[lo], y=v[lo], slot=i, dash=2, legend=False)]
            else:
                ser += [dict(name=_t("Extradorso pretendido"), x=x[up], y=v[up], slot=0), dict(name=_t("Intradorso pretendido"), x=x[lo], y=v[lo], slot=1)]
        if self.preview:
            for i, (q, x) in enumerate(zip(self.preview["qs"], self.preview["xs"])):
                ser.append(dict(name=_t("Obtido"), x=x, y=np.abs(q[:, 1]), slot="ink" if many else 2, width=1 if many else 1.5, legend=not i))
        vl = [(float(self.xs[0][n]), "") for n in self.seg] if self.seg else []
        self.plot.set_labels("x/c", "|q|/V", _t("Velocidade na superfície: arrasta as curvas") + (_t(" (extradorso cheio, intradorso ponteado)") if many else _t(" para a forma desejada")))
        self.plot.set_data(ser, vlines=vl, keep_view=self._drag is not None)
        g = self.win.geo["xy"]
        sh = [dict(name=_t("Atual"), x=g[:, 0], y=g[:, 1], slot="muted", dash=1, width=1.2)]
        if self.preview:
            n = self.preview["geo"]["xy"]
            sh.append(dict(name=_t("Novo"), x=n[:, 0], y=n[:, 1], slot=2, fill=True))
        self.shape.set_data(sh)
        self.apply_b.setEnabled(bool(self.preview))

    def _on_drag(self, stage, x0, y0, x, y):
        if not self.qs:
            return
        if stage == "start":
            self._drag = None
            best = []
            for c, (q, xc) in enumerate(zip(self.qs, self.xs)):
                d = np.hypot(xc - x0, (np.abs(q[:, 1]) - y0) / 2)
                if self.seg:
                    d[:self.seg[0]] = d[self.seg[1] + 1:] = np.inf
                i = int(np.argmin(d))
                best.append((d[i], c, i))
            d, c, i = min(best)
            if self.mode == "m" and not self.seg:
                return
            if d > .08:
                return self.win.status(_t("Arrasta dentro do troço, entre as linhas tracejadas.") if self.seg else _t("Começa a arrastar mais perto de uma curva."))
            if self.task:
                if c != self.k:
                    return self.win.status(_t("Espera um instante: as curvas dos outros ângulos ainda estão a ser atualizadas."))
                self.task.cancel()
                self.task = None
            if self.gtask:                            # a forma que está a ser calculada já não é a pedida
                self.gtask.cancel()
                self.gtask = None
                self.info.setText("")
            self.undo_.append(([q.copy() for q in self.qs], self.k))
            self.k = c
            q = self.qs[c]
            s, v = q[:, 0], q[:, 1]
            u = np.clip(np.abs(s - s[i]) / (self.sm.value() / 100 / 2), 0, 1)
            w = np.cos(u * np.pi / 2) ** 2 * (np.sign(v) == np.sign(v[i]))
            if self.seg:                              # nas pontas do troço a velocidade não muda
                a, b = s[self.seg[0]], s[self.seg[1]]
                e = np.clip(np.minimum(a - s, s - b) / (.12 * (a - b)), 0, 1)
                w = w * np.sin(e * np.pi / 2) ** 2
            self._drag = (w * np.sign(v[i]), q.copy())
            self.preview = None
        if self._drag is None:
            return
        w, base = self._drag
        q = base.copy()
        new = base[:, 1] + w * (y - y0)
        # a velocidade não pode mudar de sinal, senão desloca-se o ponto de estagnação
        q[:, 1] = np.where(np.sign(new) == np.sign(base[:, 1]), new, base[:, 1] * 1e-3)
        self.qs[self.k] = q
        self.draw()
        if stage == "end":
            self._drag = None
            if len(self.qs) > 1:
                self._others()

    def _others(self):
        """A curva mudou a um ângulo: o XFOIL diz como ficam as dos outros."""
        d, al, k, q, xy = self.win.snapshot(), list(self.alphas), self.k, self.q.copy(), self.win.geo["xy"]
        symm = self.symm.isChecked()
        self.info.setText(_t("A atualizar as curvas dos outros ângulos…"))

        def done(qs):
            if self.task is not t:
                return
            self.task = None
            for i, n in enumerate(qs):
                if i != k:
                    self.qs[i] = np.stack([self.qs[i][:, 0], _speed_at(n, self.qs[i][:, 0])], 1)
            self.info.setText("")
            self.draw()

        t = self.task = Task(lambda job, _: self.win.engine.qspecs(d, al, job, edit=(al[k], q), symm=symm), done, lambda m: self._fail(m, t))

    def _halt(self):
        for t in (self.task, self.gtask):
            if t:
                t.cancel()
        self.task = self.gtask = self.preview = None
        self.info.setText("")

    def undo(self):
        if self.undo_:
            self._halt()
            self.qs, self.k = self.undo_.pop()
            self.draw()

    def reset(self):
        if self.q0s:
            self._halt()
            self.qs, self.k, self.undo_ = [q.copy() for q in self.q0s], 0, []
            self.draw()

    def generate(self):
        if self.q is None or self.gtask:
            return
        d, xy0, a, q, mode, al = self.win.snapshot(), self.win.geo["xy"], self.alphas[self.k], self.q, self.mode, list(self.alphas)
        w = self.win
        if mode == "m" and not self.seg:
            return self._segment()
        n, rx, seg, smooth = int(self.steps.value()), self.relax.value(), self.seg, self.cpxx.isChecked()
        lims = _t("{0} de {1} a {2}").format((_t("extradorso"), _t("intradorso"))[self.side.currentIndex()], self.sx0.text(), self.sx1.text())
        op = dict(type="inverse", alpha=a, q=q.tolist(), filt=int(self.filt.value()), symm=self.symm.isChecked())
        self.info.setText(_t("A calcular…"))

        def work(job, _):
            if mode == "j":
                xy, cp = w.jf.inverse(J.Element(_t("Perfil"), xy0), None, a, 1 - q[:, 1] ** 2, n, rx, job)
                if not np.isfinite(xy).all() or np.ptp(xy[:, 1]) > 1:
                    raise J.JavaFoilError(_t("O JavaFoil divergiu. Pede uma alteração menor ou baixa a relaxação."))
                o = dict(type="coords", coords=xy.tolist(), label=_t("JavaFoil: projeto inverso (α = {0:g}°)").format(a))
                d.ops = d.ops + [o]
                return w.engine.geometry(d, job), [self._q(xy, cp)], o, xy, ""
            if mode == "m":
                r = X.solve(xy0, a, *seg, q[:, 1], smooth, job=job)
                if r is None:
                    return None
                if X.crossed(r[0]):
                    raise X.MixedError(_t("Com este pedido as duas superfícies cruzavam-se. Pede uma alteração menor."))
                o = dict(type="coords", coords=r[0].tolist(), label=_t("Projeto inverso por troço (α = {0:g}°, {1})").format(a, lims))
                d.ops = d.ops + [o]
                got = w.engine.qspec(d, a, job)
                k = slice(seg[0], seg[1] + 1)
                dq = np.abs(_speed_at(got, 1 - _arc(r[0])[k]) - q[k, 1]).mean()
                return w.engine.geometry(d, job), [got], o, r[0], (_t(" Fora do troço, a forma é a mesma. No troço, a velocidade obtida afasta-se em média {0:.3f} V da pedida, para "
                                                                      "ele encaixar no resto.").format(dq))
            d.ops = d.ops + [op]
            geo = w.engine.geometry(d, job)
            return geo, w.engine.qspecs(d, al, job), op, geo["xy"], ""

        def done(r):
            if self.gtask is not t:
                return
            self.gtask = None
            if r is None:
                return
            geo, qs, o, xy, more = r
            self.preview = dict(geo=geo, qs=qs, xs=[self._at(v, xy) for v in qs], op=o)
            p = geo["params"]
            self.info.setText(_t("Novo perfil: espessura {0:.2f} % em {1:.2f}, flecha {2:.2f} % em {3:.2f}.{4} Ainda não foi aplicado.").format(p['thickness']*100, p['x_thickness'], p['camber']*100, p['x_camber'], more))
            self.draw()

        def fail(m):
            if self.gtask is t:
                self.gtask = None
                self._fail(m)

        t = self.gtask = Task(work, done, fail)

    def apply(self):
        if self.preview:
            self.win.push_op(self.preview["op"])
            self.win.status(_t("Perfil do projeto inverso aplicado. Ctrl+Z desfaz."))


# ==========================================================================
# Consola
# ==========================================================================

ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[()][A-Z0-9]|\x1b[=>78]")


class ConsoleEntry(QLineEdit):
    def __init__(self):
        super().__init__()
        self.hist, self.pos = [], 0

    def keyPressEvent(self, ev):
        if ev.key() in (Qt.Key_Up, Qt.Key_Down) and self.hist:
            self.pos = max(0, min(len(self.hist), self.pos + (-1 if ev.key() == Qt.Key_Up else 1)))
            self.setText(self.hist[self.pos] if self.pos < len(self.hist) else "")
        else:
            super().keyPressEvent(ev)


class ConsolePage(QWidget):
    text = Signal(str)
    ended = Signal(object)

    def __init__(self, win):
        super().__init__()
        self.win, self.pty = win, None
        self.out = QPlainTextEdit(readOnly=True)
        self.out.setObjectName("mono")
        self.out.setMaximumBlockCount(8000)
        self.inp = ConsoleEntry()
        self.inp.setObjectName("mono")
        self.inp.setPlaceholderText(_t("Comando XFOIL. Enter vazio volta ao menu anterior, ? mostra o menu."))
        self.inp.returnPressed.connect(self.enter)
        self.dir_lb = muted()
        self.text.connect(self._append)
        self.ended.connect(self._ended)
        side = QWidget()
        side.setFixedWidth(270)
        s = QVBoxLayout(side)
        s.setContentsMargins(12, 0, 0, 0)
        h = QLabel(_t("Ligação ao resto da aplicação"))
        h.setObjectName("h")
        s.addWidget(h)
        s.addWidget(button(_t("Enviar o perfil atual"), self.send_airfoil, tip=_t("Carrega na consola o perfil que estás a editar")))
        s.addWidget(button(_t("Trazer o perfil da consola"), self.fetch_airfoil, tip=_t("Grava o perfil da consola (SAVE) e usa-o na aplicação")))
        s.addWidget(button(_t("Reiniciar o XFOIL"), self.restart))
        s.addWidget(button(_t("Abrir pasta de trabalho"), self.open_dir))
        s.addSpacing(12)
        h = QLabel(_t("Projeto inverso misto (QDES)"))
        h.setObjectName("h")
        s.addWidget(h)
        s.addWidget(muted(_t("Para alterar só uma parte do perfil, o mais simples é o separador Projeto inverso, motor «XFOIL, só um troço "
                             "(QDES)».\n"
                             "\n"
                             "Também o podes fazer aqui, na janela gráfica original do XFOIL:\n"
                             "\n"
                             "1. Enviar o perfil atual\n"
                             "2. OPER, depois ALFA 4 e Enter vazio\n"
                             "3. QDES\n"
                             "4. MARK e dois cliques na janela gráfica\n"
                             "5. MODI: marca pontos, termina com Done\n"
                             "6. EXEC 3\n"
                             "7. Enter vazio\n"
                             "8. Trazer o perfil da consola")))
        s.addStretch()
        l = QVBoxLayout()
        l.addWidget(self.out, 1)
        l.addLayout(hrow(self.inp, button(_t("Enviar"), self.enter), stretch=False))
        l.addWidget(self.dir_lb)
        lay = QHBoxLayout(self)
        lay.addLayout(l, 1)
        lay.addWidget(side)

    def shown(self):
        if not self.pty:
            self.restart()
        self.inp.setFocus()

    def workdir(self):
        d = os.path.join(os.path.expanduser("~"), "Documents", "Foil Studio")
        os.makedirs(d, exist_ok=True)
        return d

    def restart(self):
        self.close_pty()
        self.out.clear()
        try:
            from winpty import PtyProcess
            wd = self.workdir()
            self.dir_lb.setText(_t("Ficheiros gravados nesta consola: {0}").format(wd))
            pty = self.pty = PtyProcess.spawn([self.win.engine.exe], cwd=wd, dimensions=(50, 130))
        except Exception as ex:
            self.pty = None
            return self._append(_t("Não consegui abrir a consola: {0}\n").format(ex))

        def reader():
            try:
                while True:
                    s = pty.read(4096)
                    if s:
                        self.text.emit(s)
            except (EOFError, OSError):
                pass
            self.ended.emit(pty)

        threading.Thread(target=reader, daemon=True).start()

    def _ended(self, pty):
        if pty is self.pty:
            self.pty = None
            self._append(_t("\n[O XFOIL terminou. Usa «Reiniciar o XFOIL» para começar outra sessão.]\n"))

    def _append(self, s):
        s = re.sub(r"\x1b\[\d*C", " ", s)
        s = ANSI.sub("", s).replace("\r\n", "\n").replace("\r", "")
        c = self.out.textCursor()
        c.movePosition(QTextCursor.End)
        while "\b" in s:
            i = s.index("\b")
            c.insertText(s[:i])
            c.deletePreviousChar()
            s = s[i + 1:]
        c.insertText(s)
        self.out.setTextCursor(c)
        self.out.ensureCursorVisible()

    def send(self, *lines):
        if self.pty:
            for l in lines:
                self.pty.write(l + "\r\n")

    def enter(self):
        t = self.inp.text()
        if not self.pty:
            self.restart()
        if t.strip():
            self.inp.hist.append(t)
        self.inp.pos = len(self.inp.hist)
        self.inp.clear()
        self.send(t)

    def send_airfoil(self):
        if not self.win.geo:
            return
        if not self.pty:
            self.restart()
        E.write_coords(os.path.join(self.workdir(), "_studio.dat"), self.win.geo["xy"], "airfoil")
        self.send("", "", "", "LOAD _studio.dat", f"NAME {E._clean_name(self.win.design.source.name)}")

    def fetch_airfoil(self):
        if not self.pty:
            return self.win.warn(_t("A consola não está a correr."))
        p = os.path.join(self.workdir(), "_console.dat")
        if os.path.exists(p):
            os.remove(p)
        self.send("", "", "", "SAVE _console.dat")

        def check(n=0):
            if os.path.exists(p) and os.path.getsize(p) > 100:
                try:
                    name, xy = E.read_airfoil(p)
                except ValueError:
                    pass
                else:
                    self.win.set_source(E.Source("file", "", name, xy.tolist()))
                    return self.win.status(_t("Perfil «{0}» trazido da consola.").format(name))
            if n < 20:
                QTimer.singleShot(150, lambda: check(n + 1))
            else:
                self.win.warn(_t("A consola não tem um perfil para gravar, ou está à espera de outra resposta."))

        QTimer.singleShot(300, check)

    def open_dir(self):
        os.startfile(self.workdir())

    def close_pty(self):
        p, self.pty = self.pty, None
        if p:
            try:
                p.close(force=True)
            except Exception:
                pass
