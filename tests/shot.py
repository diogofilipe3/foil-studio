# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
import sys; sys.path.insert(0, 'tests')
from common import *
t0=time.time(); so=[int(x) for x in sys.argv[2:]]
w = make(sys.argv[1] if len(sys.argv) > 1 else 'light'); w.resize(1440, 900)
def shot(n): app.processEvents(); w.grab().save(f'shots/{n}.png')
main = w.els[0]
w.add_elements([A.Elem(E.Design(E.Source('naca', '4412', 'NACA 4412')), scale=.3, rot=-25, x=1.01, y=-.03)]); wait(w)
w.set_active(0); wait(w)
for i in range(w.tabs.count()):
    if so and i not in so: continue
    p = w.tabs.widget(i); w.tabs.setCurrentWidget(p); wait(w); print(i, w.tabs.tabText(i), round(time.time()-t0,1), errs[-1:], flush=True)
    if p is w.p_pol: p.res_f.setText('500k 1M'); p.eng.setCurrentIndex(1); p.run(); wait(w)
    if p is w.p_wing: p.run(); wait(w)
    if p is w.p_pt: p.jf_c.setChecked(True); wait(w)
    shot(i)
fim(w)
