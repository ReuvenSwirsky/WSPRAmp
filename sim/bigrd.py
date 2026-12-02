import json, wspr_sim as w
B = w.BANDS
out = []
for rd in (30, 100):
    for vr in (5, 7, 9):
        for fb in ('160m', '80m', '20m'):
            f = B[fb]; n = 120 if f < 4e6 else 60
            d = w.run('rd', MODEL='big', BIAS='direct', VR=vr, F=f, VB=1.6, C1=1e-9, RDRV=rd, NCYC=n)
            print(f"Rdrv={rd} VR={vr} {fb} Pout={d['pout']*1e3:.0f}mW Pd={d['pd_u3']:.2f}W Isup={d['i_sup']*1e3:.0f}mA Idrv_pk={d['i_drv_pk']*1e3:.0f}mA H2={d['harm_dbc'][2]:.1f} H3={d['harm_dbc'][3]:.1f} Vd_max={d['vd_max']:.1f}", flush=True)
            out.append(dict(rdrv=rd, vr=vr, band=fb, **{k: v for k, v in d.items() if not isinstance(v, (dict, list))}))
json.dump(out, open('results/big_rdrv.json', 'w'), indent=1)
