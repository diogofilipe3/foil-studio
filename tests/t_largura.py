# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""A janela tem de caber num ecrã de 1366 pontos com escala normal, em todos os separadores e ferramentas. Uso: t_largura.py [en]"""
import sys, os; os.environ['QT_QPA_PLATFORM'] = 'windows'; sys.path.insert(0, 'tests')
if 'en' in sys.argv: os.environ['FOIL_LANG'] = 'en'
from common import *
from PySide6.QtCore import Qt
M.Main.show = lambda s: (s.setAttribute(Qt.WA_DontShowOnScreen, True), M.QMainWindow.show(s))
w = make(); I = w.p_inv; larg = {}; med = lambda n: larg.update({n: (w.minimumSizeHint().width(), w.minimumSizeHint().height())})
for i in range(w.tabs.count()): w.tabs.setCurrentIndex(i); wait(w, .1); med(w.tabs.tabText(i))
w.tabs.setCurrentWidget(I)
for k in range(3): I.eng.setCurrentIndex(k); I._engine(); wait(w, .1); med('inverso ' + str(k))
w.tabs.setCurrentWidget(w.p_flow)
for k in range(5): w.p_flow.gauge.pick.setCurrentIndex(k); wait(w, .1); med('medir ' + str(k))
w.tabs.setCurrentWidget(w.p_res)
for k in range(w.p_res.sub.count()): w.p_res.sub.setCurrentIndex(k); wait(w, .1); med('resultados ' + str(k))
print(larg); ok(max(a for a, _ in larg.values()) <= 1366, 'largura', max(a for a, _ in larg.values())); ok(max(b for _, b in larg.values()) <= 760, 'altura', max(b for _, b in larg.values()))
fim(w)
