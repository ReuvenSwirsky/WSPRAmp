"""Plots from sim/results/*.json -> sim/plots/*.png  (python sim\\plot.py)"""
import json
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent; RES = HERE / 'results'; OUT = HERE / 'plots'; OUT.mkdir(exist_ok=True)
BANDS = {'160m': 1.8366e6, '80m': 3.5686e6, '40m': 7.0386e6, '30m': 10.1387e6, '20m': 14.0956e6}
fr = json.loads((RES / 'fine_bias.json').read_text())
fig, ax = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
cols = {5: 'tab:blue', 9: 'tab:orange', 12: 'tab:red'}
for ci, band in enumerate(('80m', '20m')):
    for vr in (5, 9, 12):
        r = sorted([x for x in fr if x['band'] == band and x['vr'] == vr], key=lambda x: x['vb'])
        vb = [x['vb'] for x in r]
        ax[0][ci].plot(vb, [x['pout'] * 1e3 for x in r], 'o-', color=cols[vr], label=f'{vr} V rail')
        ax[1][ci].plot(vb, [x['pd_u3'] for x in r], 'o-', color=cols[vr], label=f'{vr} V rail')
    ax[0][ci].set_title(f'{band}: Pout vs gate bias'); ax[0][ci].set_ylabel('Pout (mW)'); ax[0][ci].grid(True); ax[0][ci].legend()
    ax[1][ci].set_title(f'{band}: U3 dissipation'); ax[1][ci].set_ylabel('U3 Pd (W)'); ax[1][ci].set_xlabel('Vb (V)  (RV1 wiper, independent of rail)')
    ax[1][ci].axhline(0.4, color='k', ls='--', label='~0.4 W TO-92 limit'); ax[1][ci].grid(True); ax[1][ci].legend()
fig.tight_layout(); fig.savefig(OUT / 'pout_pd_vs_bias.png', dpi=110); plt.close(fig)
# U3 Vds peak and idle current
fig, ax = plt.subplots(1, 2, figsize=(12, 4))
for vr in (5, 9, 12):
    r = sorted([x for x in fr if x['band'] == '20m' and x['vr'] == vr], key=lambda x: x['vb'])
    ax[0].plot([x['vb'] for x in r], [x['idle_ma'] for x in r], 'o-', color=cols[vr], label=f'{vr} V')
    ax[1].plot([x['vb'] for x in r], [x.get('vd_max', np.nan) for x in r], 'o-', color=cols[vr], label=f'{vr} V')
ax[0].set_title('Idle supply current vs Vb (no drive)'); ax[0].set_xlabel('Vb (V)'); ax[0].set_ylabel('mA'); ax[0].grid(True); ax[0].legend()
ax[1].set_title('U3 Vds peak, 20 m (limit 60 V)'); ax[1].set_xlabel('Vb (V)'); ax[1].set_ylabel('V'); ax[1].grid(True); ax[1].legend()
fig.tight_layout(); fig.savefig(OUT / 'idle_and_vds.png', dpi=110); plt.close(fig)
# filter response with C7 variants
ac = json.loads((RES / 'ac_c7.json').read_text())
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
for tag, (f, db) in ac.items():
    f = np.array(f); db = np.array(db)
    ax[0].semilogx(f / 1e6, db, label=tag); ax[1].semilogx(f / 1e6, db, label=tag)
for b, f0 in BANDS.items():
    for a in ax: a.axvline(f0 / 1e6, color='gray', lw=0.5, ls=':')
ax[0].set_ylim(-80, 5); ax[0].set_title('Output filter S21 (50 ohm in/out) with C7 variants'); ax[1].set_xlim(0.5, 5); ax[1].set_ylim(-3, 1)
ax[1].set_title('zoom: 160 m / 80 m passband (C7 effect)')
for a in ax: a.set_xlabel('MHz'); a.set_ylabel('dB'); a.grid(True, which='both'); a.legend()
fig.tight_layout(); fig.savefig(OUT / 'filter_c7.png', dpi=110); plt.close(fig)
print('ok', sorted(p.name for p in OUT.iterdir()))
