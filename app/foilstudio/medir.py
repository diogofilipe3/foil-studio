# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""As ferramentas de medir do mapa do Escoamento: linha de corte, camada limite, esteira, fendas e chão. As contas estão em sonda.py."""
import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QComboBox, QLabel, QSplitter, QVBoxLayout, QWidget

from . import sonda as D
from .idioma import _t
from .pages import button, hrow, muted
from .plots import Plot
from .widgets import Num, TableDialog

TOOLS = [("", _t("Nada")), ("corte", _t("Linha de corte")), ("camada", _t("Camada limite")), ("esteira", _t("Esteira")), ("fenda", _t("Fenda e chão"))]
WHAT = [("q", _t("Velocidade v/V")), ("cp", _t("Pressão Cp")), ("loss", _t("Energia perdida (%)"))]
TIPS = {"corte": _t("Arrasta as pontas A e B no mapa, ou escreve as posições. O gráfico mostra o ar de A até B."),
        "camada": _t("Arrasta o ponto ao longo da superfície. O gráfico mostra a velocidade do ar desde a parede para fora."),
        "esteira": _t("Arrasta o ponto para trás ou para a frente. O gráfico atravessa a esteira na perpendicular ao vento."),
        "fenda": _t("O ar no sítio mais apertado entre dois perfis, ou entre o ponto mais baixo de um perfil e o chão.")}


class Measure(QWidget):
    """Painel ao lado do mapa. O separador Escoamento chama refresh() sempre que o mapa muda."""

    def __init__(self, page):
        super().__init__()
        self.page, self.quiet, self.last, self.rows = page, False, None, None
        self.a, self.b, self.home, self.where = None, None, None, []
        self.pick = QComboBox()
        for k, n in TOOLS:
            self.pick.addItem(n, k)
        self.pick.setToolTip(_t("Mede o ar no mapa: abre um gráfico ao lado"))
        self.pick.currentIndexChanged.connect(self._tool)
        self.what = QComboBox()
        for k, n in WHAT:
            self.what.addItem(n, k)
        self.what.currentIndexChanged.connect(lambda *_: self.refresh())
        num = lambda v, lo, hi, st, dec, tip="", suf="": Num(v, lo, hi, st, dec, tip, suf)
        self.xy = [num(0, -100, 100, .05, 3, t) for t in (_t("x da ponta A"), _t("y da ponta A"), _t("x da ponta B"), _t("y da ponta B"))]
        for w in self.xy:
            w.setFixedWidth(72)
            w.valueChanged.connect(self._typed)
        self.el, self.side = QComboBox(), QComboBox()
        self.side.addItems([_t("Extradorso"), _t("Intradorso")])
        self.x = num(70, 0, 100, 5, 1, _t("Posição ao longo da corda, a partir do nariz"), " %")
        self.back = num(.5, .01, 20, .1, 2, _t("Distância atrás do bordo de fuga, em cordas"))
        self.place = QComboBox()
        for w in (self.el, self.place):
            w.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        for w in (self.el, self.side, self.place):
            w.currentIndexChanged.connect(lambda *_: self.refresh())
        for w in (self.x, self.back):
            w.setFixedWidth(78)
            w.valueChanged.connect(lambda *_: self.refresh())
        self.ctl = {}

        def box(k, *rows):
            w = QWidget()
            l = QVBoxLayout(w)
            l.setContentsMargins(0, 0, 0, 0)
            for r in rows:
                l.addLayout(hrow(*r))
            self.ctl[k] = w
            return w
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 0, 0, 0)
        self.tip = muted()
        lay.addWidget(self.tip)
        self.l_el = QLabel(_t("Perfil"))
        lay.addWidget(box("corte", (QLabel("A"), self.xy[0], self.xy[1], QLabel("B"), self.xy[2], self.xy[3]),
                          (button(_t("Vertical"), lambda: self._straight(0)), button(_t("Horizontal"), lambda: self._straight(1)))))
        lay.addWidget(box("camada", (self.l_el, self.el, self.side, QLabel("x"), self.x, self._closer())))
        lay.addWidget(box("esteira", (QLabel(_t("Cordas atrás do bordo de fuga")), self.back)))
        lay.addWidget(box("fenda", (QLabel(_t("Onde")), self.place, self._closer())))
        self.b_tab = button(_t("Tabela…"), self.table, tip=_t("Os pontos do gráfico, para copiar ou guardar em CSV"))
        self.l_what = QLabel(_t("Ver"))
        lay.addLayout(hrow(self.l_what, self.what, self.b_tab))
        self.chart = Plot("", "", fmt=("{:.4g}", "{:.4g}"))
        self.chart.setMinimumSize(260, 160)
        lay.addWidget(self.chart, 1)
        self.out = QLabel()
        self.out.setTextFormat(Qt.RichText)
        self.out.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.out)
        self.say = muted()
        lay.addWidget(self.say)
        self.setMinimumWidth(330)
        self.hide()

    def attach(self, plot):
        """Junta ao mapa a linha e as pontas de arrastar."""
        pi = plot.getPlotItem()
        self.line, self.shape = (pg.PlotCurveItem(connect="finite", antialias=True) for _ in range(2))
        self.grip = [pg.TargetItem(size=13, movable=True) for _ in range(2)]
        for it, z in ((self.line, 20), (self.shape, 21), (self.grip[0], 22), (self.grip[1], 22)):
            it.setZValue(z)
            it.setVisible(False)
            pi.addItem(it, ignoreBounds=True)
        self.plot = plot
        for i, g in enumerate(self.grip):
            g.sigPositionChanged.connect(lambda g, i=i: self._dragged(i, g))

    def _closer(self):
        return button(_t("Ver de perto"), self.zoom, tip=_t("Aproxima o mapa do sítio medido. «Enquadrar» volta atrás."))

    def zoom(self):
        x, y = self.line.getData()
        if self.page.res and self.line.isVisible() and x is not None and len(x):
            m, L = (.5 * (x[0] + x[-1]), .5 * (y[0] + y[-1])), max(np.hypot(x[-1] - x[0], y[-1] - y[0]), 1e-4)
            self.plot.getViewBox().setRange(xRange=(m[0] - 2.2 * L, m[0] + 2.2 * L), yRange=(m[1] - 1.6 * L, m[1] + 1.6 * L), padding=0)

    # -- o mapa à vista
    def flow(self):
        """(solução, ângulo, superfície, direção do vento) do mapa à vista."""
        r = self.page.res
        a = 0. if r["fixed"] else np.radians(r["alpha"])
        return r.get("vflow") or r["flow"], r["alpha"], r["surf"], np.array([np.cos(a), np.sin(a)])

    def twin(self):
        """O mapa fixado que se está a subtrair: (nome, solução, ângulo, superfície, vento), ou None."""
        p, d = self.page, self.page.minus
        if not d or not p.res:
            return None
        a = 0. if d["surf"] or p.res["turn"] else np.radians(d["alpha"])
        return d["name"], p._other_flow(), d["alpha"], d["surf"], np.array([np.cos(a), np.sin(a)])

    # -- entradas
    def tool(self):
        return self.pick.currentData()

    def _tool(self, *_):
        k = self.tool()
        new = bool(k) and self.isHidden()
        self.setVisible(bool(k))
        sp = self.parentWidget()
        if new and isinstance(sp, QSplitter):
            sp.setSizes([max(300, sp.width() - 400), 400])
        for n, w in self.ctl.items():
            w.setVisible(n == k)
        self.tip.setText(TIPS.get(k, ""))
        both = k in ("corte", "esteira", "fenda")
        self.l_what.setVisible(both)
        self.what.setVisible(both)
        self.refresh()

    def _typed(self, *_):
        if self.quiet or not self.page.res:
            return
        self.a, self.b = np.array([w.value() for w in self.xy]).reshape(2, 2)
        self.refresh()

    def _straight(self, k):
        """Endireita a linha sem lhe mudar o meio nem o comprimento."""
        if not self.page.res or self.a is None:
            return
        a, b = self.a, self.b
        m, L = .5 * (a + b), .5 * np.hypot(*(b - a))
        d = np.array([L, 0.]) if k else np.array([0., L])
        if self.page.res["surf"] == 1 and not k:                  # por baixo do chão não há ar
            d[1] = min(L, max(m[1], .01))
        self.a, self.b = m - d, m + d
        self.refresh()

    def _dragged(self, i, g):
        r = self.page.res
        if self.quiet or not r:
            return
        p = np.array([g.pos().x(), g.pos().y()])
        f, _, _, w = self.flow()
        k = self.tool()
        if k == "corte":
            if i:
                self.b = p
            else:
                self.a = p
        elif k == "camada":
            e, side, x = D.nearest_foot(f.els, p)
            self.quiet = True
            self.el.setCurrentIndex(e)
            self.side.setCurrentIndex(side)
            self.x.setValue(100 * x)
            self.quiet = False
        elif k == "esteira":
            self.quiet = True
            self.back.setValue(max(.01, float((p - D.tail(f.els, w)) @ w)))
            self.quiet = False
        self.refresh()

    # -- desenho
    def clear(self):
        self.a = self.b = self.home = None
        self.rows = None
        for it in (self.line, self.shape, *self.grip):
            it.setVisible(False)
        self.chart.set_data([], empty=_t("Ainda não há resultado"))
        self.out.setText("")
        self.say.setText("")

    def _fill(self, combo, items):
        """Atualiza uma lista sem perder a escolha."""
        if [combo.itemText(i) for i in range(combo.count())] == items:
            return
        k = max(0, combo.currentIndex())
        combo.blockSignals(True)
        combo.clear()
        combo.addItems(items)
        combo.setCurrentIndex(min(k, len(items) - 1))
        combo.blockSignals(False)

    def refresh(self):
        if self.quiet:
            return
        k, r = self.tool(), self.page.res
        if not k:
            for it in (self.line, self.shape, *self.grip):
                it.setVisible(False)
            return
        if not r:
            return self.clear()
        self.quiet = True
        try:
            ink = QColor(Plot.theme["accent"])
            self.line.setPen(pg.mkPen(ink, width=2.4))
            self.shape.setPen(pg.mkPen(Plot.theme["bad"], width=2))
            for g in self.grip:
                g.setPen(pg.mkPen(ink, width=2))
                g.setBrush(pg.mkBrush(Plot.theme["bg"]))
                g.setHoverPen(pg.mkPen(Plot.theme["bad"], width=2))
                g.setHoverBrush(pg.mkBrush(Plot.theme["bg"]))
            self.shape.setVisible(False)
            t = {"corte": self._cut, "camada": self._layer, "esteira": self._wake, "fenda": self._slot}[k]() or []
            self.say.setText(" ".join(t))
            self.say.setVisible(bool(t))
        finally:
            self.quiet = False

    def _lines(self, *pts):
        """Desenha no mapa a linha medida e põe as pontas de arrastar no sítio."""
        q = np.array(pts[0])
        self.line.setData(q[:, 0], q[:, 1])
        self.line.setVisible(True)
        for i, g in enumerate(self.grip):
            g.setLabel("AB"[i] if len(pts) == 3 else None, dict(color=Plot.theme["accent"], offset=(12, -4)))
            g.setVisible(i < len(pts) - 1)
            if i < len(pts) - 1:
                p = pts[i + 1]
                g.setPos(float(p[0]), float(p[1]))

    def _numbers(self, rows, other=None):
        """[(nome, valor, valor na outra montagem)]"""
        t = "".join(f"<tr><td style='padding-right:14px'>{n}</td><td style='padding-right:14px'><b>{v}</b></td>" + (f"<td>{o}</td>" if other else "") + "</tr>" for n, v, o in rows)
        head = f"<tr><td></td><td style='padding-right:14px'>{_t('Este')}</td><td>{esc(other)}</td></tr>" if other else ""
        self.out.setText(f"<table>{head}{t}</table>")

    def _value(self, o):
        k = self.what.currentData()
        return 100 * o["loss"] if k == "loss" else o[k]

    def _limits(self):
        """Uma linha pelo meio da montagem, de cima a baixo do que se vê ao abrir."""
        f, _, surf, _ = self.flow()
        x0, x1, y0, y1 = self.page.plot.home
        q, m = np.vstack(f.els), .04 * (y1 - y0)
        x = q[:, 0].min() + .5 * np.ptp(q[:, 0])
        return np.array([[x, max(y0 + m, 0. if surf == 1 else -9e9)], [x, min(y1 - m, 0. if surf == 2 else 9e9)]])

    def _need(self):
        """A camada limite e a esteira só existem no mapa com viscosidade. Devolve o aviso, ou vazio."""
        if self.page.res.get("vflow"):
            return ""
        self.line.setVisible(False)
        for g in self.grip:
            g.setVisible(False)
        self.rows = None
        self._numbers([])
        self._plot([], "", "", empty=_t("Precisa do mapa com viscosidade"))
        why = self.page._why()
        return _t("Aqui o mapa não tem viscosidade: {0}.").format(why) if why else _t("À espera do cálculo do XFOIL para este ângulo.") if not self.page.res.get("vfail") else _t("O XFOIL não convergiu neste ângulo")

    def _cut(self):
        f, a, surf, _ = self.flow()
        if self.a is None:
            self.a, self.b = self._limits()
        if np.hypot(*(self.b - self.a)) < 1e-4:
            self.b = self.a + [0, 1e-3]
        for w, v in zip(self.xy, np.array([self.a, self.b]).ravel()):
            w.setValue(float(v))
        self._lines([self.a, self.b], self.a, self.b)
        o, tw = D.cut(f, a, self.a, self.b, surf), self.twin()
        s, z = [dict(x=o["s"], y=self._value(o), slot=0, name=_t("Este") if tw else "", width=2.2)], None
        if tw:
            z = D.cut(tw[1], tw[2], self.a, self.b, tw[3])
            s.append(dict(x=z["s"], y=self._value(z), slot=3, dash=2, name=tw[0]))
        self._plot(s, _t("Distância a partir de A (cordas)"), self.what.currentText(), up=self.what.currentData() == "cp")
        self.rows = ["s", "x", "y", "v/V", "Cp", _t("Energia perdida (%)")], np.column_stack([o["s"], o["xy"], o["q"], o["cp"], 100 * o["loss"]])
        if not np.isfinite(o["q"]).any():
            self._numbers([])
            return [_t("A linha está toda fora do ar.")]
        g = lambda v, h, fm: "–" if v is None or not np.isfinite(v["q"]).any() else fm.format(h(v))
        self._numbers([(_t("Velocidade máxima"), *(g(v, lambda v: np.nanmax(v["q"]), "{:.3f}") for v in (o, z))), (_t("Velocidade mínima"), *(g(v, lambda v: np.nanmin(v["q"]), "{:.3f}") for v in (o, z))),
                       (_t("Cp mais baixo"), *(g(v, lambda v: np.nanmin(v["cp"]), "{:.3f}") for v in (o, z)))], tw and tw[0])

    def _layer(self):
        no = self._need()
        self.el.setVisible(False)                             # o mapa com viscosidade tem sempre um só perfil
        self.l_el.setVisible(False)
        if no:
            return [no]
        f, side, x = self.flow()[0], self.side.currentIndex(), self.x.value() / 100
        L, tw = D.layer(f, side, x), self.twin()
        z = D.layer(tw[1], side, x) if tw and hasattr(tw[1], "both") else None
        k = 1000 / L["chord"]
        s = [dict(x=L["u"], y=k * L["s"], slot=0, width=2.2, name=_t("Este") if z else "")]
        if z:
            s.append(dict(x=z["u"], y=1000 / z["chord"] * z["s"], slot=3, dash=2, name=tw[0]))
        d = L["delta"]
        self._plot(s, _t("Velocidade ao longo da superfície v/V"), _t("Distância à parede (‰ da corda)"), h=[(k * d, "δ")] if np.isfinite(d) else [], v=[(0, "")] if L["u"].min() < -.01 else [])
        self.rows = [_t("Distância à parede (‰ da corda)"), "v/V", _t("Velocidade sem perdas")], np.column_stack([k * L["s"], L["u"], L["ue"]])
        self._lines([L["p"], L["p"] + L["s"][-1] * L["n"]], L["p"])
        w = L["p"] + L["s"][:, None] * L["n"] + (.09 * L["chord"] * L["u"])[:, None] * L["t"]          # o perfil de velocidades desenhado no sítio
        self.shape.setData(w[:, 0], w[:, 1])
        self.shape.setVisible(True)
        th = lambda v, q: "–" if v is None or not np.isfinite(v[q]) else f"{1000 / v['chord'] * v[q]:.2f}"
        kind = lambda v: "–" if v is None else _t("separada") if v["cf"] < 0 else _t("turbulenta") if v["turb"] else _t("laminar")
        self._numbers([(_t("Camada limite"), kind(L), kind(z)), (_t("Espessura δ (‰ da corda)"), th(L, "delta"), th(z, "delta")), (_t("Deslocamento δ* (‰)"), th(L, "d1"), th(z, "d1")),
                       (_t("Quantidade de movimento θ (‰)"), th(L, "d2"), th(z, "d2")), (_t("Fator de forma H"), *("–" if v is None else f"{v['H']:.2f}" for v in (L, z))),
                       (_t("Atrito Cf"), *("–" if v is None else f"{v['cf']:.5f}" for v in (L, z)))], tw[0] if z else None)
        if L["cf"] < 0:
            return [_t("O ar junto à parede anda para trás: está separado aqui.")]
        if L["turb"] and L["H"] > 2.4 and x > .1:
            return [_t("H acima de 2,4: o ar está perto de se separar.")]

    def _wake(self):
        no = self._need()
        if no:
            return [no]
        (f, a, _, w), tw = self.flow(), self.twin()
        o = D.wake(f, a, w, self.back.value())
        z = D.wake(tw[1], tw[2], tw[4], self.back.value()) if tw and hasattr(tw[1], "both") else None
        s = [dict(x=self._value(o), y=o["s"], slot=0, width=2.2, name=_t("Este") if z else "")]
        if z:
            s.append(dict(x=self._value(z), y=z["s"], slot=3, dash=2, name=tw[0]))
        self._plot(s, self.what.currentText(), _t("Altura (cordas)"), h=[(o["a"], ""), (o["b"], "")] if o["found"] else [])
        self._lines([o["centre"] + o["s"][0] * o["up"], o["centre"] + o["s"][-1] * o["up"]], o["centre"])
        self.rows = [_t("Altura em relação ao bordo de fuga (cordas)"), "v/V", "Cp", _t("Energia perdida (%)")], np.column_stack([o["s"], o["q"], o["cp"], 100 * o["loss"]])
        if not o["found"]:
            self._numbers([])
            return [_t("Aqui já não se vê a esteira.")]
        g = lambda v, q: "–" if v is None or not v["found"] else f"{v[q]:.3f}"
        self._numbers([(_t("Largura (cordas)"), *(g(v, "width") for v in (o, z))), (_t("Velocidade mínima"), *(g(v, "low") for v in (o, z))), (_t("Altura do meio (cordas)"), *(g(v, "mid") for v in (o, z)))], tw[0] if z else None)

    def _slot(self):
        name = lambda k: _t("Perfil {0} e chão").format(k[0] + 1) if k[1] is None else _t("Perfis {0} e {1}").format(k[0] + 1, k[1] + 1)
        f, a, surf, _ = self.flow()
        w = D.places(f.els, surf)
        self._fill(self.place, [name(k) for k, *_ in w])
        if not w:
            self.line.setVisible(False)
            for g in self.grip:
                g.setVisible(False)
            self.rows = None
            self._numbers([])
            self._plot([], "", "", empty=_t("Não há fenda nem chão"))
            return [_t("Esta ferramenta precisa de dois perfis a menos de uma corda um do outro, ou de chão.")]
        k, p, q = w[max(0, self.place.currentIndex())]
        o, tw, z = D.slot(f, a, p, q, surf), self.twin(), None
        if tw:
            z = next((D.slot(tw[1], tw[2], *u[1:], tw[3]) for u in D.places(tw[1].els, tw[3]) if u[0] == k), None)
        s = [dict(x=self._value(o), y=100 * o["s"], slot=0, width=2.2, name=_t("Este") if z else "")]
        if z:
            s.append(dict(x=self._value(z), y=100 * z["s"], slot=3, dash=2, name=tw[0]))
        self._plot(s, self.what.currentText(), _t("Distância (% da corda)"))
        self._lines([p, q])
        self.rows = [_t("Distância ao perfil {0} (% da corda)").format(k[0] + 1), "v/V", "Cp"], np.column_stack([100 * o["s"], o["q"], o["cp"]])
        g = lambda v, q, fm, m=1: "–" if v is None or not np.isfinite(v[q]) else fm.format(m * v[q])
        self._numbers([(_t("Abertura (% da corda)"), *(g(v, "size", "{:.2f}", 100) for v in (o, z))), (_t("Velocidade média"), *(g(v, "mean", "{:.3f}") for v in (o, z))),
                       (_t("Velocidade máxima"), *(g(v, "top", "{:.3f}") for v in (o, z))), (_t("Caudal (V × corda)"), *(g(v, "flow", "{:.4f}") for v in (o, z)))], tw[0] if z else None)
        return [_t("Sem viscosidade: na realidade a camada limite tapa parte da passagem, e passa menos ar.")]

    def _plot(self, series, x, y, h=(), v=(), up=False, empty=""):
        self.chart.set_labels(x, y)
        self.chart.getPlotItem().invertY(bool(up))
        self.chart.set_data(series, hlines=h, vlines=v, empty=empty)

    def table(self):
        if self.rows is None:
            return self.page.win.status(_t("Ainda não há resultados."))
        heads, z = self.rows
        z = z[np.isfinite(z).all(1)]
        TableDialog(self, self.pick.currentText(), heads, z.tolist(), ["{:.5g}"] * len(heads)).exec()


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;")
