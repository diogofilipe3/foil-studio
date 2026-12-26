# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
import sys; sys.path.insert(0,'app')
import numpy as np, time
from foilstudio import javafoil as J, flow as F, engine as E
j=J.JavaFoil(J.find_javafoil(), J.find_java()[0]); X=E.Engine()
o=J.JfOptions(stall=2)
n,a=j.create(0,101,[12,30,2,40,0,0,0,0])
t=time.time(); f=F.Flow([a],alpha=4); print('t',round(time.time()-t,3))
v=j.velocity([J.Element('a',a)],o,0,4,4,1,quantity=0)['elements'][0]
g=np.abs(f.gamma()[0]); print('max dif v/V vs JavaFoil (fechado):',np.abs(g-v[:,2])[2:-2].max(), 'CL',f.forces(), j.polar([J.Element('a',a)],o,0,[1e6],4,4,1)[0]['cl'])
d=E.Design(E.Source('naca','2412','NACA 2412')); xy=X.geometry(d)['xy']
r=X.point(d,E.Conditions(viscous=False),'ALFA',4,[(1.2,0.1),(.5,.3),(-.1,0.02)])
f=F.Flow([xy],alpha=4); cp=1-f.gamma()[0]**2; dc=np.abs(cp-r['cp'][:,2]); print('XFOIL aberto: dif Cp max',dc[1:-1].max(),'media',dc.mean(),'CL',f.forces(),r['cl'],r['cm'],len(xy))
print('sondas XFOIL',r['probes']); q=f.velocity([(1.2,.1),(.5,.3),(-.1,.02)]); print(q)
xx=F.repanel(xy); f2=F.Flow([xx],alpha=4); print('repanel',len(xx),f2.forces())
two=[a*.75, F.rotate(a*.3,-20)+[.77,-.02]]
f=F.Flow(two,alpha=4); el=[J.Element(str(i),e) for i,e in enumerate(two)]
v=j.velocity(el,o,0,4,4,1,quantity=0)['elements']
print('2 el dif',[np.abs(np.abs(g)-w[:,2])[3:-3].max() for g,w in zip(f.gamma(),v)],'CL',sum(c for c,_ in f.forces()), j.polar(el,o,0,[1e6],4,4,1)[0]['cl'])
h=j.field(el,o,0,4,200,40,30); p=h[:,:2]; ok=~f.mask(p); w=f.velocity(p); D=np.hypot(*(w-h[:,2:4]).T)[ok]; print('campo dif max',D.max(),'media',D.mean(), 'fora do corpo', ok.sum())
up=[e*[1,-1]+[0,.35] for e in two]
up=[e[::-1] for e in up]; el=[J.Element(str(i),e) for i,e in enumerate(up)]
for pv in ((.25,0.),):
  for al in (0,-4,4):
    o=J.JfOptions(stall=2,surface=1,pivot=pv); 
    v=j.velocity(el,o,0,al,al,1,quantity=0)['elements']; f=F.Flow(up,True,al)
    print('solo piv',pv,al,[round(float(np.abs(np.abs(g)-w[:,2])[3:-3].max()),4) for g,w in zip(f.gamma(),v)],'CL',sum(c for c,_ in f.forces()), j.polar(el,o,0,[1e6],al,al,1)[0]['cl'])
o=J.JfOptions(surface=1); h=j.field(el,o,0,4,200,40,30); print(h[:3]); f=F.Flow(up,True,4)
p=h[:,:2]; ok=~f.mask(p); w=f.velocity(p); D=np.hypot(*(w-h[:,2:4]).T)[ok]; print('campo solo dif max',D.max(),'media',D.mean(),ok.sum())
t=time.time(); G=F.Grid(F.Flow([F.repanel(e,120) for e in two]),-.6,1.8,-.8,.8,180,120); print('malha',round(time.time()-t,2))
j.close()
