"""Cross-check with a generic 2N7000-class VDMOS model instead of the Toshiba T2N7002AK model."""
import json, wspr_sim as w
B = w.BANDS; out = []
for vr, vb in ((5, 1.39), (5, 2.0), (9, 0.99), (12, 0.84), (12, 1.6)):
    for fb in ('80m', '20m'):
        for model in ('tosh', '2n7000'):
            n = 120 if B[fb] < 4e6 else 60
            d = w.run('x', VR=vr, F=B[fb], BIAS='direct', VB=vb, NCYC=n, MODEL=model)
            idle = w.run('xi', VR=vr, F=B[fb], BIAS='direct', VB=vb, AMP=0, FOUR=False, MODEL=model)
            line = f"{model:7s} {fb} VR={vr} Vb={vb:.2f} Pout={d['pout']*1e3:7.1f}mW Pd={d['pd_u3']:.2f}W Isup={d['i_sup']*1e3:6.1f}mA Idpk={d['id_pk']*1e3:5.0f}mA Vd_max={d['vd_max']:.1f}V H2={d['harm_dbc'][2]:.1f} H3={d['harm_dbc'][3]:.1f} idle={idle['i_sup']*1e3:.1f}mA"
            print(line, flush=True)
            out.append(dict(model=model, band=fb, vr=vr, vb=vb, pout_mw=d['pout']*1e3, pd=d['pd_u3'], idle_ma=idle['i_sup']*1e3, vd_max=d['vd_max'], id_pk=d['id_pk']))
json.dump(out, open('results/cross_2n7000.json', 'w'), indent=1)
