# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
import sys, time; sys.path.insert(0,'app')
import numpy as np
from foilstudio import engine as E, viscous as V, flow as F
t=time.time(); h,U=V._falkner_skan(); print('FS',round(time.time()-t,2),'s  H',h.round(2)[::6]); 
for H in (2.2,2.59,3.5,4.03,6,10): y,u=V.laminar(H); d=np.trapezoid(1-u,y); th=np.trapezoid(u*(1-u),y); print('lam',H,'H integrado',round(d/th,3),'umin',round(u.min(),3))
for H,re,cf in ((1.4,2000,.004),(1.8,3000,.0015),(2.5,4000,.0002),(3,5000,-.0002),(5,5000,-.0005)): y,u=V.turbulent(H,re,cf); print('turb',H,'H integrado',round(np.trapezoid(1-u,y)/np.trapezoid(u*(1-u),y),3),'dstar',round(np.trapezoid(1-u,y),3),'umin',round(u.min(),3))
for H,re,cf in ((5,5000,-.0005),(3,5000,-.0002),(7,300,-.001),(1.3,1e4,.003)): y,u=V.turbulent(H,re,cf); print('turb acertado',H,round(V._shape(y,u),3),round(u.min(),3))
eng=E.Engine()
def case(naca,al,re=1e6,mach=0.,pt=0,**k):
    d=E.Design(E.Source('naca',naca,'NACA '+naca)); c=E.Conditions(re=re,mach=mach,**k); t=time.time(); r=eng.point(d,c,'ALFA',al); t1=time.time()-t
    if not r['converged']: print(naca,al,'NAO CONVERGIU',round(t1,1),'s'); return
    t=time.time(); xy=eng.geometry(d); xy=xy['xy'] if isinstance(xy,dict) else xy
    t=time.time(); v=V.Viscous(r,re,mach,xy); t2=time.time()-t; e=v.e; n=len(e)
    mid=.5*(e[1:]+e[:-1]); dd=np.diff(e,axis=0); L=np.hypot(*dd.T); T=dd/L[:,None]; N=np.stack([T[:,1],-T[:,0]],1); gm=.5*(v.g[1:]+v.g[:-1]); sm=.5*(v.sig[1:]+v.sig[:-1])
    k=slice(3,n-4)
    o=v.outer(mid+N*1e-6); inn=v.outer(mid-N*1e-6)
    ut=-(o*T).sum(1); un=(o*N).sum(1)
    print(f'{naca} α={al} Re={re:g} M={mach}: XFOIL {t1:.2f}s campo {t2:.2f}s | CL {r["cl"]:.4f} | Ue: dif média {np.abs(ut-gm)[k].mean():.5f} máx {np.abs(ut-gm)[k].max():.4f} | normal-σ média {np.abs(un-sm)[k].mean():.5f} máx {np.abs(un-sm)[k].max():.4f} | interior média {np.hypot(*inn[k].T).mean():.5f}')
    x=np.array([[.4,0.]]); 
    # velocidade real na parede e no bordo da camada
    w=v.both(mid+N*1e-7)[0]; print('   parede: |v| máx', np.hypot(*w[k].T).max().round(4),' δ* integrado:',end=' ')
    for j in (20,40,n-25):
        D=v.D[j]; h=np.linspace(0,1,400)*D*1.0; P=mid[j]+N[j]*h[:,None]+N[j]*1e-9; re_,ex=v.both(P); a=-(re_@T[j]); b=-(ex@T[j]); print(f'x={mid[j,0]:.2f} {np.trapezoid((b-a)/b[0],h):.5f}/{v.ds[j]:.5f}',end='  ')
    # força pela circulação: contorno grande
    cp=1-np.append(v.g,v.g[0])**2; c2=np.vstack([e,e[:1]]); dz=np.diff(c2,axis=0); pm=.5*(cp[1:]+cp[:-1]); a=np.radians(al); print('\n   CL pela pressão',round(float((pm*dz[:,0]).sum()*np.cos(a)+(pm*dz[:,1]).sum()*np.sin(a)),4),end=' ')
    th=np.linspace(0,2*np.pi,20001)[:-1]; C=np.stack([.5+3*np.cos(th),3*np.sin(th)],1); vv=v.outer(C[:1]*0+C) if False else np.concatenate([v.outer(q) for q in np.array_split(C,20)]); dl=np.roll(C,-1,0)-C; print('CL pela circulação',round(float(-2*(vv*dl).sum()),4),'| H máx',v.H.max().round(2),'eventos',[len(z) if isinstance(z,list) else round(z,2) for z in v.events()])
    return v,r
if __name__=='__main__':
    case('4412',4); case('4412',12); case('0012',0); case('0012',8,re=2e5); case('4412',16); case('2412',4,mach=.4); case('0012',25)
