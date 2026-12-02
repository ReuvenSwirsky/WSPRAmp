#!/usr/bin/env python3
"""WSPRAmp rev-1.2 amplifier studies (LTspice).  python sim\\study.py <bias|fine|bands|legacy|c2|ac|filters|plots|all>"""
import sys, json, math
from pathlib import Path
import numpy as np
import wspr_sim as w
RES = w.HERE / 'results'; RES.mkdir(exist_ok=True)
B = w.BANDS; RAILS = (5, 9, 12)
def jd(name, obj): (RES / name).write_text(json.dumps(obj, indent=1))
def jl(name): return json.loads((RES / name).read_text())
def scal(d): return {k: v for k, v in d.items() if not isinstance(v, dict)}
def line(vr, label, d, idle=None):
    s = (f"VR={vr:>4} {label:<14} Pout={d['pout']*1e3:7.1f}mW Isup={d['i_sup']*1e3:6.1f}mA Pin={d['p_sup']:.2f}W eff={100*d['pout']/d['p_sup']:4.0f}% "
         f"U3 Pd={d['pd_u3']:.2f}W Vd={d['vd_min']:.1f}..{d['vd_max']:.1f}V Idpk={d['id_pk']*1e3:.0f}mA | H2={d['harm_dbc'][2]:.1f} H3={d['harm_dbc'][3]:.1f} H5={d['harm_dbc'][5]:.1f}")
    if idle: s += f" | idle {idle['i_sup']*1e3:.1f}mA {idle['pd_u3']*1e3:.0f}mW"
    return s
def ncyc(f): return 120 if f < 4e6 else 60

_idle = {}
def fine():
    rows = []
    for fb, f in B.items():
        for vr in RAILS:
            for vb in (0.0, 0.4, 0.8, 1.0, 1.2, 1.4, 1.6, 2.0, 2.2):
                if (vr, vb) not in _idle: _idle[(vr, vb)] = w.run('idle', VR=vr, F=B['20m'], BIAS='direct', VB=vb, AMP=0, FOUR=False)
                idle = _idle[(vr, vb)]
                d = w.run('drv', VR=vr, F=f, BIAS='direct', VB=vb, NCYC=ncyc(f))
                rows.append(dict(band=fb, vr=vr, vb=vb, idle_ma=idle['i_sup'] * 1e3, idle_pd_mw=idle['pd_u3'] * 1e3, **scal(d), h2=d['harm_dbc'][2], h3=d['harm_dbc'][3], h5=d['harm_dbc'][5]))
        print(fb, 'done', flush=True)
    jd('fine_bias.json', rows)

def interp_vb(rows, band, vr, pd_limit):
    r = sorted([x for x in rows if x['band'] == band and x['vr'] == vr], key=lambda x: x['vb'])
    for a, b in zip(r, r[1:]):
        if a['pd_u3'] <= pd_limit <= b['pd_u3']:
            t = (pd_limit - a['pd_u3']) / (b['pd_u3'] - a['pd_u3']); return a['vb'] + t * (b['vb'] - a['vb'])
    return r[0]['vb'] if r[0]['pd_u3'] > pd_limit else r[-1]['vb']

def bands(pd_limit=0.40):
    fr = jl('fine_bias.json'); out = []
    vb_safe = {vr: round(min(interp_vb(fr, b, vr, pd_limit) for b in B), 2) for vr in RAILS}
    print('Vb that keeps U3 Pd <= %.2f W on every band:' % pd_limit, vb_safe)
    for vr in RAILS:
        for fb, f in B.items():
            for tag, vb in (('pd_limited', vb_safe[vr]), ('vb2.0', 2.0)):
                idle = w.run('idle', VR=vr, F=f, BIAS='direct', VB=vb, AMP=0, FOUR=False)
                d = w.run('drv', VR=vr, F=f, BIAS='direct', VB=vb, NCYC=ncyc(f))
                print(fb, tag, line(vr, f'Vb={vb:.2f}', d, idle), flush=True)
                out.append(dict(band=fb, f=f, vr=vr, vb=vb, mode=tag, idle_ma=idle['i_sup'] * 1e3, **scal(d), harm=d['harm_dbc']))
    jd('bands.json', out); jd('vb_safe.json', vb_safe)

def legacy():
    # legacy v1.1 bias: RV1 straight off the amp rail (via L1). alpha set so Vb = 1.6 V at 5 V rail.
    out = []
    for vr in RAILS:
        for src, kw in (('rail', dict(BIAS='rail', ALPHA=0.32, RP=10e3)), ('3v3', dict(BIAS='v3v3', ALPHA=0.8165, RP=10e3, R4=6.8e3))):
            d = w.run('leg', VR=vr, F=B['20m'], **kw)
            idle = w.run('legidle', VR=vr, F=B['20m'], AMP=0, FOUR=False, **kw)
            print(src, line(vr, 'bias=' + src, d, idle), f"Vg_avg={d['vg_avg']:.2f}", flush=True)
            out.append(dict(src=src, vr=vr, idle_ma=idle['i_sup'] * 1e3, **scal(d)))
    jd('legacy_vs_3v3.json', out)

def c2():
    out = []
    for vr in (5, 12):
        for fb in ('160m', '80m', '20m'):
            for c2v, cpa, cb, tag in ((10e-9, 100e-9, 100e-6, 'C2=10n (v1.1)'), (100e-9, 100e-9, 100e-6, 'C2=100n'), (1e-6, 100e-9, 100e-6, 'C2=1u'), (100e-9, 100e-9, 0.0001e-6, 'C2=100n,no bulk')):
                d = w.run('c2', VR=vr, F=B[fb], BIAS='direct', VB=1.6, C2=c2v, CPA=cpa, CBULK=cb, NCYC=ncyc(B[fb]))
                print(fb, tag, line(vr, tag, d), f"rail_pp={d['vrail_pp']:.2f}V", flush=True)
                out.append(dict(band=fb, vr=vr, tag=tag, rail_pp=d['vrail_pp'], **scal(d)))
    jd('c2_study.json', out)

def acstudy():
    out = {}
    for tag, c7 in (('no C7', 0), ('10 nF', 10e-9), ('47 nF', 47e-9), ('100 nF', 100e-9)):
        f, db = w.run_ac('ac_' + tag.replace(' ', '_'), c7=c7)
        out[tag] = (f.tolist(), db.tolist())
    jd('ac_c7.json', out)
    # point values
    pts = {}
    for tag, (f, db) in out.items():
        f = np.array(f); db = np.array(db)
        pts[tag] = {bn: float(np.interp(fr, f, db)) for bn, fr in B.items()}
        pts[tag].update({f'{bn}_H2': float(np.interp(2 * fr, f, db)) for bn, fr in B.items()})
        pts[tag].update({f'{bn}_H3': float(np.interp(3 * fr, f, db)) for bn, fr in B.items()})
    jd('ac_points.json', pts)
    print(json.dumps({k: {kk: round(vv, 2) for kk, vv in v.items() if kk in ('160m', '80m', '40m', '20m', '40m_H2', '20m_H2', '20m_H3', '40m_H3')} for k, v in pts.items()}, indent=1))
    # filter response (as built: 28 MHz Butterworth)
    f, db = w.run_ac('ac_built', c7=100e-9)
    i3 = int(np.argmin(abs(db - (db[np.argmin(abs(f - 3e6))] - 3.0))))
    print('as-built filter -3 dB at about %.1f MHz' % (f[i3] / 1e6))

def filters():
    # alternative 5th-order Butterworth low-pass filters per band, fc = 1.25 * f0 and 1.15 * f0 (same C-L-C-L-C topology)
    out = []
    for fb in ('160m', '80m', '40m', '30m', '20m'):
        f0 = B[fb]
        for k in (1.3, 1.5):
            filt = w.butterworth5(k * f0)
            f, db = w.run_ac('acf', c7=100e-9, filt=filt)
            h2 = float(np.interp(2 * f0, f, db)); h3 = float(np.interp(3 * f0, f, db)); h5 = float(np.interp(5 * f0, f, db)); il = float(np.interp(f0, f, db))
            d = w.run('flt', VR=5, F=f0, BIAS='direct', VB=1.6, FILT=filt, NCYC=ncyc(f0))
            out.append(dict(band=fb, k=k, fc_mhz=k * f0 / 1e6, C4_pF=filt[0] * 1e12, L2_uH=filt[1] * 1e6, C5_pF=filt[2] * 1e12, il_db=il, H2_att=h2, H3_att=h3, pout_mw=d['pout'] * 1e3, h2=d['harm_dbc'][2], h3=d['harm_dbc'][3], h5=d['harm_dbc'][5]))
            print(out[-1], flush=True)
    jd('alt_filters.json', out)

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for c in (['fine', 'bands', 'legacy', 'c2', 'ac', 'filters'] if cmd == 'all' else [cmd]):
        globals()[{'ac': 'acstudy'}.get(c, c)]()

