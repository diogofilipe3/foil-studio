# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Escoamento: mapa de velocidade ou pressão, linhas de corrente e partículas, com o ângulo num cursor."""
import math
import os

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QPoint, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QImage, QLinearGradient, QPainter, QPainterPath
from PySide6.QtWidgets import QApplication, QCheckBox, QComboBox, QFileDialog, QGraphicsPathItem, QLabel, QProgressDialog, QSlider, QSplitter, QVBoxLayout, QWidget

from . import engine as E
from . import filme
from . import flow as F
from . import viscous as V
from .medir import Measure
from .pages import button, fmt_re, hrow, muted
from .plots import Plot
from .widgets import Num, Task
from .idioma import _t, original

# azul: sucção (ar mais rápido); laranja: pressão (ar mais lento); meio neutro
RAMP = {"light": ("#0d4f9e", "#6ea8e6", "#f1f2f3", "#f0a06a", "#b2460c"), "dark": ("#7db8f7", "#2b6cb8", "#26292b", "#b4581c", "#f7a873")}


# do valor mais baixo ao mais alto; na primeira é a física que manda: azul é sempre ar mais rápido
PALETTES = [
    (_t("Azul e laranja"), RAMP),
    (_t("Azul e vermelho"), {"light": ("#08306b", "#5a9bd4", "#f4f4f4", "#ee7b62", "#8b0f1a"), "dark": ("#8fc1f5", "#2a63a8", "#242628", "#b03a34", "#ff9a8a")}),
    (_t("Arco-íris (CFD)"), ("#0000ff", "#00ffff", "#00ff00", "#ffff00", "#ff0000")),
    ("Viridis", ("#440154", "#481f70", "#443983", "#3b518b", "#31688e", "#287c8e", "#21908c", "#20a386", "#35b779", "#5cc862", "#8ed644", "#c7e020", "#fde725")),
    ("Inferno", ("#000004", "#110a30", "#320a5e", "#560f6d", "#781c6d", "#9a2864", "#bb3654", "#d74b3e", "#ed6925", "#f98c09", "#fbb418", "#f4de52", "#fcffa4")),
    (_t("Cividis (daltónicos)"), ("#00204d", "#002f6f", "#233e6c", "#404d6b", "#575c6d", "#6a6c71", "#7c7b78", "#908b78", "#a69d75", "#bcaf6f", "#d3c164", "#ebd455", "#ffea46")),
    (_t("Cinzentos"), ("#161616", "#f6f6f6")),
]


def palette_stops(k, dark, speed, invert):
    """Cores da paleta k, do valor mais baixo ao mais alto da grandeza."""
    c = PALETTES[k][1]
    if isinstance(c, dict):
        c = c["dark" if dark else "light"]
    return c[::-1] if (k == 0 and speed) != invert else c


class SmoothImage(pg.ImageItem):
    def paint(self, p, *a):
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        super().paint(p, *a)


class Legend(QWidget):
    """Escala de cor com três valores, do mais baixo para o mais alto."""

    def __init__(self):
        super().__init__()
        self.setFixedSize(230, 34)
        self.colors, self.labels, self.mid = (), ("", "", ""), .5

    def set(self, colors, labels, mid=.5):
        """mid: posição do valor do meio, de 0 a 1."""
        self.colors, self.labels, self.mid = colors, labels, mid
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self)
        w = self.width()
        g = QLinearGradient(0, 0, w, 0)
        for i, c in enumerate(self.colors):
            g.setColorAt(i / max(len(self.colors) - 1, 1), QColor(c))
        p.fillRect(0, 2, w, 11, g)
        p.setPen(QColor(Plot.theme["ink"]))
        x = self.mid * w
        for a, t, r in zip((Qt.AlignLeft, Qt.AlignHCenter, Qt.AlignRight), self.labels,
                           (QRectF(0, 14, w, 19), QRectF(x - 40, 14, 80, 19), QRectF(0, 14, w, 19))):
            p.drawText(r, a | Qt.AlignVCenter, t)


class FlowPlot(Plot):
    moved = Signal(float, float)
    left = Signal()

    def __init__(self):
        self.home = (-.6, 1.8, -.7, .7)
        self.themed, self.surf = None, 0
        super().__init__("x", "y", aspect=True, legend=False)

    def reset_view(self):
        x0, x1, y0, y1 = self.home
        vb = self.getViewBox()
        k = vb.height() / max(vb.width(), 1)
        if self.surf:                       # a superfície fica junto à borda do gráfico
            h = max(y1 - y0, (x1 - x0) * k)
            y0, y1 = (y0, y0 + h) if self.surf == 1 else (y1 - h, y1)
        vb.setRange(xRange=(x0, x1), yRange=(y0, y1), padding=0)

    def retheme(self):
        super().retheme()
        if self.themed:
            self.themed()

    def _on_move(self, pos):
        vb = self.getViewBox()
        if vb.sceneBoundingRect().contains(pos):
            q = vb.mapSceneToView(pos)
            self.moved.emit(q.x(), q.y())
        else:
            self.left.emit()

    def leaveEvent(self, ev):
        self.left.emit()
        super().leaveEvent(ev)


def spread(z, solid, n=3):
    """Prolonga a cor para dentro do perfil, para a interpolação da imagem não manchar o contorno."""
    z = np.where(solid, np.nan, z)
    for _ in range(n):
        p = np.pad(z, 1, constant_values=np.nan)
        q = np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
        m = np.isfinite(q)
        c = m.sum(0)
        z = np.where(np.isnan(z) & (c > 0), np.where(m, q, 0).sum(0) / np.maximum(c, 1), z)
    return np.nan_to_num(z)


def nice(v):
    """Arredonda para cima a 1, 2 ou 5 vezes uma potência de dez."""
    if not v > 0:
        return 1.
    p = 10. ** math.floor(math.log10(v))
    return next(k * p for k in (1, 2, 5, 10) if k * p >= v * .999)


def contours(x, y, f, levels):
    """Segmentos das isolinhas (marching squares), como pares de pontos."""
    out = []
    a, b, c, d = f[:-1, :-1], f[:-1, 1:], f[1:, 1:], f[1:, :-1]
    X0, Y0 = np.meshgrid(x[:-1], y[:-1])
    dx, dy = x[1] - x[0], y[1] - y[0]
    with np.errstate(divide="ignore", invalid="ignore"):
        for v in levels:
            E = []
            for p, q, fx, fy in ((a, b, lambda t: t, lambda t: 0 * t), (b, c, lambda t: 0 * t + 1, lambda t: t),
                                 (d, c, lambda t: t, lambda t: 0 * t + 1), (a, d, lambda t: 0 * t, lambda t: t)):
                t = (v - p) / (q - p)
                E.append(((p > v) != (q > v), X0 + fx(t) * dx, Y0 + fy(t) * dy))
            n = sum(e[0].astype(int) for e in E)
            for i in range(4):
                for j in range(i + 1, 4):
                    m = E[i][0] & E[j][0] & ((n == 2) | ((n == 4) & ((i, j) in ((0, 1), (2, 3)))))
                    if m.any():
                        s = np.stack([np.stack([E[i][1][m], E[i][2][m]], 1), np.stack([E[j][1][m], E[j][2][m]], 1)], 1)
                        out.append(s.reshape(-1, 2))
    return np.concatenate(out) if out else np.zeros((0, 2))


class FlowPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.stale, self.task, self.again, self.res, self.geokey = True, None, None, None, None
        self.bl, self.btask, self.cur, self.fresh = None, None, None, True
        self.vtask, self.vcache = None, {}
        self.fixed, self.minus, self.less, self.ltask, self.amp, self.auto = [], None, None, None, {}, {}      # mapas fixados, o que se subtrai, a grelha dele e a escala de cada diferença
        self.plot = FlowPlot()
        self.plot.themed = self._theme
        self.plot.moved.connect(self._hover)
        self.plot.left.connect(self._unhover)
        self.sl = QSlider(Qt.Horizontal, minimum=-250, maximum=250, value=40)
        self.sl.setToolTip(_t("Arrasta, ou usa as setas do teclado"))
        self.al = Num(4, -25, 25, .5, 2, suffix=" °")
        self.al.setFixedWidth(86)
        self.sl.valueChanged.connect(lambda v: self.al.setValue(v / 10))
        self.al.valueChanged.connect(self._alpha)
        self.var = QComboBox()
        self.var.addItems([_t("Pressão Cp"), _t("Velocidade v/V"), _t("Sem cor")])
        self.var.setCurrentIndex(1)                  # é na velocidade que se vê a camada limite e a esteira
        self.var.currentIndexChanged.connect(self._var)
        self.lim = Num(1, .05, 50, .25, 2, _t("Amplitude da escala de cor"))
        self.lim.setFixedWidth(70)
        self.lim.valueChanged.connect(self._lim)
        self.legend = Legend()
        self.gauge = Measure(self)
        self.gauge.attach(self.plot)
        self.b_fix = button(_t("Fixar mapa"), self.fix, tip=_t("Guarda o mapa que está à vista. Depois mudas o ângulo, o flap ou o perfil, e subtrais um ao outro."))
        self.sub_c = QComboBox()
        self.sub_c.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.sub_c.setMinimumContentsLength(16)
        self.sub_c.setToolTip(_t("Mostra a diferença entre o mapa à vista e um que fixaste"))
        self.sub_c.activated.connect(self._minus)
        st = self.win.st
        self.pal = QComboBox()
        self.pal.addItems([n for n, _ in PALETTES])
        self.pal.setToolTip(_t("Cores do mapa. Em «Azul e laranja», azul é sempre ar mais rápido.\n"
                               "Nas outras, a escala vai do valor mais baixo ao mais alto: no arco-íris, vermelho é o valor maior."))
        self.pal.setCurrentIndex(max(0, self.pal.findText(_t(str(st.value("flow/palette", ""))))))
        self.inv = QCheckBox(_t("Inverter cores"))
        self.inv.setToolTip(_t("Troca as duas pontas da escala de cor"))
        self.inv.setChecked(str(st.value("flow/invert", "0")) == "1")
        self.pal.currentIndexChanged.connect(self._palette)
        self.inv.toggled.connect(self._palette)
        self.turn_c = QComboBox()
        self.turn_c.addItems([_t("Roda o vento"), _t("Roda o perfil")])
        self.turn_c.setCurrentIndex(int(win.turn))
        self.turn_c.activated.connect(self._turn)

        def chk(t, tip, on=False, slot=self._style):
            c = QCheckBox(t)
            c.setChecked(on)
            c.setToolTip(tip)
            c.toggled.connect(slot)
            return c
        self.c_lines = chk(_t("Linhas de corrente"), _t("Caminho do ar"), True)
        self.nl = Num(24, 5, 80, 4, 0, _t("Número de linhas de corrente"))
        self.nl.setFixedWidth(60)
        self.nl.valueChanged.connect(self._style)
        self.c_time = chk(_t("Marcas de tempo"), _t("Pontos a intervalos de tempo iguais: mais afastados onde o ar anda mais depressa"))
        self.c_part = chk(_t("Partículas"), _t("Partículas a moverem-se com o ar"), slot=self._particles)
        self.c_tuft = chk(_t("Tufos"), _t("Fios curtos que mostram a direção do ar"))
        self.c_iso = chk(_t("Isolinhas de Cp"), _t("Linhas de pressão igual"))
        self.c_vec = chk(_t("Vetores de Cp"), _t("Pressão na superfície: azul puxa para fora, laranja empurra para dentro"))
        self.c_bl = chk(_t("Camada limite"), _t("Espessura de deslocamento δ*, transição e separação.\n"
                                            "No mapa com viscosidade vêm do XFOIL, com os perfis de velocidade; nos outros, do JavaFoil"), slot=self._bl_toggle)
        self.mode = QLabel()
        self.mode.setToolTip(_t("Com um só perfil, sem solo nem água e com «Escoamento viscoso» ligado, o mapa usa a solução do XFOIL: camada "
                                "limite e esteira.\n"
                                "Nos outros casos, e enquanto se arrasta o ângulo, é um cálculo sem viscosidade."))
        self.msg = QLabel()
        self.msg.setObjectName("warn")
        self.msg.setWordWrap(True)
        self.msg.hide()
        self.read = QLabel(" ")
        self.read.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.sums = muted()
        self.sums.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay = QVBoxLayout(self)
        r1 = hrow(QLabel(_t("Ângulo α")), stretch=False)
        r1.addWidget(self.sl, 1)
        for w in (self.al, self.turn_c):
            r1.addWidget(w)
        self.rows = []

        def row(h):
            q = QWidget()
            h.setContentsMargins(0, 0, 0, 0)
            q.setLayout(h)
            self.rows.append(q)
            lay.addWidget(q)
        row(r1)
        row(hrow(QLabel(_t("Cor")), self.var, self.pal, self.inv, QLabel(_t("Escala ±")), self.lim, self.legend))
        row(hrow(self.c_lines, self.nl, self.c_time, self.c_part, self.c_tuft, self.c_iso, self.c_vec, self.c_bl))
        row(hrow(QLabel(_t("Medir")), self.gauge.pick, 12, self.b_fix, QLabel(_t("Subtrair")), self.sub_c))
        lay.addWidget(self.mode)
        lay.addWidget(self.msg)
        sp = QSplitter(Qt.Horizontal)
        sp.addWidget(self.plot)
        sp.addWidget(self.gauge)
        sp.setStretchFactor(0, 1)
        sp.setCollapsible(0, False)
        sp.setCollapsible(1, False)
        lay.addWidget(sp, 1)
        lay.addLayout(hrow(self.read, stretch=True))
        self.low = QWidget()
        h = hrow(stretch=False)
        h.setContentsMargins(0, 0, 0, 0)
        self.low.setLayout(h)
        h.addWidget(self.sums, 1)
        h.addWidget(button(_t("Gravar vídeo…"), self.export, tip=_t("Grava as partículas a moverem-se com o ar, num vídeo MP4 ou num GIF")))
        h.addWidget(button(_t("Ecrã inteiro"), lambda: self.win.set_full(True), tip=_t("Mostra só o mapa, a ocupar o ecrã todo (F11)")))
        h.addWidget(button(_t("Enquadrar"), self.plot.reset_view))
        h.addWidget(button(_t("Conferir com o JavaFoil"), self.verify, tip=_t("Compara a velocidade do cálculo sem viscosidade com a do JavaFoil em 1200 pontos")))
        lay.addWidget(self.low)
        self.c_ctl = QCheckBox(_t("Mostrar controlos"))
        self.c_ctl.setToolTip(_t("Ângulo, cores e linhas"))
        self.c_ctl.toggled.connect(lambda *_: self.full(True))
        h = hrow(muted(_t("Esc para sair")), stretch=False)
        h.addStretch(1)
        h.addWidget(self.c_ctl)
        h.addWidget(button(_t("Sair do ecrã inteiro"), lambda: self.win.set_full(False)))
        h.setContentsMargins(0, 0, 0, 0)
        self.frow = QWidget()
        self.frow.setLayout(h)
        self.frow.hide()
        lay.addWidget(self.frow)
        self._list_minus()

        pi, self.items = self.plot.getPlotItem(), []

        def add(it, z):
            it.setZValue(z)
            pi.addItem(it, ignoreBounds=True)
            self.items.append(it)
            return it
        self.img = add(SmoothImage(), -20)
        curve = lambda z, c="pairs": add(pg.PlotCurveItem(connect=c, antialias=True), z)
        self.i_iso, self.i_tuft, self.i_line = curve(1), curve(2), curve(3, "finite")
        self.i_time = add(pg.ScatterPlotItem(size=4.5), 4)
        self.i_part = curve(5, "finite")
        self.i_body = add(QGraphicsPathItem(), 10)
        self.i_body2 = add(QGraphicsPathItem(), 9.5)
        self.i_suc, self.i_pre = curve(11), curve(11)
        self.i_bl, self.i_prof = curve(12, "finite"), curve(11, "finite")
        self.i_tr, self.i_sep = add(pg.ScatterPlotItem(size=9, symbol="t1"), 13), add(pg.ScatterPlotItem(size=9, symbol="s"), 13)
        self.i_cover = add(pg.LinearRegionItem((-1e3, 0), orientation="horizontal", movable=False), 8)
        self.i_gnd = add(pg.InfiniteLine(angle=0), 9)
        self.i_piv = add(pg.ScatterPlotItem(size=8, symbol="+"), 14)
        self.settle = QTimer(self, singleShot=True, interval=220)
        self.settle.timeout.connect(self._settled)
        self.view_t = QTimer(self, singleShot=True, interval=160)
        self.view_t.timeout.connect(lambda: self.request(True))
        self.plot.getViewBox().sigRangeChanged.connect(lambda *_: self.isVisible() and self.view_t.start())
        self.anim = QTimer(self, interval=33)
        self.anim.timeout.connect(self._tick)
        self.P = None

    # -- ciclo de vida ------------------------------------------------------------
    def shown(self):
        if self.stale:
            self.request(True)
        if self.c_part.isChecked():
            self.anim.start()

    def hideEvent(self, ev):
        self.anim.stop()
        super().hideEvent(ev)

    def stop(self):
        self.anim.stop()
        self.settle.stop()
        self.view_t.stop()

    def _palette(self, *_):
        if self.bl == "xfoil":
            self.bl = None                                    # os perfis de velocidade mudam de cor com o mapa
        self.win.st.setValue("flow/palette", original(self.pal.currentText()))
        self.win.st.setValue("flow/invert", "1" if self.inv.isChecked() else "0")
        self._style()

    def _turn(self, k):
        if bool(k) == self.win.turn:
            return
        self.win.turn = bool(k)
        self.win.st.setValue("flow/turn", str(k))
        self.bl, self.fresh, self.P = None, True, None
        self.request(True)
        self.win.p_pt.draw()

    def _turn_state(self, surf):
        """Com solo ou água é sempre o perfil que roda: o chão é paralelo ao vento."""
        self.turn_c.setEnabled(not surf)
        self.turn_c.setCurrentIndex(1 if surf else int(self.win.turn))
        self.turn_c.setToolTip(
            _t("Com solo ou água, o vento é sempre horizontal e roda o perfil, porque o chão não se inclina.\n"
               "Inclinar muda mesmo a distância ao chão, e por isso muda o resultado.") if surf else
            _t("«Roda o vento»: o perfil fica parado e o vento vem inclinado.\n"
               "«Roda o perfil»: o vento fica horizontal e o perfil levanta o nariz, em torno do pivô.\n"
               "É só a vista: os coeficientes e as pressões são os mesmos. Também se aplica ao desenho do separador Ponto."))

    def invalidate(self):
        self.stale, self.bl = True, None
        if self.win.tabs.currentWidget() is self:
            self.request(True)

    def _note(self, t):
        self.msg.setText(t)
        self.msg.setVisible(bool(t))

    def _blank(self, mode, note):
        """Sem resultado possível: apaga o mapa anterior, para não parecer o desta geometria."""
        if self.vtask:
            self.vtask.cancel()
            self.vtask = None
        self.stale, self.res, self.bl, self.geokey, self.fresh = True, None, None, None, True
        for it in self.items:
            it.setVisible(False)
        self.legend.hide()
        self.gauge.clear()
        self.mode.setText(mode)
        self.sums.setText("")
        self._note(note)
        self._unhover()

    # -- cálculo ---------------------------------------------------------------------
    def request(self, fine):
        """Pede o cálculo em segundo plano; durante o arrasto só interessa o pedido mais recente."""
        if self.task:
            self.again = fine
            return
        placed = self.win.placed()
        self._turn_state(self.win.surface)
        if not placed:
            return self._blank(_t("Sem mapa: não há nenhum perfil visível."), _t("Mostra um perfil na tabela do separador Montagem."))
        from .assembly import problems
        bad = problems([(i + 1, xy) for i, xy in placed], self.win.surface)
        if bad:
            return self._blank(_t("Sem mapa: a posição dos perfis não é possível."), " ".join(bad) + _t(" Corrige a posição no separador Montagem para veres o escoamento."))
        els, surf, piv, a = [xy for _, xy in placed], self.win.surface, tuple(self.win.pivot), self.al.value()
        bad = problems([(i + 1, xy) for i, xy in placed], surf, a, piv)
        if bad:
            return self._blank(_t("Sem mapa: a este ângulo, a montagem não cabe acima do chão.") if surf == 1 else _t("Sem mapa: a este ângulo, a montagem sai da água."),
                               " ".join(bad) + _t(" Muda o ângulo, ou afasta a montagem da superfície no separador Montagem."))
        turn = self.win.turn and not surf
        fixed = bool(surf) or turn            # o desenho depende do ângulo: cada um obriga a novo mapa
        key = (tuple(e.tobytes() for e in els), surf, piv)
        if self.fresh or key != self.geokey:
            self._home([F.rotate(e, -a, piv) for e in els] if fixed else els, surf)
        vb = self.plot.getViewBox()
        (x0, x1), (y0, y1) = vb.viewRange()
        pad = .02 * (x1 - x0)
        box = (x0 - pad, x1 + pad, y0 - pad, y1 + pad)
        old = self.res["base"] if self.res and self.res["key"] == key and (not surf or self.res["alpha"] == a and self.res["fine"] >= fine) else None
        same = self.res and self.res["turn"] == turn and (not turn or self.res["alpha"] == a)
        old_grid = self.res["grid"] if old and same and self.res["grid"].box == box and self.res["fine"] >= fine else None
        ck = self._vkey(key, a)
        vf = self.vcache.get(ck) if fine else None
        vg = self.res.get("vgrid") if same and vf and self.res.get("vbase") is vf and self.res["grid"].box == box else None
        fast = surf and not fine              # com superfície, cada ângulo obriga a recalcular tudo
        n = max(40, 110 // len(els)) if fast else max(60, 340 // len(els))
        self.stale = False

        def work(job, _):
            base = old or F.Flow([e if len(e) <= n else F.repanel(e, n) for e in els], surf, a, piv)
            f = F.Turned(base, a, piv) if turn else base
            asp = (y1 - y0) / (x1 - x0)
            nx = 210 if fine else 64 if fast else 100
            g = old_grid or F.Grid(f, *box, nx, int(np.clip(nx * asp, 20, 260)))
            r = dict(flow=f, base=base, grid=g, alpha=a, key=key, fine=fine, surf=surf, turn=turn, fixed=fixed, els=els, piv=piv, ck=ck)
            if isinstance(vf, str):
                r["vfail"] = vf
            elif vf:
                r["vbase"], r["vflow"] = vf, F.Turned(vf, a, piv) if turn else vf
                r["vgrid"] = vg or self._vgrid(r["vflow"], box)
            return r

        def done(r):
            self.task = None
            if self.stale:                                   # a geometria mudou durante o cálculo: este mapa já não serve
                self.again = None
                return self.request(True)
            if turn != (self.win.turn and not surf):         # trocou-se o que roda durante o cálculo
                self.again = None
                return self.request(True)
            if not fixed and self.al.value() != a:            # o ângulo mudou durante o cálculo
                r.update(alpha=self.al.value(), vflow=None, vbase=None, vgrid=None, vfail=None)
            self.res, self.geokey, self.fresh = r, key, False
            if r.get("vflow"):
                self.bl = None                                # os perfis de velocidade desenham-se à escala da vista
            self._note("")
            self.paint()
            if self.again is not None:
                self.again = None
                self.settle.start()
                if fixed and self.al.value() != r["alpha"]:
                    self.request(False)
            else:
                self.settle.start()

        def fail(m):
            self.task = self.again = None
            if m:
                self._note(m)

        self.task = Task(work, done, fail)

    def _home(self, els, surf):
        x0, x1 = min(e[:, 0].min() for e in els), max(e[:, 0].max() for e in els)
        y0, y1 = min(e[:, 1].min() for e in els), max(e[:, 1].max() for e in els)
        w = x1 - x0
        if surf == 1:
            y0 = min(y0, 0)
        if surf == 2:
            y1 = max(y1, 0)
        c = .5 * (y0 + y1)
        h = max(y1 - y0 + .3 * w, .75 * w)
        self.plot.surf = surf
        y0, y1 = {0: (c - h / 2, c + h / 2), 1: (-.06 * w, y1 + .3 * w), 2: (y0 - .3 * w, .06 * w)}[surf]
        self.plot.home = (x0 - .35 * w, x1 + .45 * w, y0, y1)
        self.plot.reset_view()

    def _alpha(self, v):
        self.sl.blockSignals(True)
        self.sl.setValue(round(v * 10))
        self.sl.blockSignals(False)
        self.bl = None
        if not self.res or self.stale:
            return self.request(True)
        if self.res["fixed"]:
            self.request(False)
        else:
            self.res.update(alpha=v, vflow=None, vbase=None, vgrid=None, vfail=None)
            self.paint()
        self.settle.start()

    def _settled(self):
        """O utilizador parou: linhas de corrente exatas, malha fina e camada limite."""
        r = self.res
        if not r or self.stale:
            return
        if self.sl.isSliderDown():
            return self.settle.start()
        if r["fixed"] and (r["alpha"] != self.al.value() or not r["fine"]):
            return self.request(True)
        if self._why() is None and not r.get("vgrid") and not r.get("vfail"):
            return self.run_visc()
        if self.c_lines.isChecked() or self.c_time.isChecked():
            a, seeds, step, n, box = self._seeds()
            f = r.get("vflow") or r["flow"]

            def done(q):
                if self.res is r and r["alpha"] == a and f is (r.get("vflow") or r["flow"]):
                    self._lines(*q)
            Task(lambda job, _: F.streamlines(lambda p: f.velocity(p, a), seeds, step, n, box, f.mask), done)
        if self.c_bl.isChecked():
            self.run_bl()

    # -- viscosidade ---------------------------------------------------------------------
    def _why(self):
        """Porque é que o mapa não pode ter viscosidade; None se puder."""
        w = self.win
        n = len(w.placed())
        if w.surface:
            return _t("o XFOIL não calcula com solo") if w.surface == 1 else _t("o XFOIL não calcula com água")
        if n > 1:
            return _t("o XFOIL só calcula um perfil de cada vez, e aqui há vários")
        if not w.visc.isChecked():
            return _t("«Escoamento viscoso» está desligado nas Condições")
        if w.re_f.value() is None:
            return _t("o número de Reynolds não é válido")
        if w.mach.value() >= 1:
            return _t("o XFOIL só calcula abaixo de Mach 1")
        return None

    def _low(self):
        """Asa a menos de meia corda do chão: sem viscosidade, o ar acelera na fenda mais do que na realidade."""
        els = self.res["flow"].els
        return self.win.surface == 1 and min(e[:, 1].min() for e in els) < .5 * max(np.ptp(e[:, 0]) for e in els)

    def _vkey(self, key, a):
        return None if self._why() else (key, round(a, 4), repr(self.win.conditions()))

    @staticmethod
    def _vgrid(f, box):
        x0, x1, y0, y1 = box
        nx = 480
        return F.Grid(f, *box, nx, int(np.clip(nx * (y1 - y0) / (x1 - x0), 20, 420)))

    def run_visc(self):
        """Pede ao XFOIL a solução neste ângulo e troca o mapa quando ela chegar."""
        r = self.res
        if self.vtask:
            if self.vtask.ck == self._vkey(r["key"], r["alpha"]):
                return
            self.vtask.cancel()
            self.vtask = None
        i = self.win.placed()[0][0]
        e, c, a, box = self.win.els[i], self.win.conditions(), r["alpha"], r["grid"].box
        ck, d, xy = self._vkey(r["key"], a), self.win.xfoil_design(i), e.place(self.win.shape(i), unit=True)
        c.re *= e.scale
        known, piv, turn = self.vcache.get(ck), r["piv"], r["turn"]

        def work(job, _):
            f = known
            if f is None:
                p = self.win.engine.point(d, c, "ALFA", a, job=job, light=True)
                f = V.build(p, c, xy, e.scale, (e.x, e.y)) if p["converged"] else _t("o XFOIL não convergiu neste ângulo")
            if isinstance(f, str):
                return f, None, None
            v = F.Turned(f, a, piv) if turn else f
            return f, v, self._vgrid(v, box)

        def done(q):
            if self.vtask is not t:
                return
            self.vtask = None
            while len(self.vcache) > 60:
                self.vcache.pop(next(iter(self.vcache)))
            self.vcache[ck] = q[0]
            r = self.res
            if self.stale or self._vkey(r["key"], r["alpha"]) != ck or r["grid"].box != box or r["turn"] != turn:
                return self.settle.start()
            if q[1] is None:
                r["vfail"] = q[0]
            else:
                r["vbase"], r["vflow"], r["vgrid"] = q
            self.bl = None
            self.paint()
            self.settle.start()

        def fail(m):
            if self.vtask is not t:
                return
            self.vtask = None
            if m:
                self.res["vfail"] = m
                self.paint()
                self.settle.start()

        t = self.vtask = Task(work, done, fail)
        t.ck = ck
        self._mode()

    def _mode(self):
        r, why = self.res, self._why()
        v = r.get("vflow")
        if v:
            c = self.win.conditions()
            t = _t("Com viscosidade: solução do XFOIL, Re {0}. Inclui camada limite e esteira.").format(fmt_re(c.re))
            sep = v.events()[2]
            self._note(_t("O ar está separado em {0:.0f} % da corda. Com tanta separação, e depois da perda, este mapa é só aproximado: "
                          "o ar real é instável.").format(100 * sep) if sep > .1 else "")
        elif why:
            t = _t("Sem viscosidade: {0}.").format(why)
            if r["surf"]:
                h = min(e[:, 1].min() for e in r["flow"].els) if r["surf"] == 1 else -max(e[:, 1].max() for e in r["flow"].els)
                t += _t(" O vento é horizontal e quem roda é o perfil: a α = {0:g}° fica a {1:.3f} {2}.").format(r['alpha'], h, _t("do chão") if r['surf'] == 1 else _t("da superfície"))
            if self._low():
                t += _t("\n"
                        "Tão perto do chão, o CL sem viscosidade pode sair muito exagerado: confirma-o nas Polares com o JavaFoil, que "
                        "estima a perda.")
        elif r.get("vfail"):
            t = _t("Sem viscosidade: {0}.").format(r['vfail'])
            self._note(_t("O mapa abaixo não tem camada limite nem esteira. Falhar a convergência costuma indicar perda ou muita "
                          "separação: experimenta um ângulo menor."))
        else:
            t = _t("Sem viscosidade, por agora: falta o cálculo do XFOIL para este ângulo.")
        self.mode.setText(t)

    # -- desenho -----------------------------------------------------------------------
    def _theme(self):
        if self.res:
            self.bl = None
            self._style()

    def _style(self, *_):
        if self.res:
            self.paint()
            self.settle.start()

    def paint(self):
        r, t = self.res, Plot.theme
        dark = QColor(t["bg"]).lightness() < 128
        a, vis = r["alpha"], r.get("vflow")
        g, fl = (r["vgrid"], vis) if vis else (r["grid"], r["flow"])
        self._note("")
        self._mode()
        self.g, self.f = g, g.field(a)
        f, cp = self.f, g.cp(a)
        q2 = (f ** 2).sum(-1)
        x0, x1, y0, y1 = g.box
        k, L = self.var.currentIndex(), self.lim.value()
        self.img.setVisible(k < 2)
        self.legend.setVisible(k < 2)
        if k < 2:
            z, solid, i = cp if k == 0 else np.sqrt(q2), g.solid, self.pal.currentIndex()
            dif = self._subtract(k, z) if self.minus else None
            if dif is not None:
                z, solid = dif
                if k not in self.amp:                             # sem escala escrita à mão, acompanha a diferença
                    self.auto[k] = nice(max(1e-2, float(np.percentile(np.abs(z[~solid]), 98)) if (~solid).any() else 0.))
                    self._scale()
                L = self.lim.value()
                i = i if i < 2 else 0                             # uma diferença precisa de uma cor neutra no zero
            z = spread(z, solid)
            stops = palette_stops(i, dark, k == 1 or dif is not None, self.inv.isChecked())
            cmap = pg.ColorMap(np.linspace(0, 1, len(stops)), [QColor(c) for c in stops])
            lut = cmap.getLookupTable(nPts=256)
            lo, hi = (-L, L) if k == 0 or dif is not None else (1 - L, 1 + L)
            self.img.setImage(z.T.astype(np.float32), levels=(lo, hi), autoLevels=False)
            self.img.setLookupTable(lut)
            dx, dy = g.x[1] - g.x[0], g.y[1] - g.y[0]
            self.img.setRect(QRectF(x0 - dx / 2, y0 - dy / 2, x1 - x0 + dx, y1 - y0 + dy))
            low = lo if k == 0 or dif is not None else max(0., lo)               # a velocidade não desce de 0: a escala mostrada começa aí
            u = np.linspace((low - lo) / (hi - lo), 1, 33)
            self.legend.set(cmap.map(u, mode="qcolor"), (f"≤ {low:g}" if low or k == 0 else "0", "0" if k == 0 or dif is not None else "1" if low < 1 else "", f"≥ {hi:g}"),
                            ((0 if k == 0 or dif is not None else 1) - low) / (hi - low))
        ink = QColor(t["ink"])
        self.over = QColor(t["ink"])                           # cor do que se desenha por cima do mapa
        if k < 2 and self.pal.currentIndex() > 1:
            m = cmap.map(.5, mode="qcolor")
            self.over = QColor("#000000" if .299 * m.red() + .587 * m.green() + .114 * m.blue() > 105 else "#ffffff")
        line = QColor(self.over)
        line.setAlpha(120)
        path = QPainterPath()
        for e in fl.els:
            path.addPath(pg.arrayToQPath(*np.vstack([e, e[:1]]).T))
        self.i_body.setPath(path)
        self.i_body.setVisible(True)
        on = k < 2 and dif is not None
        self.i_body2.setVisible(on)
        if on:                                                       # o outro perfil a tracejado, só se nota onde não coincidem
            path = QPainterPath()
            for e in self.less.flow.els:
                path.addPath(pg.arrayToQPath(*np.vstack([e, e[:1]]).T))
            self.i_body2.setPath(path)
            self.i_body2.setBrush(pg.mkBrush(t["bg"]))
            self.i_body2.setPen(pg.mkPen(ink, width=1.4, style=Qt.DashLine))
        self.i_part.setVisible(self.c_part.isChecked())
        self.i_body.setBrush(pg.mkBrush(t["bg"]))
        self.i_body.setPen(pg.mkPen(ink, width=1.6))
        self.i_gnd.setVisible(r["surf"] > 0)
        self.i_gnd.setPos(0)
        self.i_cover.setVisible(r["surf"] > 0)
        self.i_cover.setRegion((-1e3, 0) if r["surf"] == 1 else (0, 1e3))
        self.i_cover.setBrush(pg.mkBrush(t["bg"]))
        for l in self.i_cover.lines:
            l.setVisible(False)
        self.i_gnd.setPen(pg.mkPen(ink, width=2))
        self.i_piv.setData([r["piv"][0]], [r["piv"][1]], pen=pg.mkPen(ink, width=1.5))
        self.i_piv.setVisible(r["fixed"])
        self.i_line.setPen(pg.mkPen(line, width=1.2))
        self.i_time.setBrush(pg.mkBrush(self.over))
        self.i_time.setPen(pg.mkPen(None))
        if self.c_lines.isChecked() or self.c_time.isChecked():
            _, seeds, step, n, box = self._seeds()
            self._lines(*F.streamlines(lambda p: g.sample(f, p), seeds, step * 1.6, int(n / 1.6), box, fl.mask))
        self.i_line.setVisible(self.c_lines.isChecked())
        self.i_time.setVisible(self.c_time.isChecked())
        self.i_tuft.setVisible(self.c_tuft.isChecked())
        if self.c_tuft.isChecked():
            nx = 40
            d = (x1 - x0) / nx
            p = np.stack(np.meshgrid(np.arange(x0 + d / 2, x1, d), np.arange(y0 + d / 2, y1, d)), -1).reshape(-1, 2)
            p = p[~fl.mask(p)]
            v = g.sample(f, p)
            v = v / np.maximum(np.hypot(*v.T), 1e-6)[:, None] * d * .36
            s = np.stack([p - v, p + v], 1).reshape(-1, 2)
            self.i_tuft.setData(s[:, 0], s[:, 1], pen=pg.mkPen(self.over, width=1.2))
        self.i_iso.setVisible(self.c_iso.isChecked())
        if self.c_iso.isChecked():
            z = np.where(g.solid, np.nan, cp)
            lv = np.concatenate([np.linspace(-3, 1, 17) * L])
            s = contours(g.x, g.y, z, lv[(lv < 1) & (np.abs(lv) > 1e-9)])
            c2 = QColor(self.over)
            c2.setAlpha(90)
            self.i_iso.setData(s[:, 0], s[:, 1], pen=pg.mkPen(c2, width=1))
        for it in (self.i_suc, self.i_pre):
            it.setVisible(self.c_vec.isChecked())
        if self.c_vec.isChecked():
            self._vectors(fl, a, RAMP["dark" if self.over.lightness() > 128 else "light"])    # azul puxa, laranja empurra, em todas as paletas
        self._halo()
        for it in (self.i_bl, self.i_tr, self.i_sep, self.i_prof):
            it.setVisible(self.c_bl.isChecked() and self.bl is not None and (it is not self.i_prof or bool(vis)))
        fo = fl.forces(a)
        cl, cm = sum(c for c, _ in fo), sum(m for _, m in fo)
        txt = _t("Sem viscosidade:  CL {0:.4f}   CM {1:.4f}").format(cl, cm)
        if vis:
            txt = f"XFOIL:  CL {vis.cl:.4f}   CD {vis.cd:.5f}   CM {vis.cm:.4f}" + (_t("   (referidos à corda do perfil)") if vis.scale != 1 else "")
        if len(fo) > 1:
            txt += "   (" + ",  ".join(_t("perfil {0}: CL {1:.3f}").format(i + 1, c) for (i, _), (c, _) in zip(self.win.placed(), fo)) + ")"
        if self.win.mach.value() > 0:
            txt += _t("   As velocidades do mapa não têm a correção de Mach.")
        self.sums.setText(txt)
        self.gauge.refresh()
        self._hover_now()

    def _seeds(self):
        r = self.res
        x0, x1, y0, y1 = r["grid"].box
        a = 0. if r["fixed"] else np.radians(r["alpha"])
        c = np.array([.5 * (x0 + x1), .5 * (y0 + y1)])
        d, p = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        hx, hy = .5 * (x1 - x0), .5 * (y1 - y0)
        U, V = hx * abs(d[0]) + hy * abs(d[1]), hx * abs(p[0]) + hy * abs(p[1])      # meias dimensões ao longo e através do vento
        n = int(self.nl.value())
        s = (np.arange(n) + .5) / n * 2 - 1
        seeds = c - d * U + s[:, None] * V * p
        if r["surf"] == 1:
            seeds = seeds[seeds[:, 1] > 1e-3]
        if r["surf"] == 2:
            seeds = seeds[seeds[:, 1] < -1e-3]
        step = 2 * hx / 260
        m = .06 * hx + (V + U - hx)
        return r["alpha"], seeds, step, int(2.5 * U / step) + 20, (x0 - m, x1 + m, y0 - m, y1 + m)

    def _lines(self, xy, tm):
        n, m, _ = xy.shape
        s = np.concatenate([xy, np.full((1, m, 2), np.nan)]).transpose(1, 0, 2).reshape(-1, 2)
        self.i_line.setData(s[:, 0], s[:, 1])
        if self.c_time.isChecked():
            dt = (self.res["grid"].box[1] - self.res["grid"].box[0]) / 24
            pts = []
            for j in range(m):
                ok = np.isfinite(tm[:, j])
                if ok.sum() > 2:
                    k = np.arange(0, tm[ok, j].max(), dt)
                    pts.append(np.stack([np.interp(k, tm[ok, j], xy[ok, j, i]) for i in (0, 1)], 1))
            p = np.concatenate(pts) if pts else np.zeros((0, 2))
            self.i_time.setData(p[:, 0], p[:, 1])

    def _vectors(self, fl, a, colors):
        suc, pre, gm = [], [], fl.gamma(a)
        k = min(.1, .35 / max(np.abs(1 - g ** 2).max() for g in gm))        # a seta maior não passa de 0,35 cordas
        for e, g in zip(fl.els, gm):
            cp = 1 - g ** 2
            t = np.gradient(e, axis=0)
            t /= np.maximum(np.hypot(*t.T), 1e-12)[:, None]
            n = np.stack([t[:, 1], -t[:, 0]], 1)
            i = np.arange(1, len(e) - 1, max(1, len(e) // 70))
            tip = e[i] + n[i] * np.abs(cp[i])[:, None] * k
            for m, out, s in ((cp[i] < 0, suc, 1), (cp[i] >= 0, pre, -1)):
                b, c, nn, tt = e[i][m], tip[m], n[i][m], t[i][m]
                head, back = (c, -nn) if s > 0 else (b, nn)            # a seta aponta para onde a pressão puxa
                h = np.minimum(np.hypot(*(c - b).T), .025)[:, None] * .6
                out += [np.stack([b, c], 1), np.stack([head, head + h * (back + .5 * tt)], 1), np.stack([head, head + h * (back - .5 * tt)], 1)]
        for it, s, c in ((self.i_suc, suc, colors[0]), (self.i_pre, pre, colors[4])):
            s = np.concatenate(s).reshape(-1, 2)
            it.setData(s[:, 0], s[:, 1], pen=pg.mkPen(c, width=1.4))

    def _halo(self):
        """Contorno claro ou escuro nas linhas de cor fixa, para se verem em cima de qualquer paleta."""
        for it, w in ((self.i_bl, 5), (self.i_suc, 3.6), (self.i_pre, 3.6)):
            c = pg.mkPen(it.opts["pen"]).color()
            h = QColor("#000000" if .299 * c.red() + .587 * c.green() + .114 * c.blue() > 105 else "#ffffff")
            h.setAlpha(210)
            it.setShadowPen(pg.mkPen(h, width=w) if self.pal.currentIndex() > 1 else None)

    # -- valor debaixo do rato ----------------------------------------------------------
    def _hover(self, x, y):
        self.cur = (x, y)
        self._hover_now()

    def _unhover(self):
        self.cur = None
        if self.minus and self.res:
            return self.read.setText(_t("Este mapa menos «{0}».  ΔCL = {1:+.4f}.  Acima de zero, aqui é maior.").format(self.minus["name"], self._cl() - self.minus["cl"]))
        self.read.setText(_t("Passa o rato pelo mapa para ler a velocidade e a pressão em cada ponto."))

    def _hover_now(self):
        if self.cur is None or not self.res:
            return self._unhover()
        p = np.array([self.cur])
        vis = self.res.get("vflow")
        f = vis or self.res["flow"]
        pos = f"x = {self.cur[0]:.4f}    y = {self.cur[1]:.4f}      "
        if f.mask(p)[0]:
            return self.read.setText(pos + _t("fora do escoamento"))
        if vis:
            (u, w), ext = (z[0] for z in vis.both(p))
        else:
            u, w = ext = f.velocity(p, self.res["alpha"])[0]
        q, qe = np.hypot(u, w), np.hypot(*ext)
        self.read.setText(pos + _t("v/V = {0:.4f}    Cp = {1:.4f}    u/V = {2:.4f}    w/V = {3:.4f}    direção {4:.2f}°").format(q, 1 - qe * qe, u, w, np.degrees(np.arctan2(w, u))) +
                          (_t("    ar travado pela viscosidade") if q < .99 * qe else ""))
        if self.minus and self.less:
            m = self.less.flow
            if not m.mask(p)[0]:
                u, w = m.velocity(p, self.minus["alpha"])[0]
                self.read.setText(self.read.text() + f"    Δv/V = {q - np.hypot(u, w):+.4f}")

    # -- partículas ------------------------------------------------------------------------
    def _particles(self, on):
        self.i_part.setVisible(on and self.res is not None)
        self.P = None
        if on and self.win.tabs.currentWidget() is self:
            self.anim.start()
        else:
            self.anim.stop()

    def _spawn(self, n):
        x0, x1, y0, y1 = self.res["grid"].box
        return np.random.random((n, 2)) * [x1 - x0, y1 - y0] + [x0, y0]

    def _tick(self):
        if not self.res:
            return
        g, N, H = self.g, 420, 7
        if self.P is None or self.pbox != g.box:
            self.pbox = g.box
            self.P = self._spawn(N)
            self.T = np.repeat(self.P[None], H, 0)
            self.age = np.random.randint(0, 120, N)
        x0, x1, y0, y1 = g.box
        dt = (x1 - x0) / 170
        v = g.sample(self.f, self.P)
        v2 = g.sample(self.f, self.P + .5 * dt * v)
        self.P = self.P + dt * v2
        self.age += 1
        p = self.P
        dead = (p[:, 0] < x0) | (p[:, 0] > x1) | (p[:, 1] < y0) | (p[:, 1] > y1) | (self.age > 150) | (np.hypot(*v2.T) < .02)
        dead |= self.res["flow"].mask(p)
        self.T = np.concatenate([self.T[1:], p[None]])
        if dead.any():
            q = self._spawn(int(dead.sum()))
            self.P[dead], self.T[:, dead], self.age[dead] = q, q, np.random.randint(0, 60, len(q))
        s = np.concatenate([self.T, np.full((1, N, 2), np.nan)]).transpose(1, 0, 2).reshape(-1, 2)
        self.i_part.setData(s[:, 0], s[:, 1], pen=pg.mkPen(self.over, width=1.8))

    # -- JavaFoil -----------------------------------------------------------------------------
    def _bl_toggle(self, on):
        if on and self._why() and not self.win.need_jf():
            self.c_bl.setChecked(False)
            return
        self._style()

    def run_bl(self):
        r = self.res
        if not r:
            return
        if r.get("vflow"):
            if self.bl is None:
                v = r["vflow"]
                self.bl = "xfoil"
                tr, sep, _ = v.events()
                self._draw_bl([q for l in v.layer_lines() for q in (l, np.full((1, 2), np.nan))], tr, sep, "XFOIL")
                q = v.profiles(.03 * (self.g.box[1] - self.g.box[0]))
                self.i_prof.setData(q[:, 0], q[:, 1], pen=pg.mkPen(self.over, width=1))
                self.i_prof.setVisible(True)
                self.win.status(self.win.statusBar().currentMessage() + _t(" Linhas finas: perfis de velocidade; amplia para os veres."))
            return
        if self._why() is None:
            return
        c = self.win.conditions()
        if c is None or self.bl is not None or self.btask or not self.win.jf.ready:
            return
        if r["surf"] == 2:
            return self._note(_t("A camada limite do JavaFoil não está disponível com água: a versão 2.25 dá velocidades impossíveis nesse modo."))
        a, els, o = r["alpha"], self.win.jf_elements(), self.win.jf_options()
        xt = [max(0., v) for v in (c.xtr_top, c.xtr_bot)]

        def done(bl):
            self.btask = None
            if self.res is not r or r["alpha"] != a:
                return self.settle.start()
            self.bl = bl
            line, tr, sep = [], [], []
            for e, b in zip(els, bl):
                p = F.rotate(e.xy, -a, r["piv"]) if r["fixed"] else e.xy
                if len(p) != len(b["x"]):
                    continue
                t = np.gradient(p, axis=0)
                t /= np.maximum(np.hypot(*t.T), 1e-12)[:, None]
                line += [p + np.stack([t[:, 1], -t[:, 0]], 1) * np.clip(np.nan_to_num(b["d1"]), 0, .2)[:, None], np.full((1, 2), np.nan)]
                st = b["state"]
                i = int(np.argmin(b["v"][3:-3])) + 3
                for rng in (range(i, -1, -1), range(i, len(p))):
                    prev = "lam"
                    for k in rng:
                        s = st[k].lower()
                        if prev == "lam" and s.startswith("turb"):
                            tr.append(p[k])
                            prev = "turb"
                        elif s.startswith("sep"):
                            sep.append(p[k])
                            break
            self._draw_bl(line, tr, sep, "JavaFoil")

        def fail(m):
            self.btask = None
            if m:
                self._note(m)

        self.btask = Task(lambda job, _: self.win.jf.boundary(els, o, c.mach, a, c.re, *xt, job=job), done, fail)

    def _draw_bl(self, line, tr, sep, who):
        s = np.concatenate(line)
        t = Plot.theme
        self.i_bl.setData(s[:, 0], s[:, 1], pen=pg.mkPen(t["series"][2], width=2))
        self._halo()
        for it, q, col in ((self.i_tr, tr, t["series"][2]), (self.i_sep, sep, t["bad"])):
            q = np.array(q).reshape(-1, 2)
            it.setData(q[:, 0], q[:, 1], brush=pg.mkBrush(col), pen=pg.mkPen(t["bg"], width=1))
        for it in (self.i_bl, self.i_tr, self.i_sep):
            it.setVisible(self.c_bl.isChecked())
        self.win.status(_t("Camada limite ({0}): linha verde δ*, triângulo transição, quadrado vermelho separação.").format(who))

    # -- diferença entre dois mapas
    def _cl(self):
        r = self.res
        return r["vflow"].cl if r.get("vflow") else sum(c for c, _ in r["flow"].forces(r["alpha"]))

    def fix(self):
        """Guarda o mapa à vista: a solução, e não a imagem, para servir com qualquer vista."""
        r = self.res
        if not r or self.stale:
            return
        w, vis = self.win, bool(r.get("vflow"))
        c = w.conditions()
        name = " + ".join(w.els[i].name for i, _ in w.placed()) + f", α = {r['alpha']:g}°" + (f", Re {fmt_re(c.re)}" if vis and c else "") + (_t(", com solo") if r["surf"] == 1 else _t(", com água") if r["surf"] == 2 else "") + ("" if vis else _t(", sem viscosidade"))
        d = dict(name=name, base=r["vbase"] if vis else r["base"], alpha=r["alpha"], piv=r["piv"], surf=r["surf"], vis=vis, cl=self._cl())
        i = next((i for i, q in enumerate(self.fixed) if q["name"] == name and np.array_equal(q["base"].els[0], d["base"].els[0])), None)
        if i is None:
            n, k = name, 1
            while any(q["name"] == d["name"] for q in self.fixed):
                k += 1
                d["name"] = f"{n} ({k})"
            self.fixed.append(d)
        else:
            self.fixed[i] = d
        self._list_minus()
        self.win.status(_t("Mapa fixado: {0}. Muda alguma coisa e escolhe-o em «Subtrair».").format(d["name"]))

    def forget(self):
        """Projeto novo: os mapas fixados eram do anterior."""
        self.fixed, self.minus, self.less = [], None, None
        self._list_minus()

    def _list_minus(self):
        self.sub_c.clear()
        self.sub_c.addItem(_t("Nada"), None)
        for d in self.fixed:
            self.sub_c.addItem(d["name"], d["name"])
        i = next((i for i, d in enumerate(self.fixed) if d is self.minus), None)
        if i is None:
            self.minus = self.less = None
        self.sub_c.setCurrentIndex(0 if i is None else 1 + i)
        self.sub_c.setEnabled(bool(self.fixed))
        self.sub_c.view().setMinimumWidth(self.sub_c.view().sizeHintForColumn(0) + 24)
        self._scale()

    def _minus(self, *_):
        i = self.sub_c.currentIndex()
        self.minus, self.less, self.amp = self.fixed[i - 1] if i > 0 else None, None, {"mapa": self.amp.get("mapa", 1.)}
        self._scale()
        self._style()

    def _scale(self):
        """A escala da diferença é outra: a do mapa normal fica como estava."""
        k = self.var.currentIndex()
        self.lim.blockSignals(True)
        self.lim.setValue(self.amp.get(k, self.auto.get(k, 1.)) if self.minus else self.amp.get("mapa", 1.))
        self.lim.blockSignals(False)

    def _lim(self, v):
        self.amp[self.var.currentIndex() if self.minus else "mapa"] = v
        self._style()

    def _var(self, *_):
        self._scale()
        self._style()

    def _other_flow(self):
        """A solução fixada, com o vento ou o perfil rodado como no mapa à vista."""
        d = self.minus
        return F.Turned(d["base"], d["alpha"], d["piv"]) if self.res["turn"] and not d["surf"] else d["base"]

    def _subtract(self, k, z):
        """O mapa à vista menos o fixado, na mesma grelha, ou None enquanto se calcula."""
        g, d = self.g, self.minus
        tag = (d["name"], self.res["turn"], g.box)
        if self.less is None or self.less.tag != tag:
            if not (self.ltask and self.ltask.tag == tag):
                f, box = self._other_flow(), g.box

                def work(job, _):
                    q = self._vgrid(f, box) if d["vis"] else F.Grid(f, *box, 210, int(np.clip(210 * (box[3] - box[2]) / (box[1] - box[0]), 20, 260)))
                    q.now, q.tag = q.field(d["alpha"]), tag
                    q.now_p = q.cp(d["alpha"])
                    return q

                def done(q):
                    if self.ltask is t:
                        self.ltask = None
                    if self.minus is d and self.res:
                        self.less = q
                        self.win.status(_t("Pronto"))
                        self.paint()
                t = self.ltask = Task(work, done, lambda m: None)
                t.tag = tag
            self.win.status(_t("A calcular a diferença…"))           # na barra de baixo: um aviso por cima do mapa mudava-lhe o tamanho
            return None
        q = self.less
        p = np.stack(np.meshgrid(g.x, g.y), -1).reshape(-1, 2)
        s = q.sample(np.dstack([q.now_p if k == 0 else np.hypot(*q.now.transpose(2, 0, 1)), q.solid]).astype(float), p)
        return z - s[:, 0].reshape(z.shape), g.solid | (s[:, 1] > 0).reshape(z.shape)

    # -- ecrã inteiro e vídeo ----------------------------------------------------------------------
    def full(self, on):
        """Deixa só o mapa à vista."""
        ctl = not on or self.c_ctl.isChecked()
        for w in self.rows:
            w.setVisible(ctl)
        self.low.setVisible(not on)
        self.frow.setVisible(on)

    def _shot(self, W):
        """Uma imagem do vídeo: o mapa como está no ecrã, com uma faixa por baixo que diz o que é."""
        r, t = self.res, Plot.theme
        f, k = W / self.plot.width(), W / 1280
        H, bar = int(self.plot.height() * f), int(76 * k)
        im = QImage(W, (H + bar) // 2 * 2, QImage.Format_RGB32)          # o vídeo só aceita medidas pares
        im.fill(QColor(t["bg"]))
        p = QPainter(im)
        p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing | QPainter.SmoothPixmapTransform)
        self.plot.render(p, QRectF(0, 0, W, H), self.plot.viewport().rect())
        font = QFont(self.font())

        def text(x, y, s, px):
            font.setPixelSize(max(8, int(px * k)))
            p.setFont(font)
            p.setPen(QColor(t["ink"]))
            p.drawText(QRectF(x * k, H + y * k, W, 30 * k), Qt.AlignLeft | Qt.AlignVCenter, s)
        names = [self.win.els[i].name for i, _ in self.win.placed()]
        c = self.win.conditions()
        text(20, 7, (_t("{0} perfis").format(len(names)) if len(names) > 2 else " + ".join(names)) + f"   α = {r['alpha']:g}°" + (f"   Re {fmt_re(c.re)}" if r.get("vflow") and c else ""), 20)
        text(20, 38, _t("Com viscosidade, XFOIL") if r.get("vflow") else _t("Sem viscosidade"), 17)
        if self.legend.isVisibleTo(self):
            text(745, 8, self.var.currentText() + (" " + _t("(diferença)") if self.minus else ""), 17)
            p.translate(W - 1.25 * k * self.legend.width() - 20 * k, H + 20 * k)
            p.scale(1.25 * k, 1.25 * k)
            self.legend.render(p, QPoint(0, 0), renderFlags=QWidget.DrawChildren)
        p.end()
        return np.frombuffer(im.constBits(), np.uint8).reshape(im.height(), im.bytesPerLine() // 4, 4)[:, :im.width()].copy()

    def export(self, path="", seconds=6):
        """Grava as partículas a moverem-se com o ar."""
        if not self.res or self.stale:
            return self.win.warn(_t("Não há mapa para gravar."))
        if not path:
            mp4, gif = _t("Vídeo MP4 (*.mp4)"), _t("GIF animado (*.gif)")
            path, kind = QFileDialog.getSaveFileName(self, _t("Gravar vídeo do Escoamento…").rstrip("…"), _t("escoamento") + ".mp4", f"{mp4};;{gif}")
            if not path:
                return
            if os.path.splitext(path)[1].lower() not in (".mp4", ".gif"):
                path += ".gif" if kind == gif else ".mp4"
        short, was, tmp = path.lower().endswith(".gif"), self.c_part.isChecked(), filme.temp(path)
        W, fps = (800, 15) if short else (1280, 30)
        n = int(fps * (min(seconds, 4) if short else seconds))
        d = QProgressDialog(_t("A gravar o vídeo…"), _t("Cancelar"), 0, n, self)
        d.setWindowModality(Qt.WindowModal)
        d.setMinimumDuration(0)
        bad, done, r = "", False, self.res
        self.c_part.setChecked(True)
        self.anim.stop()

        def frame():
            for _ in range(2 if short else 1):               # o GIF tem metade das imagens: cada uma anda o dobro
                self._tick()
            return self._shot(W)
        try:
            for _ in range(20):                              # as partículas começam já espalhadas e com rasto
                self._tick()
            a = frame()
            h, w = a.shape[:2]
            with (filme.Gif(tmp, w, h, fps, [frame() for _ in range(6)]) if short else filme.Mp4(tmp, w, h, fps)) as v:
                for k in range(n):
                    v.add(frame())
                    d.setValue(k)
                    QApplication.processEvents()
                    if d.wasCanceled() or self.res is not r:
                        break
                else:
                    done = True
            if done:
                os.replace(tmp, path)
        except (OSError, ValueError) as ex:
            bad = str(ex)
        finally:
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            d.close()
            self.c_part.setChecked(was)
            if was and self.isVisible():
                self.anim.start()
        if bad:
            self.win.warn(_t("Não consegui gravar o vídeo.\n{0}").format(bad))
        elif done:
            self.win.status(_t("Vídeo gravado: {0}").format(path))
        return done

    def verify(self):
        r = self.res
        if not r or not self.win.need_jf():
            return
        if r["surf"] == 2:
            return self.win.warn(_t("No modo de água não há comparação: o JavaFoil 2.25 dá velocidades impossíveis nesse caso."))
        a, els = r["alpha"], self.win.jf_elements()
        o = self.win.jf_options()

        def work(job, _):
            h = self.win.jf.field(els, o, 0, a, 200, 40, 30, job)
            f = F.Flow([e.xy for e in els], r["surf"], a, r["piv"])
            ok = ~f.mask(h[:, :2])
            d = np.hypot(*(f.velocity(h[ok, :2], a) - h[ok, 2:4]).T)
            return len(d), d.mean(), np.percentile(d, 99)

        def done(q):
            self.win.status(_t("Comparação com o JavaFoil, sem viscosidade, em {0} pontos: diferença média {1:.5f} V, e abaixo de {2:.5f} V "
                               "em 99 % deles.").format(q[0], q[1], q[2]))
        Task(work, done, lambda m: m and self.win.warn(m))
