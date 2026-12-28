# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Separador Resultados: curvas, resumo, forças, montagens, alturas ao chão, PDF e projeto. Uso: t_resultados.py [pasta das fotos]"""
import os, sys, json, re; sys.path.insert(0, 'tests')
FO = sys.argv[1] if len(sys.argv) > 1 else ''
if FO: os.environ['QT_QPA_PLATFORM'] = 'windows'
from common import *
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget
from foilstudio import pages_res as PR, pages_alt as PA, superficie as S, javafoil as J, viscous as V
from foilstudio.assembly import Elem
if FO: M.Main.show = lambda s: (s.setAttribute(Qt.WA_DontShowOnScreen), QWidget.show(s))
def foto(n): wait(w, .3); w.grab().save(f'{FO}/{n}.png') if FO else 0
def quais(*on):
    for k, b in r.boxes.items(): b.setChecked(k in on)
d = tempfile.mkdtemp(prefix='fs_res_'); w = make(); w.resize(1500, 900); r = w.p_res; w.tabs.setCurrentWidget(r); wait(w)
ok(w.tabs.tabText(w.tabs.indexOf(w.p_pol) + 1) == 'Resultados' and list(r.boxes) == ['xf', 'xt', 'jf'], 'separador a seguir às Polares'); ok(not r.curves() and 'Ainda' in r.says['xf'].text(), 'começa vazio')
r.a0.setValue(-4); r.a1.setValue(16); r.da.setValue(2); r.run(); ok(len(r.tasks) == 3, 'três cálculos'); wait(w, .5); cs = r.curves(); ok([c['sim'] for c in cs] == ['xf', 'xt', 'jf'], 'três curvas', [len(c['cols']['alpha']) for c in cs])
c = w.conditions(); c.viscous = True; pt = w.engine.point(w.xfoil_design(0), c, 'ALFA', 4.); x = cs[0]['cols']; i = list(x['alpha']).index(4); ok(abs(x['cl'][i] - pt['cl']) < 2e-3 and abs(x['cd'][i] - pt['cd']) < 5e-5, 'iguais ao Ponto', (x['cl'][i], pt['cl'], x['cd'][i], pt['cd']))
q = w.jf.polar(w.jf_elements(), w.jf_options(), 0., [1e6], -4, 16, 2.)[0]; ok(np.allclose(cs[2]['cols']['cl'], q['cl']) and np.allclose(cs[2]['cols']['xcp'], q['xcp'], atol=.006, equal_nan=True) or np.nanmax(np.abs(cs[2]['cols']['xcp'] - q['xcp'])) < .006, 'JavaFoil igual ao direto'); foto('9 Resultados')
for n in range(r.sub.count()): r.sub.setCurrentIndex(n); r.refresh(); wait(w, .2)
r.sub.setCurrentIndex(1); foto('10 Mais gráficos'); r.sub.setCurrentIndex(2); ok(r.brief.t.columnCount() == 4 and r.brief.t.rowCount() == 8, 'resumo')
# forças e pontos da superfície
r.sub.setCurrentIndex(3); f = r.force; f.want = 14.; r.draw(); wait(w, .6); s = f.surface(r.case(), 14.); p14 = w.engine.point(w.xfoil_design(0), c, 'ALFA', 14.); m = S.marks(s); ok(f.marks.rowCount() == 1 and abs(m['peak'][0] - p14['cp'][:, -1].min()) < 1e-3, 'maior sucção do XFOIL', (m['peak'][:2], p14['cp'][:, -1].min()))
sep = V._separation(np.asarray(p14['bl'])[:len(p14['cp']), 1:3], np.asarray(p14['bl'])[:len(p14['cp']), 3], np.asarray(p14['bl'])[:len(p14['cp']), 6], p14); ok(bool(m['back'][0]) and abs(m['back'][0][-1]['a'] - sep[0][0]) < .03 and not m['back'][1], 'separação em cima, no mesmo sítio do mapa', (m['back'][0][-1]['a'], sep[0][0])); ok(m['stag'][1] == 1 and 0 < m['stag'][0] < .1, 'estagnação em baixo, perto do nariz', m['stag'])
v = cs[0]['cols']; i = list(v['alpha']).index(14); up = float(f.t.item(0, 7).text()); ok(abs(up - .5 * 1.225 * 900 * .3 * v['cl'][i]) < .2 and abs(float(f.t.item(0, 5).text()) + float(f.t.item(0, 6).text()) - v['cd'][i]) < 3e-5, 'newtons; pressão mais atrito dá o total', up); foto('11 Forças')
# comparar montagens
r.pin(); ok(len(r.pins) == 1, 'juntar'); e = w.els[0]; w.els[0] = Elem(E.Design(E.Source('naca', '2412', 'NACA 2412'))); w.active = 0; w.compute(); wait(w, .5); r.sub.setCurrentIndex(0); r.run(); wait(w, .5); cs = r.curves(); ok(len(cs) == 6 and {q['name'].split(',')[0] for q in cs} == {'NACA 2412', 'NACA 4412'}, 'duas montagens', [q['name'] for q in cs]); r.pin(); r.paint_pin(0, '#aa00aa'); ok(PR.hue(r.pins[0]) == '#aa00aa', 'cor'); foto('12 Comparar montagens')
# alturas ao chão
r.sub.setCurrentIndex(4); h = r.high; h.al.setValue(-4.); w.els[0] = Elem(E.Design(E.Source('naca', '4412', 'NACA 4412'), [dict(__import__('foilstudio.pages', fromlist=['x']).INVERT)])); w.compute(); wait(w, .5); h.h0.setValue(.1); h.h1.setValue(1); h.n.setValue(6); h.run(); ok(h.task is not None, 'começa'); wait(w, .5); ok(len(h.series) == 1 and len(h.series[0]['rows']) == 6, 'uma série', h.say.text())
R = np.array(h.series[0]['rows']); xy = w.placed()[0][1]; o = w.jf_options(); o.surface = 1; el, piv = PA.at_height([xy], w.pivot, -4., float(R[2, 0])); o.pivot = piv; q = w.jf.polar([J.Element('p', el[0])], o, 0., [1e6], -4., -4., 1.)[0]; ok(abs(q['cl'][0] - R[2, 1]) < 2e-3, 'igual ao cálculo direto', (q['cl'][0], R[2, 1])); from foilstudio.flow import rotate; ok(abs(rotate(el[0], 4., piv)[:, 1].min() - R[2, 0]) < 1e-9, 'altura certa')
ok(R[0, 1] < R[-1, 1] < 0 and 'para baixo' in h.p_cl.yl, 'mais força perto do chão', R[:, 1].round(3).tolist()); h.al.setValue(0.); h.run(); wait(w, .5); ok(len(h.series) == 2, 'segunda série'); h.run(); wait(w, .5); ok(len(h.series) == 2, 'repetir não duplica'); foto('13 Alturas ao chão'); h.run(); app.processEvents(); h.cancel(); wait(w, .5); ok(h.task is None, 'cancelar')
# PDF, guardar e abrir
r.sub.setCurrentIndex(0); r.run(); wait(w, .5); z = os.path.join(d, 'r.pdf'); savep(z); r.report(); b = open(z, 'rb').read(); ok(b[:5] == b'%PDF-' and len(b) > 50000 and not r.msg.isVisible(), 'PDF', len(b)); FO and __import__('shutil').copy(z, FO + '/relatorio.pdf')
P = os.path.join(d, 'a.foil'); w.path = P; w.save(); j = json.load(open(P, encoding='utf-8')); a = [r.curves(), r.high.rows(), [p['name'] for p in r.pins]]; w.new() if 0 else None; w.dirty = False; w.open_project(P); wait(w, .5); r.refresh(); b = [r.curves(), r.high.rows(), [p['name'] for p in r.pins]]; ok(a[1:] == b[1:] and [q['name'] for q in a[0]] == [q['name'] for q in b[0]] and np.allclose(a[0][0]['cols']['cl'], b[0][0]['cols']['cl']), 'projeto guarda tudo', b[1][:1])
j['cfd'] = dict(ficheiro='x.foilcfd'); j['results'].append(dict(lixo=1)); json.dump(j, open(P, 'w', encoding='utf-8')); w.dirty = False; w.open_project(P); wait(w, .4); w.save(); ok(json.load(open(P, encoding='utf-8')).get('cfd') == j['cfd'], 'não perde os resultados de CFD de um projeto da outra aplicação'); w.dirty = False; w.new(); wait(w, .4); ok(not r.pins and not r.high.series and w.kept is None, 'projeto novo')
w.surface = 1; w.els[0].y = .3; w.compute(); wait(w, .4); r.refresh(); ok('solo' in r.says['xf'].text(), 'XFOIL não se aplica com solo', r.says['xf'].text()); r._toggle_left(); ok(not w.side.isVisible(), 'esconder esquerda'); w.tabs.setCurrentWidget(w.p_pt); ok(w.side.isVisible(), 'volta nos outros'); wait(w, .3); w.set_theme('dark', False); w.tabs.setCurrentWidget(r); wait(w, .3)
fim(w)
