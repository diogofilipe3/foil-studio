# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Resultados, Alturas ao chão: o mesmo ângulo a alturas diferentes, no JavaFoil, para ver onde a força é maior."""
import hashlib

import numpy as np
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from .flow import rotate
from .idioma import _t
from .javafoil import Element
from .pages import button, hrow, muted
from .plots import Plot
from .widgets import Num, TableDialog, Task

NEAR = .1                                              # abaixo desta altura, em cordas, o JavaFoil exagera


def at_height(els, pivot, alpha, h):
    """Sobe ou desce a montagem até o ponto mais baixo, já com o ângulo dado, ficar à altura h do chão."""
    dy = h - min(float(rotate(e, -alpha, pivot)[:, 1].min()) for e in els)
    return [np.asarray(e, float) + [0., dy] for e in els], (pivot[0], pivot[1] + dy)


def heights(a, b, n):
    """As alturas pedidas, mais juntas perto do chão."""
    a, b = sorted((a, b))
    return sorted({round(float(h), 4) for h in np.geomspace(a, b, int(n))})


class HeightPanel(QWidget):
    def __init__(self, page):
        super().__init__()
        self.page, self.win, self.series, self.task, self.turn = page, page.win, [], None, 0
        tip = _t("Do ponto mais baixo da montagem até ao chão, já com o ângulo, em cordas")
        self.al = Num(0, -40, 40, 1, 2, _t("Ângulo de ataque"), " °")
        self.h0, self.h1 = Num(.1, .001, 1000, .02, 3, tip), Num(1, .001, 1000, .1, 3, tip)
        self.n = Num(12, 1, 200, 1, 0, _t("Quantas alturas calcular. Ficam mais juntas perto do chão, onde a força muda mais depressa."))
        for w in (self.al, self.h0, self.h1, self.n):
            w.setFixedWidth(78)
        self.b_go = button(_t("Calcular"), self.run, True, _t("Calcula com o JavaFoil a montagem de agora, com solo, mesmo que na Montagem não haja solo"))
        self.b_stop = button(_t("Cancelar"), self.cancel)
        self.b_tab = button(_t("Tabela…"), self.table)
        self.b_clear = button(_t("Limpar"), self.wipe, tip=_t("Tira do gráfico todas as séries de alturas"))
        self.say = QLabel()
        self.say.setWordWrap(True)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addLayout(hrow(QLabel(_t("Ângulo α")), self.al, QLabel(_t("Altura de")), self.h0, QLabel(_t("até")), self.h1, QLabel(_t("quantas")), self.n, self.b_go, self.b_stop))
        lay.addWidget(self.say)
        self.p_cl, self.p_cd = Plot(_t("Altura ao chão (cordas)"), "CL"), Plot(_t("Altura ao chão (cordas)"), "CD", fmt=("{:.4g}", "{:.5f}"), legend=False)
        row = QHBoxLayout()
        for p in (self.p_cl, self.p_cd):
            p.setMinimumSize(170, 130)
            row.addWidget(p)
        lay.addLayout(row, 1)
        lay.addLayout(hrow(self.b_tab, self.b_clear))
        lay.addWidget(muted(_t("Cada «Calcular» junta uma série: muda o flap ou o ângulo e compara. Abaixo de {0} cordas o JavaFoil exagera a força: na "
                               "realidade a camada limite tapa a passagem e a força acaba por cair.").format("0,1")))
        self.heads = [_t("Série"), _t("Altura (cordas)"), "CL", "CD", "CL/CD", "CM"]
        self._busy()

    def _busy(self):
        on = self.task is not None
        self.b_go.setEnabled(not on)
        self.b_stop.setEnabled(on)
        for b in (self.b_tab, self.b_clear):
            b.setEnabled(bool(self.series))

    def _say(self, t, bad=False):
        self.say.setObjectName("warn" if bad else "")
        self.say.style().unpolish(self.say)
        self.say.style().polish(self.say)
        self.say.setText(t)
        self.say.setVisible(bool(t))

    def run(self):
        w = self.win
        c = w.conditions()
        if self.task or c is None or not w.design_ok:
            return
        placed = w.placed()
        if not placed:
            return self._say(_t("Não há perfis visíveis na montagem."), True)
        if not w.jf.ready:
            return self._say(_t("O JavaFoil não está ligado. Vê o separador JavaFoil."), True)
        for q in (self.al, self.h0, self.h1, self.n):
            q.interpretText()
        a, hs, o = self.al.value(), heights(self.h0.value(), self.h1.value(), self.n.value()), w.jf_options()
        o.aspect, o.sweep, o.surface = 0, 0, 1
        els, piv, xt = [(w.els[i].name, xy) for i, xy in placed], tuple(w.pivot), [max(0., v) for v in (c.xtr_top, c.xtr_bot)]
        name = " + ".join(n for n, _ in els) + f", α = {a:g}°"
        ident = [name, repr([np.round(rotate(xy, 0) - placed[0][1][0], 6).tolist() for _, xy in els]), a, c.re, c.mach, o.stall, o.transition, o.rough, *xt]
        self._say(_t("A calcular…"))
        turn = self.turn

        def work(job, progress):
            out = []
            for k, h in enumerate(hs):
                up, p = at_height([xy for _, xy in els], piv, a, h)
                o.pivot = p
                q = w.jf.polar([Element(n, e) for (n, _), e in zip(els, up)], o, c.mach, [c.re], a, a, 1., *xt, job=job)[0]
                if len(q["alpha"]):
                    out.append([h] + [float(q[n][0]) for n in ("cl", "cd", "cm")])
                progress(k + 1)
            return out

        def done(r):
            self.task = None
            if turn == self.turn:
                if r:
                    self._add(dict(name=name, ident=hashlib.sha1(repr(ident).encode()).hexdigest(), re=float(c.re), mach=float(c.mach), rows=r))
                    self._say("")
                else:
                    self._say(_t("O JavaFoil não deu nenhum ponto."), True)
            self._busy()
            self.page.refresh()

        def fail(m):
            self.task = None
            self._say(m or _t("Cálculo cancelado."), True)
            self._busy()
        self.task = Task(work, done, fail, lambda k: self._say(_t("Altura {0} de {1}…").format(k, len(hs))) if turn == self.turn else None)
        self._busy()

    def _add(self, s):
        """Junta uma série. A mesma montagem nas mesmas condições troca a que lá estava, e dois nomes iguais numeram-se."""
        i = next((i for i, q in enumerate(self.series) if q["ident"] == s["ident"]), None)
        if i is not None:
            s["name"] = self.series[i]["name"]
            self.series[i] = s
        else:
            base, k = s["name"], 1
            while any(q["name"] == s["name"] for q in self.series):
                k += 1
                s["name"] = f"{base} ({k})"
            self.series.append(s)
        self.win.dirty = True

    def cancel(self):
        if self.task:
            self.task.cancel()

    def wipe(self):
        self.series = []
        self.win.dirty = True
        self._say("")
        self._busy()
        self.page.refresh()

    # -- desenho ---------------------------------------------------------------------------------
    def charts(self):
        """[(curvas, eixo x, eixo y)] da força e da resistência."""
        from .pages_res import new_hue
        used, out = [], ([], [])
        down = bool(self.series) and np.mean([r[1] for s in self.series for r in s["rows"]]) < 0
        for s in self.series:
            used.append(new_hue(set(used)))
            v = np.array(s["rows"])
            for o, y in zip(out, ((-1 if down else 1) * v[:, 1], v[:, 2])):
                o.append(dict(name=s["name"], x=v[:, 0], y=y, slot=used[-1], symbol=7, width=1.8))
        x = _t("Altura ao chão (cordas)")
        return [(out[0], x, _t("Força para baixo (−CL)") if down else "CL"), (out[1], x, "CD")]

    def best(self):
        """Uma frase por série: onde a força é maior."""
        t = []
        for s in self.series:
            v = np.array(s["rows"])
            if len(v) < 3:
                continue
            k = int(np.argmax(np.abs(v[:, 1])))
            t.append(_t("{0}: maior força a {1:g} cordas, CL {2:.3f}.").format(s["name"], v[k, 0], v[k, 1]) + (_t(" É a altura mais baixa da série: a força pode ainda subir mais abaixo.") if k == int(np.argmin(v[:, 0])) else ""))
        re_ = {(s["re"], s["mach"]) for s in self.series}
        if len(re_) > 1:
            t.append(_t("Atenção: as séries não têm todas o mesmo Reynolds e Mach."))
        return " ".join(t)

    def draw(self):
        a, b = self.charts()
        for p, (s, x, y) in ((self.p_cl, a), (self.p_cd, b)):
            p.set_labels(x, y)
            p.set_data(s, vlines=[(NEAR, "")] if s and min(q["x"].min() for q in s) < NEAR else [], empty=_t("Ainda não há resultado"))
        if not self.task and self.say.objectName() != "warn":
            self._say(self.best())
        self._busy()

    def rows(self):
        return [[s["name"], f"{h:g}", f"{cl:.4f}", f"{cd:.5f}", f"{cl / cd:.1f}" if cd > 0 else "–", f"{cm:.4f}"] for s in self.series for h, cl, cd, cm in s["rows"]]

    def table(self):
        if self.series:
            TableDialog(self, _t("Alturas ao chão"), self.heads, self.rows(), ["{}"] * len(self.heads)).exec()

    # -- guardar com o projeto -----------------------------------------------------------------------
    def clear(self):
        self.cancel()
        self.turn += 1
        self.series, self.task = [], None
        self._say("")
        self._busy()

    def dump(self):
        return [dict(heights=s) for s in self.series]

    def load(self, s):
        rows = [[float(v) for v in r] for r in s["rows"]]
        if rows and all(len(r) == 4 and np.isfinite(r).all() for r in rows):
            self.series.append(dict(name=str(s["name"]), ident=str(s["ident"]), re=float(s["re"]), mach=float(s["mach"]), rows=rows))
