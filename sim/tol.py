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
AL=3.0e-9
cands={}
for c4 in (100e-12,120e-12,150e-12):
  for c5 in (180e-12,220e-12,270e-12):
    for n in (10,11,12):
      cands[(c4,c5,n)]=(c4,AL*n*n,c5,AL*n*n,c4)
print('old(designed .46u,70.26/227.36)',[round(x,2) for x in metrics(70.26e-12,.46e-6,227.36e-12,.46e-6,70.26e-12)])
print('old real ~1turn FT37-43 mu_eff lost: L=0.30',[round(x,2) for x in metrics(70.26e-12,.30e-6,227.36e-12,.30e-6,70.26e-12)], peak((70.26e-12,.30e-6,227.36e-12,.30e-6,70.26e-12)))
print('C4/C5 nL  loss28 H2 H3 | worst-case +-5%C +-5%L (loss,H2) | f3dB')
for k,a in cands.items():
    m=metrics(*a)
    worst=[metrics(*a,kc=kc,kl=kl) for kc in (.95,1.05) for kl in (.95,1.05)]
    wl=min(x[0] for x in worst); wh2=max(x[1] for x in worst)
    print(f"{k[0]*1e12:.0f}/{k[1]*1e12:.0f} N={k[2]} L={a[1]*1e9:.0f}nH  {m[0]:.2f} {m[1]:.1f} {m[2]:.1f} | {wl:.2f} {wh2:.1f} | f3={peak(a)[1]:.1f}")
