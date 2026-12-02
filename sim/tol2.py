import numpy as np, itertools
F0=28.1246e6; Q=100
def resp(C4,L2,C5,L3,C6,f,RS=50,RL=50,Q=Q):
    w=2*np.pi*f; s=1j*w
    # ladder from load: shunt C6, series L3, shunt C5, series L2, shunt C4 ; source RS
    Y=1/RL+s*C6; Z=1/Y
    Z=Z+s*L3+w*L3/Q
    Y=1/Z+s*C5; Z=1/Y
    Z=Z+s*L2+w*L2/Q
    Y=1/Z+s*C4; Zin=1/Y
    # voltage at load via chain: compute current backwards
    # do forward with ABCD instead
    def sh(Yv): return np.array([[1,0],[Yv,1]],complex)
    def se(Zv): return np.array([[1,Zv],[0,1]],complex)
    M=sh(s*C4)@se(s*L2+w*L2/Q)@sh(s*C5)@se(s*L3+w*L3/Q)@sh(s*C6)
    A,B,Cc,D=M[0,0],M[0,1],M[1,0],M[1,1]
    H=2*RL/(A*RL+B+Cc*RS*RL+D*RS)*0+RL/(A*RL+B+RS*(Cc*RL+D))
    return 20*np.log10(abs(2*H))   # 0 dB = matched max
def metrics(c4,l2,c5,l3,c6,kc=1,kl=1):
    a=(c4*kc,l2*kl,c5*kc,l3*kl,c6*kc)
    return [resp(*a,F0*m) for m in (1,2,3)]
def peak(a):
    f=np.linspace(15e6,60e6,901); r=[resp(*a,x) for x in f]; i=int(np.argmax(r)); 
    f3=f[np.where(np.array(r)>=-3)[0][-1]]
    return f[i]/1e6,f3/1e6

print('SERIES  L  C4/C6 C5 | nominal loss,H2,H3 | worst over L+-10% C+-5%: maxloss, worstH2, worstH3 | f3dB nom / min / max')
import itertools
rows=[]
for L in (0.27e-6,0.33e-6,0.39e-6):
  for c4 in (100e-12,120e-12,150e-12,180e-12):
    for c5 in (180e-12,220e-12,270e-12,330e-12):
      a=(c4,L,c5,L,c4); m=metrics(*a)
      w=[metrics(*a,kc=kc,kl=kl) for kc in (.95,1.05) for kl in (.9,1.0,1.1)]
      ml=min(x[0] for x in w); h2=max(x[1] for x in w); h3=max(x[2] for x in w)
      f3=[peak((c4*kc,L*kl,c5*kc,L*kl,c4*kc))[1] for kc in (.95,1.05) for kl in (.9,1.1)]
      rows.append((L,c4,c5,m,ml,h2,h3,peak(a)[1],min(f3),max(f3)))
good=[r for r in rows if r[4]>-0.8]
good.sort(key=lambda r:r[5])
for r in good[:14]:
    print(f"L={r[0]*1e6:.2f}u {r[1]*1e12:.0f}/{r[2]*1e12:.0f} | {r[3][0]:.2f} {r[3][1]:.1f} {r[3][2]:.1f} | {r[4]:.2f} {r[5]:.1f} {r[6]:.1f} | {r[7]:.1f} {r[8]:.1f} {r[9]:.1f}")
