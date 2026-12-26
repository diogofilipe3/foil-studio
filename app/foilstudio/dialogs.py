# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Biblioteca de perfis, calculadora de Reynolds e explicações."""
import math
import os
import re
import unicodedata

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QTextCharFormat
from PySide6.QtWidgets import (QComboBox, QDialog, QFileDialog, QFormLayout, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QListWidgetItem, QPlainTextEdit, QPushButton,
                               QSplitter, QTextBrowser, QTextEdit, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from . import engine as E
from .plots import Plot
from .widgets import Num, fmt_re, ok_cancel
from .idioma import LANG, _t

if LANG == "en":
    from .ajuda_en import FIRST, HELP, PAGES
else:
    from .ajuda import FIRST, HELP, PAGES


def default_library():
    p = os.path.join(os.path.expanduser("~"), "Desktop", "my work", "airfoils")
    return p if os.path.isdir(p) else ""


class LibraryDialog(QDialog):
    def __init__(self, parent, folder, title=_t("Biblioteca de perfis"), ok=_t("Usar este perfil")):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(860, 540)
        self.folder, self.result_airfoil, self.names = folder, None, []
        self.path_lb = QLabel()
        self.path_lb.setObjectName("muted")
        b = QPushButton(_t("Escolher pasta…"))
        b.clicked.connect(self.pick)
        self.search = QLineEdit(placeholderText=_t("Procurar por nome de ficheiro, p. ex. e387 ou naca"))
        self.search.textChanged.connect(self.refill)
        self.list = QListWidget()
        self.list.currentItemChanged.connect(self.preview)
        self.list.itemDoubleClicked.connect(lambda *_: self.result_airfoil and self.accept())
        self.plot = Plot("x/c", "y/c", aspect=True, legend=False)
        self.info = QLabel()
        self.bb = ok_cancel(self, ok)
        self.okb = self.bb.buttons()[0]
        top = QHBoxLayout()
        top.addWidget(self.path_lb, 1)
        top.addWidget(b)
        right = QVBoxLayout()
        right.addWidget(self.plot, 1)
        right.addWidget(self.info)
        mid = QHBoxLayout()
        mid.addWidget(self.list, 2)
        mid.addLayout(right, 3)
        lay = QVBoxLayout(self)
        lay.addLayout(top)
        lay.addWidget(self.search)
        lay.addLayout(mid, 1)
        lay.addWidget(self.bb)
        self.scan()

    def pick(self):
        d = QFileDialog.getExistingDirectory(self, _t("Pasta com ficheiros .dat"), self.folder)
        if d:
            self.folder = d
            self.scan()

    def scan(self):
        self.names = []
        if self.folder and os.path.isdir(self.folder):
            self.names = sorted((n for n in os.listdir(self.folder)
                                 if n.lower().endswith((".dat", ".txt", ".cor"))), key=str.lower)
        self.path_lb.setText(_t("{0}  ({1} perfis)").format(self.folder, len(self.names)) if self.folder else
                             _t("Escolhe uma pasta com ficheiros de coordenadas (.dat)."))
        self.refill()

    def refill(self):
        q = self.search.text().lower().split()
        self.list.clear()
        for n in self.names:
            if all(w in n.lower() for w in q):
                self.list.addItem(QListWidgetItem(n))
        if self.list.count():
            self.list.setCurrentRow(0)
        else:
            self.result_airfoil = None
            self.plot.set_data([], empty=_t("Nenhum perfil encontrado") if self.names else _t("Sem perfis nesta pasta"))
            self.info.setText("")

    def preview(self, it, _=None):
        if not it:
            return
        try:
            name, xy = E.read_airfoil(os.path.join(self.folder, it.text()))
            p = E.geometry_params(xy)
        except Exception as ex:
            self.result_airfoil = None
            self.plot.set_data([], empty=_t("Ficheiro ilegível"))
            self.info.setText(str(ex))
            return
        self.result_airfoil = (name, xy)
        self.plot.set_data([dict(x=xy[:, 0], y=xy[:, 1], slot=0, fill=True)])
        self.info.setText(_t("{0}\nEspessura {1:.2f} % em x/c = {2:.2f}.  Flecha {3:.2f} %.  {4} pontos.").format(name, p['thickness']*100, p['x_thickness'], p['camber']*100, len(xy)))


class ReynoldsDialog(QDialog):
    """Re e Mach a partir das condições de voo, com as fórmulas do manual do XFOIL."""

    def __init__(self, parent, type_=1):
        super().__init__(parent)
        self.setWindowTitle(_t("Calcular Reynolds e Mach"))
        self.kind = QComboBox()
        self.kind.addItems([_t("Tipo 1: velocidade e corda fixas"), _t("Tipo 2: voo nivelado, sustentação fixa"),
                            _t("Tipo 3: sustentação e velocidade fixas, corda variável")])
        self.kind.setCurrentIndex(type_ - 1)
        self.v = Num(15, 0.01, 340, 1, 3, suffix=" m/s")
        self.c = Num(200, 0.1, 1e5, 10, 2, suffix=" mm")
        self.h = Num(0, 0, 11000, 100, 0, _t("Atmosfera padrão ISA até 11 km"), " m")
        self.dt = Num(0, -60, 60, 1, 1, _t("Diferença em relação à temperatura ISA"), " °C")
        self.w = Num(2, 0.001, 1e6, 0.1, 3, suffix=" kg")
        self.s = Num(0.3, 1e-4, 1e4, 0.05, 4, suffix=" m²")
        self.ar = Num(8, 0.1, 100, 0.5, 2)
        self.out = QLabel()
        self.out.setObjectName("value")
        self.note = QLabel()
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        self.f = QFormLayout()
        for lb, w in ((_t("Tipo de polar"), self.kind), (_t("Velocidade"), self.v), (_t("Corda"), self.c),
                      (_t("Massa"), self.w), (_t("Área da asa"), self.s), (_t("Alongamento"), self.ar),
                      (_t("Altitude"), self.h), (_t("Desvio de temperatura"), self.dt)):
            self.f.addRow(lb, w)
            (w.currentIndexChanged if w is self.kind else w.valueChanged).connect(self.calc)
        lay = QVBoxLayout(self)
        lay.addLayout(self.f)
        lay.addWidget(self.out)
        lay.addWidget(self.note)
        lay.addWidget(ok_cancel(self, _t("Usar estes valores")))
        self.calc()

    def calc(self):
        t = self.kind.currentIndex() + 1
        for w, on in ((self.v, t != 2), (self.c, t == 1), (self.w, t != 1), (self.s, t != 1), (self.ar, t != 1)):
            self.f.setRowVisible(w, on)
        T0 = 288.15 - 0.0065 * self.h.value()
        p = 101325 * (T0 / 288.15) ** 5.25588
        T = T0 + self.dt.value()
        rho = p / (287.053 * T)
        mu = 1.458e-6 * T ** 1.5 / (T + 110.4)
        a = math.sqrt(1.4 * 287.053 * T)
        W, S, AR, V = self.w.value() * 9.80665, self.s.value(), self.ar.value(), self.v.value()
        if t == 1:
            self.re, self.mach = rho * V * self.c.value() / 1000 / mu, V / a
            names = "Re", "Mach"
        elif t == 2:
            self.re = math.sqrt(2 * rho * W / AR) / mu
            self.mach = math.sqrt(2 / 1.4 * W / S / p)
            names = "Re·√CL", "Mach·√CL"
        else:
            self.re, self.mach = 2 * W / (mu * V * math.sqrt(S * AR)), V / a
            names = "Re·CL", "Mach"
        self.type = t
        self.out.setText(f"{names[0]} = {fmt_re(self.re)}     {names[1]} = {self.mach:.3f}")
        self.note.setText(_t("Ar: ρ = {0:.4f} kg/m³,  μ = {1:.3e} Pa·s,  velocidade do som = {2:.1f} m/s").format(rho, mu, a))


def _fold(t):
    """Sem acentos nem maiúsculas, com o mesmo número de letras, para a pesquisa."""
    return "".join(unicodedata.normalize("NFD", c)[0] for c in t).lower()


class HelpDialog(QDialog):
    """Explicações de todas as funções, por separador e com pesquisa. Não usa a internet."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle(_t("Explicações"))
        self.setWindowFlag(Qt.WindowMaximizeButtonHint)
        self.resize(980, 700)
        self.search = QLineEdit(placeholderText=_t("Procurar em todas as páginas, por exemplo: camada limite"))
        self.search.setClearButtonEnabled(True)
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setObjectName("help")
        self.view = QTextBrowser()
        self.view.setOpenLinks(False)
        self.view.anchorClicked.connect(lambda u: self.go(u.fragment()))
        self.none = QLabel(_t("Nada encontrado. Experimenta outra palavra, ou só o princípio dela."))
        self.none.setObjectName("muted")
        self.none.setWordWrap(True)
        self.none.hide()
        left = QWidget()
        l = QVBoxLayout(left)
        l.setContentsMargins(0, 0, 0, 0)
        l.addWidget(self.search)
        l.addWidget(self.none)
        l.addWidget(self.tree, 1)
        sp = QSplitter()
        sp.addWidget(left)
        sp.addWidget(self.view)
        sp.setSizes([310, 670])
        sp.setStretchFactor(1, 1)
        lay = QVBoxLayout(self)
        lay.addWidget(sp)
        self.items, self.text, self.key = {}, {}, None
        for group, pages in HELP:
            g = QTreeWidgetItem(self.tree, [group])
            f = g.font(0)
            f.setBold(True)
            g.setFont(0, f)
            for k, title, html, words in pages:
                it = QTreeWidgetItem(g, [title])
                it.setData(0, Qt.UserRole, k)
                self.items[k] = it
                self.text[k] = _fold(title), _fold(words + " " + group), _fold(re.sub(r"<[^>]+>", " ", html))
        self.tree.expandAll()
        self.tree.currentItemChanged.connect(self._show)
        self.search.textChanged.connect(self._filter)
        self.search.returnPressed.connect(self.tree.setFocus)

    def go(self, key):
        if key not in self.items:
            return
        if self.items[key].isHidden():
            self.search.clear()
        self.tree.setCurrentItem(self.items[key])
        self.tree.scrollToItem(self.items[key])

    def _words(self):
        return [w for w in _fold(self.search.text()).split() if w]

    def _filter(self, *_):
        ws, best = self._words(), []
        for k, it in self.items.items():
            t = self.text[k]
            hit = all(any(w in p for p in t) for w in ws)
            it.setHidden(not hit)
            if hit and ws:
                best.append((-40 * t[0].startswith(" ".join(ws)) - sum(8 * (w in t[0]) + 4 * (w in t[1]) + min(t[2].count(w), 3) for w in ws), len(best), k))
        for i in range(self.tree.topLevelItemCount()):
            g = self.tree.topLevelItem(i)
            g.setHidden(all(g.child(j).isHidden() for j in range(g.childCount())))
        self.none.setVisible(bool(ws) and not best)
        if best:
            self.tree.setCurrentItem(self.items[min(best)[2]])
        self._mark()

    def _show(self, it, _=None):
        if not it:
            return
        k = it.data(0, Qt.UserRole)
        if k is None:                                       # título de um separador: mostra a primeira página dele
            return self.go(it.child(0).data(0, Qt.UserRole)) if not it.child(0).isHidden() else None
        self.key = k
        self.retheme()

    def retheme(self):
        if not self.key:
            return
        t = Plot.theme
        self.view.document().setDefaultStyleSheet(
            f"h2 {{ color: {t['ink']}; font-size: 15pt; }} h3 {{ color: {t['ink']}; font-size: 11pt; margin-top: 14px; }} a {{ color: {t['accent']}; }} "
            f"p, li, td {{ color: {t['ink']}; line-height: 135%; }}")
        group, title, html, _ = PAGES[self.key]
        self.view.setHtml(f"<h2>{title}</h2>" + html)
        self._mark()

    def _mark(self):
        """Realça as palavras procuradas."""
        sel, ws = [], self._words()
        if ws and self.key:
            txt = _fold(self.view.document().toPlainText())
            f = QTextCharFormat()
            f.setBackground(QColor(Plot.theme["warn_bg"]))
            f.setFontUnderline(True)
            for w in ws:
                i = txt.find(w) if len(w) > 1 else -1
                while i >= 0 and len(sel) < 300:
                    x = QTextEdit.ExtraSelection()
                    c = self.view.textCursor()
                    c.setPosition(i)
                    c.setPosition(i + len(w), c.MoveMode.KeepAnchor)
                    x.cursor, x.format = c, f
                    sel.append(x)
                    i = txt.find(w, i + len(w))
        self.view.setExtraSelections(sel)


class TextDialog(QDialog):
    def __init__(self, parent, title, text="", html="", path=""):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(820, 640)
        lay = QVBoxLayout(self)
        if html:
            w = QTextBrowser()
            w.setHtml(html)
        else:
            if path:
                with open(path, encoding="latin-1") as f:
                    text = f.read()
            w = QPlainTextEdit(text)
            w.setReadOnly(True)
            w.setObjectName("mono")
            find = QLineEdit(placeholderText=_t("Procurar no texto e premir Enter"))
            find.returnPressed.connect(lambda: self._find(w, find.text()))
            lay.addWidget(find)
        lay.addWidget(w)
        self.w = w

    @staticmethod
    def _find(w, t):
        if t and not w.find(t):
            w.moveCursor(w.textCursor().MoveOperation.Start)
            w.find(t)
