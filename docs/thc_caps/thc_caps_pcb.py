"""WSPRAmp rev 1.2: swap the seven SMD capacitors C9-C15 for through-hole parts (KiCad python / pcbnew).
   kicad python:  python thc_caps_pcb.py <in.kicad_pcb> <out.kicad_pcb>
Pad 1 of every capacitor stays exactly where it was, so the existing copper still lands on it; pad 2 (GND) sits
on the ground pours.  Only the spur tracks to the old C13/C14/C15 chip pads are removed and re-run to the new positions."""
import sys, pcbnew
from pcbnew import FromMM as mmi, ToMM as mm, VECTOR2I
SRC, DST = sys.argv[1:3]
FPBASE = r'C:\Program Files\KiCad\10.0\share\kicad\footprints'
P = lambda x, y: VECTOR2I(mmi(x), mmi(y))
IO = pcbnew.PCB_IO_KICAD_SEXPR()
b = pcbnew.LoadBoard(SRC)
FP100 = ('Capacitor_THT', 'C_Disc_D3.8mm_W2.6mm_P2.50mm')
FP10 = ('Capacitor_THT', 'C_Disc_D5.1mm_W3.2mm_P5.00mm')
MP100 = 'KEMET C315C104K5R5TA (X7R 100 nF 50 V, radial, 2.54 mm lead pitch)'
MP10 = 'KEMET C322C106K3R5TA (X7R 10 uF 25 V, radial, 5.08 mm lead pitch)'
# ref: (footprint, value, MPN, pad-1 x, pad-1 y, rotation)
NEW = {'C9': (FP100, '100nF', MP100, 104.55, 88.5, 0), 'C10': (FP10, '10uF 25V', MP10, 125.03, 91.0, 0),
       'C11': (FP100, '100nF', MP100, 125.55, 94.5, 0), 'C12': (FP10, '10uF 25V', MP10, 48.52, 88.0, 0),
       'C13': (FP100, '100nF', MP100, 49.05, 91.6, 0), 'C14': (FP10, '10uF 25V', MP10, 58.0, 95.2, 180),
       'C15': (FP100, '100nF', MP100, 58.0, 91.5, 180)}
REFXY = {'C9': (105.8, 86.4), 'C10': (132.6, 91.0), 'C11': (126.8, 96.8), 'C12': (50.8, 85.3), 'C13': (46.6, 91.6),
         'C14': (50.8, 95.2), 'C15': (62.4, 92.0)}
LOADED = {r_: IO.FootprintLoad(FPBASE + '\\' + v_[0][0] + '.pretty', v_[0][1], False, None) for r_, v_ in NEW.items()}
close = lambda p, q: abs(p[0] - q[0]) < 0.03 and abs(p[1] - q[1]) < 0.03
def seg(t): return (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
vamp = b.FindNet('/VAMP')
KEEP = []   # removed objects stay alive: freeing them under the board's caches crashes pcbnew
for ref, (fpid, val, mpn, x, y, rot) in NEW.items():
    old = b.FindFootprintByReference(ref)
    fp = LOADED[ref]
    fp.SetFPID(pcbnew.LIB_ID(*fpid)); fp.SetReference(ref); fp.SetValue(val)
    fp.SetField('Description', old.GetFieldsText().get('Description', ''))
    fp.SetField('MPN', mpn)
    for nm in ('Datasheet', 'Description', 'MPN', 'KiLib_Generator'):
        try: fp.GetField(nm).SetVisible(False)
        except Exception: pass
    fp.Value().SetVisible(False)
    fp.SetPath(old.GetPath())
    fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
    for pad in fp.Pads():
        op = old.FindPadByNumber(pad.GetNumber()); pad.SetNet(op.GetNet())
    fp.Reference().SetTextSize(VECTOR2I(mmi(0.9), mmi(0.9))); fp.Reference().SetTextThickness(mmi(0.15))
    fp.Reference().SetTextAngleDegrees(0); fp.Reference().SetPosition(P(*REFXY[ref]))
    KEEP.append(old); b.Remove(old); b.Add(fp)
# --- remove only the old VAMP spur tracks that ran to the C14/C15 chip pads
SPUR = [((59.8, 92.6), (58.0, 94.47)), ((58.0, 94.47), (55.4, 94.4)), ((55.4, 94.4), (55.0, 93.95)),   # VAMP spurs to the old C14/C15 chip pads
        ((48.6, 90.6), (49.05, 91.0))]                                                                  # +5V spur to the old C13 chip pad
n = 0
for t in list(b.GetTracks()):
    if t.Type() != pcbnew.PCB_TRACE_T: continue
    s, e = seg(t)
    if any((close(s, a) and close(e, c)) or (close(s, c) and close(e, a)) for a, c in SPUR): KEEP.append(t); b.Remove(t); n += 1
print('removed spur tracks', n)
# --- re-run the spurs to the new pad-1 positions
def trk(a, c, net, w=0.6, layer=pcbnew.F_Cu):
    t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(mmi(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
trk((59.8, 92.6), (59.8, 95.2), vamp); trk((59.8, 95.2), (58.0, 95.2), vamp)   # VAMP -> C14 pad 1
trk((58.0, 91.5), (59.8, 91.5), vamp)                                                  # VAMP -> C15 pad 1
trk((48.6, 90.6), (49.05, 91.6), b.FindNet('+5V'))                                      # +5V -> C13 pad 1
Z = b.Zones()
filler = pcbnew.ZONE_FILLER(b); filler.Fill(Z)
pcbnew.SaveBoard(DST, b); print('saved', DST)
