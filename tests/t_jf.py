# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
import sys; sys.path.insert(0,'app')
import numpy as np, time
from foilstudio import javafoil as J
d=J.find_javafoil(); e,v=J.find_java(); print(d,e,v)
j=J.JavaFoil(d,e); t=time.time(); print(j.check(), j.js, j.java_ver, round(time.time()-t,2))
n,a=j.create(0,61,[12,30,2,40,0,0,0,0]); print(n,a.shape,a[0],a[30],a[-1])
E1=J.Element
o=J.JfOptions(stall=1)
r=j.modify([E1('a',a)],[0],[('Rotate',25.,0.,5.)]); print('rot+5: le',r[0][30],'te',r[0][0])
r=j.modify([E1('a',a)],[0],[('Flap',25.,10.)]); print('flap+10 te',r[0][0],r[0].shape)
r=j.modify([E1('a',a)],[0],[('Scale',75.),('Move',10.,5.)]); print('scale .75 rot-5',r[0][0],r[0][30])
r=j.modify([E1('a',a)],[0],[('Flip',.25,0.)]); print('flip',r[0][:3], len(r[0]))
for s in (('Thickness',15.),('Camber',4.),('PointCount',81),('Smooth',.1),('TEThickness',1.)):
    try: r=j.modify([E1('a',a)],[0],[s]); from foilstudio.engine import geometry_params as G; p=G(r[0]); print(s,r[0].shape,round(p['thickness'],4),round(p['camber'],4),round(p['te_gap'],4))
    except Exception as x: print(s,x)
b=a*.3; 
two=[E1('p',a),E1('q',b+[1.02,-.05])]
v=j.velocity(two,o,0,0,8,4); print([x.shape for x in v['elements']],v['alphas'],v['cps'],v['mcr'])
bl=j.boundary(two,o,0,4,5e5); print([len(x['x']) for x in bl])
t=time.time(); p=j.polar(two,o,0,[5e5],-4,12,4); print(p[0],round(time.time()-t,2))
p=j.polar(two,o,0,[5e5],4,4,1,sel=[0]); print('so o 1:',p[0]['cl'])
t=time.time(); f=j.field(two,o,0,4,200,30,20); print(f.shape,f[0],f[-1],round(time.time()-t,2))
print(j.aircraft(two,o,(10,10,1),(-2,8,2),.2)[:900])
for ext in ('txt','xml','dxf','igs'):
    q=j.path('z.'+ext); j.export(two,q); s=open(q,'rb').read(); print(ext,len(s))
    try: n,bb=j.import_(q); print('  volta',n,[x.shape for x in bb])
    except Exception as x: print('  ',x)
print(j.script("Options.MachNumber(0.1);\nModify.Select([1]);\nModify.Rotate(0.25,0,3);",two,o)[1][0][0])
j.close()
