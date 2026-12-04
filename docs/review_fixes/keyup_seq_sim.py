#!/usr/bin/env python3
"""Key-up sequence check for ClaudeResponse.md (item 6).  Windows: python docs\\review_fixes\\keyup_seq_sim.py

Same amplifier netlist as sim/wspr_sim.py with the transient changes listed in ClaudeReport.md
("Transient test netlist used for item 6"), C7 = 4.7 nF as on the board.  Three kinds of run:

  paen_first  bias on, then RF starts (the order the firmware uses now)
  rf_first    RF starts with PA_EN low, PA_EN goes high `pa_delay` later
  settled     drive starts centred on 1.65 V, so C1 has no step to settle (true steady state)

Netlists and LTspice logs go to %TEMP%\\wspr_keyup_sim; the table goes to keyup_seq_sim.txt here.
"""
import os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get('TEMP', '.')) / 'wspr_keyup_sim'
WORK.mkdir(exist_ok=True)
LTSPICE = os.environ.get('LTSPICE_EXE', r'C:\Users\rober\AppData\Local\Programs\ADI\LTspice\LTspice.exe')
F = 28.1246e6
T = 1 / F
# generic models copied from sim/wspr_sim.py: (model line, device line, C1, bias voltage)
FETS = {
    'u6': ('.model MBIG VDMOS(Vto=1.5 Kp=1.2 Rd=0.25 Rs=0.08 Rg=5 Cgdmax=45p Cgdmin=12p Cgs=210p Cjo=80p Rb=0.4)',
           'M1 nd g 0 0 MBIG', 1e-9, 1.9),
    'u3': ('.model M7000 VDMOS(Vto=2.1 Kp=0.45 Rd=1.0 Rs=0.3 Rg=10 Cgdmax=20p Cgdmin=4p Cgs=30p Cjo=25p Rb=1)',
           'M1 nd g 0 0 M7000', 220e-12, 2.2),
}


def netlist(name, fet, r1, mode, rf, tail=60e-6, park=0.0, pa_delay=0.0, t0=20e-6):
    model, dev, c1, vb = FETS[fet]
    alpha = vb * 12.2 / (3.3 * 10)          # RV1 wiper position for the wanted bias
    t1 = t0 + rf
    tstop = t1 + tail
    tp = t0 + pa_delay
    w = 20e-6                               # averaging window at the end of the RF burst
    L = [f'* {name}',
         'Vsup vin 0 5', 'Rsup vin vin2 0.3', 'C14 vin2 bx 10u', 'Rbulk bx 0 0.02', 'C15 vin2 0 100n',
         'L1 vin2 n5 1u Rser=0.13', 'C2 n5 0 10n', 'LP1 n5 nd 2.5u Rser=0.05', 'LS1 nd n7 2.5u Rser=0.05',
         'K1 LP1 LS1 0.998', 'R3 c3b nd 100', 'C3 n5 c3b 33p', 'C7 n7 n7x 4.7n', 'Lc7 n7x n7a 10n',
         'C4 n7a 0 120p', 'L2 n7a n8 0.39u Rser=2.3', 'C5 n8 0 180p', 'L3 n8 out 0.39u Rser=2.3',
         'C6 out 0 120p', 'Rload out 0 50']
    if mode == 'settled':
        L.append(f'Bdrv drv 0 V=1.65+1.65*min(1,time/1u)*limit(-1,1,20*sin(2*pi*{F}*time))')
    else:
        L.append(f'Bdrv drv 0 V=if(time<{t0},0,if(time<{t1},'
                 f'1.65+1.65*limit(-1,1,20*sin(2*pi*{F}*(time-{t0})-pi/2)),{park}))')
    L += ['Rdrv drv drvr 100', f'C1 drvr g {c1}', f'R1 g w {r1}']
    L.append(f'V3 v3 0 PWL(0 0 {tp} 0 {tp + 1e-6} 3.3)' if mode == 'rf_first' else 'V3 v3 0 3.3')
    L += ['R4 v3 top 2.2k', f'RV1a top w {(1 - alpha) * 10e3}', f'RV1b w 0 {alpha * 10e3}', model, dev,
          '.options method=gear reltol=1e-5 gmin=1e-12 numdgt=7',
          '.save V(g) V(out) V(vin2) V(nd) I(Vsup)',
          f'.tran 0 {tstop} 0 {T / 200}',
          f'.meas tran i_steady AVG -I(Vsup) FROM={t1 - w} TO={t1}',
          f'.meas tran pout_steady AVG V(out)*V(out)/50 FROM={t1 - w} TO={t1}',
          f'.meas tran vg_steady AVG V(g) FROM={t1 - w} TO={t1}']
    if mode != 'settled':
        L += [f'.meas tran i_peak_up MAX -I(Vsup) FROM={t0} TO={t1}',
              f'.meas tran i_peak_dn MAX -I(Vsup) FROM={t1} TO={tstop}',
              f'.meas tran vout_pk_up MAX V(out) FROM={t0} TO={t1}',
              f'.meas tran vout_pk_steady MAX V(out) FROM={t1 - w} TO={t1}',
              '.meas tran vrail_min MIN V(vin2)', '.meas tran vd_max MAX V(nd)',
              '.meas tran vg_max MAX V(g)', '.meas tran vg_min MIN V(g)']
    if mode == 'rf_first':
        L.append(f'.meas tran i_peak_bias_off MAX -I(Vsup) FROM={t0} TO={tp}')
    if mode == 'paen_first':
        for k in (100, 200, 300, 400):
            if k * 1e-6 + 10e-6 < rf:
                L.append(f'.meas tran pout_{k}us AVG V(out)*V(out)/50 FROM={t0 + k * 1e-6} TO={t0 + k * 1e-6 + 10e-6}')
    L.append('.end')
    (WORK / f'{name}.cir').write_text('\n'.join(L) + '\n', encoding='ascii')


def run(name):
    t = time.time()
    log = WORK / f'{name}.log'
    if log.exists():
        log.unlink()
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = 0
    subprocess.run([LTSPICE, '-b', str(WORK / f'{name}.cir')], cwd=WORK, timeout=1800, startupinfo=si,
                   creationflags=0x08000000 | 0x00004000)
    b = log.read_bytes()
    txt = b.decode('utf-16') if b[1:2] == b'\x00' else b.decode('latin1')
    res = {m.group(1).lower(): float(m.group(2)) for m in re.finditer(r'^(\w+):\s.*?=\s*([-+0-9.eE]+)', txt, re.M)}
    raw = WORK / f'{name}.raw'
    if raw.exists():
        raw.unlink()                        # hundreds of MB each
    return name, time.time() - t, res


CASES = {
    # the order the firmware uses now: PA_EN high, bias settled, then RF
    'u6_100k_paen_first_450us': dict(fet='u6', r1=100e3, mode='paen_first', rf=450e-6, tail=400e-6, park=3.3),
    'u6_100k_paen_first_1500us': dict(fet='u6', r1=100e3, mode='paen_first', rf=1500e-6),
    'u6_22k_paen_first_450us': dict(fet='u6', r1=22e3, mode='paen_first', rf=450e-6),
    'u3_100k_paen_first_600us': dict(fet='u3', r1=100e3, mode='paen_first', rf=600e-6),
    # true steady state, no key-up step
    'u6_100k_settled': dict(fet='u6', r1=100e3, mode='settled', rf=40e-6, tail=0, t0=0),
    'u6_22k_settled': dict(fet='u6', r1=22e3, mode='settled', rf=40e-6, tail=0, t0=0),
    'u6_10k_settled': dict(fet='u6', r1=10e3, mode='settled', rf=40e-6, tail=0, t0=0),
    'u3_100k_settled': dict(fet='u3', r1=100e3, mode='settled', rf=40e-6, tail=0, t0=0),
    'u3_10k_settled': dict(fet='u3', r1=10e3, mode='settled', rf=40e-6, tail=0, t0=0),
    # proposed order: RF first, PA_EN high afterwards (2 us = "next line of code", 500 us = with a wait)
    'u6_100k_rf_first_2us': dict(fet='u6', r1=100e3, mode='rf_first', rf=1000e-6, pa_delay=2e-6),
    'u6_100k_rf_first_500us': dict(fet='u6', r1=100e3, mode='rf_first', rf=1200e-6, pa_delay=500e-6),
    'u3_100k_rf_first_2us': dict(fet='u3', r1=100e3, mode='rf_first', rf=400e-6, pa_delay=2e-6),
    'u3_100k_rf_first_200us': dict(fet='u3', r1=100e3, mode='rf_first', rf=600e-6, pa_delay=200e-6),
}

if __name__ == '__main__':
    sel = sys.argv[1:] or list(CASES)
    for n in sel:
        netlist(n, **CASES[n])
    out = []
    with ThreadPoolExecutor(4) as ex:
        for name, dt, res in ex.map(run, sel):
            out.append(f'=== {name}  {dt:.0f}s  meas={len(res)} ===')
            out += [f'  {k:16s}{res[k]:.6g}' for k in sorted(res)]
            print('\n'.join(out[-len(res) - 1:]), flush=True)
    if not sys.argv[1:]:
        (HERE / 'keyup_seq_sim.txt').write_text('\n'.join(out) + '\n', encoding='ascii')
