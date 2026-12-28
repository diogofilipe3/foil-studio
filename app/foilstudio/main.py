# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Janela principal."""
import copy
import json
import os
import sys

import pyqtgraph as pg
from PySide6.QtCore import QLocale, QPoint, QProcess, QProcessEnvironment, QSettings, Qt, QThreadPool, QTimer, Signal
from PySide6.QtGui import QAction, QActionGroup, QColor, QIcon, QKeySequence, QPalette, QPixmap
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel,
                               QLineEdit, QMainWindow, QMessageBox, QScrollArea, QTabWidget, QToolButton, QVBoxLayout, QWidget)

from . import assembly as A
from . import engine as E
from . import javafoil as J
from .dialogs import FIRST, HelpDialog, LibraryDialog, ReynoldsDialog, TextDialog, default_library
from .pages import ConsolePage, GeometryPage, InversePage, PointPage, PolarPage, button, hrow, muted
from .pages_asm import AssemblyPage
from .pages_flow import FlowPage
from .pages_jf import JavaFoilPage, SurfacePage, WingPage
from .pages_res import ResultsPage
from .plots import THEMES, Plot
from .widgets import Field, Num, Section, Task, fmt_re, positive
from .idioma import LANG, LANGS, _t

APP = "Foil Studio"
VERSION = "1.4"
PROJECT = _t("Projeto Foil Studio (*.foil)")


def res_path(*p):
    base = getattr(sys, "_MEIPASS", None) or os.path.join(os.path.dirname(__file__), "..")
    return os.path.abspath(os.path.join(base, *p))


def qss(t):
    return f"""
* {{ font-family: 'Segoe UI'; font-size: 9.5pt; color: {t['ink']}; }}
QMainWindow, QDialog, QMenuBar, QStatusBar {{ background: {t['panel']}; }}
QScrollArea, QScrollArea > QWidget > QWidget {{ background: {t['panel']}; border: none; }}
QWidget#side {{ background: {t['panel']}; }}
QTabWidget::pane {{ border: none; }}
QTabBar {{ qproperty-drawBase: 0; }}
QTabBar::tab {{ background: transparent; padding: 9px 16px; border: none; border-bottom: 3px solid transparent; color: {t['muted']}; }}
QTabBar::tab:selected {{ color: {t['ink']}; font-weight: 600; border-bottom-color: {t['accent']}; }}
QTabBar::tab:hover:!selected {{ color: {t['ink']}; background: {t['hover']}; }}
QTabBar::tab:focus {{ background: {t['hover']}; }}
QLineEdit, QPlainTextEdit, QTextBrowser, QListWidget, QTableWidget {{
  background: {t['field']}; border: 1px solid {t['border']}; border-radius: 3px; selection-background-color: {t['accent']};
  selection-color: {t['on_accent']}; }}
QLineEdit {{ padding: 3px 6px; min-height: 20px; }}
QDoubleSpinBox QLineEdit {{ border: none; padding: 0; min-height: 0; background: transparent; }}
QLineEdit:focus, QListWidget:focus, QTableWidget:focus, QPlainTextEdit:focus {{ border: 1px solid {t['accent']}; }}
QLineEdit[bad="true"] {{ border: 2px solid {t['bad']}; }}
QPushButton {{ background: {t['field']}; border: 1px solid {t['border']}; border-radius: 3px; padding: 5px 11px; min-height: 18px; }}
QPushButton:hover {{ background: {t['hover']}; }}
QPushButton:pressed, QPushButton:checked {{ background: {t['grid']}; border-color: {t['ink']}; }}
QPushButton:focus {{ border: 1px solid {t['accent']}; }}
QPushButton:disabled {{ color: {t['muted']}; background: {t['panel']}; border-color: {t['grid']}; }}
QPushButton#primary {{ background: {t['accent']}; color: {t['on_accent']}; border: 1px solid {t['accent']}; font-weight: 600; }}
QPushButton#primary:hover {{ border-color: {t['ink']}; }}
QPushButton#primary:focus {{ border: 2px solid {t['ink']}; }}
QPushButton#primary:disabled {{ background: {t['grid']}; color: {t['muted']}; border-color: {t['grid']}; }}
QToolButton#section {{ border: none; font-weight: 600; padding: 5px 0; background: transparent; }}
QToolButton#section:hover, QToolButton#section:focus {{ color: {t['accent']}; }}
QToolButton#help {{ background: {t['field']}; border: 1px solid {t['border']}; border-radius: 3px; font-weight: 600; min-width: 28px; min-height: 26px; margin: 2px 12px 2px 6px; }}
QToolButton#help:hover {{ background: {t['hover']}; }}
QToolButton#help:focus {{ border: 1px solid {t['accent']}; }}
QTreeWidget#help {{ background: {t['field']}; border: 1px solid {t['border']}; border-radius: 3px; }}
QTreeWidget#help:focus {{ border: 1px solid {t['accent']}; }}
QTreeWidget#help::item {{ padding: 3px 2px; }}
QLabel#h {{ font-weight: 600; }}
QLabel#muted {{ color: {t['muted']}; }}
QLabel#value {{ font-size: 13pt; font-weight: 600; }}
QLabel#name {{ font-size: 14pt; font-weight: 600; }}
QLabel#warn {{ background: {t['warn_bg']}; color: {t['warn']}; padding: 6px 10px; border-radius: 3px; }}
QLabel {{ background: transparent; }}
QHeaderView::section {{ background: {t['panel']}; color: {t['muted']}; border: none; border-bottom: 1px solid {t['border']}; padding: 4px 6px; }}
QTableWidget {{ gridline-color: {t['grid']}; }}
QPlainTextEdit#mono, QLineEdit#mono {{ font-family: Consolas; font-size: 10pt; }}
QMenu {{ background: {t['field']}; border: 1px solid {t['border']}; }}
QMenu::item {{ padding: 5px 26px; }}
QMenu::item:selected, QMenuBar::item:selected {{ background: {t['hover']}; }}
QMenu::item:disabled {{ color: {t['muted']}; }}
QToolTip {{ background: {t['field']}; color: {t['ink']}; border: 1px solid {t['border']}; padding: 4px; }}
QProgressBar {{ background: {t['grid']}; border: none; border-radius: 3px; }}
QProgressBar::chunk {{ background: {t['accent']}; border-radius: 3px; }}
QSplitter::handle {{ background: {t['grid']}; }}
"""


def palette(t):
    """Cores dos controlos nativos (caixas, setas, barras de deslocamento)."""
    p, R, c = QPalette(), QPalette.ColorRole, {k: QColor(v) for k, v in t.items() if isinstance(v, str)}
    for role, k in ((R.Window, "panel"), (R.WindowText, "ink"), (R.Base, "field"), (R.AlternateBase, "panel"), (R.Text, "ink"),
                    (R.Button, "field"), (R.ButtonText, "ink"), (R.BrightText, "bad"), (R.Highlight, "accent"),
                    (R.HighlightedText, "on_accent"), (R.Link, "accent"), (R.Accent, "accent"), (R.ToolTipBase, "field"),
                    (R.ToolTipText, "ink"), (R.PlaceholderText, "muted"), (R.Light, "field"), (R.Midlight, "hover"),
                    (R.Mid, "border"), (R.Dark, "border"), (R.Shadow, "border")):
        p.setColor(role, c[k])
    for role in (R.WindowText, R.Text, R.ButtonText):
        p.setColor(QPalette.ColorGroup.Disabled, role, c["muted"])
    return p


class Main(QMainWindow):
    ran = Signal(dict)

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP)
        self.resize(1360, 860)
        self.st = QSettings("Foil Studio", "Foil Studio")
        exe = self.st.value("exe", "")
        self.engine = E.Engine(exe if exe and os.path.exists(exe) else None)
        self.engine.on_run = self.ran.emit
        self.logs = []
        self.turn = str(self.st.value("flow/turn", "0")) == "1"        # o ângulo α inclina o vento (não) ou o perfil (sim)
        self.ran.connect(self._log)
        self.library = self.st.value("library", "") or default_library()
        self.els, self.active, self.surface, self.pivot = [A.Elem()], 0, 0, (.25, 0.)
        self.cache = {}                                 # forma calculada pelo XFOIL, por definição do perfil
        self.geo, self.geo0, self.design_ok = None, None, False
        self.jf = J.JavaFoil()
        self.jf.on_run = self.ran.emit
        self.java_bad = []
        self.find_jf()
        self.undo_s, self.redo_s, self.path, self.dirty, self.gtask = [], [], None, False, None
        self.full = False
        self.kept = None                                # resultados de CFD de um projeto da Foil Studio CFD: aqui não se veem, mas voltam para o ficheiro

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self._side()
        self.p_asm, self.p_geo, self.p_flow = AssemblyPage(self), GeometryPage(self), FlowPage(self)
        self.p_pt, self.p_surf, self.p_pol = PointPage(self), SurfacePage(self), PolarPage(self)
        self.p_res = ResultsPage(self)
        self.p_inv, self.p_wing, self.p_jf, self.p_con = InversePage(self), WingPage(self), JavaFoilPage(self), ConsolePage(self)
        for w, n in ((self.p_asm, _t("Montagem")), (self.p_geo, _t("Forma")), (self.p_flow, _t("Escoamento")), (self.p_pt, _t("Ponto")),
                     (self.p_surf, _t("Superfície")), (self.p_pol, _t("Polares")), (self.p_res, _t("Resultados")), (self.p_inv, _t("Projeto inverso")), (self.p_wing, _t("Asa")),
                     (self.p_jf, "JavaFoil"), (self.p_con, _t("Consola XFOIL"))):
            self.tabs.addTab(w, n)
            w.layout().setContentsMargins(14, 12, 14, 10)
        self.tabs.currentChanged.connect(self._tab)
        self.help_d = None
        self.help_b = QToolButton(text="?")
        self.help_b.setObjectName("help")
        self.help_b.setAccessibleName(_t("Explicação deste separador"))
        self.help_b.setToolTip(_t("Explicação deste separador (F1)"))
        self.help_b.clicked.connect(lambda: self.explain())
        self.tabs.setCornerWidget(self.help_b)
        root = QWidget()
        lay = QHBoxLayout(root)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(self.side)
        lay.addWidget(self.tabs, 1)
        self.setCentralWidget(root)
        self._menus()
        self.cond_timer = QTimer(singleShot=True, interval=250)
        self.cond_timer.timeout.connect(self._invalidate)
        self.pan_timer = QTimer(singleShot=True, interval=350)
        self.pan_timer.timeout.connect(self._paneling)
        self.set_theme(self.st.value("theme", "") or
                       ("dark" if QApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark else "light"), False)
        self.statusBar().showMessage(_t("Pronto"))
        self.compute()

    # -- painel lateral ----------------------------------------------------
    def _side(self):
        body = QWidget()
        l = QVBoxLayout(body)
        l.setContentsMargins(14, 12, 12, 12)
        l.setSpacing(8)
        self.name_lb = QLabel()
        self.name_lb.setObjectName("name")
        self.name_lb.setWordWrap(True)
        self.geo_lb = muted()
        self.act_lb = muted()
        self.naca = QLineEdit("4412")
        self.naca.setPlaceholderText(_t("4 ou 5 dígitos"))
        self.naca.returnPressed.connect(self.use_naca)
        l.addWidget(self.name_lb)
        l.addWidget(self.geo_lb)
        l.addWidget(self.act_lb)
        l.addLayout(hrow(QLabel("NACA"), self.naca, button(_t("Gerar"), self.use_naca), stretch=False))
        l.addLayout(hrow(button(_t("Biblioteca…"), self.open_library), button(_t("Abrir ficheiro…"), self.open_airfoil)))

        c = Section(_t("Condições"))
        self.visc = QCheckBox(_t("Escoamento viscoso"))
        self.visc.setChecked(True)
        self.visc.setToolTip(_t("Desligado: só escoamento potencial, sem resistência nem camada limite"))
        c.form.addRow(self.visc)
        self.re_f = c.row("Reynolds", Field("1e6", positive), _t("Aceita 1e6, 500k ou 200 000. Referido a uma corda unitária."))
        self.mach = c.row("Mach", Num(0, 0, .99, .05, 4), _t("Correção de Kármán-Tsien. Só fiável em regime subsónico."))
        c.form.addRow(button(_t("Calcular Re…"), self.re_calc))
        self.ncrit = c.row("Ncrit", Num(9, .01, 30, .5, 2), _t("Expoente do método eⁿ: quanto maior, mais limpo o escoamento e mais tarde a transição"))
        self.env = QComboBox()
        for n, v in ((_t("Ambiente típico…"), None), (_t("Planador (13)"), 13), (_t("Motoplanador (12)"), 12), (_t("Túnel de vento limpo (11)"), 11),
                     (_t("Túnel de vento médio (9)"), 9), (_t("Túnel de vento turbulento (6)"), 6)):
            self.env.addItem(n, v)
        self.env.activated.connect(lambda *_: self.env.currentData() and self.ncrit.setValue(self.env.currentData()))
        c.form.addRow("", self.env)
        self.xt = c.row(_t("Transição sup."), Num(1, -1, 1, .05, 4), _t("x/c da transição forçada no extradorso. 1 = transição livre. Negativo = s/c."))
        self.xb = c.row(_t("Transição inf."), Num(1, -1, 1, .05, 4), _t("x/c da transição forçada no intradorso. 1 = transição livre. Negativo = s/c."))
        l.addWidget(c)

        a = Section(_t("Opções de cálculo"), False)
        self.typ = QComboBox()
        self.typ.addItems([_t("1: Re e Mach fixos"), _t("2: Re·√CL e Mach·√CL fixos"), _t("3: Re·CL fixo")])
        a.row(_t("Tipo"), self.typ, _t("Tipo 1: velocidade e corda fixas. Tipo 2: voo nivelado, sustentação fixa. Tipo 3: corda variável."))
        self.iter = a.row(_t("Iterações"), Num(100, 1, 1000, 10, 0), _t("Limite de iterações de Newton por ponto (ITER)"))
        self.vacc = a.row(_t("Aceleração"), Num(.01, 0, 1, .005, 4), _t("VACCEL. Com Re abaixo de 100 000 experimenta 0. Não altera a solução convergida."))
        self.damp = QCheckBox(_t("Amplificação modificada (DAMP)"))
        self.damp.setToolTip(_t("Variante da equação de amplificação incluída no XFOIL 6.99. Altera os resultados."))
        a.form.addRow(self.damp)
        self.xcm = a.row(_t("CM em x"), Num(.25, -10, 10, .05, 4), _t("Ponto de referência do momento (XYCM)"))
        self.ycm = a.row(_t("CM em y"), Num(0, -10, 10, .05, 4), _t("Ponto de referência do momento (XYCM)"))
        l.addWidget(a)

        j = Section("JavaFoil", False)
        self.jstall, self.jtrans, self.jrough = QComboBox(), QComboBox(), QComboBox()
        for w, names in ((self.jstall, J.STALL), (self.jtrans, J.TRANSITION), (self.jrough, J.ROUGH)):
            w.addItems(names)
            w.setMinimumContentsLength(10)
            w.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        j.row(_t("Perda"), self.jstall, _t("Correção empírica da perda. O autor do JavaFoil recomenda o modelo de Eppler para vários perfis."))
        j.row(_t("Transição"), self.jtrans, _t("Critério de transição. Os de Drela (eⁿ) são os mais próximos do XFOIL, com n = 9 menos a rugosidade."))
        j.row(_t("Acabamento"), self.jrough, _t("Efeito da rugosidade na transição e no atrito"))
        self.jar = j.row(_t("Alongamento"), Num(0, 0, 100, 1, 0), _t("Envergadura / corda média. 0 é asa infinita. Aplica-se às polares do JavaFoil."))
        self.jsweep = j.row(_t("Enflechamento"), Num(0, -60, 60, 1, 1, suffix=" °"), _t("Ângulo de enflechamento da asa"))
        l.addWidget(j)

        p = Section(_t("Painéis"), False)
        self.pn = p.row(_t("Número de nós"), Num(160, 20, E.MAX_PANELS, 20, 0), _t("Máximo {0}. Mais painéis resolvem melhor bolhas de separação.").format(E.MAX_PANELS))
        self.pb = p.row(_t("Concentração"), Num(1, 0, 3, .1, 3), _t("Concentração de painéis onde há curvatura (P)"))
        self.pt = p.row(_t("Razão BF/BA"), Num(.15, .01, 10, .05, 3), _t("Densidade no bordo de fuga face ao bordo de ataque (T)"))
        self.pr = p.row(_t("Razão refinada"), Num(.2, .01, 10, .05, 3), _t("Densidade na zona refinada face ao bordo de ataque (R)"))
        self.pxt = [Num(1, 0, 1, .05, 3), Num(1, 0, 1, .05, 3)]
        self.pxb = [Num(1, 0, 1, .05, 3), Num(1, 0, 1, .05, 3)]
        for lb, pair in ((_t("Refinar sup."), self.pxt), (_t("Refinar inf."), self.pxb)):
            w = QWidget()
            h = QHBoxLayout(w)
            h.setContentsMargins(0, 0, 0, 0)
            for q in pair:
                q.setMinimumWidth(56)
                h.addWidget(q)
            p.row(lb, w, _t("Intervalo x/c com painéis mais finos, por exemplo 0.4 a 0.6 sobre uma bolha"))
        self.pcop = QCheckBox(_t("Usar os pontos do ficheiro"))
        self.pcop.setToolTip(_t("Não redistribui os painéis (PCOP em vez de PANE)"))
        p.form.addRow(self.pcop)
        l.addWidget(p)
        l.addStretch()

        self.visc.toggled.connect(self._visc)
        for w in (self.mach, self.ncrit, self.xt, self.xb, self.iter, self.vacc, self.xcm, self.ycm):
            w.valueChanged.connect(self._cond)
        self.re_f.editingFinished.connect(self._cond)
        self.visc.toggled.connect(self._cond)
        self.damp.toggled.connect(self._cond)
        for w in (self.jstall, self.jtrans, self.jrough):
            w.currentIndexChanged.connect(self._cond)
        self.jar.valueChanged.connect(self._cond)
        self.jsweep.valueChanged.connect(self._cond)
        self.typ.currentIndexChanged.connect(self._cond)
        for w in (self.pn, self.pb, self.pt, self.pr, *self.pxt, *self.pxb):
            w.valueChanged.connect(lambda *_: self.pan_timer.start())
        self.pcop.toggled.connect(lambda *_: self.pan_timer.start())

        sc = QScrollArea()
        sc.setWidget(body)
        sc.setWidgetResizable(True)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sc.setFixedWidth(312)
        sc.setFrameShape(QFrame.NoFrame)
        self.side = sc

    def _visc(self, on):
        for w in (self.re_f, self.ncrit, self.env, self.xt, self.xb, self.iter, self.vacc, self.damp):
            w.setEnabled(on)

    def _cond(self, *_):
        if self.isVisible():
            self.dirty = True
            self.cond_timer.start()

    def _paneling(self):
        self.design.paneling = self._read_paneling()
        self.dirty = True
        self.compute()

    def _read_paneling(self):
        return E.Paneling(int(self.pn.value()), self.pb.value(), self.pt.value(), self.pr.value(),
                          tuple(w.value() for w in self.pxt), tuple(w.value() for w in self.pxb), self.pcop.isChecked())

    def conditions(self):
        re_ = self.re_f.value()
        if re_ is None and self.visc.isChecked():
            self.warn(_t("Não percebi o número de Reynolds. Exemplos válidos: 1e6, 500k, 200000."))
            self.re_f.setFocus()
            return None
        return E.Conditions(self.visc.isChecked(), re_ or 1e6, self.mach.value(), self.typ.currentIndex() + 1, self.ncrit.value(),
                            self.xt.value(), self.xb.value(), int(self.iter.value()), self.vacc.value(), self.damp.isChecked(),
                            self.xcm.value(), self.ycm.value())

    def tilt_note(self):
        r = self.els[self.active].rot
        return "" if abs(r) < 8 else _t("Este perfil está rodado {0:g}° na montagem, por isso recebe o ar a α {1} {2:g}°. ").format(r, '+' if r > 0 else '−', abs(r))

    def xfoil_conditions(self):
        """Condições para o perfil ativo: o Reynolds da montagem refere-se a uma corda unitária."""
        c = self.conditions()
        if c:
            c.re *= self.els[self.active].scale
        return c

    def jf_options(self):
        return J.JfOptions(self.jstall.currentIndex(), self.jtrans.currentIndex(), self.jrough.currentIndex(),
                           int(self.jar.value()), self.jsweep.value(), self.surface, pivot=self.pivot)

    def set_jf_options(self, o):
        ws = (self.jstall, self.jtrans, self.jrough, self.jar, self.jsweep)
        for w, v in zip(ws, (o.stall, o.transition, o.rough, o.aspect, o.sweep)):
            w.blockSignals(True)
            (w.setCurrentIndex if isinstance(w, QComboBox) else w.setValue)(v)
            w.blockSignals(False)

    def set_conditions(self, c):
        ws = (self.visc, self.re_f, self.mach, self.typ, self.ncrit, self.xt, self.xb, self.iter, self.vacc, self.damp, self.xcm, self.ycm)
        for w in ws:
            w.blockSignals(True)
        self.visc.setChecked(c.viscous)
        self.re_f.setText(f"{c.re:g}" if c.re < 1e4 or c.re >= 1e7 else fmt_re(c.re) if positive(fmt_re(c.re)) == c.re else repr(c.re))
        self.typ.setCurrentIndex(c.type - 1)
        for w, v in ((self.mach, c.mach), (self.ncrit, c.ncrit), (self.xt, c.xtr_top), (self.xb, c.xtr_bot), (self.iter, c.iter),
                     (self.vacc, c.vaccel), (self.xcm, c.xcm), (self.ycm, c.ycm)):
            w.setValue(v)
        self.damp.setChecked(c.damp)
        for w in ws:
            w.blockSignals(False)
        self._visc(c.viscous)
        self.cond_timer.start()

    # -- menus -----------------------------------------------------------------
    def _menus(self):
        def act(m, text, fn, key=None):
            a = QAction(text, self)
            a.triggered.connect(lambda *_: fn())
            if key:
                a.setShortcut(QKeySequence(key))
            m.addAction(a)
            return a
        f = self.menuBar().addMenu(_t("&Ficheiro"))
        act(f, _t("Novo projeto"), self.new, "Ctrl+N")
        act(f, _t("Abrir projeto…"), self.open_project, "Ctrl+O")
        act(f, _t("Guardar projeto"), self.save, "Ctrl+S")
        act(f, _t("Guardar projeto como…"), lambda: self.save(True), "Ctrl+Shift+S")
        f.addSeparator()
        act(f, _t("Abrir perfil (.dat)…"), self.open_airfoil, "Ctrl+I")
        act(f, _t("Biblioteca de perfis…"), self.open_library, "Ctrl+L")
        ex = f.addMenu(_t("Exportar geometria"))
        act(ex, _t("Montagem completa (.txt, .xml, .dxf, .igs)…"), self.export_assembly)
        for t, k in ((_t("Com nome (SAVE)…"), "SAVE"), (_t("Só coordenadas (PSAV)…"), "PSAV"), ("ISES (ISAV)…", "ISAV")):
            act(ex, t, lambda k=k: self.export_airfoil(k))
        act(f, _t("Guardar gráficos do separador…"), self.save_image, "Ctrl+G")
        act(f, _t("Relatório dos Resultados em PDF…"), self.save_report, "Ctrl+P")
        act(f, _t("Gravar vídeo do Escoamento…"), self.save_film)
        f.addSeparator()
        act(f, _t("Sair"), self.close, "Ctrl+Q")
        e = self.menuBar().addMenu(_t("&Editar"))
        self.a_undo = act(e, _t("Desfazer alteração ao perfil"), self.undo, "Ctrl+Z")
        self.a_redo = act(e, _t("Refazer"), self.redo, "Ctrl+Y")
        act(e, _t("Mudar nome do perfil…"), self.rename)
        v = self.menuBar().addMenu(_t("&Ver"))
        act(v, _t("Tema claro ou escuro"), lambda: self.set_theme("light" if self.theme == "dark" else "dark"), "Ctrl+T")
        lg, self.lang_g = v.addMenu(_t("Língua (Language)")), QActionGroup(self)
        for k, n in LANGS:
            a = act(lg, n, lambda k=k: self.set_language(k))
            a.setCheckable(True)
            a.setChecked(k == LANG)
            self.lang_g.addAction(a)
        a = act(v, _t("Escoamento em ecrã inteiro"), lambda: self.set_full(not self.full), "F11")
        self.addAction(a)                                     # com o menu escondido, o atalho só funciona se for da janela
        self.a_esc = QAction(self, enabled=False)
        self.a_esc.setShortcut(QKeySequence("Esc"))
        self.a_esc.triggered.connect(lambda *_: self.set_full(False))
        self.addAction(self.a_esc)
        act(v, _t("Comandos enviados aos motores…"), self.show_log, "Ctrl+K")
        t = self.menuBar().addMenu(_t("Ferra&mentas"))
        act(t, _t("Calcular Reynolds e Mach…"), self.re_calc, "Ctrl+R")
        act(t, _t("Usar outro xfoil.exe…"), self.pick_exe)
        act(t, _t("Usar o xfoil.exe incluído"), self.own_exe)
        h = self.menuBar().addMenu(_t("A&juda"))
        act(h, _t("Explicações"), lambda: self.explain("inicio"))
        act(h, _t("Explicação deste separador"), self.explain, "F1")
        act(h, _t("Manual do XFOIL (inglês)"), lambda: self._show(TextDialog(self, _t("Manual do XFOIL"), path=res_path("docs", "xfoil_doc.txt"))))
        act(h, _t("Exemplos de sessões XFOIL"), lambda: self._show(TextDialog(self, _t("Exemplos de sessões"), path=res_path("docs", "sessions.txt"))))
        act(h, _t("Acerca"), self.about)

    def _show(self, d):
        d.setAttribute(Qt.WA_DeleteOnClose)
        d.show()

    def about(self):
        QMessageBox.about(self, _t("Acerca"), _t("<b>{0} {1}</b><br>XFOIL 6.99 e JavaFoil na mesma janela.<br><br>© 2026 diogofilipe3. Software livre, licença GNU GPL 3 ou posterior, sem qualquer garantia.<br><br>XFOIL © Mark Drela e Harold Youngren, "
                                             "distribuído sob a licença GNU GPL. O executável original é usado sem alterações e o código-fonte está em "
                                             "web.mit.edu/drela/Public/web/xfoil.<br><br>JavaFoil © Martin Hepperle, www.mh-aerotools.de. Não vem com esta "
                                             "aplicação: é usado o que estiver instalado neste computador, sem alterações.<br><br>Motores em "
                                             "uso:<br>{2}<br>{3}").format(APP, VERSION, self.engine.exe, self.jf.folder or _t("JavaFoil não encontrado")))

    # -- estado do perfil ----------------------------------------------------
    @property
    def design(self):
        return self.els[self.active].design

    @design.setter
    def design(self, d):
        self.els[self.active].design = d

    def snapshot(self):
        return copy.deepcopy(self.design)

    def xfoil_design(self, i=None):
        """Um perfil (o ativo, se não se disser qual) como o XFOIL o deve ver: corda 1, com o espelho e a rotação que tem na montagem."""
        i = self.active if i is None else i
        e = self.els[i]
        d = self.snapshot() if i == self.active else E.Design.from_dict(e.design.to_dict())
        if e.flip:
            d.ops = d.ops + [dict(type="scal", x=1.0, y=-1.0)]
        if e.rot:
            d.ops = d.ops + [dict(type="adeg", deg=e.rot)]
        return d

    def state(self):
        return copy.deepcopy((self.els, self.active, self.surface, self.pivot))

    def _restore(self, s):
        self.els, self.active, self.surface, self.pivot = s
        self._sync_paneling()

    def shape(self, i):
        g = self.cache.get(_key(self.els[i].design))
        return g["xy"] if g else None

    def placed(self, hidden=False):
        """[(índice, coordenadas na montagem)] dos perfis já calculados."""
        return [(i, e.place(self.shape(i))) for i, e in enumerate(self.els) if (e.shown or hidden) and self.shape(i) is not None]

    def jf_elements(self, which="all"):
        if which == "active":
            e = self.els[self.active]
            return [J.Element(e.name, e.place(self.shape(self.active), unit=True))]
        return [J.Element(self.els[i].name, xy) for i, xy in self.placed()]

    def check_assembly(self):
        """Verdadeiro se a montagem pode ser calculada; senão explica porquê."""
        p = self.placed()
        if not p:
            self.warn(_t("Não há perfis visíveis na montagem."))
            return False
        bad = A.problems([(i + 1, xy) for i, xy in p], self.surface)
        if bad:
            self.warn(_t("Esta montagem não pode ser calculada:\n\n") + "\n".join(bad) + _t("\n\nCorrige a posição no separador Montagem."))
        return not bad

    def _push(self):
        self.undo_s.append(self.state())
        del self.undo_s[:-100]
        self.redo_s.clear()
        self.dirty = True

    def set_active(self, i):
        if i != self.active and 0 <= i < len(self.els):
            self.active = i
            self._sync_paneling()
            self.compute()

    def add_elements(self, new, replace=False):
        """Junta perfis à montagem; o último fica ativo."""
        self._push()
        self.els = new if replace else self.els + new
        self.active = len(self.els) - 1 if not replace else 0
        self._sync_paneling()
        self.compute()

    def placement_changed(self):
        """Mudou só a colocação: as formas mantêm-se."""
        self._labels()
        self.p_asm.refresh()
        self._invalidate()

    def _invalidate(self):
        for p in (self.p_flow, self.p_pt, self.p_surf, self.p_wing, self.p_res):
            p.invalidate()

    def _labels(self):
        e, n = self.els[self.active], len(self.els)
        t = _t("Perfil ativo: {0} de {1}").format(self.active + 1, n) if n > 1 else ""
        if not e.plain:
            t += ("\n" if t else "") + _t("Corda {0:.4g}, ângulo {1:.4g}°").format(e.scale, e.rot) + (_t(", espelhado") if e.flip else "")
        self.act_lb.setText(t)
        self.act_lb.setVisible(bool(t))
        self.act_lb.setToolTip(_t("O XFOIL calcula só este perfil, isolado, já com este ângulo e com o Reynolds da corda dele."))

    def push_op(self, op):
        self.set_ops(self.design.ops + [op])

    def set_ops(self, ops):
        self._push()
        self.design.ops = ops
        self.compute()

    def set_source(self, s):
        self._push()
        self.design.source, self.design.ops = s, []
        self.compute()

    def set_design(self, d, c=None):
        self._push()
        self.design = d
        self._sync_paneling()
        if c:
            self.set_conditions(c)
        self.compute()

    def _sync_paneling(self):
        p = self.design.paneling
        ws = (self.pn, self.pb, self.pt, self.pr, *self.pxt, *self.pxb, self.pcop)
        for w in ws:
            w.blockSignals(True)
        for w, v in zip(ws[:-1], (p.n, p.bunch, p.te_le, p.refine, *p.top, *p.bot)):
            w.setValue(v)
        self.pcop.setChecked(p.use_file_points)
        for w in ws:
            w.blockSignals(False)

    def undo(self):
        if self.undo_s:
            self.redo_s.append(self.state())
            self._restore(self.undo_s.pop())
            self.compute()

    def redo(self):
        if self.redo_s:
            self.undo_s.append(self.state())
            self._restore(self.redo_s.pop())
            self.compute()

    def compute(self):
        """Gera no XFOIL as formas que ainda não estão calculadas e avisa os separadores."""
        if self.gtask:
            self.gtask.cancel()
        d = self.snapshot()
        need = [copy.deepcopy(e.design) for e in self.els] + [E.Design(d.source, [], d.paneling)]
        self.a_undo.setEnabled(bool(self.undo_s))
        self.a_redo.setEnabled(bool(self.redo_s))

        def work(job, _):
            out = {}
            for q in need:
                k = _key(q)
                out[k] = self.cache.get(k) or out.get(k) or self.engine.geometry(q, job)
            return out

        def done(r):
            if self.gtask is not t:
                return
            self.gtask = None
            if len(self.cache) > 200:
                self.cache.clear()
            self.cache.update(r)
            self.geo, self.geo0 = r[_key(d)], r[_key(need[-1])]["xy"]
            self.design_ok = True
            p = self.geo["params"]
            self.name_lb.setText(d.source.name)
            self.geo_lb.setText(_t("{0:.2f} % de espessura, {1:.2f} % de flecha").format(p['thickness']*100, p['camber']*100) +
                                (_t("\n{0} modificação(ões)").format(len(d.ops)) if d.ops else ""))
            self._title()
            self._labels()
            self.p_asm.refresh()
            self.p_geo.refresh()
            self.p_inv.invalidate()
            self._invalidate()

        def fail(m):
            if self.gtask is not t:
                return
            self.gtask = None
            if not m:
                return
            if self.undo_s and self.geo:
                self._restore(self.undo_s.pop())
                self._labels()
                self.p_asm.refresh()
                self.p_geo.refresh()
                m += _t("\n\nA geometria anterior foi reposta.")
            else:
                self.design_ok = False
            self.warn(m)

        t = self.gtask = Task(work, done, fail)

    def _title(self):
        n = os.path.basename(self.path) if self.path else _t("Sem título")
        self.setWindowTitle(f"{self.design.source.name}  |  {n}  |  {APP}")

    # -- ações -----------------------------------------------------------------
    def use_naca(self):
        c = self.naca.text().upper().replace("NACA", "").strip()
        if not (c.isdigit() and len(c) in (4, 5)):
            return self.warn(_t("O gerador do XFOIL aceita códigos NACA de 4 ou 5 dígitos, por exemplo 2412 ou 23012.\n"
                                "Para a série 6, usa a Biblioteca."))
        if len(c) == 5 and c[:3] not in ("210", "220", "230", "240", "250"):
            return self.warn(_t("Nos códigos de 5 dígitos, o XFOIL só gera as séries 210, 220, 230, 240 e 250 (por exemplo 23012)."))
        self.set_source(E.Source("naca", c, f"NACA {c}"))

    def set_library(self, folder):
        self.library = folder
        self.st.setValue("library", folder)

    def open_library(self):
        d = LibraryDialog(self, self.library)
        r = d.exec()
        if d.folder:
            self.set_library(d.folder)
        if r and d.result_airfoil:
            n, xy = d.result_airfoil
            self.set_source(E.Source("file", "", n, xy.tolist()))

    def open_airfoil(self):
        p, _ = QFileDialog.getOpenFileName(self, _t("Abrir perfil"), self.library, _t("Coordenadas (*.dat *.txt *.cor);;Todos (*)"))
        if p:
            self.load_airfoil(p)

    def load_airfoil(self, p):
        """Um perfil substitui o ativo; um ficheiro com vários substitui a montagem."""
        try:
            with open(p, encoding="latin-1") as f:
                n, blocks = J.read_elements(f.read(), os.path.splitext(os.path.basename(p))[0])
            if len(blocks) == 1:
                n, xy = E.read_airfoil(p)
        except (OSError, ValueError) as ex:
            return self.warn(_t("Não consegui ler {0}.\n{1}").format(os.path.basename(p), ex))
        if len(blocks) == 1:
            self.set_source(E.Source("file", "", n, xy.tolist()))
        else:
            self.add_elements(self.elems_from(n, blocks), replace=True)

    def elems_from(self, name, blocks):
        """Perfis de uma montagem já posicionada: a forma fica com corda 1 e a colocação à parte."""
        names = [q.strip() for q in name.split(" + ")]
        out = []
        for i, b in enumerate(blocks):
            b = E.parse_airfoil("x\n" + "\n".join(f"{x:.9f} {y:.9f}" for x, y in b))[1]
            p = E.geometry_params(b)
            le, c = p["le"], p["chord"]
            nm = names[i] if len(names) == len(blocks) else name if len(blocks) == 1 else f"{name} {i + 1}"
            out.append(A.Elem(E.Design(E.Source("file", "", nm[:48] or _t("Perfil {0}").format(i + 1), ((b - le) / c).tolist())),
                              scale=float(c), x=float(le[0]), y=float(le[1])))
        return out

    def export_assembly(self):
        els = self.jf_elements()
        if not els:
            return
        flt = _t("Texto (*.txt)") + (_t(";;XML (*.xml);;DXF, para CAD (*.dxf);;IGES, para CAD (*.igs)") if self.jf.ready else "")
        p, _ = QFileDialog.getSaveFileName(self, _t("Exportar montagem"), " + ".join(e.name for e in els)[:60], flt)
        if not p:
            return
        try:
            if os.path.splitext(p)[1].lower() in (".xml", ".dxf", ".igs"):
                self.jf.export(els, p)
            else:
                J.write_elements(p, els)
            self.status(_t("Montagem gravada em {0}").format(p))
        except (E.XfoilError, OSError) as ex:
            self.warn(str(ex))

    def export_airfoil(self, fmt):
        if not self.design_ok:
            return
        p, _ = QFileDialog.getSaveFileName(self, _t("Exportar perfil"), self.design.source.name, _t("Coordenadas (*.dat)"))
        if p:
            try:
                self.engine.export(self.snapshot(), p, fmt)
                self.status(_t("Perfil gravado em {0}").format(p))
            except (E.XfoilError, OSError) as ex:
                self.warn(str(ex))

    def save_image(self):
        p, _ = QFileDialog.getSaveFileName(self, _t("Guardar gráficos"), self.design.source.name, _t("Imagem PNG (*.png)"))
        if not p:
            return
        plots = [w for w in self.tabs.currentWidget().findChildren(Plot) if w.isVisible()]
        root, ext = os.path.splitext(p)
        for i, w in enumerate(plots, 1):
            pm = QPixmap(w.size() * 3)          # tal como no ecrã, com o triplo da resolução
            pm.setDevicePixelRatio(3)
            w._leave()
            QWidget.render(w, pm, QPoint())
            f = f"{root}{'' if len(plots) == 1 else f'_{i}'}{ext or '.png'}"
            if not pm.save(f):
                return self.warn(_t("Não consegui gravar {0}").format(f))
        self.status(_t("{0} imagem(ns) gravada(s).").format(len(plots)) if plots else _t("Este separador não tem gráficos."))

    def save_report(self):
        self.tabs.setCurrentWidget(self.p_res)         # o relatório mostra o que lá está escolhido
        self.p_res.refresh()
        self.p_res.report()

    def save_film(self):
        self.tabs.setCurrentWidget(self.p_flow)
        self.p_flow.export()

    def rename(self):
        from PySide6.QtWidgets import QInputDialog
        n, ok = QInputDialog.getText(self, _t("Mudar nome"), _t("Nome do perfil"), text=self.design.source.name)
        if ok and n.strip():
            self._push()
            self.design.source.name = n.strip()[:48]
            self.compute()

    def re_calc(self):
        d = ReynoldsDialog(self, self.typ.currentIndex() + 1)
        if d.exec():
            c = self.conditions() or E.Conditions()
            c.viscous, c.re, c.mach, c.type = True, round(d.re), round(min(d.mach, .99), 4), d.type
            self.dirty = True
            self.set_conditions(c)

    def pick_exe(self):
        p, _ = QFileDialog.getOpenFileName(self, _t("Escolher xfoil.exe"), os.path.dirname(self.engine.exe), "xfoil (*.exe)")
        if p:
            old, self.engine.exe = self.engine.exe, p
            try:
                self.engine.geometry(E.Design())
            except E.XfoilError as ex:
                self.engine.exe = old
                return self.warn(_t("Este executável não respondeu como o XFOIL. Mantive o anterior.\n\n{0}").format(ex))
            self.st.setValue("exe", p)
            self.compute()

    def own_exe(self):
        self.engine.exe = E.default_exe()
        self.st.remove("exe")
        self.compute()
        self.status(_t("A usar o xfoil.exe incluído na aplicação."))

    # -- projetos ----------------------------------------------------------------
    def _confirm(self):
        if not self.dirty:
            return True
        b = QMessageBox(QMessageBox.Question, APP, _t("Guardar as alterações deste projeto?"), parent=self)
        s = b.addButton(_t("Guardar"), QMessageBox.AcceptRole)
        n = b.addButton(_t("Não guardar"), QMessageBox.DestructiveRole)
        b.addButton(_t("Cancelar"), QMessageBox.RejectRole)
        b.exec()
        return self.save() if b.clickedButton() is s else b.clickedButton() is n

    def new(self):
        if self._confirm():
            self.p_pol.cancel()
            self.p_pol.polars = []
            self.p_pol.refresh()
            self.p_pt.unpin()
            self.p_res.clear()
            self.p_flow.forget()
            self.kept = None
            self.els, self.active, self.surface, self.pivot, self.path = [A.Elem()], 0, 0, (.25, 0.), None
            self.set_jf_options(J.JfOptions())
            self.undo_s, self.redo_s = [], []
            self._sync_paneling()
            self.set_conditions(E.Conditions())
            self.compute()
            self.dirty = False

    def save(self, as_=False):
        p = self.path
        if as_ or not p:
            p, _ = QFileDialog.getSaveFileName(self, _t("Guardar projeto"), self.design.source.name, PROJECT)
            if not p:
                return False
        c = self.conditions()
        if c is None:
            return False
        try:
            with open(p + ".tmp", "w", encoding="utf-8") as f:
                json.dump(dict(app=APP, version=2, elements=[e.to_dict() for e in self.els], active=self.active, surface=self.surface,
                               pivot=self.pivot, conditions=E.asdict(c), javafoil=E.asdict(self.jf_options()), polars=self.p_pol.polars, results=self.p_res.dump(),
                               **(dict(cfd=self.kept[1]) if self.kept and self.kept[0] == p else {})), f)
            os.replace(p + ".tmp", p)
        except OSError as ex:
            self.warn(_t("Não consegui guardar.\n{0}").format(ex))
            return False
        self.path, self.dirty = p, False
        self._title()
        self.status(_t("Projeto guardado."))
        return True

    def open_project(self, p=None):
        if not self._confirm():
            return
        if not p:
            p, _ = QFileDialog.getOpenFileName(self, _t("Abrir projeto"), "", _t("Projetos (*.foil *.xfs);;") + PROJECT + _t(";;Projeto XFOIL Studio (*.xfs)"))
        if not p:
            return
        try:
            with open(p, encoding="utf-8") as f:
                j = json.load(f)
            els = [A.Elem.from_dict(e) for e in j["elements"]] if "elements" in j else [A.Elem(E.Design.from_dict(j["design"]))]
            c, pol = E.Conditions(**j["conditions"]), j["polars"]
            o = J.JfOptions(**j.get("javafoil", {}))
            act, surf, piv = int(j.get("active", 0)), int(j.get("surface", 0)), tuple(j.get("pivot", (.25, 0.)))
            if not 0 <= act < len(els) or len(piv) != 2:
                raise ValueError(_t("Os dados da montagem não estão completos."))
        except (OSError, ValueError, KeyError, TypeError) as ex:
            return self.warn(_t("Este ficheiro não é um projeto válido.\n{0}").format(ex))
        self.p_pol.cancel()
        self.p_pol.polars = pol
        self.p_pol.refresh()
        self.els, self.active, self.surface, self.pivot = els, act, surf, piv
        self.p_res.clear()
        self.p_res.load(j.get("results"))
        self.p_flow.forget()
        self.kept = (p, j["cfd"]) if j.get("cfd") else None
        self.undo_s, self.redo_s = [], []
        self.path = p if "elements" in j else None      # um projeto do XFOIL Studio nunca é gravado por cima
        self.set_jf_options(o)
        self._sync_paneling()
        self.set_conditions(c)
        self.compute()
        self.dirty = False

    # -- JavaFoil ---------------------------------------------------------------
    def find_jf(self):
        """Procura o JavaFoil e o Java; os caminhos escolhidos à mão têm prioridade."""
        self.jf.stop()
        self.jf.folder = J.find_javafoil(self.st.value("jf_folder", "") or "")
        java, info = J.find_java(self.st.value("java", "") or "")
        self.jf.java, self.jf_java_ver = java, info if java else None
        self.java_bad = [] if java else info
        return self.jf.ready

    def need_jf(self):
        if self.jf.ready:
            return True
        self.warn(_t("Esta função usa o JavaFoil, que não está ligado.\n\n") + self.p_jf.missing_text())
        self.tabs.setCurrentWidget(self.p_jf)
        return False

    # -- vários --------------------------------------------------------------
    def _tab(self, *_):
        w = self.tabs.currentWidget()
        if self.full and w is not self.p_flow:
            self.set_full(False)
        self.show_side()
        if hasattr(w, "shown"):
            w.shown()

    def _log(self, r):
        self.logs.append(r)
        del self.logs[:-40]

    def set_full(self, on):
        """Põe o mapa do Escoamento a ocupar o ecrã todo, ou volta ao normal."""
        if on == self.full:
            return
        self.full = on
        if on:
            self.tabs.setCurrentWidget(self.p_flow)
        for w in (self.side, self.menuBar(), self.statusBar(), self.tabs.tabBar(), self.help_b):
            w.setVisible(not on)
        self.a_esc.setEnabled(on)
        self.p_flow.full(on)
        s = self.windowState()                                # guarda se a janela estava maximizada
        self.setWindowState(s | Qt.WindowFullScreen if on else s & ~Qt.WindowFullScreen)

    def show_side(self):
        """A coluna da esquerda só pode estar escondida nos Resultados e no ecrã inteiro."""
        self.side.setVisible(not self.full and (self.p_res.left or self.tabs.currentWidget() is not self.p_res))

    def show_log(self):
        if not self.logs:
            return self.status(_t("Ainda não foi enviado nenhum comando."))
        parts = []
        for r in reversed(self.logs[-12:]):
            parts.append(_t("{0}\n{1}\n{2}\n\nCOMANDOS\n--------\n{3}\n\nRESPOSTA\n--------\n{4}\n").format('=' * 78, r['title'], '=' * 78, r['script'].rstrip(), r['output'].strip()))
        self._show(TextDialog(self, _t("Comandos enviados ao XFOIL e ao JavaFoil (mais recentes primeiro)"), "\n\n".join(parts)))

    def status(self, t):
        self.statusBar().showMessage(t, 9000)

    def warn(self, t):
        QMessageBox.warning(self, APP, t)

    def explain(self, key=None):
        """Abre as explicações numa página; sem dizer qual, na do separador à vista."""
        if self.help_d is None:
            self.help_d = HelpDialog(self)
        self.help_d.search.clear()
        self.help_d.go(key or FIRST[self.tabs.tabText(self.tabs.currentIndex())])
        self.help_d.show()
        self.help_d.raise_()
        self.help_d.activateWindow()

    def set_theme(self, name, save=True):
        self.theme = name
        if save:
            self.st.setValue("theme", name)
        Plot.theme = THEMES[name]
        QApplication.styleHints().setColorScheme(Qt.ColorScheme.Dark if name == "dark" else Qt.ColorScheme.Light)
        pal = palette(THEMES[name])
        QApplication.setPalette(pal)
        # o Fusion desenha o contorno com a cor da janela escurecida em 140 %
        pal.setColor(QPalette.ColorRole.Window, QColor(THEMES[name]["border"]).lighter(140))
        for c in ("QDoubleSpinBox", "QComboBox", "QCheckBox"):
            QApplication.setPalette(pal, c)
        QApplication.instance().setStyleSheet(qss(THEMES[name]))
        if self.help_d:
            self.help_d.retheme()
        for p in self.findChildren(Plot):
            p.retheme()
        self.p_pol.refresh()
        self.p_res.refresh()

    def set_language(self, k):
        """Guarda a língua e volta a abrir a aplicação: os textos são escolhidos no arranque."""
        def back():
            for a, (c, _) in zip(self.lang_g.actions(), LANGS):
                a.setChecked(c == LANG)
        if k == LANG:
            return back()
        b = QMessageBox(QMessageBox.Question, APP, _t("A aplicação tem de reiniciar para mudar de língua. Os cálculos a decorrer param."), parent=self)
        go = b.addButton(_t("Reiniciar agora"), QMessageBox.AcceptRole)
        b.addButton(_t("Cancelar"), QMessageBox.RejectRole)
        b.exec()
        if b.clickedButton() is not go or not self._confirm():
            return back()
        self.st.setValue("lang", k)
        self.st.sync()
        self.dirty = False                                    # já se perguntou se era para guardar
        self.close()
        self._relaunch()

    def _relaunch(self):
        p, env = QProcess(), QProcessEnvironment.systemEnvironment()
        env.remove("FOIL_LANG")
        env.insert("PYINSTALLER_RESET_ENVIRONMENT", "1")      # sem isto a nova cópia herda as pastas da que está a fechar
        p.setProcessEnvironment(env)
        p.setProgram(sys.executable)
        p.setArguments(([] if getattr(sys, "frozen", False) else [os.path.abspath(sys.argv[0])]) + ([self.path] if self.path else []))
        p.startDetached()

    def closeEvent(self, ev):
        if not self._confirm():
            return ev.ignore()
        self.p_con.close_pty()
        self.p_flow.stop()
        for t in list(Task.alive):
            t.cancel()
        QThreadPool.globalInstance().waitForDone(3000)
        self.jf.close()
        ev.accept()


def _key(d):
    return json.dumps(d.to_dict(), sort_keys=True)


def main():
    if os.name == "nt":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("FoilStudio.App")
    QLocale.setDefault(QLocale.c())
    pg.setConfigOptions(antialias=True)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName(APP)
    app.setWindowIcon(QIcon(res_path("docs", "icon.ico")))
    w = Main()
    w.show()
    for a in sys.argv[1:]:
        if a.lower().endswith((".foil", ".xfs")):
            w.open_project(a)
        elif os.path.isfile(a):
            w.load_airfoil(a)
    return app.exec()
