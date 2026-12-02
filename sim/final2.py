import json, wspr_sim as w
F=28.1246e6; FL=(120e-12,0.33e-6,220e-12,0.33e-6,120e-12)
FET={'U3':dict(MODEL='tosh',C1=220e-12),'U6':dict(MODEL='big',C1=1e-9)}
VBS=(1.0,1.3,1.6,1.9,2.2)
rows=[]
def one(fet,vr,vb,rd,amp=1.0):
    d=w.run('fin2',VR=vr,F=F,BIAS='direct',VB=vb,NCYC=60,FILT=FL,C7=4.7e-9,C2=10e-9,RDRV=rd,AMP=amp,**FET[fet])
    return d
for fet in FET:
  for vr in (5,7,9):
    for rd in (30,100):
      for vb in VBS:
        d=one(fet,vr,vb,rd)
        idle=one(fet,vr,vb,rd,amp=0)
        r=dict(fet=fet,vr=vr,rd=rd,vb=vb,pout=d['pout']*1e3,pd=d['pd_u3'],isup=d['i_sup']*1e3,idle=idle['i_sup']*1e3,vd=d['vd_max'],h=[d['harm_dbc'][k] for k in (2,3,4,5)],idrv=d.get('i_drv_pk',0)*1e3)
        rows.append(r)
        print(fet,vr,rd,vb,f"P={r['pout']:.0f}mW Pd={r['pd']:.2f} Is={r['isup']:.0f} Idle={r['idle']:.0f}mA Vd={r['vd']:.1f} H={[round(x,1) for x in r['h']]} Idrv={r['idrv']:.1f}mA",flush=True)
json.dump(rows,open('results/final10m_78F.json','w'),indent=1)
