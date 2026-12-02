#!/usr/bin/env python3
"""WSPRAmp amplifier-stage SPICE harness (LTspice batch).  Windows: python sim\\wspr_sim.py <cmd>
Netlists are generated (sim/cases/*.cir), run with LTspice -b, and .meas/.four results are parsed from the .log.
Component values = WSPRAmp rev-1.2 schematic (C7 = 100 nF).  GPIO drive = 3.3 V square through C1 (220 pF).
"""
import os, re, subprocess, sys, json, math, struct
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
CASES = HERE / 'cases'; CASES.mkdir(exist_ok=True)
LTSPICE = os.environ.get('LTSPICE_EXE', r'C:\Users\rober\AppData\Local\Programs\ADI\LTspice\LTspice.exe')
BANDS = {'160m': 1.8366e6, '80m': 3.5686e6, '40m': 7.0386e6, '30m': 10.1387e6, '20m': 14.0956e6}

def _hidden():
    """Launch LTspice with no window / no focus steal, below-normal priority (Windows only)."""
    kw = {}
    if os.name == 'nt':
        si = subprocess.STARTUPINFO(); si.dwFlags |= subprocess.STARTF_USESHOWWINDOW; si.wShowWindow = 0  # SW_HIDE
        kw = dict(startupinfo=si, creationflags=0x08000000 | 0x00004000)  # CREATE_NO_WINDOW | BELOW_NORMAL_PRIORITY_CLASS
    return kw
DEF = dict(RDRV=30, C1=220e-12, VR=5.0, F=14.0956e6, C7=100e-9, C2=100e-9, CPA=100e-9, CBULK=100e-6, RP=10e3, ALPHA=None, VB=None,
           BIAS='direct',  # direct: Vb source (5k) | v3v3: 3.3 V -> R4 -> RV1(RP) | rail: legacy RV1 from L1 output
           R4=6.8e3, AMP=1.0, FILT=(70.26e-12,0.46e-6,227.36e-12,0.46e-6,70.26e-12), NCYC=60, MODEL='tosh', RLOAD=50.0, MEAS=True, FOUR=True, RSUPPLY=0.05, tag='case')

MODELS = {
 'big': ('.model MBIG VDMOS(Vto=1.5 Kp=1.2 Rd=0.25 Rs=0.08 Rg=5 Cgdmax=45p Cgdmin=12p Cgs=210p Cjo=80p Rb=0.4 mfg=generic-IRL510-class)', 'M1 nd g 0 0 MBIG'),
 'tosh': ('.lib Contrib/Toshiba/LVMOS/T2N7002AK_G0_00_enc.lib', 'XU3 nd g 0 T2N7002AK_G0_00'),
 # generic 2N7000-class level-1 (datasheet-ish: Vth~2.1 V typ, ~0.5 A @ Vgs=4.5 V); used only as a cross-check
 '2n7000': ('.model M7000 VDMOS(Vto=2.1 Kp=0.45 Rd=1.0 Rs=0.3 Rg=10 Cgdmax=20p Cgdmin=4p Cgs=30p Cjo=25p Rb=1 mfg=generic)', 'M1 nd g 0 0 M7000'),
}

def netlist(**kw):
    p = dict(DEF); p.update(kw)
    F = p['F']; T = 1.0 / F
    ramp = 1e-6
    tstop = ramp + 1e-6 + p['NCYC'] * T if p['AMP'] > 0 else 6e-6
    ncm = max(8, int(p['NCYC'] // 4))
    t2 = tstop; t1 = tstop - ncm * T
    L = []
    a = L.append
    a(f'* WSPRAmp amp stage  {p["tag"]}')
    a(f'.param VR={p["VR"]} F={F} ')
    a(f'Vsup vin 0 {{VR}}')
    a(f'Rsup vin vin2 {p["RSUPPLY"]}')
    a(f'Cbulk vin2 bx {p["CBULK"]}'); a('Rbulk bx 0 0.3')
    a(f'Cpa vin2 0 {p["CPA"]}')
    a('L1 vin2 n5 1u Rser=0.05')
    a(f'C2 n5 0 {p["C2"]}')
    a('LP1 n5 nd 2.5u Rser=0.05')
    a('LS1 nd n7 2.5u Rser=0.05')
    a('K1 LP1 LS1 0.998')
    a('R3 c3b nd 100'); a('C3 n5 c3b 32p')
    if p['C7'] and p['C7'] > 0:
        a(f'C7 n7 n7x {p["C7"]}'); a('Lc7 n7x n7a 10n'); 
    else:
        a('Rshort n7 n7a 1m')
    c4, l2, c5, l3, c6 = p['FILT']
    a(f'C4 n7a 0 {c4:.6g}'); a(f'L2 n7a n8 {l2:.6g} Rser=0.03'); a(f'C5 n8 0 {c5:.6g}'); a(f'L3 n8 out {l3:.6g} Rser=0.03'); a(f'C6 out 0 {c6:.6g}')
    a(f'Rload out 0 {p["RLOAD"]}')
    # gate drive: 1.65 V mean, ramps to a 3.3 V p-p square after 1 us (avoids the C1 charge-up transient)
    a(f'Bdrv drv 0 V=1.65+{1.65*p["AMP"]}*min(1,time/{ramp})*limit(-1,1,20*sin(2*pi*{{F}}*time))')
    a(f'Rdrv drv drvr {p[chr(82)+chr(68)+chr(82)+chr(86)]}'); a(f'C1 drvr g {p[chr(67)+chr(49)]}'); a('R1 g w 100k')
    if p['BIAS'] == 'direct':
        a(f'Vb wb 0 {p["VB"]}'); a('Rwb wb w 5k')
    elif p['BIAS'] == 'v3v3':
        a('V3 v3 0 3.3'); a(f'R4 v3 top {p["R4"]}'); a(f'RV1a top w {(1-p["ALPHA"])*p["RP"]}'); a(f'RV1b w 0 {p["ALPHA"]*p["RP"]}')
    elif p['BIAS'] == 'rail':
        a(f'RV1a n5 w {(1-p["ALPHA"])*p["RP"]}'); a(f'RV1b w 0 {p["ALPHA"]*p["RP"]}')
    lib, dev = MODELS[p['MODEL']]
    a(lib); a(dev)
    a('.options plotwinsize=0 numdgt=7 gmin=1e-12')
    a(f'.tran 0 {tstop:.9g} 0 {T/150:.6g}')
    if p['MEAS']:
        a(f'.meas tran pout AVG V(out)*V(out)/{p["RLOAD"]} FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran vout_pk MAX V(out) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran vd_max MAX V(nd) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran vd_min MIN V(nd) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran id_pk MAX I(LP1)-I(LS1) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran id_avg AVG I(LP1)-I(LS1) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran pd_u3 AVG V(nd)*(I(LP1)-I(LS1)) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran i_sup AVG -I(Vsup) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran i_sup_pk MAX -I(Vsup) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran p_sup AVG -I(Vsup)*V(vin) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran vg_avg AVG V(g) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran vg_max MAX V(g) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran vg_min MIN V(g) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran vrail_pp PP V(n5) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran vc7_dc AVG V(n7)-V(n7a) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran i_drv_pk MAX abs(I(Rdrv)) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran vout_dc AVG V(out) FROM={t1:.9g} TO={t2:.9g}')
        a(f'.meas tran ic7_rms RMS I(C7) FROM={t1:.9g} TO={t2:.9g}')
    if p['FOUR'] and p['AMP'] > 0:
        a(f'.four {F:.9g} 15 V(out)')
    a('.end')
    return '\n'.join(L) + '\n'

def run(name, **kw):
    cir = CASES / f'{name}.cir'
    cir.write_text(netlist(tag=name, **kw), encoding='utf-8')
    log = CASES / f'{name}.log'
    if log.exists(): log.unlink()
    subprocess.run([LTSPICE, '-b', str(cir)], cwd=CASES, check=False, timeout=900, **_hidden())
    return parse_log(log)

def parse_log(log):
    txt = log.read_text(errors='ignore') if log.exists() else ''
    # LTspice may write UTF-16
    if not txt.strip() and log.exists(): txt = log.read_bytes().decode('utf-16', errors='ignore')
    res = {}
    for m in re.finditer(r'^(\w+):\s.*?=\s*([-+0-9.eE]+)', txt, re.M):
        res[m.group(1).lower()] = float(m.group(2))
    four = {}
    m = re.search(r'Fourier components of V\(out\)(.*?)(?:Total Harmonic|\Z)', txt, re.S)
    if m:
        for ln in m.group(1).splitlines():
            q = ln.split()
            if len(q) >= 5 and q[0].isdigit():
                four[int(q[0])] = (float(q[1]), float(q[2]), float(q[3]))
        t = re.search(r'Total Harmonic Distortion:\s*([-+0-9.eE]+)', txt)
        if t: res['thd_pct'] = float(t.group(1))
    if four:
        res['harm_dbc'] = {k: 20 * math.log10(max(v[2], 1e-12)) for k, v in four.items() if k > 1}
        res['four_fund_v'] = four[1][1]
    res['_ok'] = 'pout' in res or 'i_sup' in res
    return res

# ---- raw reader (transient: time double + float32 vars ; ac: complex double) ----
def read_raw(path):
    b = Path(path).read_bytes()
    i = b.find('B\x00i\x00n\x00a\x00r\x00y\x00:\x00\n\x00'.encode('latin1'))
    enc = 'utf-16-le'
    if i < 0:
        i = b.find(b'Binary:\n'); enc = 'ascii'; hdr = b[:i].decode('ascii'); data = b[i + 8:]
    else:
        hdr = b[:i].decode('utf-16-le'); data = b[i + len('B\x00i\x00n\x00a\x00r\x00y\x00:\x00\n\x00'):]
    nv = int(re.search(r'No\. Variables:\s*(\d+)', hdr).group(1)); npnt = int(re.search(r'No\. Points:\s*(\d+)', hdr).group(1))
    names = re.findall(r'^\s*\d+\s+(\S+)\s+\S+\s*$', hdr.split('\nVariables:')[-1], re.M)
    cplx = 'complex' in hdr.lower().split('flags:')[1].split('\n')[0]
    if cplx:
        arr = np.frombuffer(data[:npnt * nv * 16], dtype='<f8').reshape(npnt, nv * 2)
        out = {n: arr[:, 2 * k] + 1j * arr[:, 2 * k + 1] for k, n in enumerate(names)}
    else:
        rec = 8 + 4 * (nv - 1)
        raw = np.frombuffer(data[:npnt * rec], dtype=np.uint8).reshape(npnt, rec)
        t = np.abs(raw[:, :8].copy().view('<f8')[:, 0])
        out = {names[0]: t}
        vals = raw[:, 8:].copy().view('<f4').reshape(npnt, nv - 1)
        for k, n in enumerate(names[1:]): out[n] = vals[:, k].astype(float)
    return out


def butterworth5(fc, R=50.0):
    """5th-order Butterworth C-L-C-L-C low-pass (same topology as C4,L2,C5,L3,C6)."""
    w = 2 * math.pi * fc
    g = [0.618034, 1.618034, 2.0, 1.618034, 0.618034]
    return (g[0] / (w * R), g[1] * R / w, g[2] / (w * R), g[3] * R / w, g[4] / (w * R))

def ac_netlist(c7=100e-9, filt=None, name='ac'):
    filt = filt or DEF['FILT']
    c4, l2, c5, l3, c6 = filt
    L = [f'* filter response (50 ohm source/load) {name}',
         'Vin in 0 AC 1', 'Rs in n7 50']
    if c7: L += [f'C7 n7 n7x {c7}', 'Lc7 n7x n7a 10n']
    else: L += ['Rshort n7 n7a 1m']
    L += [f'C4 n7a 0 {c4:.6g}', f'L2 n7a n8 {l2:.6g} Rser=0.03', f'C5 n8 0 {c5:.6g}', f'L3 n8 out {l3:.6g} Rser=0.03', f'C6 out 0 {c6:.6g}', 'Rload out 0 50',
          '.ac dec 400 0.3Meg 300Meg', '.end']
    return '\n'.join(L) + '\n'

def run_ac(name, **kw):
    cir = CASES / f'{name}.cir'; cir.write_text(ac_netlist(name=name, **kw), encoding='utf-8')
    for ext in ('.raw', '.log'):
        q = CASES / f'{name}{ext}'
        if q.exists(): q.unlink()
    subprocess.run([LTSPICE, '-b', str(cir)], cwd=CASES, check=False, timeout=300, **_hidden())
    r = read_raw(CASES / f'{name}.raw')
    f = np.real(r['frequency']); v = r['V(out)']
    return f, 20 * np.log10(np.abs(2 * v) + 1e-30)





