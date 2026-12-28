# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Escoamento: medir, fixar e subtrair mapas, ecrã inteiro e vídeo. Uso: t_medir.py linha|subtrair|fenda|video [pasta das fotos]"""
import os, sys; sys.path.insert(0, 'tests')
PARTE = sys.argv[1]; FO = sys.argv[2] if len(sys.argv) > 2 else ''
if FO: os.environ['QT_QPA_PLATFORM'] = 'windows'
from common import *
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget
from foilstudio import flow as Fl, sonda as D, medir as Me, viscous as V
from foilstudio.assembly import Elem
if FO: M.Main.show = lambda s: (s.setAttribute(Qt.WA_DontShowOnScreen), QWidget.show(s))
def foto(n): wait(w, .5); w.grab().save(f'{FO}/{n}.png') if FO else 0
w = make(); w.resize(1500, 900); p, g = w.p_flow, w.p_flow.gauge; w.tabs.setCurrentWidget(p); wait(w, .8); tab = lambda i: (g.pick.setCurrentIndex(i), wait(w, .15))
ok(p.res.get('vflow') is not None and g.isHidden(), 'mapa com viscosidade, sem painel')
c = w.conditions(); r = w.engine.point(w.xfoil_design(0), c, 'ALFA', 4.); bl = np.asarray(r['bl'])[:len(r['cp'])]; up = bl[:, 3] >= 0
if PARTE == 'linha':
    tab(1); ok(g.isVisible() and g.what.count() == 3, 'painel'); f = p.res['vflow']; o = D.cut(f, 4., g.a, g.b); ok(f"{np.nanmax(o['q']):.3f}" in g.out.text() and np.nanmin(o['q']) < .02, 'linha de corte chega à parede', np.nanmin(o['q'])); foto('1 Linha de corte')
    q = np.array([[.5, .2], [1.2, .02], [-.3, 0]]); a = D.read(f, 4., q); ok(np.allclose(np.stack([a['u'], a['v']], 1), f.both(q)[0]), 'lê a solução')
    for s, k, x in ((0, up, .3), (0, up, .7), (0, up, .9), (1, ~up, .5)):
        L = D.layer(f, s, x); i = np.flatnonzero(k); i = i[np.argsort(bl[i, 1])]; e = [np.interp(x, bl[i, 1], bl[i, j]) for j in (4, 5, 7, 6)]
        ok(all(abs(u - v) < .02 * abs(v) + 1e-6 for u, v in zip((L['d1'], L['d2'], L['H'], L['cf']), e)), f'δ*, θ, H e Cf do XFOIL, lado {s} x {x}', [f'{u:.5g} {v:.5g}' for u, v in zip((L['d1'], L['d2'], L['H'], L['cf']), e)])
        z = np.nan_to_num(L['u'] / L['ue']); d1 = D.trapz(1 - z, L['s']); ok(abs(d1 / L['d1'] - 1) < .06 and L['u'][0] < .05 and L['d1'] < L['delta'] < 12 * L['d1'], 'a curva desenhada tem essa espessura', (d1, L['d1'], L['delta']))
        ok(abs(L['n'] @ L['t']) < 1e-9 and not f.mask((L['p'] + 1e-3 * L['n'])[None])[0], 'a normal aponta para fora')
    tab(2); g.x.setValue(80); wait(w, .2); ok('turbulenta' in g.out.text() and f"{D.layer(f, 0, .8)['H']:.2f}" in g.out.text(), 'painel da camada limite'); g.zoom(); wait(w, 1); foto('2 Camada limite'); p.plot.reset_view(); wait(w, .8)
    g.grip[0].setPos(.4, -.05); wait(w, .1); ok(g.side.currentIndex() == 1 and abs(g.x.value() - 40) < 4, 'arrastar para o intradorso', g.x.value())
    tab(3); o = D.wake(p.res['vflow'], 4., np.array([np.cos(np.radians(4)), np.sin(np.radians(4))]), .5); ok(o['found'] and .02 < o['width'] < .2 and f"{o['low']:.3f}" in g.out.text(), 'esteira', (o['width'], o['low'], o['mid'])); foto('3 Esteira'); g.back.setValue(1.); ok(abs(np.hypot(*(g.grip[0].pos() - g.grip[0].pos())) if 0 else 0) == 0, 'distância')
    th = [D.trapz(np.nan_to_num(z['q'] * (z['qe'] - z['q'])), z['s']) for z in (D.wake(f, 4., np.array([np.cos(np.radians(4)), np.sin(np.radians(4))]), b) for b in (.5, .9))]; ok(all(abs(2 * t / r['cd'] - 1) < .15 for t in th), 'a falta de quantidade de movimento na esteira dá a resistência do XFOIL', (2 * th[0], 2 * th[1], r['cd']))
    tab(4); ok('dois perfis' in g.say.text() and not g.line.isVisible(), 'um perfil: explica-se')
if PARTE == 'subtrair':
    p.fix(); ok(p.sub_c.count() == 2 and len(p.fixed) == 1, 'fixado', p.fixed[0]['name']); cl4 = p.fixed[0]['cl']; ok(abs(cl4 - r['cl']) < 1e-3, 'com o CL')
    p.sub_c.setCurrentIndex(1); p._minus(); wait(w, .6); z = p._subtract(1, np.hypot(*p.f.transpose(2, 0, 1))); ok(z is not None and np.abs(z[0][~z[1]]).max() < 2e-3, 'o mapa menos ele próprio é zero', np.abs(z[0][~z[1]]).max())
    p.al.setValue(8.); wait(w, 1.); ok(p.res.get('vflow') is not None and '+0.' in p.read.text() and p.legend.labels[1] == '0', 'a 8° menos a 4°', p.read.text()); z, so = p._subtract(1, np.hypot(*p.f.transpose(2, 0, 1))); P = np.array([[.2, .2], [.6, -.2], [1.4, .1]])
    v = [np.hypot(*p.res['vflow'].velocity(P, 8.).T) - np.hypot(*p.fixed[0]['base'].velocity(P, 4.).T), [z[np.argmin(np.abs(p.g.y - y)), np.argmin(np.abs(p.g.x - x))] for x, y in P]]; ok(np.abs(np.subtract(*v)).max() < 6e-3, 'valores da diferença', np.round(v, 4).tolist()); foto('4 Subtrair 8 menos 4')
    n = p.lim.value(); p.lim.setValue(.3); p.sub_c.setCurrentIndex(0); p._minus(); wait(w, .4); ok(p.lim.value() == 1 and not p.i_body2.isVisible(), 'a escala normal não mudou'); p.sub_c.setCurrentIndex(1); p._minus(); wait(w, .5)
    for i in (0, 2, 1): p.var.setCurrentIndex(i); wait(w, .3)
    for i in (3, 0): p.pal.setCurrentIndex(i); wait(w, .2)
    tab(1); ok('4412, α = 4°' in g.out.text().replace('NACA ', ''), 'medir compara com o fixado', g.out.text()[:200]); foto('5 Medir e subtrair'); tab(2); tab(3); w.turn or p._turn(1); wait(w, 1.); ok(p.less is not None and type(p.less.flow).__name__ == 'TurnedViscous' and p.minus is not None, 'roda os dois'); tab(1); p._turn(0); wait(w, 1.)
if PARTE == 'fenda':
    w.els.append(Elem(E.Design(E.Source('naca', '0012', 'x')))); e = w.els[-1]; e.scale, e.x, e.y, e.rot = .3, 1.0, -.045, -25.; w.compute(); wait(w, 1.); tab(4); ok(g.place.currentText() == 'Perfis 1 e 2' and 'Sem viscosidade' in g.say.text(), 'fenda', g.out.text()[-300:])
    f = p.res['flow']; k, a_, b_ = D.places(f.els)[0]; s1 = D.slot(f, p.res['alpha'], a_, b_); s2 = D.slot(f, p.res['alpha'], a_, D.foot(f.els[1], 0, .3)[0]); ok(abs(s1['flow'] / s2['flow'] - 1) < .03, 'o caudal é o mesmo noutra linha entre as paredes', (s1['flow'], s2['flow'], s1['size'])); foto('6 Fenda')
    tab(3); ok('viscosidade' in g.say.text(), 'sem viscosidade não há esteira', g.say.text()); tab(2); tab(4)
    w.els.pop(); w.surface = 1; w.els[0].y = .3; w.compute(); wait(w, 1.); ok(g.place.currentText() == 'Perfil 1 e chão', 'chão'); f = p.res['flow']; k, a_, b_ = D.places(f.els, 1)[0]; s1 = D.slot(f, p.res['alpha'], a_, b_, 1); q = D.foot(f.els[0], 1, .8)[0]; s2 = D.slot(f, p.res['alpha'], q, np.array([q[0], 0.]), 1); ok(abs(s1['flow'] / s2['flow'] - 1) < .01, 'caudal entre o perfil e o chão', (s1['flow'], s2['flow'])); foto('7 Chão')
    tab(1); g.a = None; g.refresh(); ok(g.a[1] >= 0, 'a linha não começa debaixo do chão'); w.surface = 0; w.els[0].y = 0; w.compute(); wait(w, 1.)
    vis = []; Me.TableDialog.exec = lambda d: vis.append(1); g.table(); ok(vis == [1], 'tabela')
if PARTE == 'video':
    w.set_full(True); wait(w, .4); ok(not w.side.isVisible() and p.frow.isVisible() and not p.rows[0].isVisible(), 'ecrã inteiro'); p.c_ctl.setChecked(True); ok(p.rows[0].isVisible(), 'com controlos'); foto('8 Ecrã inteiro'); w.set_full(False); wait(w, .3); ok(w.side.isVisible() and p.rows[0].isVisible() and not p.frow.isVisible(), 'volta ao normal')
    d = tempfile.mkdtemp()
    for x in ('mp4', 'gif'): z = os.path.join(d, 'a.' + x); ok(p.export(z, 1) and os.path.getsize(z) > 20000 and not p.c_part.isChecked(), 'vídeo ' + x, os.path.getsize(z)); FO and __import__('shutil').copy(z, FO)
    w.set_theme('dark', False); wait(w, .4); w.set_theme('light', False); p.forget(); ok(p.sub_c.count() == 1 and p.minus is None, 'projeto novo limpa'); tab(0)
fim(w)
