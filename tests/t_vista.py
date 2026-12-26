# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Rodar o vento ou o perfil: os números têm de ser iguais. Paletas, legenda, preferências e solo com inclinação."""
import sys; sys.path.insert(0, 'tests'); from common import *
from foilstudio import flow as F, javafoil as J
from foilstudio.pages import INVERT
from foilstudio.pages_flow import PALETTES, palette_stops
w = make(); Q = w.p_flow; w.tabs.setCurrentWidget(Q); wait(w, .8)
rot = lambda p, a: F.rotate(p, -a, (.25, 0.))
def estado():
    r = Q.res; f = r.get('vflow') or r['flow']; return r, f
def ponto(p):
    Q._hover(*p); t = Q.read.text(); return [float(x) for x in __import__('re').findall(r'(?:v/V|Cp) = (-?[\d.]+)', t)]
def modo(k): Q.turn_c.setCurrentIndex(k); Q._turn(k); wait(w, .8)
P = np.array([[.3, .12], [.02, .06], [.95, .05], [1.3, .01], [.5, -.2], [-.2, .1], [.7, .078]])
def par(nome, a):
    Q.al.setValue(a); modo(0); r0, f0 = estado(); v0 = [ponto(p) for p in P]; s0 = Q.sums.text(); i0 = Q.i_line.getData()[0]
    modo(1); r1, f1 = estado(); v1 = [ponto(p) for p in rot(P, a)]; s1 = Q.sums.text()
    ok(s0 == s1, f'{nome} α={a}: mesma linha de coeficientes', s1[:60])
    ok(type(f1).__name__.startswith('Turned') and hasattr(f0, 'both') == hasattr(f1, 'both'), f'{nome} α={a}: mesmo tipo de mapa', type(f1).__name__)
    d = max(abs(x - y) for p, q in zip(v0, v1) for x, y in zip(p, q)); ok(d < 1.01e-3, f'{nome} α={a}: v/V e Cp debaixo do rato', f'dif. máx {d:.5f}')
    g = max(np.abs(x - y).max() for x, y in zip(f0.gamma(a), f1.gamma(a))); ok(g < 1e-12, f'{nome} α={a}: pressão na superfície', g)
    far = f1.velocity(np.array([[-60., 3.]]))[0]; ok(abs(np.degrees(np.arctan2(far[1], far[0]))) < .6, f'{nome} α={a}: vento horizontal', far.round(4))
    n = f1.els[0]; ok(n[np.argmin(n[:, 0])][1] > n[0][1] if a > 0 else True, f'{nome} α={a}: nariz para cima')
    return r0, r1
for a in (4., 12., -6.): par('um perfil', a)
# linhas, camada limite e vetores rodam em conjunto
Q.al.setValue(8.); Q.c_bl.setChecked(True); Q.c_vec.setChecked(True); modo(0); wait(w, .8)
A0 = {k: np.stack(getattr(Q, k).getData(), 1) for k in ('i_bl', 'i_suc', 'i_pre', 'i_tr')}; modo(1); wait(w, .8)
for k in A0:
    q = np.stack(getattr(Q, k).getData(), 1); d = np.nanmax(np.abs(q - rot(A0[k], 8.))) if len(q) == len(A0[k]) else 9; ok(d < 1e-9, f'{k} roda com o perfil', d)
Q.c_part.setChecked(True); wait(w, .4); ok(Q.P is not None and np.isfinite(Q.P).all(), 'partículas'); Q.c_part.setChecked(False)
# arrasto do ângulo com o perfil a rodar
t = time.time(); Q.sl.setSliderDown(True)
for v in range(-50, 120, 5): Q.sl.setValue(v); app.processEvents(); time.sleep(.01)
Q.sl.setSliderDown(False); wait(w, .8); ok(Q.res['alpha'] == Q.al.value() == 11.5 and Q.res.get('vflow') is not None, 'fim do arrasto', f"{time.time()-t:.1f} s")
xy = Q.res['els'][0]; ok(np.abs(Q.res['flow'].els[0] - rot(Q.res['base'].els[0], 11.5)).max() < 1e-12, 'perfil inclinado 11,5°')
# prova independente: resolver de raiz o perfil já inclinado, com vento a 0°
G = F.Flow([rot(xy, 11.5)], 0, 0.); f0, f1 = F.Flow([xy], 0, 11.5), None
m = lambda f, a: f.forces(a)[0][0]; ok(abs(m(G, 0) - m(f0, 11.5)) < 1e-9, 'perfil inclinado resolvido de raiz: mesmo CL', (m(G, 0), m(f0, 11.5)))
d = np.abs(F.Turned(f0, 11.5, (.25, 0.)).velocity(rot(P, 11.5)) - G.velocity(rot(P, 11.5), 0)).max(); ok(d < 1e-9, 'e mesma velocidade', d)
c = w.conditions(); D = E.Design(E.Source('naca', '4412', 'x')); R = E.Design(E.Source('naca', '4412', 'x'), [dict(type='adeg', deg=6.)])
a, b = w.engine.point(D, c, 'ALFA', 6.), w.engine.point(R, c, 'ALFA', 0.); print('XFOIL vento a 6°', a['cl'], a['cd'], a['cm'], ' perfil a 6°', b['cl'], b['cd'], b['cm'])
ok(abs(a['cl'] - b['cl']) < 2e-3 and abs(a['cd'] - b['cd']) < 2e-5, 'XFOIL: igual nos dois modos')
# Ponto
w.tabs.setCurrentWidget(w.p_pt); w.p_pt.val.setValue(9); w.p_pt.run(); wait(w, .6); cl = w.p_pt.res['cl']; z = w.p_pt.body.series[-1]; ok(abs(z['y'][0] - z['y'][1]) < 1e-12, 'Ponto: linha do vento horizontal'); w.turn = False; w.p_pt.draw(); z = w.p_pt.body.series[-1]
ok(abs(np.degrees(np.arctan2(z['y'][1] - z['y'][0], z['x'][1] - z['x'][0])) - 9) < 1e-6 and cl == w.p_pt.res['cl'], 'Ponto: linha do vento a 9°'); w.turn = True
# montagem de dois perfis, como um só corpo
w.tabs.setCurrentWidget(Q); w.els = [A.Elem(E.Design(E.Source('naca', '4412', 'a'))), A.Elem(E.Design(E.Source('naca', '4412', 'b')), scale=.3, rot=20., x=.98, y=-.05)]; w.active = 0; w.compute(); wait(w, .8)
P = P[[0, 1, 4, 5]]; r0, r1 = par('dois perfis', 6.); e = r1['flow'].els; q = r1['base'].els; ok(all(np.abs(x - rot(y, 6.)).max() < 1e-12 for x, y in zip(e, q)), 'a montagem roda como um só corpo')
# solo: a opção fica presa e a distância muda mesmo
w.els = [A.Elem(E.Design(E.Source('naca', '4412', 'a'), [dict(INVERT)]))]; w.surface = 1; w.compute(); wait(w, .6); w.p_asm.height.setValue(.2); w.p_asm.set_height(); wait(w, .8)
ok(not Q.turn_c.isEnabled() and Q.turn_c.currentIndex() == 1, 'com solo, roda o perfil'); w.turn = False; Q.al.setValue(3.); wait(w, .8); print(Q.mode.text()); c1 = Q.res['flow'].forces()[0][0]; h = A.clearance(Q.res['els'], 1, 3.); ok(f'{h:.3f}' in Q.mode.text(), 'distância com o ângulo', h)
w.turn = True; Q.invalidate(); wait(w, .8); ok(Q.res['flow'].forces()[0][0] == c1, 'com solo a escolha não muda o CL', c1)
o = w.jf_options(); j = w.jf.velocity(w.jf_elements(), o, 0., 3., 3., 1., 0); v = np.abs(j['elements'][0][:, 2]); g = np.abs(F.Flow([w.jf_elements()[0].xy], 1, 3., w.pivot).gamma()[0]); d = np.abs(v - g)[3:-3]; print('   JavaFoil com solo a 3°: v máx', v.max(), 'aplicação', g.max(), 'dif. média', d.mean(), 'p95', np.percentile(d, 95)); ok(d.mean() < .01, 'solo inclinado: mesma velocidade que o JavaFoil')
w.p_asm.height.setValue(.1); w.p_asm.set_height(); Q.al.setValue(20.); wait(w, .8); print(Q.mode.text(), '|', Q.msg.text()); ok(Q.res is None and 'chão' in Q.msg.text(), 'ângulo em que bate no chão: sem mapa')
Q.al.setValue(2.); wait(w, .8); ok(Q.res is not None, 'volta a haver mapa')
B = w.p_pol; w.tabs.setCurrentWidget(B); B.eng.setCurrentIndex(2); B.a0.setValue(-4); B.a1.setValue(20); B.da.setValue(2); B.run(); wait(w); al = B.polars[-1]['cols']['alpha']; print(B.msg.text() if hasattr(B, 'msg') else '', al); ok(max(al) < 20 and all(A.clearance([x.xy for x in w.jf_elements()], 1, a, w.pivot) > 0 for a in al), 'polar só com ângulos acima do chão')
S = w.p_surf; w.tabs.setCurrentWidget(S); S.a0.setValue(0); S.a1.setValue(21); S.da.setValue(7); S.run(); wait(w); ok('chão' in S.msg.text(), 'Superfície avisa', S.msg.text())
# paletas
w.surface = 0; w.els = [A.Elem()]; w.compute(); w.tabs.setCurrentWidget(Q); wait(w, .8); cl = Q.sums.text()
for th in ('light', 'dark'):
    w.set_theme(th, False)
    for k in range(len(PALETTES)):
        for var in (0, 1):
            for inv in (False, True):
                Q.var.setCurrentIndex(var); Q.pal.setCurrentIndex(k); Q.inv.setChecked(inv); wait(w, .05) if k == 0 else app.processEvents()
                lut = Q.img.lut; st = palette_stops(k, th == 'dark', var == 1, inv); L = Q.legend.colors
                hx = lambda c: '#%02x%02x%02x' % tuple(int(x) for x in c[:3])
                if not (hx(lut[0]) == st[0] and hx(lut[-1]) == st[-1] and L[-1].name() == st[-1] and (L[0].name() == st[0] or Q.lim.value() > 1)): ok(False, f'paleta {k} {th} {var} {inv}', (hx(lut[0]), st[0], L[0].name()))
ok(True, 'legenda igual ao mapa em todas as paletas'); wait(w, .8); ok(Q.sums.text() == cl, 'cores não mexem nos números')
ok(w.st.d.get('flow/palette') == 'Cinzentos' and w.st.d.get('flow/invert') == '1', 'escolha gravada', w.st.d)
stv = w.st; N0 = M.Main.__init__
class QS(St):
    def __init__(s, *a): s.d = dict(stv.d, **{'flow/turn': '1'})
M.QSettings = QS; w2 = M.Main(); ok(w2.p_flow.pal.currentText() == 'Cinzentos' and w2.p_flow.inv.isChecked() and w2.turn and w2.p_flow.turn_c.currentIndex() == 1, 'e volta ao abrir'); w2.dirty = False; w2.close()
fim(w)
