WSPRAmp rev 1.3 — PCB fabrication package
========================================
Source board: git eaa8dc1 (branch rev-1.3, branched from rev-1.2 at 58f5c17).
Change from rev 1.2: copper pours only (GND thermal spokes 0.5 mm / gap 0.5 mm,
two extra solid RF grounds). Outline, drills, mask, paste and placement are
identical to rev 1.2 (silk differs only by the 'rev 1.3' text); see docs/REV1.3_THERMALS.md.
Generated with KiCad 10.0.8 kicad-cli (Gerber X2, mm, format 4.6, absolute;
Excellon metric, decimal zeros, PTH and NPTH separate). Silk has soldermask
subtracted so legend ink is kept off the pads.

Board
-----
- Outline: 101 x 64 mm (Edge.Cuts centre lines; 101.05 x 64.05 mm including
  the 0.05 mm outline stroke)
- 2 copper layers, 1.6 mm FR4, 1 oz copper
- Finish: HASL or ENIG (either is fine)
- Soldermask / silkscreen: any colour
- Holes: 123 plated through-holes (101 component + 22 vias) and 4 NPTH
  mounting holes (2.2 mm) in the corners
- Minimum track width: 0.30 mm
- Minimum clearance: 0.20 mm (default netclass)
- Minimum drill: 0.30 mm (one via; next size is 0.40 mm)

J1 is an edge-launch SMA connector. Its copper is 0.38 mm from the board
edge on purpose — that is how the connector sits on the outline. It is not
a routing error.

F.Paste and B.Paste are included but empty: this is a through-hole board
with no SMT paste.

This is a standard KiCad-named RS-274X / Excellon package that both DKRed
(Digi-Key) and PCBWay accept. They will usually auto-assign layers from
these names; if a tool asks you to map them, use the list below.

File list
---------
  WSPRAmp-layout-F_Cu.gbr          Front copper
  WSPRAmp-layout-B_Cu.gbr          Back copper
  WSPRAmp-layout-F_Mask.gbr        Front soldermask (positive = openings)
  WSPRAmp-layout-B_Mask.gbr        Back soldermask
  WSPRAmp-layout-F_Silkscreen.gbr  Front legend
  WSPRAmp-layout-B_Silkscreen.gbr  Back legend
  WSPRAmp-layout-F_Paste.gbr       Front paste (empty)
  WSPRAmp-layout-B_Paste.gbr       Back paste (empty)
  WSPRAmp-layout-Edge_Cuts.gbr     Board outline
  WSPRAmp-layout-job.gbrjob        Gerber job file
  WSPRAmp-layout-PTH.drl           Plated drills
  WSPRAmp-layout-NPTH.drl          Non-plated drills
  WSPRAmp-layout-PTH-drl_map.pdf   PTH drill map
  WSPRAmp-layout-NPTH-drl_map.pdf  NPTH drill map
  WSPRAmp-layout-drill.rpt         Drill tool report
  WSPRAmp-layout-bom.csv           Bill of materials (with MPNs)
  WSPRAmp-layout-pos.csv           Pick-and-place (both sides, mm)
  README_FAB.txt                   This file

Naming notes
------------
KiCad's default names (this zip, --no-protel-ext) look like
WSPRAmp-layout-F_Cu.gbr and WSPRAmp-layout-PTH.drl.

- DKRed's KiCad tutorial uses the same layer set and recognises names such
  as -F.Cu, -B.Cu, -F.Silkscreen, -B.Silkscreen, -F.Mask, -B.Mask,
  -Edge_Cuts, -PTH.drl and -NPTH.drl (dot or underscore). They also list
  older aliases (.pho, .gto/.gbo, .gts/.gbs, .gko, .drl). Upload this zip
  and assign any layer the builder does not pick automatically.
- PCBWay accepts Gerber X2 / RS-274X and Excellon, including .gbr / .drl
  and the older Protel extensions (.gtl, .gbl, .gts, .gbs, .gto, .gbo,
  .gml). This zip does not use Protel extensions. Their uploader maps
  KiCad names in the usual way.

Do not use the older folders pcbway_production/ or dkred-export/ — those
are rev 1.1.
