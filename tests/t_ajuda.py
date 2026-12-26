# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""As explicações: nomes iguais aos da aplicação, ligações, pesquisa, botão «?» e números dos exemplos refeitos pelos motores."""
import re, sys; sys.path.insert(0, 'tests'); from common import *
from PySide6.QtWidgets import QAbstractButton, QComboBox, QLabel, QWidget, QLineEdit, QGroupBox, QTableWidget
from PySide6.QtGui import QAction, QKeySequence
from foilstudio import ajuda as H, flow as F, javafoil as J, mixed as X, pages as PG
from foilstudio.dialogs import ReynoldsDialog, _fold
from dataclasses import replace
NUM = 'num' in sys.argv
w = make(); w.p_asm.refresh()
# 1. nomes
def limpa(t): return re.sub(r'<[^>]+>', '', t).replace('&', '').strip().rstrip('…:.').strip()
ui = set()
for top in [w, ReynoldsDialog(w)]:
    for x in top.findChildren(QWidget):
        if isinstance(x, (QAbstractButton, QLabel)): ui.add(limpa(x.text()))
        if isinstance(x, QComboBox): ui |= {limpa(x.itemText(i)) for i in range(x.count())}
        if hasattr(x, 'tt') and x.tt: ui.add(limpa(x.tt))
        if isinstance(x, QTableWidget): ui |= {limpa(x.horizontalHeaderItem(i).text()) for i in range(x.columnCount()) if x.horizontalHeaderItem(i)}
for a in w.findChildren(QAction): ui.add(limpa(a.text()))
for m in w.menuBar().actions(): ui.add(limpa(m.menu().title())); ui |= {limpa(a.text()) for a in m.menu().actions()} | {limpa(s.text()) for a in m.menu().actions() if a.menu() for s in a.menu().actions()}
ui |= {w.tabs.tabText(i) for i in range(w.tabs.count())}
falta = {}
# nomes que só aparecem dentro de gráficos, resultados ou nomes de polares: confirma-se no código
fonte = ''.join(open(f'app/foilstudio/{f}.py', encoding='utf-8').read() for f in ('pages', 'pages_asm')); FORA = [x for x in ('Invíscido', 'Obtido', 'Fenda mínima', 'invertido') if x in fonte]
for k, (g, t, h, _) in H.PAGES.items():
    for q in re.findall('«([^»]+)»', h):
        q = limpa(q)
        if q not in ui and q not in FORA: falta.setdefault(q, []).append(k)
print('   nomes na aplicação', len(ui)); ok(not falta, 'todos os nomes entre « » existem', falta)
# 2. ligações, grupos e separadores
lig = [(k, l) for k, p in H.PAGES.items() for l in re.findall(r"href='#(\w+)'", p[2])]; mau = [x for x in lig if x[1] not in H.PAGES]; ok(not mau and len(H.PAGES) == sum(len(p) for _, p in H.HELP), f'{len(lig)} ligações, {len(H.PAGES)} páginas', mau)
tabs = [w.tabs.tabText(i) for i in range(w.tabs.count())]; ok(all(t in H.FIRST for t in tabs), 'há página para cada separador')
for i, t in enumerate(tabs):
    w.tabs.setCurrentIndex(i); app.processEvents(); w.help_b.click()
    if H.PAGES[w.help_d.key][0] != t or not w.help_d.isVisible(): ok(False, '? em ' + t, w.help_d.key)
ok(True, '«?» abre a página de cada separador'); D = w.help_d
ok([a for a in w.findChildren(QAction) if a.shortcut() == QKeySequence('F1')][0].text() == 'Explicação deste separador', 'F1')
from PySide6.QtCore import QUrl
D.view.anchorClicked.emit(QUrl('#reynolds')); ok(D.key == 'reynolds' and 'Número de Reynolds' in D.view.toPlainText(), 'ligação entre páginas')
# 3. pesquisa
for q, k in (('reynolds', 'reynolds'), ('ncrit', 'ncrit'), ('camada limite', 'camadalimite'), ('CAMADA', 'camadalimite'), ('transicao', 'transicao'), ('fator de forma', 'fatorh'), ('pressao cp', 'cp'), ('solo', 'solo'), ('fenda', 'fenda'), ('asa finita', 'asafinita'),
             ('viscosidade', 'viscosidade'), ('curvatura', 'curvatura'), ('arco-iris', 'cores'), ('daltonico', 'cores'), ('qdes', 'qdes'), ('varios angulos', 'mdes'), ('roda o perfil', 'roda'), ('polares', 'polares'), ('downforce', None), ('zoom', 'graficos'), ('guardar', 'menus')):
    D.search.setText(q); vis = [x for x, it in D.items.items() if not it.isHidden()]
    ok(bool(vis) and (k is None or D.key == k), f'procurar «{q}»', (D.key, len(vis), len(D.view.extraSelections())))
D.search.setText('zzzz'); ok(D.none.isVisible() and all(i.isHidden() for i in D.items.values()), 'sem resultados'); D.search.clear(); ok(not any(i.isHidden() for i in D.items.values()) and not D.none.isVisible(), 'limpar mostra tudo')
ok(all(len(_fold(p[2])) == len(p[2]) for p in H.PAGES.values()), 'realce alinhado com o texto')
for th in ('dark', 'light'): w.set_theme(th, False); ok(th == w.theme and '<h2' in D.view.toHtml() or len(D.view.toPlainText()) > 50, 'tema ' + th)
proib = [k for k, p in H.PAGES.items() if re.search(r'\b(você|arquivo|tela|usuário|mouse)\b', p[2])]; ok(not proib, 'português de Portugal', proib)
# 4. exemplos
if NUM:
    eng, o, tx = w.engine, w.jf_options(), lambda k: H.PAGES[k][2]
    d = E.Design(E.Source('naca', '4412', 'x')); inv = E.Design(E.Source('naca', '4412', 'x'), [dict(PG.INVERT)]); xy, ix = eng.geometry(d)['xy'], eng.geometry(inv)['xy']; El = lambda q: J.Element('p', q)
    C = lambda **k: replace(w.conditions(), **k); pt = lambda a, **k: eng.point(d, C(**k), 'ALFA', a)
    def num(k, v, dec, nome, tol=None):
        """o valor aparece no texto com estas casas decimais"""
        ds = [f'{x:.{dec}f}'.replace('.', ',').replace('-', '−') for x in (v, v + 10. ** -dec * .3, v - 10. ** -dec * .3)]; ok(any(s in tx(k) for s in ds), f'{k}: {nome}', ds[0])
    for re_ in (1e5, 1e6, 5e6): num('reynolds', pt(4., re=re_)['cd'], 4, f'CD a {re_:g}')
    for n in (4, 9, 12): p = pt(4., re=5e5, ncrit=n); num('ncrit', p['cd'], 4, f'CD N={n}'); num('ncrit', 100 * p['xtr_top'], 0, f'transição N={n}')
    p, q = pt(4., re=5e5), pt(4., re=5e5, xtr_top=.1, xtr_bot=.1); num('transicao', p['cd'], 4, 'livre'); q1 = pt(4., re=5e5, xtr_top=.1); print('   forçada nos dois lados', q['cl'], q['cd'], ' só em cima', q1['cl'], q1['cd']); num('transicao', q['cd'], 4, 'forçada'); num('transicao', q['cl'], 2, 'CL forçada')
    for a in (4., 16.): num('viscosidade', pt(a)['cl'], 2, f'CL a {a:g}'); num('viscosidade', pt(a, viscous=False)['cl'], 2, f'CL sem viscosidade a {a:g}')
    for a in (4., 10.): num('cp', pt(a)['cp'][:, 2].min(), 1, f'Cp mín a {a:g}')
    for a in (4., 14.):
        p = pt(a); b = p['bl'][:len(p['cp'])]; i = int(np.argmin(b[:, 1])); s = b[:i]; ds = 100 * np.interp(.9, s[::-1, 1], s[::-1, 4]); num('camadalimite', ds, 1 if a < 5 else 0, f'δ* a {a:g}')
    for a in (4., 10., 14.):
        p = pt(a); b = p['bl'][:len(p['cp'])]; i = int(np.argmin(b[:, 1])); s = b[:i]; H12 = np.interp(.9, s[::-1, 1], s[::-1, 4] / s[::-1, 5]); num('fatorh', H12, 1, f'H a {a:g}')
    h, c, m = eng.polar(d, C(), -6., 18., .5); c = {k: np.array(v) for k, v in c.items()}; i, j = int(np.argmax(c['cl'])), int(np.argmax(c['cl'] / c['cd'])); num('polares', c['cl'][i], 2, 'CLmax'); print('   ', c['alpha'][i], c['alpha'][j], (c['cl'] / c['cd'])[j], np.interp(0, c['cl'][:i], c['alpha'][:i])); ok(c['alpha'][i] == 15 and c['alpha'][j] == 5.5 and round((c['cl'] / c['cd'])[j]) == 133, 'polares: ângulos')
    h, c, m = eng.polar(inv, C(), -16., 6., 1.); num('paracima', min(c['cl']), 2, 'CL mínimo XFOIL'); num('paracima', min(l / dd for l, dd in zip(c['cl'], c['cd'])), 0, 'CL/CD XFOIL')
    jp = lambda e, oo, a0, a1, da=1.: w.jf.polar(e, oo, 0., [1e6], a0, a1, da, 1, 1)[0]
    r = jp([El(ix)], o, -16, 6); num('paracima', min(r['cl']), 2, 'CL mínimo JavaFoil'); num('paracima', min(np.array(r['cl']) / np.array(r['cd'])), 0, 'CL/CD JavaFoil')
    num('solo', jp([El(ix)], o, 0, 0)['cl'][0], 2, 'longe')
    for hh in (.5, .2, .1): num('solo', jp([El(ix - [0, ix[:, 1].min() - hh])], replace(o, surface=1), 0, 0)['cl'][0], 2, f'solo a {hh}')
    for ar in (0, 10, 6): r = jp([El(xy)], replace(o, aspect=ar), 4, 4); num('asafinita', r['cl'][0], 2, f'CL Λ={ar}'); num('asafinita', r['cd'][0], 3, f'CD Λ={ar}')
    te = .5 * (xy[0] + xy[-1]); f0 = F.rotate(xy * .3, -25, (0, 0)); f0 = f0 + [te[0] - .005 - f0[:, 0].min(), te[1] - f0[:, 1].max()]; fino = F.repanel(xy, 400); num('fenda', jp([El(xy)], o, 0, 0)['cl'][0], 2, 'sem flap')
    for gap in (.02, .08):
        a, b = 0., .4
        for _ in range(26):
            mm = .5 * (a + b); z = F.repanel(f0 - [0, mm], 400); dd = np.sqrt(((fino[:, None] - z[None]) ** 2).sum(-1)).min(); a, b = (mm, b) if dd < gap else (a, mm)
        num('fenda', jp([El(xy), El(f0 - [0, b])], o, 0, 0)['cl'][0], 2, f'fenda {gap}')
    k = PG.curvature(eng.geometry(E.Design(E.Source('naca', '0012', 'x')))['xy']).max(); num('curvatura', k, 0, 'curvatura 0012'); num('curvatura', 1 / k, 4, 'raio')
    I = w.p_inv; w.tabs.setCurrentWidget(I); I.eng.setCurrentIndex(0); I._engine(); wait(w); I.alpha.setValue(2); I.more.setText('8 0'); I._more(); wait(w)
    perto = lambda x, q, X0: int(np.argmin(abs(x - X0) + 10 * (q[:, 1] < 0))); i = perto(I.xs[1], I.qs[1], .3); b = [q.copy() for q in I.qs]
    for st, dy in (('start', 0), ('move', -.05), ('end', -.1)): I._on_drag(st, I.xs[1][i], b[1][i, 1], I.xs[1][i], b[1][i, 1] + dy)
    wait(w); v = [round(float(I.qs[j][perto(I.xs[j], I.qs[j], .3), 1] - b[j][perto(I.xs[j], b[j], .3), 1]), 4) for j in range(3)]; print('   MDES a 2, 8 e 0°:', v)
    ok(abs(v[1] + .1) < .003 and abs(v[0] + .085) < .006 and abs(v[2] + .08) < .006, 'mdes: exemplo'); I.undo()
    I.more.setText(''); I._more(); I.alpha.setValue(4); I.eng.setCurrentIndex(1); I._engine(); wait(w); I.side.setCurrentIndex(0); I.sx0.setValue(.2); I.sx1.setValue(.7); I.cpxx.setChecked(False); wait(w); i = perto(I.x, I.q, .45); y = I.q[i, 1]
    for st, dy in (('start', 0), ('move', -.05), ('end', -.1)): I._on_drag(st, I.x[i], y, I.x[i], y + dy)
    I.generate(); wait(w); dn = np.array(I.preview['op']['coords']) - w.geo['xy']; print('   QDES: alteração de', 100 * dn[:, 1].min(), 'a', 100 * dn[:, 1].max(), '% da corda;', I.info.text()); ok(abs(100 * dn[:, 1].min() + .6) < .1, 'qdes: exemplo')
    V = 15 * .2 / 1.4607e-5; print('   Re 200 mm 15 m/s', V); ok('205 000' in tx('reynolds') and abs(V - 205000) < 1500, 'reynolds: conta')
    ok('37 N' in tx('palavras') and round(.9 * .5 * 1.225 * 225 * .3) == 37, 'palavras: força')
fim(w)
