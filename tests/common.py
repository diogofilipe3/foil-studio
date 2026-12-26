# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Arranque comum dos testes da interface. As preferências ficam só em memória."""
import os, sys, tempfile, time
sys.path.insert(0, 'app')
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ.setdefault('FOIL_LANG', 'pt')                    # os testes procuram os textos em português
os.environ.setdefault('QT_QPA_FONTDIR', 'C:/Windows/Fonts')
import faulthandler
if os.environ.get('LIMITE'): faulthandler.dump_traceback_later(int(os.environ['LIMITE']), exit=True)
import numpy as np
from PySide6.QtCore import QLocale
from PySide6.QtWidgets import QApplication, QFileDialog
import foilstudio.main as M
from foilstudio import engine as E, assembly as A
QLocale.setDefault(QLocale.c())
app = QApplication([]); app.setStyle('Fusion')
errs, warns, falhas = [], [], []
sys.excepthook = lambda t, v, tb: (errs.append(repr(v)), sys.__excepthook__(t, v, tb))
class St:
    def __init__(s): s.d = {}
    def value(s, k, d=None, **_): return s.d.get(k, d)
    def setValue(s, k, v): s.d[k] = v
    def remove(s, k): s.d.pop(k, None)
M.QSettings = lambda *a: St()                              # as preferências de quem usa a aplicação não entram nos testes
def make(theme='light'):
    w = M.Main(); w.st = St(); w.p_pt.jf_c.setChecked(False); w.warn = lambda t: (warns.append(t), print('AVISO', t)); w.set_theme(theme, False); w.show(); wait(w); return w
def wait(w, sec=.35, mx=60):
    t = last = time.time()
    while time.time() - t < mx:
        app.processEvents(); time.sleep(.004)
        ts = [w.pan_timer, w.cond_timer, w.p_pt.timer, w.p_surf.timer, w.p_flow.settle, w.p_flow.view_t]
        if M.Task.alive or any(x.isActive() for x in ts): last = time.time()
        if time.time() - last > sec: return
    print('TEMPO ESGOTADO', M.Task.alive); falhas.append('tempo')
def ok(c, n, x=''):
    print('ok   ' if c else 'FALHA', n, x)
    if not c: falhas.append(n)
def savep(p): QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (p, ''))
def openp(p): QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (p, ''))
def fim(w):
    w.dirty = False; ok(not errs, 'sem exceções', errs[:3]); print('FALHAS:', falhas); sys.stdout.flush(); M.QTimer.singleShot(50, w.close); app.exec(); sys.exit(bool(falhas))
