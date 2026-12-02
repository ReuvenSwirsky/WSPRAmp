"""WSPRAmp rev 1.2 PCB edit (KiCad python / pcbnew).

  kicad python:  python rev12_pcb.py <in.kicad_pcb> <out.kicad_pcb> <parts.json>

Adds the rev-1.2 power parts inside the existing board outline, relabels the silkscreen, re-routes the
changed nets with a small two-layer grid router (DC / bias nets only; no RF nets are touched) and refills zones.
"""
import sys, json, math, heapq, itertools
import pcbnew
from pcbnew import FromMM as mmi, ToMM as mm, VECTOR2I

SRC, DST, PARTS = sys.argv[1:4]
FPBASE = r'C:\Program Files\KiCad\10.0\share\kicad\footprints'
board = pcbnew.LoadBoard(SRC)
parts = json.load(open(PARTS, encoding='utf-8'))
P = lambda x, y: VECTOR2I(mmi(x), mmi(y))
F, B = pcbnew.F_Cu, pcbnew.B_Cu

NETREG = {}
def get_net(name):
    if name in NETREG: return NETREG[name]
    n = board.FindNet(name)
    if n is None:
        n = pcbnew.NETINFO_ITEM(board, name); board.Add(n)
    return n

# ---------------------------------------------------------------- 1. remove the copper that changes
def kill(pred):
    for t in list(board.GetTracks()):
        if pred(t): board.Remove(t)
def seg_is(t, a, b, net=None):
    if t.GetClass() != 'PCB_TRACK': return False
    s, e = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
    close = lambda p, q: abs(p[0] - q[0]) < 0.02 and abs(p[1] - q[1]) < 0.02
    return (close(s, a) and close(e, b)) or (close(s, b) and close(e, a))
OLD = [((43.14, 80.46), (43.14, 85.0)), ((43.14, 85.0), (58.0, 85.0)), ((58.0, 85.0), (61.0, 88.0)),       # +5V feed to L1 (now VAMP via JP1)
       ((76.24, 88.0), (81.0, 83.24)), ((81.0, 83.24), (86.0, 88.0))]                                       # L1.2 -> RV1.1 bias feed (now R4)
n_removed = 0
_tracks = list(board.GetTracks())
_kill = [t for t in _tracks if any(seg_is(t, a, b) for a, b in OLD)]
for t in _kill: board.Remove(t)
n_removed = len(_kill)
print('removed old track segments:', n_removed)

# U3's gate and drain nets get names so the alternate TO-220 FET (U6) can share them
_members = {}
for _fp in board.GetFootprints():
    for _pad in _fp.Pads(): _members.setdefault(_pad.GetNetname(), set()).add(_fp.GetReference())
U3_ROLES = {}
for _pad in board.FindFootprintByReference('U3').Pads():
    _nn = _pad.GetNetname(); _mem = _members[_nn]
    if _nn == 'GND': U3_ROLES[_pad.GetNumber()] = 'S'
    elif 'LP1' in _mem: U3_ROLES[_pad.GetNumber()] = 'D'; _pad.GetNet().SetNetname('/FET_D'); NETREG['/FET_D'] = _pad.GetNet()
    else: U3_ROLES[_pad.GetNumber()] = 'G'; _pad.GetNet().SetNetname('/FET_G'); NETREG['/FET_G'] = _pad.GetNet()
print('U3 pad roles (TO-92 footprint pad -> function):', U3_ROLES)
# ---------------------------------------------------------------- 2. new footprints
LIBDIR = {'Connector_PinHeader_2.54mm': 1, 'Fuse': 1, 'Diode_THT': 1, 'Capacitor_THT': 1, 'Capacitor_SMD': 1, 'Converter_DCDC': 1, 'Resistor_THT': 1}
# ref: (x, y, rotation)  -- origin is pad 1 for through-hole parts, the centre for chip capacitors
PLACE = {
 'J3': (131.0, 81.5, 0), 'F1': (123.0, 81.5, 180), 'D1': (108.5, 81.5, 0), 'D3': (101.5, 81.5, 0),
 'C8': (97.0, 87.5, 0), 'C9': (105.5, 88.5, 0), 'U5': (115.0, 90.5, 0),
 'C10': (126.5, 91.0, 0), 'C11': (126.5, 94.5, 0),
 'JP1': (91.5, 94.6, 90), 'JP2': (100.5, 94.6, 90), 'D2': (107.5, 94.6, 0),
 'C12': (50.0, 88.0, 0), 'C13': (50.0, 91.0, 0), 'C14': (58.0, 93.0, 90), 'C15': (55.0, 93.0, 90),
 'R4': (89.5, 84.3, 0), 'U6': (66.0, 41.0, 0),
}
new_fps = {}
for ref, info in parts.items():
    lib, name = info['footprint'].split(':')
    fp = pcbnew.FootprintLoad(FPBASE + '\\' + lib + '.pretty', name)
    assert fp is not None, info['footprint']
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(ref); fp.SetValue(info['value'])
    flds = {f.GetName(): f.GetText() for f in fp.GetFields()}
    for fname in ('MPN', 'Manufacturer'):
        if fname in info: flds[fname] = info[fname]
    if 'Description' in info: flds['Description'] = info['Description']
    if 'Datasheet' in info: flds['Datasheet'] = info['Datasheet']
    fp.SetFields(flds)
    for f_ in fp.GetFields():
        if f_.GetName() not in ('Reference', 'Value'): f_.SetVisible(False)
    x, y, rot = PLACE[ref]
    fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
    fp.SetPath(pcbnew.KIID_PATH('/' + info['uuid']))
    fp.Value().SetVisible(False)
    fp.Reference().SetTextSize(VECTOR2I(mmi(0.9), mmi(0.9))); fp.Reference().SetTextThickness(mmi(0.15))
    for pad in fp.Pads():
        net = info['nets'].get(pad.GetNumber())
        if net is None: continue
        pad.SetNet(get_net(net if net in ('GND', '+5V') else '/' + net))
    board.Add(fp); new_fps[ref] = fp
# existing pads that change net
board.FindFootprintByReference('L1').FindPadByNumber('1').SetNet(get_net('/VAMP'))
board.FindFootprintByReference('RV1').FindPadByNumber('1').SetNet(get_net('/BIAS_TOP'))
board.FindFootprintByReference('RZ1').FindPadByNumber('16').SetNet(get_net('/PA_EN'))
for _r in ('C7', 'C2'):
    c_ = board.FindFootprintByReference(_r); c_.SetValue('100nF')
    _f = {f.GetName(): f.GetText() for f in c_.GetFields()}; _f['Sim.Params'] = 'C=100nF'; c_.SetFields(_f)
    for f_ in c_.GetFields():
        if f_.GetName() not in ('Reference', 'Value'): f_.SetVisible(False)
# RZ1 value text
board.FindFootprintByReference('RZ1').SetValue('RP2350-Zero')

# ---------------------------------------------------------------- 3. silkscreen
LOGO_DX, LOGO_DY = 6.0, -13.0
for d in list(board.GetDrawings()):
    bb = d.GetBoundingBox()
    L, T = mm(bb.GetLeft()), mm(bb.GetTop())
    if d.GetLayer() == pcbnew.F_SilkS and d.GetClass() == 'PCB_SHAPE' and L > 97 and T > 80:
        d.Move(P(LOGO_DX if L < 110 else 4.0, LOGO_DY) - P(0, 0))
    if d.GetClass() == 'PCB_TEXT' and 'WSPR' in d.GetText() and d.GetLayer() == pcbnew.F_SilkS:
        d.SetText('RP2350-Zero\nPico 2 Zero 2350\nWSPR transmitter rev 1.2'); d.SetTextSize(VECTOR2I(mmi(1.1), mmi(1.1))); d.SetTextThickness(mmi(0.18)); d.SetPosition(P(116.0, 72.0))
def silk(text, x, y, layer=pcbnew.F_SilkS, size=0.9, mirror=False, just=None, rot=0):
    t = pcbnew.PCB_TEXT(board); t.SetText(text); t.SetLayer(layer); t.SetPosition(P(x, y))
    t.SetTextSize(VECTOR2I(mmi(size), mmi(size))); t.SetTextThickness(mmi(0.15)); t.SetMirrored(mirror)
    t.SetTextAngleDegrees(rot)
    if just: t.SetHorizJustify(just)
    board.Add(t); return t
EXTRA_SILK = []
J2_LABEL_DY = 2.4
def build_labels():
    L = pcbnew.GR_TEXT_H_ALIGN_LEFT
    silk('EXT 5-9V', 127.2, 87.4, just=L, size=0.8)
    silk('+', 133.2, 81.5, size=1.0); silk('-', 133.2, 84.04, size=1.0)
    silk('JP1 AMP SRC', 90.3, 92.3, just=L, size=0.8)
    silk('EXT', 91.5, 97.0, size=0.8); silk('AMP', 94.04, 97.0, size=0.8); silk('USB', 96.58, 97.0, size=0.8)
    silk('JP2 PICO', 100.0, 92.3, just=L, size=0.8)
    silk('REG', 100.5, 97.0, size=0.8); silk('5V', 103.04, 97.0, size=0.8)
build_labels()
_j2 = board.FindFootprintByReference('J2')
_names = {'1': 'VCC', '2': 'GND', '3': 'TX', '4': 'RX', '5': 'PPS'}
_xs = [mm(q.GetPosition().x) for q in _j2.Pads()]; _ys = [mm(q.GetPosition().y) for q in _j2.Pads()]
print('J2 pad positions', [(q.GetNumber(), round(mm(q.GetPosition().x), 2), round(mm(q.GetPosition().y), 2)) for q in _j2.Pads()])
for q in _j2.Pads():
    silk(_names[q.GetNumber()], mm(q.GetPosition().x), mm(q.GetPosition().y) - J2_LABEL_DY, size=0.8)
silk('U3 (TO-92) or U6 (TO-220): fit ONE', 56.5, 36.0, just=pcbnew.GR_TEXT_H_ALIGN_LEFT, size=0.8)
# mode table on the back (bottom) silkscreen, readable from the back
B_S = pcbnew.B_SilkS
table = ('POWER MODES   JP1 / JP2 / J3\n'
         'a) all USB: 2-3 / open / none\n'
         'b) amp EXT, Pico+GPS USB: 1-2 / open / 5-9V\n'
         'c) all EXT, USB UNPLUGGED: 1-2 / closed / 8-9V')
_t = silk(table, 98.0, 76.7, layer=B_S, size=0.8, mirror=True, just=pcbnew.GR_TEXT_H_ALIGN_LEFT)
_t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_TOP); _t.SetTextThickness(mmi(0.12))
_t2 = silk('U3 TO-92 pads 1-3 = D G S (BS170)\n2N7000 is S-G-D: turn part 180 deg\nU6 TO-220 pins 1-3 = G D S, tab = D', 82.0, 35.3, layer=B_S, size=0.8, mirror=True, just=pcbnew.GR_TEXT_H_ALIGN_LEFT)
_t2.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_TOP); _t2.SetTextThickness(mmi(0.12))
# reference text positions (avoid silk overlaps)
REFPOS = {'C12': (3.6, 0), 'C13': (3.6, 0), 'C14': (0, 2.9), 'C15': (0, 2.9), 'C10': (3.6, 0), 'C11': (3.6, 0)}
for r_, (dx_, dy_) in REFPOS.items():
    ref_t = new_fps[r_].Reference(); x_, y_, _ = PLACE[r_]; ref_t.SetPosition(P(x_ + dx_, y_ + dy_)); ref_t.SetTextAngleDegrees(0)
for r_ in ('JP1','JP2','U6'): new_fps[r_].Reference().SetVisible(False)
board.FindFootprintByReference('C5').Reference().SetPosition(P(117.0, 63.0))

# ---------------------------------------------------------------- 4. router
G = 0.2; OX, OY = 37.0, 31.0; NX, NY = int(106 / G), int(70 / G)
EDGE = (40.0, 34.0, 141.0, 98.0)
CLR = 0.30
def cell(x, y): return int(round((x - OX) / G)), int(round((y - OY) / G))
def xy(i, j): return OX + i * G, OY + j * G

class Obst:
    """per-layer owner maps; owner = net code of the covering item (-1 = hard obstacle, -2 = several nets)"""
    def __init__(self): self.own = {F: {}, B: {}}
    def mark(self, layer, shape, net, infl):
        m = self.own[layer]
        if shape[0] == 'c':
            _, cx, cy, r = shape; R = r + infl
            for i in range(*[int(v) for v in (cell(cx - R, cy)[0] - 1, cell(cx + R, cy)[0] + 2)]):
                for j in range(cell(cx, cy - R)[1] - 1, cell(cx, cy + R)[1] + 2):
                    x, y = xy(i, j)
                    if (x - cx) ** 2 + (y - cy) ** 2 <= R * R: self._set(m, i, j, net)
        elif shape[0] == 'r':
            _, x0, y0, x1, y1 = shape
            for i in range(cell(x0 - infl, 0)[0] - 1, cell(x1 + infl, 0)[0] + 2):
                for j in range(cell(0, y0 - infl)[1] - 1, cell(0, y1 + infl)[1] + 2):
                    x, y = xy(i, j)
                    dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
                    if dx * dx + dy * dy <= infl * infl: self._set(m, i, j, net)
        elif shape[0] == 's':
            _, ax, ay, bx, by, hw = shape; R = hw + infl
            for i in range(cell(min(ax, bx) - R, 0)[0] - 1, cell(max(ax, bx) + R, 0)[0] + 2):
                for j in range(cell(0, min(ay, by) - R)[1] - 1, cell(0, max(ay, by) + R)[1] + 2):
                    x, y = xy(i, j)
                    vx, vy = bx - ax, by - ay; L2 = vx * vx + vy * vy
                    t = 0 if L2 == 0 else max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / L2))
                    if (x - ax - t * vx) ** 2 + (y - ay - t * vy) ** 2 <= R * R: self._set(m, i, j, net)
    @staticmethod
    def _set(m, i, j, net):
        k = (i, j); o = m.get(k)
        m[k] = net if o is None or o == net else (-1 if net == -1 or o == -1 else -2)

def collect_items():
    items = []   # (layer list, shape, net)
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            c = pad.GetPosition(); net = pad.GetNetCode()
            layers = [l for l in (F, B) if pad.IsOnLayer(l)]
            bb = pad.GetBoundingBox()
            x0, y0, x1, y1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
            if pad.GetShape() == pcbnew.PAD_SHAPE_CIRCLE: shp = ('c', mm(c.x), mm(c.y), max(x1 - x0, y1 - y0) / 2)
            else: shp = ('r', x0, y0, x1, y1)
            for l in layers: items.append((l, shp, net, ('pad', fp.GetReference(), pad.GetNumber())))
        # NPTH mounting holes etc are pads without net -> hard obstacle (net 0 handled below)
    for t in [x for x in _tracks if x not in _kill]:
        if t.GetClass() == 'PCB_VIA':
            c = t.GetPosition(); items.append((F, ('c', mm(c.x), mm(c.y), mm(t.GetWidth(F)) / 2), t.GetNetCode(), 'via')); items.append((B, ('c', mm(c.x), mm(c.y), mm(t.GetWidth(F)) / 2), t.GetNetCode(), 'via'))
        else:
            s, e = t.GetStart(), t.GetEnd()
            items.append((t.GetLayer(), ('s', mm(s.x), mm(s.y), mm(e.x), mm(e.y), mm(t.GetWidth()) / 2), t.GetNetCode(), 'trk'))
    for z in board.Zones():
        if z.GetIsRuleArea() and (z.GetDoNotAllowTracks() or z.GetDoNotAllowVias()):
            bb = z.GetBoundingBox()
            for l in (F, B): items.append((l, ('r', mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())), -1, 'keepout'))
    return items

def drawn_text_items():
    return []

class Router:
    def __init__(self):
        self.items = collect_items()
        self.new = []   # routed items, same tuple form
        self.nov = set()
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                c = pad.GetPosition(); ci, cj = cell(mm(c.x), mm(c.y))
                for di in range(-9, 10):
                    for dj in range(-9, 10):
                        if math.hypot(di, dj) * G <= 1.7: self.nov.add((ci + di, cj + dj))
    def build(self, net, w, via_d):
        infl_t = CLR + w / 2; infl_v = CLR + via_d / 2
        self.mt = Obst(); self.mv = Obst()
        for l, shp, n, _ in self.items + self.new:
            nn = -1 if n == 0 and False else n
            self.mt.mark(l, shp, nn, infl_t); self.mv.mark(l, shp, nn, infl_v)
        # board edge
        for m, infl in ((self.mt, infl_t + 0.3), (self.mv, infl_v + 0.3)):
            x0, y0, x1, y1 = EDGE
            for l in (F, B):
                m.mark(l, ('r', x0 - 5, y0 - 5, x1 + 5, y0), -1, infl); m.mark(l, ('r', x0 - 5, y1, x1 + 5, y1 + 5), -1, infl)
                m.mark(l, ('r', x0 - 5, y0 - 5, x0, y1 + 5), -1, infl); m.mark(l, ('r', x1, y0 - 5, x1 + 5, y1 + 5), -1, infl)
        self.net = net
    def free(self, m, l, i, j):
        if not (0 <= i < NX and 0 <= j < NY): return False
        o = m.own[l].get((i, j)); return o is None or o == self.net
    def route(self, sources, targets, via_cost=12.0):
        """Dijkstra/A* from any source cell-layer to any target cell-layer; returns list of (i,j,layer)"""
        tset = set(targets); tx = [(t[0], t[1]) for t in tset]
        def h(i, j):
            return min(math.hypot(i - a, j - b) for a, b in tx[:6]) * 0.0
        pq = []; cost = {}; prev = {}
        cnt = itertools.count()
        for s in sources:
            cost[s] = 0.0; heapq.heappush(pq, (0.0, next(cnt), s))
        while pq:
            c, _, cur = heapq.heappop(pq)
            if c > cost.get(cur, 1e18): continue
            if cur in tset:
                path = [cur]
                while path[-1] in prev: path.append(prev[path[-1]])
                return path[::-1]
            i, j, l = cur
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                ni, nj = i + di, j + dj
                if not self.free(self.mt, l, ni, nj): continue
                if di and dj and not (self.free(self.mt, l, i + di, j) and self.free(self.mt, l, i, j + dj)): continue
                step = 1.4142 if di and dj else 1.0
                if l == B: step *= 1.15      # prefer the top layer (the back is the ground plane)
                nc = c + step; nxt = (ni, nj, l)
                if nc < cost.get(nxt, 1e18):
                    cost[nxt] = nc; prev[nxt] = cur; heapq.heappush(pq, (nc, next(cnt), nxt))
            ol = B if l == F else F
            if (i, j) not in self.nov and self.free(self.mv, l, i, j) and self.free(self.mv, ol, i, j):
                nxt = (i, j, ol); nc = c + via_cost
                if nc < cost.get(nxt, 1e18):
                    cost[nxt] = nc; prev[nxt] = cur; heapq.heappush(pq, (nc, next(cnt), nxt))
        return None

PADC = {}
def pad_cells(pad):
    c = pad.GetPosition(); i, j = cell(mm(c.x), mm(c.y)); PADC[(i, j)] = (mm(c.x), mm(c.y))
    return [(i, j, l) for l in (F, B) if pad.IsOnLayer(l)]

R_ = Router()
NET_W = {'/VEXT': 0.6, '/VFUSE': 0.6, '/VIN': 0.6, '/VAMP': 0.6, '+5V': 0.6, '/+5V_REG': 0.6, '/5V_EXT': 0.6, '/PA_EN': 0.35, '/BIAS_TOP': 0.35, '/FET_G': 0.35, '/FET_D': 0.6}
SPUR = ('/FET_G', '/FET_D')
ROUTE_ORDER = ['/FET_D', '/FET_G', '/PA_EN', '/BIAS_TOP', '/VEXT', '/VFUSE', '/5V_EXT', '/+5V_REG', '/VAMP', '/VIN', '+5V']
unrouted = []
for nname in ROUTE_ORDER:
    net = get_net(nname); code = net.GetNetCode(); w = NET_W[nname]; vd = 0.8 if w > 0.4 else 0.6; vdr = 0.4 if w > 0.4 else 0.3
    pads = [p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNetCode() == code]
    if nname in SPUR:
        pads = sorted([q for q in pads if q.GetParentFootprint().GetReference() in ('U3', 'U6')], key=lambda q: q.GetParentFootprint().GetReference() != 'U3')
    # skip pads already joined by remaining copper (+5V: Zero pad 23 has no copper any more)
    R_.build(code, w, vd)
    tree = set(pad_cells(pads[0])); R_.tree_pads = {id(pads[0])}
    remaining = pads[1:]
    segs = []
    while remaining:
        best = None
        # connect the pad closest to the tree first
        def dist(p):
            c = p.GetPosition(); return min(math.hypot(mm(c.x) - xy(a, b)[0], mm(c.y) - xy(a, b)[1]) for a, b, _ in tree)
        remaining.sort(key=dist); p = remaining.pop(0)
        path = R_.route(pad_cells(p), tree)
        if path is None:
            unrouted.append((nname, p.GetParentAsString() if hasattr(p, 'GetParentAsString') else '', p.GetNumber())); print('UNROUTED', nname, p.GetParentFootprint().GetReference(), p.GetNumber()); continue
        for s_ in path: tree.add(s_)
        segs.append(path)
        # register routed copper as obstacle for later nets (and as own-net targets)
        for a, b in zip(path, path[1:]):
            (i0, j0, l0), (i1, j1, l1) = a, b
            x0, y0 = xy(i0, j0); x1, y1 = xy(i1, j1)
            if l0 == l1: R_.new.append((l0, ('s', x0, y0, x1, y1, w / 2), code, 'new'))
            else:
                R_.new.append((F, ('c', x0, y0, vd / 2), code, 'new')); R_.new.append((B, ('c', x0, y0, vd / 2), code, 'new'))
        R_.build(code, w, vd)   # rebuild with new copper (own net = free)
    # emit tracks
    net_item = net
    for path in segs:
        # collapse straight runs
        run = [path[0]]
        def emit(a, b, l):
            if a == b: return
            t = pcbnew.PCB_TRACK(board); t.SetStart(P(*a)); t.SetEnd(P(*b)); t.SetWidth(mmi(w)); t.SetLayer(l); t.SetNet(net_item); board.Add(t)
        i0, j0, l0 = path[0]; start = (i0, j0); dirv = None; cur_l = l0
        pts = [(PADC.get((i, j), xy(i, j)) if (k_ in (0, len(path) - 1)) else xy(i, j), l) for k_, (i, j, l) in enumerate(path)]
        k = 0
        while k < len(pts) - 1:
            (a, la), (b, lb) = pts[k], pts[k + 1]
            if la != lb:
                v = pcbnew.PCB_VIA(board); v.SetPosition(P(*a)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetDrill(mmi(vdr)); v.SetWidth(F, mmi(vd)) if False else v.SetWidth(mmi(vd)); v.SetNet(net_item); board.Add(v); k += 1; continue
            # extend along the same direction
            d = (round((b[0] - a[0]) / G), round((b[1] - a[1]) / G)); m = k + 1
            while m < len(pts) - 1 and pts[m + 1][1] == la and (round((pts[m + 1][0][0] - pts[m][0][0]) / G), round((pts[m + 1][0][1] - pts[m][0][1]) / G)) == d: m += 1
            # snap pad ends to pad centres exactly
            sa, sb = pts[k][0], pts[m][0]
            emit(sa, sb, la); k = m
    print('routed', nname, len(segs), 'connections')
print('unrouted:', unrouted)

# ---------------------------------------------------------------- 5. zones + save
filler = pcbnew.ZONE_FILLER(board); filler.Fill(board.Zones())
pcbnew.SaveBoard(DST, board)
print('saved', DST)
