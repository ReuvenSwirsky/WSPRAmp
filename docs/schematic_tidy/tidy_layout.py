"""Layout-only tidy of WSPRAmp-layout.kicad_sch (rev 1.2). Moves symbols/text, adds visible rail wires and junctions.
No part values, pin-to-net connections or net names are changed. Run once on the committed schematic."""
import re, sys, uuid
sys.path.insert(0, '.')
from tidylib import spans

SRC = r'D:\repos\WSPRAmp-rev12\WSPRAmp-layout.kicad_sch'
s = open(SRC, encoding='utf-8', newline='').read().replace('\r\n', '\n')
root_end = s.rstrip().rfind(')')
items = []   # [ws_before, chunk]
pos = s.index('(', 1) if False else None
sp = spans(s)
prev = 0
for a, b in sp:
    items.append([s[prev:a], s[a:b]])
    prev = b
tail = s[prev:]

def fmt(x):
    t = f'{x:.4f}'.rstrip('0').rstrip('.')
    return t if t != '-0' else '0'
def same(a, b): return abs(float(a) - float(b)) < 1e-3

def kind(c): return c[1:c.index('\n') if '\n' in c[:30] else 12].split()[0].strip('(')
def sym_ref(c):
    m = re.search(r'\(property "Reference" "([^"]*)"', c)
    return m.group(1) if m else None

def find_symbol(ref):
    for it in items:
        if it[1].startswith('(symbol\n') and sym_ref(it[1]) == ref:
            return it
    raise KeyError(ref)

def shift_all_at(chunk, dx, dy):
    return re.sub(r'\(at ([\d.\-]+) ([\d.\-]+) ([\d.\-]+)\)',
                  lambda m: f'(at {fmt(float(m.group(1)) + dx)} {fmt(float(m.group(2)) + dy)} {m.group(3)})', chunk)

def move_symbol(ref, dx, dy):
    it = find_symbol(ref); it[1] = shift_all_at(it[1], dx, dy)

def set_symbol_angle(ref, ang):
    it = find_symbol(ref)
    it[1] = re.sub(r'(\(lib_id "[^"]*"\)\s*\(at [\d.\-]+ [\d.\-]+ )[\d.\-]+\)', lambda m: m.group(1) + f'{ang})', it[1], count=1)

def set_prop(ref, name, x, y, ang=None, justify='keep'):
    it = find_symbol(ref); c = it[1]
    m = re.search(r'\(property "%s" "[^"]*"\n\t+\(at [\d.\-]+ [\d.\-]+ ([\d.\-]+)\)' % re.escape(name), c)
    assert m, (ref, name)
    a = m.group(1) if ang is None else str(ang)
    start = m.start()
    end_m = re.search(r'\n\t\t\(property |\n\t\t\(pin |\n\t\t\(instances ', c[m.end():])
    end = m.end() + end_m.start()
    blk = c[start:end]
    blk = re.sub(r'\(at [\d.\-]+ [\d.\-]+ [\d.\-]+\)', f'(at {fmt(x)} {fmt(y)} {a})', blk, count=1)
    if justify is None:
        blk = re.sub(r'\n\t+\(justify [^)]*\)', '', blk)
    elif justify != 'keep':
        blk = re.sub(r'\(justify [^)]*\)', f'(justify {justify})', blk)
    it[1] = c[:start] + blk + c[end:]

def wire_pts(c):
    m = re.search(r'\(xy ([\d.\-]+) ([\d.\-]+)\) \(xy ([\d.\-]+) ([\d.\-]+)\)', c)
    return tuple(map(float, m.groups())) if m else None

def del_wire(p, q):
    n = 0
    for it in items[:]:
        if it[1].startswith('(wire'):
            w = wire_pts(it[1])
            if (same(w[0], p[0]) and same(w[1], p[1]) and same(w[2], q[0]) and same(w[3], q[1])) or \
               (same(w[0], q[0]) and same(w[1], q[1]) and same(w[2], p[0]) and same(w[3], p[1])):
                items.remove(it); n += 1
    assert n == 1, ('wire', p, q, n)

def label_at(c):
    m = re.search(r'\(at ([\d.\-]+) ([\d.\-]+) ([\d.\-]+)\)', c); return tuple(map(float, m.groups()))
def del_label(name, x, y):
    n = 0
    for it in items[:]:
        if it[1].startswith('(label "%s"' % name):
            lx, ly, _ = label_at(it[1])
            if same(lx, x) and same(ly, y): items.remove(it); n += 1
    assert n == 1, ('label', name, x, y, n)
def rot_label(name, x, y, ang):
    for it in items:
        if it[1].startswith('(label "%s"' % name):
            lx, ly, _ = label_at(it[1])
            if same(lx, x) and same(ly, y):
                it[1] = re.sub(r'\(at ([\d.\-]+) ([\d.\-]+) [\d.\-]+\)', lambda m: f'(at {m.group(1)} {m.group(2)} {ang})', it[1], count=1)
                j = 'right bottom' if ang in (180, 270) else 'left bottom'
                it[1] = re.sub(r'\(justify [^)]*\)', f'(justify {j})', it[1]); return
    raise KeyError((name, x, y))

NEW = []
def add_wire(p, q):
    NEW.append('(wire\n\t\t(pts\n\t\t\t(xy %s %s) (xy %s %s)\n\t\t)\n\t\t(stroke\n\t\t\t(width 0.1524)\n\t\t\t(type solid)\n\t\t)\n\t\t(uuid "%s")\n\t)' % (fmt(p[0]), fmt(p[1]), fmt(q[0]), fmt(q[1]), uuid.uuid4()))
def add_junction(p):
    NEW.append('(junction\n\t\t(at %s %s)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "%s")\n\t)' % (fmt(p[0]), fmt(p[1]), uuid.uuid4()))
def add_label(name, p, ang):
    j = 'right bottom' if ang in (180, 270) else 'left bottom'
    NEW.append('(label "%s"\n\t\t(at %s %s %d)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n\t\t(uuid "%s")\n\t)' % (name, fmt(p[0]), fmt(p[1]), ang, j, uuid.uuid4()))

def move_text(start, x, y, newtext=None):
    for it in items:
        if it[1].startswith('(text "') and it[1][7:7 + len(start)] == start:
            it[1] = re.sub(r'\(at [\d.\-]+ [\d.\-]+ ([\d.\-]+)\)', lambda m: f'(at {fmt(x)} {fmt(y)} {m.group(1)})', it[1], count=1)
            if newtext is not None:
                it[1] = re.sub(r'^\(text "[^"]*"', lambda m: '(text "' + newtext + '"', it[1], count=1)
            return
    raise KeyError(start)

# ---------------- Row A: external power chain on one straight VIN / +5V_REG line (y = 30.48) -------------
# VIN rail: D1 -> D3 -> C8 -> C9 -> U5 IN, one straight wire, taps on a 1.27 grid
for p, q in [((201.93, 30.48), (201.93, 27.94)), ((214.63, 30.48), (214.63, 27.94)), ((226.06, 30.48), (226.06, 27.94)),
             ((240.03, 30.48), (237.49, 30.48)), ((189.23, 30.48), (191.77, 30.48)), ((226.06, 38.1), (226.06, 40.64))]:
    del_wire(p, q)
for x in (201.93, 214.63, 226.06):
    del_label('VIN', x, 27.94)
del_label('VIN', 237.49, 30.48)
move_symbol('C9', 3.81, 0); move_symbol('#PWR09', 3.81, 0)
move_symbol('#FLG01', 0, 2.54)               # PWR_FLAG now sits on the rail at C8
xs = [189.23, 191.77, 201.93, 214.63, 229.87, 240.03]
for a, b in zip(xs, xs[1:]): add_wire((a, 30.48), (b, 30.48))
for x in (201.93, 214.63, 229.87): add_junction((x, 30.48))
add_wire((229.87, 38.1), (229.87, 40.64))
# regulator output rail
for p, q in [((255.27, 30.48), (257.81, 30.48)), ((261.62, 31.75), (261.62, 29.21)), ((261.62, 39.37), (261.62, 41.91)),
             ((274.32, 31.75), (274.32, 29.21)), ((274.32, 39.37), (274.32, 41.91))]:
    del_wire(p, q)
del_label('+5V_REG', 257.81, 30.48); del_label('+5V_REG', 261.62, 29.21); del_label('+5V_REG', 274.32, 29.21)
move_symbol('C10', -2.54, -1.27); move_symbol('#PWR11', -2.54, -1.27)
move_symbol('C11', 0, -1.27); move_symbol('#PWR12', 0, -1.27)
xs = [255.27, 259.08, 274.32, 276.86]
for a, b in zip(xs, xs[1:]): add_wire((a, 30.48), (b, 30.48))
for x in (259.08, 274.32): add_junction((x, 30.48))
add_label('+5V_REG', (276.86, 30.48), 0)
for x in (259.08, 274.32): add_wire((x, 38.1), (x, 40.64))
# cap text: ref / value to the right of each cap
for r, cx in (('C8', 214.63), ('C9', 229.87), ('C10', 259.08), ('C11', 274.32)):
    set_prop(r, 'Reference', cx + 2.37, 33.0); set_prop(r, 'Value', cx + 2.37, 35.5)
rot_label('VFUSE', 179.07, 30.48, 90)            # no longer lies over F1's text
set_prop('D1', 'Reference', 183.0, 25.0, None, 'right'); set_prop('D1', 'Value', 183.0, 27.5, None, 'right')
set_prop('F1', 'Value', 171.14, 34.0)
set_prop('D1', 'Reference', 183.0, 25.0, None, 'right'); set_prop('D1', 'Value', 183.0, 27.5, None, 'right')
set_prop('F1', 'Value', 171.14, 34.0)
set_prop('D3', 'Reference', 204.5, 33.0, 90); set_prop('D3', 'Value', 204.5, 36.0, 90)

# ---------------- Row B: Pico +5V / amp VAMP rails, jumpers, D2 ------------------------------------------
# D2: turned 180 deg so its cathode (net 5V_EXT) faces JP2 pin 1 and is wired to it
for p, q in [((153.67, 58.42), (156.21, 58.42)), ((146.05, 58.42), (143.51, 58.42)), ((166.37, 58.42), (163.83, 58.42))]:
    del_wire(p, q)
del_label('+5V_REG', 156.21, 58.42); del_label('5V_EXT', 143.51, 58.42); del_label('5V_EXT', 163.83, 58.42)
move_symbol('D2', 6.35, 0); set_symbol_angle('D2', 180)
set_prop('D2', 'Reference', 153.8, 53.0, None, 'right'); set_prop('D2', 'Value', 153.8, 55.5, None, 'right')
add_wire((152.4, 58.42), (149.86, 58.42)); add_label('+5V_REG', (149.86, 58.42), 180)
add_wire((160.02, 58.42), (163.83, 58.42)); add_wire((163.83, 58.42), (166.37, 58.42)); add_label('5V_EXT', (163.83, 58.42), 90)
add_junction((163.83, 58.42))
set_prop('JP2', 'Reference', 172, 49.5); set_prop('JP2', 'Value', 172, 52)
set_prop('JP1', 'Reference', 192, 49.5); set_prop('JP1', 'Value', 192, 52)
# +5V caps (C12, C13) and VAMP caps (C14, C15): 15.24 mm pitch, shared visible rail wire at the cap tops
for p, q in [((209.55, 55.88), (209.55, 53.34)), ((222.25, 55.88), (222.25, 53.34)), ((233.68, 55.88), (233.68, 53.34)), ((246.38, 55.88), (246.38, 53.34)),
             ((222.25, 63.5), (222.25, 66.04)), ((233.68, 63.5), (233.68, 66.04)), ((246.38, 63.5), (246.38, 66.04))]:
    del_wire(p, q)
del_label('+5V', 209.55, 53.34); del_label('+5V', 222.25, 53.34); del_label('VAMP', 233.68, 53.34); del_label('VAMP', 246.38, 53.34)
move_symbol('C13', 2.54, 0); move_symbol('#PWR14', 2.54, 0)
move_symbol('C14', 6.35, 0); move_symbol('#PWR16', 6.35, 0)
move_symbol('C15', 8.89, 0); move_symbol('#PWR17', 8.89, 0)
add_wire((205.74, 55.88), (209.55, 55.88)); add_wire((209.55, 55.88), (224.79, 55.88)); add_junction((209.55, 55.88)); add_label('+5V', (205.74, 55.88), 180)
add_wire((237.49, 55.88), (240.03, 55.88)); add_wire((240.03, 55.88), (255.27, 55.88)); add_junction((240.03, 55.88)); add_label('VAMP', (237.49, 55.88), 180)
for x in (224.79, 240.03, 255.27): add_wire((x, 63.5), (x, 66.04))

# ---------------- Text blocks ------------------------------------------------------------------------------
move_text('MODE JUMPERS', 172, 72)
move_text('.param RV', 185.42, 88.0)
move_text('.model VN66AF', 210.82, 88.0)
move_text('PA_EN (GP15)', 52, 98, 'PA_EN (GP15): drive LOW (output) at boot, HIGH only while transmitting.\\nBias comes from 3.3 V via R4/RV1, so idle current does not track VAMP.')
move_text('K1 LP LS', 177.8, 102.0)

# ---------------- Analog area text ------------------------------------------------------------------------
set_prop('R4', 'Reference', 80.01, 113.6, 90, None); set_prop('R4', 'Value', 80.01, 115.5, 90, None)
for r, cx in (('C4', 190.5), ('C5', 198.12), ('C6', 205.74)):
    set_prop(r, 'Reference', cx - 2.5, 121.0); set_prop(r, 'Value', cx - 2.5, 123.0)
for r, cx in (('L2', 199.39), ('L3', 207.01)):
    set_prop(r, 'Reference', cx, 104.9, 90, None); set_prop(r, 'Value', cx, 106.5, 90, None)
set_prop('J1', 'Reference', 236.0, 103.5); set_prop('J1', 'Value', 236.0, 105.9)

# ---------------- write ------------------------------------------------------------------------------------
last_wire = max(i for i, it in enumerate(items) if it[1].startswith('(wire'))
ins = [['\n\t', c] for c in NEW]
items[last_wire + 1:last_wire + 1] = ins
out = ''.join(a + b for a, b in items) + tail
open(SRC, 'w', encoding='utf-8', newline='').write(out)
print('new items', len(NEW), 'chunks', len(items))
