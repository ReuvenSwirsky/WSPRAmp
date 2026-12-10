"""Add board-level F.Silkscreen labels S / G / D beside the three U3 (TO-92) pads.
The letter for each pad is derived from the pad's net (GND = source, /FET_D = drain, /FET_G = gate),
so the labels follow whatever pin order the board has. Edits the .kicad_pcb text only (no pcbnew).
usage: python3 u3_silk_labels.py board.kicad_pcb"""
import re, sys, uuid
path = sys.argv[1]
t = open(path, encoding='utf-8').read()
if 'u3silk-' in t:
    sys.exit('labels already present')

# --- U3 pads and their nets
i = t.index('(property "Reference" "U3"')
s = t.rfind('\n\t(footprint ', 0, i)
e = t.find('\n\t(footprint ', i)
u3 = t[s:e]
fx, fy = map(float, re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)', u3).groups())
pads = {}
for m in re.finditer(r'\(pad "(\d)" thru_hole \w+\s*\n\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)(.*?)\n\t\t\)', u3, re.S):
    n, px, py = m.group(1), float(m.group(2)), float(m.group(3))
    net = re.search(r'\(net (?:\d+ )?"([^"]*)"\)', m.group(5)).group(1)
    pads[n] = (fx + px, fy - py, net)   # footprint rotation is 180 deg: local -> global = (-x, +y) i.e. mirror both
    # sanity below
rot = re.search(r'\n\t\t\(at [-\d.]+ [-\d.]+(?: ([-\d.]+))?\)', u3).group(1)
assert rot in ('180', '-180'), rot
ROLE = {'GND': 'S', '/FET_D': 'D', '/FET_G': 'G'}
labels = {n: ROLE[p[2]] for n, p in pads.items()}
assert sorted(labels.values()) == ['D', 'G', 'S'], labels

# positions: left pad (pad 3) -> left of outline; right pad (pad 1) -> right of outline; middle pad (pad 2) -> below outline
POS = {'3': (67.35, 53.0), '1': (74.05, 53.0), '2': (70.73, 56.6)}
out = []
for n in ('3', '1', '2'):
    x, y = POS[n]
    u = str(uuid.uuid5(uuid.NAMESPACE_URL, f'u3silk-{n}-{labels[n]}'))
    out.append(f'\t(gr_text "{labels[n]}"\n\t\t(at {x} {y} 0)\n\t\t(layer "F.SilkS")\n\t\t(uuid "{u}")\n'
               f'\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)\n')
k = t.index('\n\t(gr_text ') + 1
t = t[:k] + ''.join(out) + t[k:]
open(path, 'w', encoding='utf-8', newline='\n').write(t)
for n in ('3', '2', '1'):
    print(f'pad {n} at ({pads[n][0]:.2f},{pads[n][1]:.2f}) net {pads[n][2]} -> label {labels[n]} at {POS[n]}')
