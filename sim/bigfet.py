import json, wspr_sim as w
B = w.BANDS
def ncyc(f): return 120 if f < 4e6 else 60
def row(**kw):
    d = w.run('big', MODEL='big', BIAS='direct', **kw)
    i = w.run('bigi', MODEL='big', BIAS='direct', AMP=0, FOUR=False, **{k: v for k, v in kw.items() if k not in ('NCYC',)})
    return d, i
import sys
if sys.argv[1] == 'c1':
    out = []
    for c1 in (220e-12, 470e-12, 1e-9, 2.2e-9):
        for fb in ('80m', '20m'):
            d, i = row(VR=5, F=B[fb], VB=1.6, C1=c1, NCYC=ncyc(B[fb]))
            print(f"C1={c1*1e12:.0f}p {fb} Pout={d['pout']*1e3:.0f}mW Pd={d['pd_u3']:.2f}W Isup={d['i_sup']*1e3:.0f}mA Vg={d['vg_min']:.2f}..{d['vg_max']:.2f} Idrv_pk={d.get('i_drv_pk',0)*1e3:.0f}mA H2={d['harm_dbc'][2]:.1f} H3={d['harm_dbc'][3]:.1f} idle={i['i_sup']*1e3:.1f}mA", flush=True)
            out.append(dict(c1=c1, band=fb, **{k: v for k, v in d.items() if not isinstance(v, dict) and not isinstance(v, list)}))
    json.dump(out, open('results/big_c1.json', 'w'), indent=1)
else:
    c1 = float(sys.argv[2]); out = []
    for vr in (5, 7, 9):
        for fb, f in B.items():
            for vb in (0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2):
                d, i = row(VR=vr, F=f, VB=vb, C1=c1, NCYC=ncyc(f))
                out.append(dict(band=fb, vr=vr, vb=vb, idle_ma=i['i_sup']*1e3, h2=d['harm_dbc'][2], h3=d['harm_dbc'][3], h5=d['harm_dbc'][5], **{k: v for k, v in d.items() if not isinstance(v, (dict, list))}))
        print('rail', vr, 'done', flush=True)
        json.dump(out, open('results/big_sweep.json', 'w'), indent=1)
