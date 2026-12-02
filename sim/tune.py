import json, numpy as np, wspr_sim as w
F = 28.1246e6
FILTS = {'old_27.8MHz_butter': w.DEF['FILT'],
         'bw38': (51e-12, 0.33e-6, 160e-12, 0.33e-6, 51e-12),
         'ch30': (120e-12, 0.36e-6, 200e-12, 0.36e-6, 120e-12),
         'ch33': (110e-12, 0.33e-6, 180e-12, 0.33e-6, 110e-12)}
out = {'ac': {}, 'td': [], 'c7': [], 'c2': []}
for n, fl in FILTS.items():
    f, db = w.run_ac('tune_ac', c7=4.7e-9, filt=fl)
    g = lambda x: float(np.interp(x, f, db))
    out['ac'][n] = {'28.1': g(F), 'H2': g(2*F), 'H3': g(3*F), 'H4': g(4*F), 'H5': g(5*F)}
    print('AC', n, {k: round(v, 2) for k, v in out['ac'][n].items()}, flush=True)
FET = {'tosh': dict(MODEL='tosh', C1=220e-12, VB=1.5), 'big': dict(MODEL='big', C1=1e-9, VB=1.6)}
def td(tag, fl, fet, **kw):
    d = w.run('tune', VR=5, F=F, BIAS='direct', NCYC=60, FILT=fl, C7=kw.pop('C7', 4.7e-9), **FET[fet], **kw)
    r = dict(tag=tag, fet=fet, pout_mw=d['pout']*1e3, pd=d['pd_u3'], isup_ma=d['i_sup']*1e3, vd_max=d['vd_max'], h=[d['harm_dbc'][k] for k in (2, 3, 4, 5)], rail_pp=d['vrail_pp'])
    print(tag, fet, f"Pout={r['pout_mw']:.0f}mW Pd={r['pd']:.2f}W Isup={r['isup_ma']:.0f}mA Vd={r['vd_max']:.1f}V H2-5={[round(x,1) for x in r['h']]} railpp={r['rail_pp']:.2f}", flush=True)
    return r
for n, fl in FILTS.items():
    for fet in FET: out['td'].append(td(n, fl, fet))
for c7 in (1e-9, 4.7e-9, 10e-9, 100e-9): out['c7'].append(dict(c7=c7, **td(f'C7={c7*1e9:g}n', FILTS['ch30'], 'big', C7=c7)))
for c2 in (1e-9, 4.7e-9, 10e-9, 100e-9): out['c2'].append(dict(c2=c2, **td(f'C2={c2*1e9:g}n', FILTS['ch30'], 'big', C2=c2)))
json.dump(out, open('results/tune10m.json', 'w'), indent=1)
