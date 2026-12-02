import json, wspr_sim as w
F=28.1246e6; FL=(120e-12,0.39e-6,180e-12,0.39e-6,120e-12)
FET={'U3_tosh':dict(MODEL='tosh',C1=220e-12),'U3_2N7000':dict(MODEL='2n7000',C1=220e-12),'U6':dict(MODEL='big',C1=1e-9)}
plan=[('U3_2N7000',vr,vb) for vr in (5,7,9) for vb in (1.9,2.2,2.5,2.8)]+[('U3_tosh',vr,1.9) for vr in (5,9)]+[('U6',vr,1.9) for vr in (5,9)]
def one(fet,vr,vb,rd,amp=1.0):
    return w.run('fin3',VR=vr,F=F,BIAS='direct',VB=vb,NCYC=60,FILT=FL,C7=4.7e-9,C2=10e-9,RDRV=rd,AMP=amp,**FET[fet])
rows=[]
for fet,vr,vb in plan:
  for rd in (30,100):
    d=one(fet,vr,vb,rd); idle=one(fet,vr,vb,rd,amp=0)
    r=dict(fet=fet,vr=vr,rd=rd,vb=vb,pout=d['pout']*1e3,pd=d['pd_u3'],isup=d['i_sup']*1e3,idle=idle['i_sup']*1e3,vd=d['vd_max'],h=[d['harm_dbc'][k] for k in (2,3,4,5)])
    rows.append(r); print(fet,vr,rd,vb,f"P={r['pout']:.0f}mW Pd={r['pd']:.2f} Is={r['isup']:.0f} Idle={r['idle']:.0f} Vd={r['vd']:.1f} H={[round(x,1) for x in r['h']]}",flush=True)
json.dump(rows,open('results/final10m_390nH.json','w'),indent=1)
