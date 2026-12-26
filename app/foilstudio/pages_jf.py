# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Superfície, Asa e JavaFoil: o que só o JavaFoil calcula, e a ligação a ele."""
import os
import re

import numpy as np
from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QComboBox, QFileDialog, QGridLayout, QLabel, QPlainTextEdit, QSplitter, QVBoxLayout, QWidget

from . import engine as E
from . import javafoil as J
from .pages import button, hrow, muted
from .plots import Plot
from .widgets import Num, TableDialog, Task, fmt_re


def head(text):
    l = QLabel(text)
    l.setObjectName("h")
    return l


def warn_label():
    m = QLabel()
    m.setObjectName("warn")
    m.setWordWrap(True)
    m.hide()
    return m


NO_WATER = "O modo de água do JavaFoil 2.25 dá velocidades impossíveis (várias vezes V no nariz de um perfil simétrico a 0°), por isso não é usado aqui. O efeito da água está no separador Escoamento."

# chave, nome, rótulo do eixo, código do cartão Velocity (None: camada limite)
QUANT = [("cp", "Pressão Cp", "Cp", 1), ("v", "Velocidade v/V", "v/V", 0), ("m", "Mach local", "Mach", 2),
         ("d1", "Espessura de deslocamento δ*", "δ*", None), ("d2", "Espessura de quantidade de movimento θ", "θ", None),
         ("d3", "Espessura de energia δ₃", "δ₃", None), ("cf", "Atrito superficial Cf", "Cf", None), ("h12", "Fator de forma H₁₂", "H₁₂", None),
         ("h32", "Fator de forma H₃₂", "H₃₂", None), ("re2", "Reynolds local Reθ", "Reθ", None), ("y1", "Altura da primeira célula para CFD, y⁺ = 1", "y₁ (%)", None)]


class SurfacePage(QWidget):
    """Distribuições do JavaFoil ao longo de todos os perfis, a vários ângulos."""

    def __init__(self, win):
        super().__init__()
        self.win, self.task, self.stale, self.res = win, None, True, None
        self.q = QComboBox()
        for k, t, _, _ in QUANT:
            self.q.addItem(t, k)
        self.a0, self.a1, self.da = Num(0, -40, 40, 1, 2), Num(8, -40, 40, 1, 2), Num(4, .1, 20, 1, 2)
        for w in (self.a0, self.a1, self.da):
            w.setFixedWidth(70)
            w.valueChanged.connect(lambda *_: self.timer.start())
        self.q.currentIndexChanged.connect(lambda *_: self.timer.start())
        self.timer = QTimer(self, singleShot=True, interval=250)
        self.timer.timeout.connect(self.run)
        self.msg = warn_label()
        self.info = muted()
        self.plot = Plot("x", "Cp", invert_y=True)
        self.body = Plot("x", "y", aspect=True, legend=False)
        sp = QSplitter(Qt.Vertical)
        sp.addWidget(self.plot)
        sp.addWidget(self.body)
        sp.setSizes([520, 180])
        self.tab = button("Tabela…", self.table)
        lay = QVBoxLayout(self)
        lay.addWidget(muted("Calculado pelo JavaFoil para todos os perfis visíveis da montagem, com solo se estiver ligado."))
        lay.addLayout(hrow(self.q, 12, QLabel("α de"), self.a0, QLabel("a"), self.a1, QLabel("passo"), self.da, button("Calcular", self.run, True), self.tab))
        lay.addWidget(self.msg)
        lay.addWidget(sp, 1)
        lay.addWidget(self.info)

    def _note(self, t):
        self.msg.setText(t)
        self.msg.setVisible(bool(t))

    def invalidate(self):
        self.stale = True
        if self.win.tabs.currentWidget() is self:
            self.timer.start()

    def shown(self):
        if self.stale:
            self.timer.start(0)

    def run(self):
        self.timer.stop()
        w = self.win
        if not w.jf.ready:
            self._note("Este separador precisa do JavaFoil. " + w.p_jf.missing_text())
            return self.plot.set_data([], empty="Sem JavaFoil")
        c = w.conditions()
        if c is None or not w.placed():
            return
        if w.surface == 2:
            return self._note(NO_WATER)
        from .assembly import problems
        bad = problems([(i + 1, xy) for i, xy in w.placed()], w.surface)
        if bad:
            return self._note(" ".join(bad) + " Corrige a posição no separador Montagem.")
        al = E.Engine.sweep_values(min(self.a0.value(), self.a1.value()), max(self.a0.value(), self.a1.value()), self.da.value())
        if len(al) > 8:
            return self._note("São no máximo 8 ângulos de cada vez, para o gráfico se conseguir ler. Aumenta o passo.")
        for a in al:
            bad = problems([(i + 1, xy) for i, xy in w.placed()], w.surface, a, w.pivot)
            if bad:
                return self._note(" ".join(bad) + " Muda o intervalo de ângulos ou sobe a montagem.")
        k, name, yl, code = QUANT[self.q.currentIndex()]
        els, o, idx = w.jf_elements(), w.jf_options(), [i for i, _ in w.placed()]
        xt = [max(0., v) for v in (c.xtr_top, c.xtr_bot)]
        if self.task:
            self.task.cancel()
        self.stale = False

        def work(job, _):
            if code is not None:
                r = w.jf.velocity(els, o, c.mach, al[0], al[-1], self.da.value(), code, job)
                return dict(alphas=r["alphas"], xy=[e[:, :2] for e in r["elements"]], y=[e[:, 2:] for e in r["elements"]], cps=r["cps"], mcr=r["mcr"])
            b = [w.jf.boundary(els, o, c.mach, a, c.re, *xt, job=job) for a in al]
            return dict(alphas=list(al), xy=[np.stack([e["x"], e["y"]], 1) for e in b[0]],
                        y=[np.stack([q[i][k] for q in b], 1) for i in range(len(b[0]))], cps=None, mcr=None)

        def done(r):
            if self.task is not t:
                return
            self.task = None
            r.update(name=name, yl=yl, key=k, idx=idx, mach=c.mach)
            self.res = r
            self._note("")
            self.draw()

        def fail(m):
            if self.task is t:
                self.task = None
                self._note(m)

        t = self.task = Task(work, done, fail)

    def draw(self):
        r = self.res
        self.plot.getPlotItem().invertY(r["key"] == "cp")
        self.plot.set_labels("x", r["yl"], r["name"])
        many = len(r["xy"]) > 1
        ser = []
        for i, a in enumerate(r["alphas"]):
            for e, (xy, y) in enumerate(zip(r["xy"], r["y"])):
                v = y[:, i].astype(float).copy()
                if r["key"] in ("h12", "h32"):
                    v[v <= 0] = np.nan
                ser.append(dict(name=f"α = {a:g}°" + (f", perfil {r['idx'][e] + 1}" if many else ""), x=xy[:, 0], y=v, slot=i, dash=e % 4, width=1.8, legend=e == 0 or len(r["alphas"]) * len(r["xy"]) <= 10))
        self.plot.set_data(ser)
        self.body.set_data([dict(name=f"Perfil {i + 1}", x=xy[:, 0], y=xy[:, 1], slot="muted", fill=True) for i, xy in zip(r["idx"], r["xy"])])
        t = "Cada cor é um ângulo" + (" e cada traço é um perfil." if many else ".")
        if r["cps"]:
            t += "   Mach crítico: " + ",  ".join(f"{m:.2f} a {a:g}°" for a, m in zip(r["alphas"], r["mcr"]) if np.isfinite(m))
        self.info.setText(t)

    def table(self):
        r = self.res
        if not r:
            return self.win.status("Ainda não há resultados.")
        rows = [[i + 1, *p, *v] for i, xy, y in zip(r["idx"], r["xy"], r["y"]) for p, v in zip(xy, y)]
        TableDialog(self, r["name"], ["Perfil", "x", "y"] + [f"{r['yl']} a {a:g}°" for a in r["alphas"]], rows,
                    ["{:d}", "{:.5f}", "{:.5f}"] + ["{:.6g}"] * len(r["alphas"])).exec()


# --------------------------------------------------------------------------

class WingPage(QWidget):
    """Cartão Aircraft: polares com carga alar constante."""
    G = 9.80665
    NU = 14.56          # viscosidade cinemática fixa do JavaFoil 2.25, em 10⁻⁶ m²/s

    def __init__(self, win):
        super().__init__()
        self.win, self.task, self.res = win, None, None
        N = lambda v, lo, hi, st, d=2, suf="", tip="": Num(v, lo, hi, st, d, tip, suf)
        self.w0, self.w1, self.dw = N(5, .01, 5000, 5), N(15, .01, 5000, 5), N(5, .01, 5000, 5)
        self.a0, self.a1, self.da = N(-2, -40, 40, 1), N(12, -40, 40, 1), N(1, .1, 10, .5)
        self.ch = N(.2, .001, 100, .05, 3, " m", "Corda média da asa")
        self.rho = N(1.225, .001, 2000, .05, 4, " kg/m³", "1,225 é o ar ao nível do mar")
        self.nu = N(self.NU, .01, 1000, .5, 2, "", "Viscosidade cinemática, em 10⁻⁶ m²/s. Ar ao nível do mar: 14,6. Água a 20 °C: 1,0. Muda com a altitude e a temperatura.")
        self.ar = N(10, 0, 100, 1, 0, "", "Envergadura / corda média. 0 é asa infinita, sem resistência induzida.")
        for w in (self.w0, self.w1, self.dw, self.a0, self.a1, self.da, self.ar, self.nu):
            w.setFixedWidth(74)
        for w in (self.ch, self.rho):
            w.setFixedWidth(112)
        self.go = button("Calcular", self.run, True)
        self.msg = warn_label()
        self.best = QLabel()
        self.best.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.plots = [Plot("CD", "CL"), Plot("CL", "CL/CD", legend=False), Plot("Velocidade (m/s)", "Descida (m/s)", legend=False, invert_y=True), Plot("CL", "Reynolds", legend=False)]
        g = QGridLayout()
        g.setSpacing(8)
        for i, p in enumerate(self.plots):
            g.addWidget(p, i // 2, i % 2)
        lay = QVBoxLayout(self)
        lay.addWidget(muted("Uma asa em voo muda de velocidade quando muda de CL, porque o peso é fixo. Aqui o JavaFoil acerta o Reynolds em cada ponto "
                            "para a carga alar indicada e junta a resistência induzida do alongamento. A velocidade e a descida são tiradas do CL e do CD dele."))
        lay.addLayout(hrow(QLabel("Carga alar (kg/m²) de"), self.w0, QLabel("a"), self.w1, QLabel("passo"), self.dw, 12, QLabel("α de"), self.a0, QLabel("a"), self.a1, QLabel("passo"), self.da))
        lay.addLayout(hrow(QLabel("Corda"), self.ch, QLabel("Alongamento"), self.ar, QLabel("Densidade"), self.rho, QLabel("Viscosidade (10⁻⁶ m²/s)"), self.nu))
        lay.addLayout(hrow(self.go, button("Tabela…", self.table)))
        lay.addWidget(self.msg)
        lay.addLayout(g, 1)
        lay.addWidget(self.best)
        for p in self.plots:
            p.set_data([], empty="Carrega em Calcular")

    def _note(self, t):
        self.msg.setText(t)
        self.msg.setVisible(bool(t))

    def invalidate(self):
        if self.res:
            self._note("A geometria ou as condições mudaram desde este cálculo.")

    def run(self):
        w = self.win
        c = w.conditions()
        if c is None or not w.need_jf() or self.task:
            return
        if w.surface == 2:
            return self._note(NO_WATER)
        if not w.check_assembly():
            return
        if (self.w1.value() - self.w0.value()) / self.dw.value() > 8.01:
            return self._note("São no máximo 8 cargas alares de cada vez. Aumenta o passo.")
        o = w.jf_options()
        o.aspect = int(self.ar.value())
        els, xt = w.jf_elements(), [max(0., v) for v in (c.xtr_top, c.xtr_bot)]
        wl = [self.w0.value(), max(self.w0.value(), self.w1.value()), self.dw.value()]
        al = [min(self.a0.value(), self.a1.value()), max(self.a0.value(), self.a1.value()), self.da.value()]
        # O JavaFoil tem a viscosidade fixa e arredonda a corda ao milímetro. Como só o Reynolds conta,
        # calcula-se com uma corda de 10 m e a densidade que dá o mesmo Reynolds.
        rho, chord = self.rho.value(), 10.
        o.density = rho * (chord * self.nu.value() / (self.ch.value() * self.NU)) ** 2
        self.go.setEnabled(False)

        def done(r):
            self.task = None
            self.go.setEnabled(True)
            down = sum(np.nanmean(p["cl"]) for p in r) < 0
            self._note("Esta montagem puxa para baixo na maior parte dos ângulos. A velocidade e a descida só existem onde o CL é positivo." if down else "")
            for p in r:
                with np.errstate(divide="ignore", invalid="ignore"):
                    p["v"] = np.where(p["cl"] > .02, np.sqrt(2 * p["ws"] * self.G / (rho * np.maximum(p["cl"], .02))), np.nan)
                    p["ld"] = p["cl"] / p["cd"]
                    p["sink"] = p["v"] * p["cd"] / p["cl"]
            self.res = r
            self.draw()

        def fail(m):
            self.task = None
            self.go.setEnabled(True)
            self._note(m)

        self.task = Task(lambda job, _: parse_aircraft(w.jf.aircraft(els, o, wl, al, chord, *xt, job=job)), done, fail)

    def draw(self):
        for pl, (x, y) in zip(self.plots, (("cd", "cl"), ("cl", "ld"), ("v", "sink"), ("cl", "re"))):
            pl.set_data([dict(name=f"{p['ws']:g} kg/m²", x=p[x], y=p[y], slot=i, symbol=4, extra=[f"α = {a:g}°" for a in p["alpha"]]) for i, p in enumerate(self.res)])
        t = []
        for p in self.res:
            if np.isfinite(p["sink"]).any():
                i, j = int(np.nanargmax(np.where(np.isfinite(p["v"]), p["ld"], np.nan))), int(np.nanargmin(p["sink"]))
                t.append(f"{p['ws']:g} kg/m²:  melhor CL/CD {p['ld'][i]:.1f} a {p['v'][i]:.1f} m/s,  descida mínima {p['sink'][j]:.2f} m/s a {p['v'][j]:.1f} m/s")
        self.best.setText("\n".join(t))

    def table(self):
        if not self.res:
            return self.win.status("Ainda não há resultados.")
        ks = ["alpha", "re", "cl", "cd", "cm", "ld", "v", "sink"]
        rows = [[p["ws"], *r] for p in self.res for r in zip(*[p[k] for k in ks])]
        TableDialog(self, "Asa com carga constante", ["Carga alar (kg/m²)", "α (°)", "Re", "CL", "CD", "CM", "CL/CD", "V (m/s)", "Descida (m/s)"], rows,
                    ["{:g}", "{:g}", "{:.0f}", "{:.3f}", "{:.5f}", "{:.3f}", "{:.1f}", "{:.2f}", "{:.3f}"]).exec()


def parse_aircraft(txt):
    out = []
    for b in re.split(r"(?m)^Name =", txt)[1:]:
        m = re.search(r"m/S = ([\d.,E+-]+)", b)
        rows = []
        for l in b.splitlines():
            p = l.split("\t")
            if len(p) >= 9 and re.match(r"\s*-?\d", p[0]):
                rows.append([J._f(v) for v in p[:5]])
        if m and rows:
            a = np.array(rows)
            out.append(dict(ws=float(m.group(1)), **{k: a[:, i] for i, k in enumerate(("alpha", "re", "cl", "cd", "cm"))}))
    if not out:
        raise J.JavaFoilError("O JavaFoil não devolveu nenhum ponto.")
    return out


# --------------------------------------------------------------------------

EXAMPLE = """// Exemplo: roda o perfil 1 de 5 em 5 graus e grava as polares.
// Os comandos são os do JavaFoil 2.25. As coordenadas de Move, Rotate e SetPivot são em % da corda.
Options.StallModel(1);
for (var i = 0; i < 3; i++) {
    Modify.Select([1]);
    Modify.Rotate(25, 0, 5);
    Polar.Analyze(500000, 500000, 100000, -4, 12, 2, 100, 100, 0, i > 0 ? 1 : 0);
}
"""


class JavaFoilPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.blocks = win, None
        self.state = QLabel()
        self.state.setObjectName("value")
        self.detail = QLabel()
        self.detail.setWordWrap(True)
        self.detail.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.code = QPlainTextEdit(EXAMPLE)
        self.code.setObjectName("mono")
        self.out = QPlainTextEdit(readOnly=True)
        self.out.setObjectName("mono")
        self.out.setPlaceholderText("Aqui aparece a polar que o script deixar calculada e as mensagens do JavaFoil.")
        self.js_note = muted()
        self.run_b = button("Correr script", self.run, True)
        self.use_b = button("Usar a geometria do script", self.use, tip="Substitui a montagem pela geometria com que o script terminou. Ctrl+Z desfaz.")
        self.use_b.setEnabled(False)
        sp = QSplitter(Qt.Vertical)
        sp.addWidget(self.code)
        sp.addWidget(self.out)
        sp.setSizes([320, 240])
        lay = QVBoxLayout(self)
        lay.addWidget(self.state)
        lay.addWidget(self.detail)
        lay.addLayout(hrow(button("Procurar outra vez", self.search), button("Escolher pasta do JavaFoil…", self.pick_jf), button("Escolher Java…", self.pick_java),
                           12, button("Página do JavaFoil", lambda: QDesktopServices.openUrl(QUrl(J.URL_JAVAFOIL)), tip=J.URL_JAVAFOIL),
                           button("Página do Java", lambda: QDesktopServices.openUrl(QUrl(J.URL_JAVA)), tip=J.URL_JAVA)))
        lay.addSpacing(10)
        lay.addWidget(head("Scripts"))
        lay.addWidget(self.js_note)
        lay.addLayout(hrow(self.run_b, self.use_b, button("Abrir…", self.open), button("Guardar…", self.save)))
        lay.addWidget(sp, 1)
        self.checked = False
        self.refresh()

    def missing_text(self):
        j, t = self.win.jf, []
        if not j.folder:
            t.append("Falta o JavaFoil. É gratuito e instala-se a partir de www.mh-aerotools.de (JavaFoil, página de instalação). Se já o tens noutra pasta, escolhe-a no separador JavaFoil.")
        if not j.java:
            v = ", ".join(map(str, self.win.java_bad or []))
            t.append((f"O Java que encontrei (versão {v}) não serve. " if v else "Falta o Java. ") +
                     "O JavaFoil precisa de um Java entre 8 e 25; o 8 é o melhor, porque também corre scripts. É gratuito em adoptium.net (Temurin 8, JRE).")
        return "\n".join(t)

    def refresh(self):
        j, w = self.win.jf, self.win
        if j.ready:
            self.state.setText("JavaFoil ligado" + (f", versão {j.ver.split(' ')[0]}" if j.ver else ""))
            self.detail.setText(f"JavaFoil: {j.folder}\nJava {w.jf_java_ver or '?'}: {j.java}\n"
                                "É usado sem alterações e as preferências dele não são tocadas.")
        else:
            self.state.setText("JavaFoil não ligado")
            self.detail.setText(self.missing_text() + "\nO XFOIL, a Montagem e o Escoamento funcionam sem ele.")
        ok = j.ready and (w.jf_java_ver or 99) <= J.JAVA_JS
        self.run_b.setEnabled(ok)
        self.js_note.setText("O script parte da montagem visível, com as opções do painel lateral. Os números dos perfis começam em 1." if ok or not j.ready else
                             f"Os scripts precisam de um Java entre 8 e {J.JAVA_JS}, porque o motor de JavaScript saiu das versões seguintes. Tudo o resto funciona com este Java.")

    def shown(self):
        if self.win.jf.ready and not self.checked:
            self.check()

    def check(self):
        self.checked = True

        def fail(m):
            self.state.setText("O JavaFoil não respondeu")
            self.detail.setText(m)
        Task(lambda job, _: self.win.jf.check(), lambda *_: self.refresh(), lambda m: m and fail(m))

    def _changed(self):
        self.win.jf.ver = ""
        self.refresh()
        if self.win.jf.ready:
            self.check()
        self.win._invalidate()

    def search(self):
        self.win.st.remove("jf_folder")
        self.win.st.remove("java")
        self.win.find_jf()
        self._changed()

    def pick_jf(self):
        d = QFileDialog.getExistingDirectory(self, "Pasta onde o JavaFoil está instalado", self.win.jf.folder or "")
        if d:
            if not J.jar_dir(d):
                return self.win.warn("Não encontrei o javafoil.jar e o mhclasses.jar nesta pasta. Escolhe a pasta JavaFoil que o instalador criou.")
            self.win.st.setValue("jf_folder", d)
            self.win.find_jf()
            self._changed()

    def pick_java(self):
        p, _ = QFileDialog.getOpenFileName(self, "Escolher java.exe", os.path.dirname(self.win.jf.java or ""), "Java (java.exe)")
        if p:
            v = J.java_version(p)
            if v is None or not J.JAVA_MIN <= v <= J.JAVA_MAX:
                return self.win.warn("Este ficheiro não respondeu como o Java." if v is None else f"É o Java {v}. O JavaFoil precisa de um Java entre {J.JAVA_MIN} e {J.JAVA_MAX}.")
            self.win.st.setValue("java", p)
            self.win.find_jf()
            self._changed()

    # -- scripts ------------------------------------------------------------------
    def run(self):
        if not self.win.need_jf() or not self.win.placed():
            return
        els, o, txt = self.win.jf_elements(), self.win.jf_options(), self.code.toPlainText()
        self.run_b.setEnabled(False)
        self.out.setPlainText("A correr…")

        def done(r):
            dlg, self.blocks, pol = r
            self.run_b.setEnabled(True)
            self.use_b.setEnabled(True)
            self.out.setPlainText((dlg + "\n\n" if dlg else "") + (pol.strip() or "O script terminou sem polares calculadas."))

        def fail(m):
            self.run_b.setEnabled(True)
            self.out.setPlainText(m)
        Task(lambda job, _: self.win.jf.script(txt, els, o, job), done, fail)

    def use(self):
        if self.blocks:
            self.win.add_elements(self.win.elems_from("Script", self.blocks), replace=True)
            self.win.status("A montagem passou a ser a geometria do script. Ctrl+Z desfaz.")

    def open(self):
        p, _ = QFileDialog.getOpenFileName(self, "Abrir script", "", "Scripts do JavaFoil (*.jfscript *.js *.txt);;Todos (*)")
        if p:
            with open(p, encoding="utf-8", errors="replace") as f:
                self.code.setPlainText(f.read())

    def save(self):
        p, _ = QFileDialog.getSaveFileName(self, "Guardar script", "script", "Scripts do JavaFoil (*.jfscript)")
        if p:
            with open(p, "w", encoding="utf-8") as f:
                f.write(self.code.toPlainText())
