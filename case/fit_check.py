#!/usr/bin/env python3
"""Fit check for wspramp_case.scad against the KiCad board file (text parse only; no KiCad API).

usage: python3 fit_check.py WSPRAmp-layout.kicad_pcb [wspramp_case.scad]
needs: openscad on PATH, python3 with trimesh, numpy, shapely, manifold3d
Exports base/lid STLs with openscad, then checks board outline vs cavity, standoffs vs
mounting holes, wall openings vs J1/RZ1 USB/J3/GPS, part heights vs lid, and collisions
of every part block (and the J1 SMA) with the printed parts (must be zero volume).
"""
import re, sys, math, subprocess, tempfile, os, json
import numpy as np, trimesh
from shapely.geometry import Point, Polygon

pcb_path = sys.argv[1]
scad = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wspramp_case.scad')
tmp = tempfile.mkdtemp()
def run(part):
    out = os.path.join(tmp, part + '.stl')
    r = subprocess.run(['openscad', '-D', 'part="%s"' % part, '-o', out, scad], capture_output=True, text=True)
    return out, r.stderr
base_f, err = run('base')
lid_f, _ = run('lid')
m = re.search(r'ECHO: "FIT", ([-\d.e]+), ([-\d.e]+), ([-\d.e]+), ([-\d.e]+), ([-\d.e]+), ([-\d.e]+), ([-\d.e]+)', err)
ccx, ccy, zb, zt, z_in, z_top, split_z = map(float, m.groups())
src = open(scad).read()
def param(name):
    return float(re.search(r'^\s*%s\s*=\s*([-\d.]+)' % name, src, re.M).group(1))
rows_all = re.findall(r'\[([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+),"([^"]*)"\]', src)
blocks_all = [(float(a), float(b), float(c), float(d), float(e), n) for a, b, c, d, e, n in rows_all]
shift = np.array([ccx, ccy, 0.0])
base = trimesh.load(base_f); base.apply_translation(shift)
lid = trimesh.load(lid_f);  lid.apply_translation(shift)
asm = trimesh.boolean.union([base, lid], engine='manifold')   # assembled case: split-line holes are complete
ok_all = True
def report(ok, msg):
    global ok_all
    ok_all &= bool(ok)
    print(('PASS  ' if ok else 'FAIL  ') + msg)

# ---------------- PCB parse ----------------
t = open(pcb_path, encoding='utf8').read()
edge = re.search(r'\(gr_rect\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)[^()]*(?:\([^()]*(?:\([^()]*\)[^()]*)*\)\s*)*?\(layer "Edge.Cuts"\)', t)
bx0, by0, bx1, by1 = map(float, edge.groups())
fps = {}
starts = [mm.start() for mm in re.finditer(r'\n\t\(footprint "', t)] + [len(t)]
for a, b in zip(starts, starts[1:]):
    seg = t[a:b]
    at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', seg)
    ref = re.search(r'\(property "Reference" "([^"]*)"', seg).group(1)
    x, y, ang = float(at.group(1)), float(at.group(2)), float(at.group(3) or 0)
    th = math.radians(ang); pads = []
    for pm in re.finditer(r'\(pad "([^"]*)" (\w+) (\w+)\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\(size ([-\d.]+) ([-\d.]+)\)', t[a:b]):
        px, py = float(pm.group(4)), float(pm.group(5))
        pads.append((x + px*math.cos(th) + py*math.sin(th), y - px*math.sin(th) + py*math.cos(th), max(float(pm.group(7)), float(pm.group(8)))/2))
    fps[ref] = dict(x=x, y=y, ang=ang, pads=pads)
print('board outline (PCB): x %.1f..%.1f  y %.1f..%.1f  = %.1f x %.1f mm' % (bx0, bx1, by0, by1, bx1-bx0, by1-by0))
print('case: board bottom z=%.2f top z=%.2f lid underside z=%.2f top z=%.2f joint z=%.1f' % (zb, zt, z_in, z_top, split_z))

# ---------------- helpers: slices as closed loops (world coords) ----------------
def loops(mesh, axis, coord):
    nrm = [0, 0, 0]; nrm[axis] = 1
    o = [0, 0, 0]; o[axis] = coord
    s = mesh.section(plane_origin=o, plane_normal=nrm)
    return [] if s is None else [np.asarray(d) for d in s.discrete]
def area2(l, ax):
    p = np.delete(l, axis_drop[ax], axis=1)
    return Polygon(p).area, p
axis_drop = {0: 0, 1: 1, 2: 2}

# ---------------- A. outline vs cavity ----------------
L = sorted(((Polygon(l[:, :2]).area, l) for l in loops(base, 2, 3.0)), key=lambda t: -t[0])
cavloop = L[1][1][:, :2]            # 2nd-largest loop at z=3: the cavity (largest = outer wall)
cx0, cy0 = cavloop.min(0); cx1, cy1 = cavloop.max(0)
g_left = bx0 - cx0; g_right = cx1 - bx1; g_top = cy1 + by0; g_bottom = -by1 - cy0
print('cavity x %.2f..%.2f  y(PCB) %.2f..%.2f  = %.2f x %.2f mm' % (cx0, cx1, -cy1, -cy0, cx1-cx0, cy1-cy0))
print('board-to-wall gaps: left %.2f  right %.2f  top %.2f  bottom %.2f mm' % (g_left, g_right, g_top, g_bottom))
report(min(g_left, g_right, g_top, g_bottom) >= 0.4, 'board outline fits inside the cavity with >= 0.4 mm gap on every side')

# ---------------- B. standoffs vs H1-H4 ----------------
hs = {k: v for k, v in fps.items() if re.fullmatch(r'H\d', k)}
cens = []
for area, l in L:
    if 20 < area < 30: cens.append(l[:, :2].mean(0))
for k, h in sorted(hs.items()):
    d = min(np.hypot(c[0]-h['x'], c[1]+h['y']) for c in cens)
    report(d < 0.05, '%s (%.1f,%.1f): standoff axis offset %.3f mm (standoff OD %.1f, pilot hole from the same axis)' % (k, h['x'], h['y'], d, param('standoff_od')))
so_r = param('standoff_od')/2
allpads = [(k, p) for k, f in fps.items() for p in f['pads'] if not re.fullmatch(r'H\d', k)]
for k, h in sorted(hs.items()):
    dmin = min((math.hypot(p[0]-h['x'], p[1]-h['y']) - p[2] - so_r, kk) for kk, p in allpads)
    report(dmin[0] > 0.3, '%s: standoff edge to nearest pad (%s) %.2f mm' % (k, dmin[1], dmin[0]))

# ---------------- C. wall openings ----------------
def openings(axis, coord):
    """holes in the wall slice: list of (centre world xyz, (width along wall, height))"""
    ls = loops(asm, axis, coord)
    ls = sorted(ls, key=lambda l: -np.prod([e for e in np.ptp(l, axis=0) if e > 1e-6]))
    res = []
    for l in ls[1:]:
        mn, mx = l.min(0), l.max(0); c = (mn + mx) / 2; ext = mx - mn
        along = 1 if axis == 0 else 0
        res.append((c, (ext[along], ext[2]), mx[2]))
    return res
# planes 0.9 mm into the wall: past the 0.63 mm grommet pad, before the 1.2 mm J1 pocket, inside the lap lip
def real(lst): return [h for h in lst if h[1][1] > 1.0 and h[1][0] < 30
                       and not (h[0][2] - h[1][1]/2 >= split_z - 0.1 and h[2] <= split_z + param('lip_h') + 0.5)]   # drop lap-joint clearance slivers
right = real(openings(0, cx1 + 0.9))
left = real(openings(0, cx0 - 0.9))
topw = real(openings(1, cy1 + 0.9))
j1 = fps['J1']; rz = fps['RZ1']; j3 = fps['J3']
usb_y = rz['y'] - 10.16        # RZ1 is rotated 90 deg: USB-C centre line = module centre = local x 10.16
print('wall openings found in the base:')
for name, lst in (('right', right), ('left', left), ('top', topw)):
    for c, (w, h), zmax in lst:
        print('   %-5s centre PCB (x %.2f, y %.2f)  bbox-centre z=%.2f  top z=%.2f  size %.2f x %.2f' % (name, c[0], -c[1], c[2], zmax, w, h))
def pick(lst, idx, val, tol):
    return [x for x in lst if abs((-x[0][1] if idx == 1 else x[0][0]) - val) < tol]
r1 = pick(right, 1, j1['y'], 0.3)
report(len(r1) == 1, 'J1 opening on the right wall: PCB y=%.2f vs J1 y=%.3f' % (-r1[0][0][1] if r1 else float('nan'), j1['y']))
if r1:
    zc = r1[0][0][2]   # round hole (teardrop=false): bbox centre
    report(abs(zc - (zb + 2.245)) < 0.05 and r1[0][1][0] >= 6.8, 'J1 hole centre z=%.2f vs SMA axis z=%.3f, dia %.2f mm >= 6.8 (1/4-36 thread 6.35)' % (zc, zb + 2.245, r1[0][1][0]))
u1 = pick(left, 1, usb_y, 0.3)
report(len(u1) == 1, 'USB-C opening on the left wall: PCB y=%.2f vs Pico USB-C centre y=%.2f, size %.1f x %.1f mm, z=%.2f (USB-C axis z=%.2f)' % ((-u1[0][0][1], usb_y, *u1[0][1], u1[0][0][2], zb + 8.2) if u1 else (float('nan'),) * 7))
j3y = sum(p[1] for p in j3['pads'])/len(j3['pads'])
g1 = [x for x in right if abs(-x[0][1] - j3y) < 3.5 and x[1][0] > 9]
gd = param('grommet_hole_d') + param('hole_tol')
if g1:
    report(abs(g1[0][0][2] - split_z) < 0.05 and abs(g1[0][1][0] - gd) < 0.1 and abs(g1[0][1][1] - gd) < 0.1,
           'grommet hole in the base/lid split, right wall: PCB y %.2f (J3 pin-pair centre %.2f), centre z=%.2f (joint z=%.1f), %.2f x %.2f mm round'
           % (-g1[0][0][1], j3y, g1[0][0][2], split_z, *g1[0][1]))
    # wall thickness at the grommet (above the hole, inside the thinned pad)
    zz = split_z + gd/2 + 1.5        # just above the hole, inside the thinned pad
    xs = np.arange(cx1 - 1, cx1 + 4, 0.01)
    inside = asm.contains(np.c_[xs, np.full_like(xs, g1[0][0][1]), np.full_like(xs, zz)])
    th = inside.sum() * 0.01
    report(abs(th - param('grommet_panel_t')) < 0.05, 'wall at the grommet thinned to %.2f mm (grommet panel/groove %.2f mm); full wall elsewhere %.1f mm' % (th, param('grommet_panel_t'), param('wall')))
else:
    report(False, 'grommet hole not found in the split')
report(len(topw) == 1, 'GPS bulkhead SMA hole (6.5 mm + D-flat 5.85, + tol) on the top wall at PCB x=%.1f, %.2f wide x %.2f high, centre z=%.2f (GPS header J2 x %.1f..%.1f)' % ((topw[0][0][0], *topw[0][1], topw[0][2] - topw[0][1][0]/2, min(p[0] for p in fps['J2']['pads']), max(p[0] for p in fps['J2']['pads'])) if topw else (float('nan'),) * 6))

# room behind the GPS bulkhead SMA (inside the case, along +/-y from the top wall)
if topw:
    gx = topw[0][0][0]; gz = topw[0][2] - topw[0][1][0]/2
    ahead = [(y0 - (-cy1), n) for (x0, y0, x1, y1, top, n) in blocks_all
             if x0 - 3.2 < gx < x1 + 3.2 and zb + top > gz - 3.2]
    if ahead:
        d, n = min(ahead)
        print('INFO  inside depth in front of the GPS SMA hole: %.1f mm to %s (the bulkhead connector body + nut must be shorter than this)' % (d, n))
allh = right + left + topw
allh = [h for h in allh if not any(h is g for g in g1)]
report(all(h[2] <= split_z - 1.5 for h in allh), 'all wall openings except the split grommet end >= 1.5 mm below the lid joint (highest opening top z=%.1f, joint z=%.1f)' % (max(h[2] for h in allh), split_z))

# ---------------- D. collisions ----------------
blocks = [b for b in blocks_all if b[5] != 'J1']
def box(x0, y0, x1, y1, z0, z1):
    b = trimesh.creation.box(extents=[x1-x0, y1-y0, z1-z0]); b.apply_translation([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]); return b
bt = param('board_t')
solids = [('board slab', box(bx0, -by1, bx1, -by0, zb, zb + bt))]
for (x0, y0, x1, y1, top, n) in blocks:
    solids.append((n, box(x0, -y1, x1, -y0, zt, zb + top)))
# J1 SMA from the 3D model: square flange 7.93 (x 140.5..142.37), barrel r 3.18 to x 147.7, pin tip to 148.73
ja = zb + 2.245
solids.append(('J1 flange', box(140.5, -(j1['y'] + 3.965), 142.37, -(j1['y'] - 3.965), ja - 3.965, ja + 3.965)))
bar = trimesh.creation.cylinder(radius=3.18, height=5.4, sections=48); bar.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 1, 0]))
bar.apply_translation([142.37 + 2.7, -j1['y'], ja]); solids.append(('J1 barrel', bar))
tip = trimesh.creation.cylinder(radius=2.7, height=1.1, sections=32); tip.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 1, 0]))
tip.apply_translation([147.7 + 0.55, -j1['y'], ja]); solids.append(('J1 pin end', tip))
bad = []
for n, s in solids:
    for pn, pm in (('base', base), ('lid', lid)):
        try:
            v = trimesh.boolean.intersection([s, pm], engine='manifold').volume
        except Exception as e:
            v = 0.0 if 'empty' in str(e).lower() else -1
        if v > 0.5: bad.append((n, pn, v))
report(not bad, 'no part block / board / J1 SMA overlaps the base or lid (%d solids tested)%s' % (len(solids), '' if not bad else ': ' + str(bad)))
v = trimesh.boolean.intersection([base, lid], engine='manifold').volume
report(v < 0.5, 'base and lid do not overlap in the assembled position (overlap volume %.3f mm3)' % v)

# ---------------- USB-C plug ----------------
def export(part, extra=()):
    out = os.path.join(tmp, part + '_'.join(extra).replace('=', '') + '.stl')
    subprocess.run(['openscad', '-D', 'part="%s"' % part, *sum([['-D', e] for e in extra], []), '-o', out, scad], capture_output=True)
    m_ = trimesh.load(out); m_.apply_translation(shift); return m_
plug0 = export('usb_plug_installed', ('plug_ribs=false',))
plug1 = export('usb_plug_installed')
v0 = trimesh.boolean.intersection([plug0, base], engine='manifold').volume
report(v0 < 0.05, 'USB plug body (ribs off) clears the slot: overlap %.3f mm3 (clearance %.2f mm per side)' % (v0, param('plug_clear')))
v1 = trimesh.boolean.intersection([plug1, base], engine='manifold').volume
report(0.05 < v1 < 5, 'USB plug crush ribs bite %.2f mm into the slot wall: interference volume %.2f mm3 (friction fit)' % (param('plug_rib_interf'), v1))
pin = plug1.bounds[1][0]
report(pin <= cx0 + 0.01, 'USB plug inner face at x=%.2f, flush with the wall inside (x=%.2f); %.2f mm short of the Pico USB-C face (x=40.25)' % (pin, cx0, 40.25 - pin))
hitp = [n for n, s_ in solids if trimesh.boolean.intersection([s_, plug1], engine='manifold').volume > 0.01]
report(not hitp, 'USB plug touches no board part%s' % ('' if not hitp else ': ' + str(hitp)))
v2 = trimesh.boolean.intersection([plug1, lid], engine='manifold').volume
report(v2 < 0.01, 'USB plug does not touch the lid (overlap %.3f mm3)' % v2)

# ---------------- E. heights vs lid ----------------
tops = sorted(((zb + top, n) for *_, top, n in blocks), reverse=True)
print('tallest parts (z measured from case bottom; lid underside z=%.1f):' % z_in)
for z, n in tops[:6]:
    print('   %-8s top z=%.1f  clearance to lid %.1f mm' % (n, z, z_in - z))
report(z_in - tops[0][0] >= 2.0, 'lid underside clears the tallest part (%s) by %.1f mm (needs >= 2.0)' % (tops[0][1], z_in - tops[0][0]))
# under-board lead clearance
report(param('standoff_h') >= 3.0, 'under-board clearance %.1f mm (>= 3 mm; model leads of U6 are longer, clip them to <= 3 mm)' % param('standoff_h'))
# lid access tubes: lowest point of each tube vs the parts directly below it
tube_pts = {'RV1 tube': (83.5, 90.5, 3.5), 'BOOT/RESET tube 1': (57.5, 68.3, 3.2), 'BOOT/RESET tube 2': (57.5, 77.3, 3.2)}
tube_z = {'RV1 tube': zb + 7.0 + 3.0, 'BOOT/RESET tube 1': zb + 9.1 + 3.0, 'BOOT/RESET tube 2': zb + 9.1 + 3.0}
on = lambda n: re.search(r'^\s*%s\s*=\s*true' % n, src, re.M) is not None
for k, (x, y, r) in tube_pts.items():
    if not on('rv1_access' if 'RV1' in k else 'boot_access'):
        print('INFO  %s disabled (lid is solid there)' % k); continue
    under = [(zb + top, n) for (x0, y0, x1, y1, top, n) in blocks if x0 - r < x < x1 + r and y0 - r < y < y1 + r]
    mz = max(under)[0] if under else zt
    report(tube_z[k] > mz + 0.5, '%s bottom z=%.1f, highest neighbouring part below/beside it z=%.1f (%s)' % (k, tube_z[k], mz, max(under)[1] if under else '-'))
# lid tube/vents positions vs parts
print('print volume: base %.1f x %.1f x %.1f mm, lid %.1f x %.1f x %.1f mm (Bambu P2S bed 256 x 256)' % (*base.extents, *lid.extents))
print('\nOVERALL:', 'ALL CHECKS PASSED' if ok_all else 'SOME CHECKS FAILED')
sys.exit(0 if ok_all else 1)
