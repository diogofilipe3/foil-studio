# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Mapa com viscosidade na janela: igualdades que têm de se verificar, avisos e casos sem viscosidade."""
import sys; sys.path.insert(0, 'tests')
from common import *
w = make('light'); w.resize(1440, 900); P = w.p_flow; w.tabs.setCurrentWidget(P); wait(w)
def at(p, a):
    P.al.setValue(a); wait(w); v = P.res.get('vflow'); assert v, P.mode.text(); return v.velocity(np.array(p, float)), v
pts = np.array([[1.2, .03], [.5, .3], [.9, .09], [-.2, 0], [1.05, .0], [.6, .095]])
a, v = at(pts, 6); P2 = w.p_pt; w.tabs.setCurrentWidget(P2); P2.val.setValue(6); wait(w); ok(abs(P2.res['cl'] - v.cl) < 1e-4 and abs(P2.res['cd'] - v.cd) < 1e-6, 'CL e CD iguais aos do Ponto', (v.cl, v.cd)); w.tabs.setCurrentWidget(P)
e = w.els[0]; e.mirror_v((.25, 0)); w.placement_changed(); wait(w); b, v = at(pts * [1, -1], -6); ok(np.abs(a - b * [1, -1]).max() < 4e-3, 'invertido a −6° dá o simétrico', np.abs(a - b * [1, -1]).max().round(5)); e.mirror_v((.25, 0))
e.turn(6, (.25, 0)); w.placement_changed(); wait(w); c, v = at(P_ := A.rotate(pts, -6, (.25, 0)), 0); r = A.rotate(a, -6); ok(np.abs(c - r).max() < 6e-3, 'rodado 6° com vento a 0° = α 6°', np.abs(c - r).max().round(5)); e.turn(-6, (.25, 0))
e.scale, e.x, e.y = .5, .3, .2; w.re_f.setText('2e6'); w.cond_timer.start(); w.placement_changed(); wait(w); c, v = at(pts * .5 + [.3, .2], 6); ok(np.abs(c - a).max() < 3e-3, 'metade da corda com o dobro do Re e deslocado = igual', np.abs(c - a).max().round(5)); e.scale, e.x, e.y = 1., 0., 0.; w.re_f.setText('1e6'); w.cond_timer.start(); w.placement_changed(); wait(w)
w.typ.setCurrentIndex(1); wait(w); _, v = at(pts, 6); ok(P.res['vflow'].cl > .5, 'CL fixo (tipo 2)', (v.cl, v.cd)); w.typ.setCurrentIndex(0); wait(w)
w.iter.setValue(2); wait(w); P.al.setValue(19); wait(w); ok(P.res.get('vflow') is None and 'não convergiu' in P.mode.text() and P.msg.isVisible(), 'sem convergência: aviso e mapa sem viscosidade', P.mode.text()); w.iter.setValue(100); wait(w)
P.al.setValue(18); wait(w); ok('aproximado' in P.msg.text(), 'aviso de separação', P.msg.text())
w.re_f.setText('abc'); w.cond_timer.start(); wait(w); ok('Reynolds' in P.mode.text(), 'Reynolds inválido', P.mode.text()); w.re_f.setText('1e6'); w.cond_timer.start(); wait(w)
w.p_asm._surface(1); w.p_asm.height.setValue(.3); w.p_asm.set_height(); wait(w); wait(w); ok('solo' in P.mode.text() and not P.res.get('vflow'), 'com solo', P.mode.text()); w.p_asm._surface(0); wait(w)
w.add_elements([A.Elem(E.Design(E.Source('naca', '0010', 'NACA 0010')), scale=.3, rot=-25, x=1.01, y=-.03)]); wait(w); ok('vários' in P.mode.text(), 'dois perfis', P.mode.text())
w.tabs.setCurrentWidget(P2); wait(w); ok('isolado' in P2.msg.text(), 'Ponto avisa que os outros não contam', P2.msg.text()); w.els[1].shown = False; w.placement_changed(); w.tabs.setCurrentWidget(P); wait(w); P.al.setValue(6); wait(w); ok(P.res.get('vflow') and abs(P.res['vflow'].cl - 1.125) < .002, 'segundo perfil escondido: viscosidade do visível', P.mode.text())
w.set_active(0); w.p_asm.select([1]); w.p_asm.delete(); wait(w); ok(len(w.els) == 1, 'volta a um perfil')
w.tabs.setCurrentWidget(P2); P2.val.setValue(16); wait(w); ok('separado' in P2.msg.text(), 'Ponto avisa da separação', P2.msg.text()); w.typ.setCurrentIndex(1); P2.val.setValue(4); wait(w); ok(abs(P2.res['re'] - 1e6 / P2.res['cl'] ** .5) < 1, 'Re efetivo do tipo 2', P2.res['re']); w.typ.setCurrentIndex(0); wait(w); w.tabs.setCurrentWidget(P); wait(w)
P.al.setValue(5); [P.al.setValue(5 + k / 10) for k in range(12)]; wait(w); ok(P.res.get('vflow') and abs(P.res['vflow'].alpha - 6.1) < 1e-3, 'arrasto rápido acaba no ângulo certo', P.res['vflow'].alpha)
for c in (P.c_time, P.c_part, P.c_tuft, P.c_iso, P.c_vec, P.c_bl): c.setChecked(True); wait(w, .2)
for k in range(3): P.var.setCurrentIndex(k); wait(w, .2)
[P._tick() for _ in range(80)]; ok(np.isfinite(P.P).all(), 'todas as camadas do desenho'); P.verify(); wait(w); print(w.statusBar().currentMessage()); fim(w)
