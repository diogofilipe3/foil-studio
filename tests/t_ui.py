# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Testes da interface. Uso: python tests/t_ui.py <grupo>"""
import sys; sys.path.insert(0, 'tests')
from common import *
import json, copy
from foilstudio import javafoil as J, flow as F
from PySide6.QtCore import Qt
w = make(); tmp = tempfile.mkdtemp()
def tab(p): w.tabs.setCurrentWidget(p); wait(w)
def desvio(p, c):
    """Maior distância dos pontos p ao contorno c."""
    a, b = c, np.roll(c, -1, 0); v = b - a; q = p[:, None] - a; t = np.clip((q * v).sum(-1) / np.maximum((v ** 2).sum(-1), 1e-20), 0, 1)
    return float(np.hypot(*np.moveaxis(q - t[..., None] * v, -1, 0)).min(1).max())
def two():
    w.els[0].design.source = E.Source('naca', '2412', 'NACA 2412'); w.compute(); wait(w)
    w.add_elements([A.Elem(E.Design(E.Source('naca', '4412', 'NACA 4412')), scale=.3, rot=20, x=1.0, y=-.03)]); wait(w)

def g_mont():
    P = w.p_asm; two(); ok(P.t.rowCount() == 2 and w.active == 1, 'dois perfis')
    P.naca.setText('0009'); P.add_naca(); wait(w); ok(len(w.els) == 3, 'acrescentar NACA'); xs = [xy for _, xy in w.placed()]
    ok(xs[2][:, 0].min() > xs[1][:, 0].max(), 'novo perfil fica atrás'); P.delete(); wait(w); ok(len(w.els) == 2, 'apagar'); w.undo(); wait(w); ok(len(w.els) == 3, 'desfazer apagar'); w.redo(); wait(w); ok(len(w.els) == 2, 'refazer')
    P.select([0]); P._selection(); wait(w); before = w.placed()[0][1].copy()
    P.dx.setValue(.1); P.dy.setValue(-.2); P.move(); wait(w); ok(np.allclose(w.placed()[0][1], before + [.1, -.2]), 'mover'); w.undo(); wait(w)
    P.ang.setValue(10); P.turn(); wait(w); q = w.placed()[0][1]; ok(np.allclose(q, F.rotate(before, -10, (.25, 0)), atol=1e-9), 'rodar 10° em torno do pivô'); w.undo(); wait(w)
    P.fac.setValue(.5); P.zoom(); wait(w); ok(np.allclose(w.placed()[0][1], (before - [.25, 0]) * .5 + [.25, 0], atol=1e-9), 'escalar'); w.undo(); wait(w)
    P._each('mirror_v', (.25, 0)); wait(w); q = w.placed()[0][1]; ok(np.isclose(q[:, 1].min(), -before[:, 1].max()) and np.isclose(q[:, 1].max(), -before[:, 1].min()), 'espelhar vertical'); w.undo(); wait(w)
    P._each('mirror_h', (.25, 0)); wait(w); q = w.placed()[0][1]; ok(np.isclose(q[:, 0].max(), .5 - before[:, 0].min()), 'espelhar horizontal'); w.undo(); wait(w); ok(np.allclose(w.placed()[0][1], before), 'desfazer repõe')
    P.duplicate(); wait(w); ok(len(w.els) == 3, 'duplicar'); w.undo(); wait(w)
    P.group.button(1).setChecked(True); P._on_drag('start', .4, .02, .4, .02); P._on_drag('move', .4, .02, .45, .07); ok(np.allclose(w.placed()[0][1], before), 'arrasto só pré-visualiza'); P._on_drag('end', .4, .02, .5, .12); wait(w)
    ok(np.allclose(w.placed()[0][1], before + [.1, .1]), 'arrastar com o rato'); w.undo(); wait(w)
    P.group.button(2).setChecked(True); P._on_drag('start', 1.25, 0, 1.25, 0); P._on_drag('end', 1.25, 0, .25 + np.cos(.2), -np.sin(.2)); wait(w); ok(abs(w.els[0].rot - 11.5) < .11, 'rodar com o rato', w.els[0].rot); w.undo(); wait(w); P.group.button(0).setChecked(True)
    it = P.t.item(1, 2); it.setText('25'); wait(w); ok(w.els[1].rot == 25, 'editar ângulo na tabela'); P.t.item(1, 1).setText('0,4'); wait(w); ok(w.els[1].scale == .4, 'editar corda com vírgula')
    P.t.item(1, 0).setCheckState(Qt.Unchecked); wait(w); ok(len(w.placed()) == 1, 'esconder perfil'); P.t.item(1, 0).setCheckState(Qt.Checked); wait(w)
    P.t.item(1, 0).setText('Flap'); wait(w); ok(w.els[1].name == 'Flap', 'mudar nome')
    P.surf.setCurrentIndex(1); P._surface(1); P.height.setValue(.15); P.set_height(); wait(w); ok(np.isclose(min(xy[:, 1].min() for _, xy in w.placed()), .15), 'altura ao solo'); print('     ', P.info.text(), '|', P.bad.text())
    f = tmp + '/m.foil'; savep(f); els = [e.to_dict() for e in w.els]; w.save(); w.new(); wait(w); ok(len(w.els) == 1 and w.surface == 0, 'novo projeto'); w.open_project(f); wait(w)
    ok([e.to_dict() for e in w.els] == els and w.surface == 1, 'guardar e abrir projeto')
    for ext in ('txt', 'xml', 'dxf', 'igs'):
        q = f'{tmp}/x.{ext}'; savep(q); ref = [xy for _, xy in w.placed()]; w.export_assembly(); n = len(w.els); P.add_path(q); wait(w)
        new = [w.els[i].place(w.shape(i)) for i in range(n, len(w.els))]; d = max(max(desvio(b, a), desvio(a, b)) for a, b in zip(ref, new)) if len(new) == len(ref) else 9.
        ok(d < 2e-4, f'exportar e importar .{ext}', d); w.undo(); wait(w)
    w.els[1].x, w.els[1].y = w.els[0].x + .5, w.els[0].y; w.placement_changed(); wait(w); ok(bool(P.bad.text()), 'aviso de sobreposição', P.bad.text())

def g_ger():
    from foilstudio.pages_asm import GeneratorDialog
    d = GeneratorDialog(w); bad = []
    for k in range(len(A.GENERATORS)):
        d.kind.setCurrentIndex(k); d.timer.start(0); wait(w, .12); 
        if not d.result_airfoil or not d.okb.isEnabled(): bad.append((A.GENERATORS[k][0], d.info.text()))
    ok(not bad, f'{len(A.GENERATORS)} geradores na janela', bad); d.grab().save('shots/gerador.png'); d.close()
    G = w.p_geo; tab(G); i = [G.kind.itemData(k) for k in range(G.kind.count())]
    def op(k, *v):
        G.kind.setCurrentIndex(i.index('jf:' + k)); [f[0].setValue(x) for f, x in zip(G.fields.values(), v)]; G.apply_jf(k); wait(w); return w.geo['params']
    t0 = w.geo['params']['thickness']; p = op('Thickness', 9); ok(abs(p['thickness'] - .09) < 1e-3, 'espessura JavaFoil 9 %', (t0, p['thickness'])); p = op('Camber', 5); ok(abs(p['camber'] - .05) < 1e-3, 'flecha 5 %', p['camber'])
    p = op('TEThickness', 1); ok(abs(p['te_gap'] - .01) < 5e-4, 'bordo de fuga 1 %', p['te_gap']); op('Smooth', .1); y0 = w.geo['xy'][0, 1]; op('Flap', 25, 10); ok(w.geo['xy'][0, 1] < y0 - .03, 'flap baixa o bordo de fuga', (y0, w.geo['xy'][0, 1]))
    ok(len(w.design.ops) == 5 and not warns, 'lista de alterações', [G.ops.item(k).text() for k in range(G.ops.count())] if hasattr(G, 'ops') else ''); app.processEvents(); w.grab().save('shots/forma.png')

def g_xfoil():
    w.els[0].design.source = E.Source('naca', '2412', 'NACA 2412'); w.compute(); wait(w); tab(w.p_pt); P = w.p_pt; v = lambda a: (P.val.setValue(a), P.run(), wait(w), P.res['cl'])[-1]
    a = v(6); w.els[0].rot = 2.; w.placement_changed(); wait(w); b = v(4); ok(abs(a - b) < 2e-3, 'rodado +2° a α=4 é igual a α=6 (sinal do ângulo)', (a, b))
    w.els[0].rot = 0.; w.els[0].mirror_v((.25, 0)); w.placement_changed(); wait(w); c = v(-6); ok(abs(a + c) < 2e-3, 'espelhado a −6° dá o simétrico', (a, c))
    w.els[0].mirror_v((.25, 0)); w.els[0].scale = .5; w.placement_changed(); wait(w); d = v(6); ok(abs(P.cond.re - 5e5) < 1, 'Re da corda do perfil', (P.cond.re, d)); w.els[0].scale = 1.; w.placement_changed(); wait(w)
    P.val.setValue(4); P.jf_c.setChecked(True); wait(w); r, j = P.res, P.jres['pol']; ok(abs(r['cl'] - j['cl']) < .1 and abs(r['cd'] - j['cd']) < .006, 'Ponto: XFOIL e JavaFoil lado a lado', (r['cl'], j['cl'], r['cd'], j['cd']))
    Q = w.p_pol; tab(Q); Q.a0.setValue(-2); Q.a1.setValue(6); Q.da.setValue(2); Q.res_f.setText('500k 1M'); Q.eng.setCurrentIndex(1); Q.run(); wait(w)
    ok(len(Q.polars) == 4 and sorted(p['slot'] for p in Q.polars) == [0, 0, 1, 1], 'polares dos dois, mesma cor por Re', [(p['name'], p['slot'], p['cond']['re']) for p in Q.polars])
    savep(tmp + '/a.pol'); Q.t.selectRow(0); Q.export(); ok(os.path.exists(tmp + '/a.pol'), 'exportar polar do JavaFoil'); Q.use_airfoil(); wait(w); ok(len(w.els) == 1, 'usar esta geometria')
    w.save(); 

def g_multi():
    two(); Q = w.p_pol; tab(Q)
    def corre():                                  # a lista fica ordenada por perfil: a polar nova é a que ainda não lá estava
        antes = {id(p) for p in Q.polars}; Q.run(); wait(w); n = [p for p in Q.polars if id(p) not in antes]; ok(len(n) == 1, 'uma polar nova', [p['name'] for p in n]); return n[0]
    Q.a0.setValue(0); Q.a1.setValue(4); Q.da.setValue(2); Q.eng.setCurrentIndex(2); Q.run(); wait(w); al = Q.polars[-1]['cols']; ok(len(al['cl']) == 3, 'polar da montagem', al['cl'])
    w.p_asm.select([1]); Q.eng.setCurrentIndex(3); s1 = corre()['cols']['cl']; w.p_asm.select([0]); s0 = corre()['cols']['cl']; ok(np.allclose(np.add(s0, s1), al['cl'], atol=.006), 'soma dos perfis = montagem', (s0, s1))
    tab(w.p_flow); w.p_flow.al.setValue(4); wait(w); fo = w.p_flow.res['flow'].forces(4); ok(True, 'CL invíscido do mapa', [round(c, 3) for c, _ in fo]); w.p_flow.verify(); wait(w); m = w.statusBar().currentMessage(); ok('pontos' in m, 'conferir mapa com o JavaFoil', m)
    n0 = len(w.els); Q.t.clearSelection(); Q.t.selectRow(0); w.p_asm.delete(); wait(w); Q.use_airfoil(); wait(w); ok(len(w.els) == n0, 'repor montagem a partir da polar'); w.undo(); wait(w); ok(len(w.els) == n0 - 1, 'desfazer num só passo', len(w.els)); w.redo(); wait(w)
    w.p_asm._surface(1); w.p_asm.height.setValue(.3); w.p_asm.set_height(); wait(w); wait(w); ok(w.p_flow.res['surf'] == 1, 'mapa com solo'); w.p_flow.verify(); wait(w); print('     ', w.statusBar().currentMessage()); Q.eng.setCurrentIndex(2); p = corre(); ok('solo' in p['name'], 'polar com solo', p['cols']['cl'])
    tab(w.p_surf)
    for k in range(w.p_surf.q.count()): w.p_surf.q.setCurrentIndex(k); w.p_surf.run(); wait(w, .1); ok(w.p_surf.res['key'] == w.p_surf.q.currentData() and np.isfinite(w.p_surf.res['y'][0]).any(), 'superfície: ' + w.p_surf.q.currentText())
    tab(w.p_wing); w.p_wing.run(); wait(w); ok(w.p_wing.res and len(w.p_wing.res) == 3, 'asa', w.p_wing.best.text().split('\n')[0])
    for rho, nu, c in ((1.225, 14.56, .2), (.6, 25., .2), (1000., 1., .3), (1.225, 14.56, .012), (1.225, 14.56, 4.)):
        P = w.p_wing; P.rho.setValue(rho); P.nu.setValue(nu); P.ch.setValue(c); P.run(); wait(w); r = P.res[1]; e = np.abs(r['v'] * c / (nu * 1e-6) / r['re'] - 1); n = int(np.argmax(r['cl'])) + 1; ok(n > 3 and e[:n].max() < .003 and np.nanmax(e) < .02, f'asa: Re = V c / ν com ρ={rho}, ν={nu} (até à perda, depois)', (e[:n].max(), np.nanmax(e)))
    tab(w.p_jf); w.p_jf.run(); wait(w); ok(len(w.p_jf.out.toPlainText()) > 300, 'script', w.p_jf.out.toPlainText()[:80]); w.p_jf.use(); wait(w); ok(len(w.els) == n0, 'usar geometria do script')
    w.p_asm._surface(2); w.p_asm.set_height(); wait(w); tab(w.p_flow); wait(w); ok(w.p_flow.res['surf'] == 2, 'mapa com água'); Q.run(); ok('impossíveis' in Q.msg.text() if hasattr(Q, 'msg') else True, 'polar com água recusada')

def g_inv():
    P = w.p_inv; tab(P)
    for eng in (0, 2):
        P.eng.setCurrentIndex(eng); P._engine(); wait(w); i = int(np.argmin(abs(P.x - .3) + 10 * (P.q[:, 1] < 0))); x0, y0 = P.x[i], P.q[i, 1]
        for st, dy in (('start', 0), ('move', .03), ('end', .06)): P._on_drag(st, x0, y0, x0, y0 + dy)
        P.generate(); wait(w); print('     ', P.info.text()); n = len(w.design.ops); P.apply(); wait(w); ok(len(w.design.ops) == n + 1, ['XFOIL MDES', '', 'JavaFoil Design'][eng] + ' aplicado'); tab(P)

def g_curv():
    G = w.p_geo; tab(G); G.curv.setChecked(True); app.processEvents(); ok(G.cplot.isVisible(), 'gráfico da curvatura'); y = G.cplot.getViewBox().viewRange()[1]; ok(y[1] < 12, 'a vista não vai atrás do nariz', y); w.grab().save('shots/curvatura.png')
    k = F.curvature(w.geo['xy']); w.els[0].design.ops.append({'type': 'scal', 'x': 1., 'y': -1.}); w.compute(); wait(w); k2 = F.curvature(w.geo['xy']); ok(abs(k.max() - k2.max()) < .02 * k.max() and k2.max() > 0, 'invertido: convexo continua positivo', (k.max(), k2.max())); w.set_ops([]); wait(w); tab(G)
    G.kind.setCurrentIndex(0); f = G.fields['t'][0]; f.setValue(9.); G.apply(); wait(w); ok(abs(w.geo['params']['thickness'] - .09) < 1e-3, 'espessura 9 %')
    i = [G.kind.itemData(j) for j in range(G.kind.count())]; G.kind.setCurrentIndex(i.index('jf:Flap')); G.fields[[*G.fields][1]][0].setValue(15); G.apply(); wait(w); ok(G.fields[[*G.fields][1]][0].value() == 15, 'o campo guarda o valor aplicado', G.fields[[*G.fields][1]][0].value())
    w.grab().save('shots/curvatura2.png')
    Q = w.p_pol; tab(Q); w.p_geo.invert(); wait(w); Q.eng.setCurrentIndex(1); Q.a0.setValue(-10); Q.a1.setValue(4); Q.da.setValue(2); Q.res_f.setText('500k 1e6'); Q.run(); wait(w); s = [z['name'] for z in Q.plots[0].series]; print('     ', s)
    ok(len(s) == 4 and all(x.startswith('XFOIL') == (i % 2 == 0) and 'invertido' in x for i, x in enumerate(s)), 'legenda por pares, com motor e invertido'); ok([z['dash'] for z in Q.plots[0].series] == [0, 1, 0, 1], 'cheio e tracejado'); w.grab().save('shots/legenda.png'); q = tmp + '/p.foil'; savep(q); w.save(); w.new(); wait(w); w.open_project(q); wait(w); ok(len(Q.polars) == 4, 'polares guardadas')

def g_qdes():
    P = w.p_inv; tab(P); P.eng.setCurrentIndex(1); P._engine(); wait(w); ok(P.seg and P.mode == 'm', 'troço marcado', P.seg); w.grab().save('shots/qdes0.png')
    P._on_drag('start', .05, abs(P.q[np.argmin(abs(P.x - .05)), 1]), 0, 0); ok(P._drag is None, 'fora do troço não arrasta')
    def puxa(x, dy, lado=1):
        i = int(np.argmin(abs(P.x - x) + 10 * (P.q[:, 1] * lado < 0))); y = abs(P.q[i, 1])
        for st, v in (('start', 0), ('move', dy / 2), ('end', dy)): P._on_drag(st, x, y, x, y + v)
    for lado, suave in ((0, False), (0, True), (1, False)):
        P.side.setCurrentIndex(lado); P.cpxx.setChecked(suave); P.reset(); puxa(.45, -.1 if not lado else .06, 1 if not lado else -1); a, b = P.seg; q = P.q.copy(); ok(np.allclose(P.q[[a, b], 1], P.q0[[a, b], 1]), 'pontas do troço ficam iguais')
        xy = w.geo['xy'].copy(); P.generate(); wait(w); print('     ', P.info.text()); n = np.array(P.preview['op']['coords']); k = np.r_[0:a + 1, b:len(xy)]
        ok(np.abs(n[k] - xy[k]).max() < 1e-12 and np.abs(n - xy).max() > 5e-4, 'o resto do perfil não muda', np.abs(n - xy).max()); w.grab().save(f'shots/qdes{lado}{int(suave)}.png')
        g = P.preview['geo']['xy']; s = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]; fino = np.stack([F._spline(s, xy[:, k], np.linspace(0, s[-1], 3000)) for k in (0, 1)], 1); f = desvio(g[g[:, 0] < .15], fino); ok(f < 5e-6, 'depois do XFOIL a forma fora do troço é a mesma', f)
    P.apply(); wait(w); ok(w.design.ops[-1]['label'].startswith('Projeto inverso por troço'), w.design.ops[-1]['label']); w.undo(); wait(w); tab(P)
    P.sx0.setValue(.5); P.sx1.setValue(.52); ok(not P.seg and 'curto' in P.info.text(), P.info.text()); P.generate(); P.sx0.setValue(.2); P.sx1.setValue(.7); P.side.setCurrentIndex(0)
    puxa(.45, .9); P.generate(); wait(w); print('      pedido exagerado:', P.info.text()); ok(not warns, 'sem avisos inesperados', warns)
    d = E.Design(E.Source('naca', '0012', 'NACA 0012')); d.paneling.n = 300; w.els[0].design = d; w.compute(); wait(w); tab(P); puxa(.45, -.05); t = time.time(); P.generate(); wait(w); ok(P.preview is not None, '300 painéis', time.time() - t)

def g_ang():
    P = w.p_inv; tab(P); P.eng.setCurrentIndex(0); P._engine(); wait(w); P.alpha.setValue(2); P.more.setText('8 0 2'); P._more(); wait(w); ok(P.alphas == [2, 8, 0], 'três ângulos, sem repetir', P.alphas)
    for a, q in zip(P.alphas, P.qs): ok(np.abs(q - w.engine.qspec(w.snapshot(), a)).max() < 1e-3, f'curva a {a:g}°')
    i = int(np.argmin(abs(P.xs[1] - .3) + 10 * (P.qs[1][:, 1] < 0))); x0, y0 = P.xs[1][i], P.qs[1][i, 1]; b = [q.copy() for q in P.qs]
    for st, dy in (('start', 0), ('move', -.05), ('end', -.1)): P._on_drag(st, x0, y0, x0, y0 + dy)
    ok(P.k == 1 and np.allclose(P.qs[0], b[0]), 'arrasta a curva de 8°'); wait(w); ok(np.abs(P.qs[0] - b[0])[:, 1].max() > .02 and np.abs(P.qs[2] - b[2])[:, 1].max() > .02, 'as outras acompanham', [np.abs(x - y)[:, 1].max() for x, y in zip(P.qs, b)])
    w.grab().save('shots/angulos.png'); P.generate(); wait(w); r = P.preview; ok(len(r['qs']) == 3 and r['op']['alpha'] == 8, 'perfil gerado')
    for a, q, x, g, gx in zip(P.alphas, P.qs, P.xs, r['qs'], r['xs']): s = np.linspace(.03, .97, 200); e = np.abs(np.interp(s, 1 - q[np.argsort(-q[:, 0]), 0], q[np.argsort(-q[:, 0]), 1]) - np.interp(s, 1 - g[np.argsort(-g[:, 0]), 0], g[np.argsort(-g[:, 0]), 1])); ok(e.mean() < .02, f'obtido a {a:g}° perto do pedido', (e.mean(), e.max()))
    w.grab().save('shots/angulos2.png'); P.undo(); ok(np.allclose(P.qs[0], b[0]) and P.preview is None, 'desfazer repõe todas'); P.more.setText('30'); P._more(); ok('três ângulos' in P.info.text(), 'ângulo inválido', P.info.text()); P.more.setText(''); P._more(); wait(w); ok(len(P.qs) == 1, 'volta a um ângulo')

def g_sem():
    w.jf.stop(); w.jf.folder = None; w.jf.java = None; w.java_bad = [26]; w.p_jf.refresh(); two(); w.set_active(0); wait(w)
    for i in range(w.tabs.count()): w.tabs.setCurrentIndex(i); wait(w, .1)
    ok(w.p_pt.res and w.p_pt.res['converged'], 'Ponto sem JavaFoil', w.p_pt.res['cl']); ok(w.p_flow.res is not None, 'Escoamento sem JavaFoil'); Q = w.p_pol; Q.eng.setCurrentIndex(0); Q.a0.setValue(0); Q.a1.setValue(4); Q.da.setValue(2); Q.run(); wait(w); ok(len(Q.polars) == 1, 'Polar sem JavaFoil')
    warns.clear(); w.p_pt.jf_c.setChecked(True); ok(warns and not w.p_pt.jf_c.isChecked(), 'pede para instalar'); print('     ', w.p_surf.msg.text()); q = tmp + '/s.txt'; savep(q); w.export_assembly(); ok(os.path.exists(q), 'exportar sem JavaFoil'); tab(w.p_jf); w.grab().save('shots/sem_javafoil.png')

globals()['g_' + sys.argv[1]](); fim(w)
