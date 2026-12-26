# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Montagem: vários perfis numa só geometria, com colocação direta no desenho."""
import copy
import os

import numpy as np
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QAbstractItemView, QButtonGroup, QCheckBox, QComboBox, QDialog, QFileDialog, QFormLayout, QFrame,
                               QHBoxLayout, QHeaderView, QLabel, QLineEdit, QPushButton, QScrollArea, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from . import assembly as A
from . import engine as E
from . import javafoil as J
from .dialogs import LibraryDialog
from .flow import inside
from .pages import button, hrow, muted
from .plots import Plot
from .widgets import Num, Task, ok_cancel, parse_number
from .idioma import _t


def head(text):
    l = QLabel(text)
    l.setObjectName("h")
    return l


class GeneratorDialog(QDialog):
    """Os geradores de perfis do JavaFoil, com pré-visualização."""

    def __init__(self, win):
        super().__init__(win)
        self.win, self.result_airfoil, self.task = win, None, None
        self.setWindowTitle(_t("Gerador de perfis do JavaFoil"))
        self.resize(860, 440)
        self.kind = QComboBox()
        self.kind.setMaxVisibleItems(24)
        self.kind.addItems([g[0] for g in A.GENERATORS])
        self.kind.currentIndexChanged.connect(self._build)
        self.note = muted()
        self.host = QWidget()
        self.form = QFormLayout(self.host)
        self.form.setContentsMargins(0, 0, 0, 0)
        self.n = Num(121, 21, 301, 20, 0, _t("Pontos do contorno"))
        self.close_te = QCheckBox(_t("Fechar o bordo de fuga"))
        self.close_te.setChecked(True)
        self.close_te.setToolTip(_t("Altera as séries NACA para o bordo de fuga acabar em bico"))
        self.plot = Plot("x/c", "y/c", aspect=True, legend=False)
        self.info = QLabel()
        self.bb = ok_cancel(self, _t("Acrescentar"))
        self.okb = self.bb.buttons()[0]
        left = QVBoxLayout()
        left.addWidget(self.kind)
        left.addWidget(self.note)
        left.addWidget(self.host)
        f2 = QFormLayout()
        f2.addRow(_t("Pontos"), self.n)
        left.addLayout(f2)
        left.addWidget(self.close_te)
        left.addStretch()
        lw = QWidget()
        lw.setLayout(left)
        lw.setFixedWidth(360)
        right = QVBoxLayout()
        right.addWidget(self.plot, 1)
        right.addWidget(self.info)
        mid = QHBoxLayout()
        mid.addWidget(lw)
        mid.addLayout(right, 1)
        lay = QVBoxLayout(self)
        lay.addLayout(mid, 1)
        lay.addWidget(self.bb)
        self.timer = QTimer(self, singleShot=True, interval=200)
        self.timer.timeout.connect(self.make)
        self.n.valueChanged.connect(lambda *_: self.timer.start())
        self.close_te.toggled.connect(lambda *_: self.timer.start())
        self._build()

    def _build(self):
        while self.form.rowCount():
            self.form.removeRow(0)
        _, note, fields = A.GENERATORS[self.kind.currentIndex()]
        self.note.setText(note)
        self.note.setVisible(bool(note))
        self.fields = []
        for _, lb, v, lo, hi, st in fields:
            w = Num(v, lo, hi, st, 3)
            w.valueChanged.connect(lambda *_: self.timer.start())
            self.fields.append(w)
            self.form.addRow(lb, w)
        self.timer.start()

    def make(self):
        k = self.kind.currentIndex()
        p = A.generator_params(k, [w.value() for w in self.fields])
        n, c = int(self.n.value()) // 2 * 2 + 1, self.close_te.isChecked()
        self.okb.setEnabled(False)
        if self.task:
            self.task.cancel()

        def work(job, _):
            nm, xy = self.win.jf.create(k, n, p, c, job)
            if not np.isfinite(xy).all() or np.ptp(xy[:, 0]) < .5:
                raise J.JavaFoilError(_t("O JavaFoil não consegue gerar um perfil com estes valores."))
            return nm, E.parse_airfoil("x\n" + "\n".join(f"{a:.8f} {b:.8f}" for a, b in xy))[1]

        def done(r):
            if self.task is not t:
                return
            nm, xy = r
            self.result_airfoil = (nm if nm != _t("Perfil") else A.GENERATORS[k][0], xy)
            q = E.geometry_params(xy)
            self.plot.set_data([dict(x=xy[:, 0], y=xy[:, 1], slot=0, fill=True)])
            self.info.setText(_t("{0}\nEspessura {1:.2f} % em x/c = {2:.2f}.  Flecha {3:.2f} %.").format(self.result_airfoil[0], q['thickness']*100, q['x_thickness'], q['camber']*100))
            self.okb.setEnabled(True)

        def fail(m):
            if self.task is t and m:
                self.result_airfoil = None
                self.plot.set_data([], empty=_t("Sem perfil"))
                self.info.setText(m)

        t = self.task = Task(work, done, fail)


class AssemblyPage(QWidget):
    COLS = [_t("Perfil"), _t("Corda"), _t("Ângulo"), "x", "y"]

    def __init__(self, win):
        super().__init__()
        self.win, self._drag, self._busy = win, None, False
        self.plot = Plot("x", "y", aspect=True, legend=False)
        self.plot.scene().sigMouseClicked.connect(self._click)
        self.group = QButtonGroup(self)
        modes = []
        for i, (t, tip) in enumerate(((_t("Ver"), _t("Arrastar desloca a vista")), (_t("Mover"), _t("Arrasta um perfil para o mudar de sítio")),
                                      (_t("Rodar"), _t("Arrasta em volta do pivô para rodar os perfis selecionados")))):
            b = QPushButton(t, checkable=True)
            b.setToolTip(tip)
            self.group.addButton(b, i)
            modes.append(b)
        modes[0].setChecked(True)
        self.group.idToggled.connect(self._mode)
        self.nodes = QCheckBox(_t("Pontos"))
        self.nodes.toggled.connect(lambda *_: self.draw())
        self.info = QLabel()
        self.info.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.bad = QLabel()
        self.bad.setObjectName("warn")
        self.bad.setWordWrap(True)
        left = QVBoxLayout()
        left.addLayout(hrow(*modes, 12, self.nodes, button(_t("Enquadrar"), self.plot.reset_view)))
        left.addWidget(self.bad)
        left.addWidget(self.plot, 1)
        left.addWidget(self.info)

        body = QWidget()
        r = QVBoxLayout(body)
        r.setContentsMargins(12, 0, 8, 0)
        r.addWidget(head(_t("Acrescentar perfil")))
        self.naca = QLineEdit(placeholderText=_t("NACA, p. ex. 2412"))
        self.naca.returnPressed.connect(self.add_naca)
        r.addLayout(hrow(self.naca, button(_t("Acrescentar"), self.add_naca), stretch=False))
        r.addLayout(hrow(button(_t("Biblioteca…"), self.add_library), button(_t("Ficheiro…"), self.add_file, tip=_t("Um ou vários perfis no mesmo ficheiro. Com o JavaFoil ligado, também .xml, .dxf e .igs"))))
        self.gen_b = button(_t("Gerador do JavaFoil…"), self.add_generated, tip=_t("22 famílias de perfis: NACA, TsAGI, NPL, Joukowsky, Parsec, DHMTU e outras"))
        r.addLayout(hrow(self.gen_b))
        r.addSpacing(8)
        r.addWidget(head(_t("Perfis da montagem")))
        self.t = QTableWidget(0, len(self.COLS))
        self.t.setHorizontalHeaderLabels(self.COLS)
        for j, tip in enumerate((_t("Desmarca para o deixar fora dos cálculos"), _t("Tamanho em relação a uma corda unitária"), _t("Graus. Positivo levanta o bordo de ataque"),
                                 _t("Posição do bordo de ataque"), _t("Posição do bordo de ataque"))):
            self.t.horizontalHeaderItem(j).setToolTip(tip)
        self.t.verticalHeader().setDefaultSectionSize(26)
        self.t.setSelectionBehavior(QAbstractItemView.SelectRows)
        h = self.t.horizontalHeader()
        h.setSectionResizeMode(QHeaderView.Fixed)
        h.setSectionResizeMode(0, QHeaderView.Stretch)
        for j in range(1, 5):
            self.t.setColumnWidth(j, 56)
        self.t.verticalHeader().setFixedWidth(22)
        self.t.setFixedHeight(170)
        self.t.itemChanged.connect(self._item)
        self.t.itemSelectionChanged.connect(self._selection)
        r.addWidget(self.t)
        r.addLayout(hrow(button(_t("Duplicar"), self.duplicate), button(_t("Apagar"), self.delete),
                         button(_t("Editar forma"), lambda: self.win.tabs.setCurrentWidget(self.win.p_geo), tip=_t("Espessura, flecha, flap e as outras alterações à forma do perfil ativo"))))
        r.addSpacing(8)
        r.addWidget(head(_t("Transformar a seleção")))
        f = QFormLayout()
        f.setContentsMargins(0, 0, 0, 0)
        f.setVerticalSpacing(6)
        n = lambda v, st, dec=4, lo=-1000, hi=1000, tip="": Num(v, lo, hi, st, dec, tip)
        self.px, self.py = n(.25, .05), n(0, .05)
        for w in (self.px, self.py):
            w.valueChanged.connect(self._pivot)
        self.dx, self.dy, self.ang, self.fac = n(0, .01), n(0, .01), n(0, 1, 3), n(1, .05, 4, .001, 1000)
        W = lambda *w: self._wrap(*w)
        f.addRow(_t("Pivô x, y"), W(self.px, self.py))
        f.addRow(_t("Mover Δx, Δy"), W(self.dx, self.dy, button(_t("Mover"), self.move)))
        f.addRow(_t("Rodar (°)"), W(self.ang, button(_t("Rodar"), self.turn)))
        f.addRow(_t("Escalar (×)"), W(self.fac, button(_t("Escalar"), self.zoom)))
        r.addLayout(f)
        r.addLayout(hrow(button(_t("Espelhar na vertical"), lambda: self._each("mirror_v", self.pivot()), tip=_t("Troca cima com baixo em torno do pivô: força para baixo")),
                         button(_t("na horizontal"), lambda: self._each("mirror_h", self.pivot()), tip=_t("Troca frente com trás em torno do pivô"))))
        r.addSpacing(8)
        r.addWidget(head(_t("Superfície em y = 0")))
        self.surf = QComboBox()
        self.surf.addItems([_t("Nenhuma: escoamento livre"), _t("Solo"), _t("Água, com o perfil por baixo")])
        self.surf.setToolTip(_t("Com solo ou água, o ângulo α roda a montagem em torno do pivô e o vento fica horizontal"))
        self.surf.activated.connect(self._surface)
        self.height = n(.2, .05, 4, 0, 100, _t("Distância livre entre a montagem e a superfície"))
        r.addWidget(self.surf)
        r.addLayout(hrow(QLabel(_t("Distância")), self.height, button(_t("Colocar"), self.set_height, tip=_t("Desloca todos os perfis até o ponto mais próximo ficar a esta distância"))))
        self.surf_note = muted()
        r.addWidget(self.surf_note)
        r.addStretch()
        sc = QScrollArea()
        sc.setWidget(body)
        sc.setWidgetResizable(True)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sc.setFrameShape(QFrame.NoFrame)
        sc.setFixedWidth(376)
        lay = QHBoxLayout(self)
        lay.addLayout(left, 1)
        lay.addWidget(sc)

    @staticmethod
    def _wrap(*ws):
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(6)
        for x in ws:
            h.addWidget(x, 1 if isinstance(x, Num) else 0)
        return w

    # -- seleção --------------------------------------------------------------
    def sel(self):
        s = sorted({i.row() for i in self.t.selectedIndexes()})
        return s or [self.win.active]

    def _selection(self):
        if self._busy:
            return
        r = self.t.currentRow()
        s = self.sel()
        if r in s:
            self.win.set_active(r)
        elif s:
            self.win.set_active(s[0])
        self.draw()

    def select(self, rows):
        self._busy = True
        self.t.clearSelection()
        m = self.t.selectionModel()
        for r in rows:
            for c in range(self.t.columnCount()):
                m.select(self.t.model().index(r, c), m.SelectionFlag.Select)
        self._busy = False

    def _hit(self, x, y):
        p = np.array([[x, y]])
        hits = [i for i, xy in self.win.placed(True) if inside(p, xy)[0]]
        if hits:
            return hits[-1]
        (x0, x1), _ = self.plot.getViewBox().viewRange()
        best = min(((float(np.hypot(*(xy - p).T).min()), i) for i, xy in self.win.placed(True)), default=(9e9, None))
        return best[1] if best[0] < .015 * (x1 - x0) else None

    def _click(self, ev):
        if ev.button() != Qt.LeftButton or ev.double():
            return
        q = self.plot.getViewBox().mapSceneToView(ev.scenePos())
        i = self._hit(q.x(), q.y())
        if i is None:
            return
        rows = {i}
        if ev.modifiers() & Qt.ControlModifier:
            rows = set(self.sel()) ^ {i} or {i}
        self.select(sorted(rows))
        self.win.set_active(i if i in rows else min(rows))
        self.draw()

    # -- edição ---------------------------------------------------------------
    def pivot(self):
        self.px.interpretText(), self.py.interpretText()
        return self.px.value(), self.py.value()

    def _pivot(self):
        if not self._busy:
            self.win.pivot = (self.px.value(), self.py.value())
            self.win.dirty = True
            self.draw()
            if self.win.surface:
                self.win._invalidate()

    def _each(self, fn, *a):
        s = self.sel()
        self.win._push()
        for i in s:
            getattr(self.win.els[i], fn)(*a)
        self.win.a_undo.setEnabled(True)
        self.win.placement_changed()

    def move(self):
        self.dx.interpretText(), self.dy.interpretText()
        self._each("move", self.dx.value(), self.dy.value())

    def turn(self):
        self.ang.interpretText()
        self._each("turn", self.ang.value(), self.pivot())

    def zoom(self):
        self.fac.interpretText()
        self._each("zoom", self.fac.value(), self.pivot())

    def _item(self, it):
        if self._busy:
            return
        i, j = it.row(), it.column()
        e = self.win.els[i]
        if j == 0:
            on = it.checkState() == Qt.Checked
            nm = it.text().strip()[:48]
            if on != e.shown:
                self.win._push()
                self.win.els[i].shown = on
            elif nm and nm != e.name:
                self.win._push()
                self.win.els[i].design.source.name = nm
                return self.win.compute()
            return self.win.placement_changed()
        v = parse_number(it.text().replace("°", ""))
        if v is not None and (j != 1 or v > 0):
            self.win._push()
            setattr(self.win.els[i], ("", "scale", "rot", "x", "y")[j], A.wrap(v) if j == 2 else v)
        self.win.placement_changed()

    def duplicate(self):
        s = self.sel()
        new = [copy.deepcopy(self.win.els[i]) for i in s]
        for e in new:
            e.move(0, -.25 * e.scale)
        n = len(self.win.els)
        self.win.add_elements(new)
        self.refresh()
        self.select(range(n, n + len(new)))
        self.win.status(_t("Cópia colocada por baixo do original. Usa Mover para a pôr no sítio."))

    def delete(self):
        s = self.sel()
        if len(s) >= len(self.win.els):
            return self.win.warn(_t("A montagem precisa de pelo menos um perfil."))
        self.win._push()
        self.win.els = [e for i, e in enumerate(self.win.els) if i not in s]
        self.win.active = min(min(s), len(self.win.els) - 1)
        self.win._sync_paneling()
        self.win.compute()

    # -- acrescentar ------------------------------------------------------------
    def _add(self, elems):
        """Coloca os perfis novos atrás dos que já existem, para não se sobreporem."""
        p = self.win.placed(True)
        if p and len(elems) == 1 and elems[0].plain:
            x1 = max(xy[:, 0].max() for _, xy in p)
            a = self.win.els[-1]
            elems[0].x, elems[0].y = round(float(x1) + .02, 4), round(a.y - .05, 4)
            self.win.status(_t("Perfil acrescentado atrás dos outros. Ajusta a corda e a posição na tabela ou arrasta-o com Mover."))
        self.win.add_elements(elems)

    def add_naca(self):
        c = self.naca.text().upper().replace("NACA", "").strip()
        if not (c.isdigit() and (len(c) == 4 or len(c) == 5 and c[:3] in ("210", "220", "230", "240", "250"))):
            return self.win.warn(_t("Escreve um código NACA de 4 dígitos (2412) ou de 5 dígitos das séries 210 a 250 (23012). Para as outras "
                                    "séries usa o Gerador do JavaFoil."))
        self._add([A.Elem(E.Design(E.Source("naca", c, f"NACA {c}")))])

    def add_library(self):
        d = LibraryDialog(self, self.win.library, ok=_t("Acrescentar"))
        r = d.exec()
        if d.folder:
            self.win.set_library(d.folder)
        if r and d.result_airfoil:
            n, xy = d.result_airfoil
            self._add([A.Elem(E.Design(E.Source("file", "", n, xy.tolist())))])

    def add_file(self):
        extra = " *.xml *.dxf *.igs" if self.win.jf.ready else ""
        p, _ = QFileDialog.getOpenFileName(self, _t("Acrescentar perfis"), self.win.library, _t("Coordenadas (*.dat *.txt *.cor{0});;Todos (*)").format(extra))
        if p:
            self.add_path(p)

    def add_path(self, p):
        try:
            if os.path.splitext(p)[1].lower() in (".xml", ".dxf", ".igs"):
                n, blocks = self.win.jf.import_(p)
            else:
                with open(p, encoding="latin-1") as f:
                    n, blocks = J.read_elements(f.read(), os.path.splitext(os.path.basename(p))[0])
                if len(blocks) == 1:
                    n, xy = E.read_airfoil(p)
                    return self._add([A.Elem(E.Design(E.Source("file", "", n, xy.tolist())))])
            self._add(self.win.elems_from(n, blocks))
        except (E.XfoilError, OSError, ValueError) as ex:
            self.win.warn(_t("Não consegui ler {0}.\n{1}").format(os.path.basename(p), ex))

    def add_generated(self):
        if not self.win.need_jf():
            return
        d = GeneratorDialog(self.win)
        if d.exec() and d.result_airfoil:
            n, xy = d.result_airfoil
            self._add([A.Elem(E.Design(E.Source("file", "", n, xy.tolist())))])

    # -- superfície ---------------------------------------------------------------
    def _surface(self, k):
        if k != self.win.surface:
            self.win._push()
            self.win.surface = k
            self.win.a_undo.setEnabled(True)
            self.win.placement_changed()

    def set_height(self):
        self.height.interpretText()
        p = self.win.placed()
        if not p:
            return
        h = self.height.value()
        dy = -h - max(xy[:, 1].max() for _, xy in p) if self.win.surface == 2 else h - min(xy[:, 1].min() for _, xy in p)
        self.win._push()
        for e in self.win.els:
            e.move(0, float(dy))
        self.win.a_undo.setEnabled(True)
        self.win.placement_changed()

    # -- arrasto -------------------------------------------------------------------
    def _mode(self, *_):
        m = self.group.checkedId()
        self.plot.getViewBox().editor = self._on_drag if m else None
        self.plot.setCursor([Qt.ArrowCursor, Qt.SizeAllCursor, Qt.CrossCursor][m])

    def _on_drag(self, stage, x0, y0, x, y):
        rot = self.group.checkedId() == 2
        if stage == "start":
            i = self._hit(x0, y0)
            if i is not None and i not in self.sel():
                self.select([i])
                self.win.set_active(i)
            if i is None and not rot:
                self._drag = None
                return self.win.status(_t("Começa a arrastar em cima de um perfil."))
            self._drag = [(k, copy.deepcopy(self.win.els[k])) for k in self.sel()]
        if not self._drag:
            return
        new = [(k, copy.deepcopy(e)) for k, e in self._drag]
        if rot:
            p = self.pivot()
            a = np.degrees(np.arctan2(y0 - p[1], x0 - p[0]) - np.arctan2(y - p[1], x - p[0]))
            a = round(A.wrap(float(a)), 1)
            for _, e in new:
                e.turn(a, p)
            t = _t("Rotação {0:+.1f}°").format(a)
        else:
            dx, dy = round(x - x0, 4), round(y - y0, 4)
            for _, e in new:
                e.move(dx, dy)
            t = f"Δx = {dx:+.4f}   Δy = {dy:+.4f}"
        if stage == "end":
            self._drag = None
            self.win._push()
            for k, e in new:
                self.win.els[k] = e
            self.win.a_undo.setEnabled(True)
            self.win.placement_changed()
        else:
            self.info.setText(t)
            self.draw(dict(new), True)

    # -- desenho -------------------------------------------------------------------
    def draw(self, preview=None, keep=False):
        s = set(self.sel())
        ser = []
        for i, e in enumerate(self.win.els):
            xy = self.win.shape(i)
            if xy is None:
                continue
            on = i in s
            q = (preview or {}).get(i, e).place(xy)
            c = np.vstack([q, q[:1]])
            ser.append(dict(name=f"{i + 1}  {e.name}" + ("" if e.shown else _t(" (fora dos cálculos)")), x=c[:, 0], y=c[:, 1], slot=0 if on else "muted",
                            fill=True, width=2.2 if on else 1.4, dash=0 if e.shown else 1, symbol=5 if self.nodes.isChecked() else None))
        px, py = self.win.pivot
        ser.append(dict(name=_t("Pivô"), x=[px], y=[py], slot=1, symbol=9, noline=True))
        hl = {0: [], 1: [(0, _t("Solo"))], 2: [(0, _t("Superfície da água"))]}[self.win.surface]
        self.plot.set_data(ser, hlines=hl, keep_view=keep or self.group.checkedId() > 0)
        if hl and not (keep or self.group.checkedId()):
            self.plot.getViewBox().setRange(yRange=(min(0, *[np.min(q["y"]) for q in ser]), max(0, *[np.max(q["y"]) for q in ser])))

    def refresh(self):
        w = self.win
        keep = [i for i in self.sel() if i < len(w.els)]
        if w.active not in keep:
            keep = [w.active]
        self._busy = True
        self.t.blockSignals(True)
        self.t.setRowCount(len(w.els))
        for i, e in enumerate(w.els):
            it = QTableWidgetItem(e.name)
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Checked if e.shown else Qt.Unchecked)
            it.setToolTip(e.name + (_t(", espelhado") if e.flip else ""))
            self.t.setItem(i, 0, it)
            for j, v in enumerate((e.scale, e.rot, e.x, e.y), 1):
                c = QTableWidgetItem(f"{v:.4g}" + ("°" if j == 2 else ""))
                c.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.t.setItem(i, j, c)
        self.t.blockSignals(False)
        self.px.setValue(w.pivot[0]), self.py.setValue(w.pivot[1])
        self.surf.setCurrentIndex(w.surface)
        self.surf_note.setText(_t("O efeito da água vale para velocidades altas (número de Froude infinito) e só existe no separador Escoamento.") if w.surface == 2 else "")
        self.surf_note.setVisible(w.surface == 2)
        self._busy = False
        self.select(keep)
        self.draw()
        self._numbers()

    def _numbers(self):
        p = self.win.placed()
        parts = []
        if len(p) > 1:
            g = min(((A.gap(a, b)[0], i, j) for k, (i, a) in enumerate(p) for j, b in p[k + 1:]))
            parts.append(_t("Fenda mínima {0:.4f}, entre os perfis {1} e {2}").format(g[0], g[1] + 1, g[2] + 1))
        if p and self.win.surface:
            h = min(xy[:, 1].min() for _, xy in p) if self.win.surface == 1 else -max(xy[:, 1].max() for _, xy in p)
            parts.append(_t("Distância à superfície {0:.4f}, com α = 0°").format(h))
        if p:
            x0, x1 = min(xy[:, 0].min() for _, xy in p), max(xy[:, 0].max() for _, xy in p)
            parts.append(_t("Comprimento total {0:.4f}").format(x1 - x0))
        self.info.setText("      ".join(parts))
        bad = A.problems([(i + 1, xy) for i, xy in p], self.win.surface)
        self.bad.setText(" ".join(bad))
        self.bad.setVisible(bool(bad))
