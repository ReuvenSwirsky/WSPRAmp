/* =====================================================================
   WSPRAmp rev 1.2 - parametric 3D-printable enclosure
   ---------------------------------------------------------------------
   Board data taken from WSPRAmp-layout.kicad_pcb @ c65781f (rev 1.2):
     board 101 x 64 mm, 1.6 mm FR4, PCB x 40..141, y 34..98 (KiCad coords)
     mounting holes H1..H4 (2.2 mm NPTH, M2) at (43.5,37.5) (137.5,37.5)
                                              (43.5,94.5) (137.5,94.5)
     J1 edge-launch SMA at (138.619, 53), barrel points +x (right)
     RZ1 Pico/RP2350-Zero: USB-C faces -x (left) at PCB y = 72.84
     J2 GPS header (44..54, 43), GPS reserve area (41..58, 41..60)
     J3 external power header (131, 81.5..84)
   All "PCB" coordinates below are KiCad coordinates (x right, y DOWN);
   the model converts them with pt(x,y) = [x,-y], so looking at the case
   from above you see the board exactly as in KiCad's front view
   (top edge of the board = +Y side = "top" wall).

   Two printed parts, no supports needed:
     base : floor + 4 board standoffs + walls + 4 lid screw ears
            (print floor-down)
     lid  : top plate + skirt + 4 ears + RV1 / BOOT / RESET access tubes
            (print upside down: engraved callsign face on the bed)
   The lid sits on a lap joint (inner lip on the base) and is held by four
   M3 screws in the corner ears (no screws touch the board).

   Render / export:
     openscad -D 'part="base"'      -o base.stl      wspramp_case.scad
     openscad -D 'part="lid_print"' -o lid.stl       wspramp_case.scad
     openscad -D 'part="plate"'     -o plate.3mf     wspramp_case.scad
     part = base | lid | lid_print | plate | assembly | open | lid_top
   ===================================================================== */

part = "assembly";        // see list above
$fn  = 48;

/* [Callsign] */
callsign       = "N2GF";             // engraved in the lid top
callsign_size  = 15;                 // mm, cap height
callsign_font  = "Liberation Sans:style=Bold";
callsign_pos   = [112, 70];          // PCB coords of the text centre
engrave_depth  = 0.8;                // lid_t is 2.4 mm
callsign_inlay = true;               // export a separate inlay part (AMS: second colour)

/* [Board - from the PCB file] */
board_x0 = 40;  board_x1 = 141;      // PCB x extent
board_y0 = 34;  board_y1 = 98;       // PCB y extent
board_t  = 1.6;
mount_holes = [[43.5,37.5],[137.5,37.5],[43.5,94.5],[137.5,94.5]];

/* [Shell] */
wall        = 2.2;     // side walls
floor_t     = 2.0;     // base floor
lid_t       = 2.4;     // lid top plate
clear_side  = 0.6;     // board-to-wall gap: left, top, bottom (print tolerance)
clear_right = 1.7;     // right gap: J1 flange front face is at x=142.37 (STEP model) -> wall 0.3 mm behind it
corner_r    = 1.0;     // inner cavity corner radius
split_z     = 23;      // height of the base/lid joint above the case bottom
lip_h       = 3;       // lap-joint lip height
lip_w       = 1.0;     // lip thickness (inner half of the wall)
lip_tol     = 0.2;     // lid groove clearance

/* [Board mounting] */
standoff_h   = 4.0;    // clearance under the board for solder tails / clipped leads
standoff_od  = 5.6;
use_inserts  = false;  // false: M2 screw self-taps (pilot 1.7); true: M2 heat-set insert (3.2 hole)
m2_pilot_d   = 1.7;
m2_insert_d  = 3.2;
m2_pilot_depth = 5.0;

/* [Height budget - measured from the board BOTTOM] */
max_part_h   = 20.5;   // tallest part: U6 TO-220 (optional IRL510) 20.4 mm; set 18.6 if U6 is not fitted
top_margin   = 7.5;    // air between the tallest part and the lid underside (5 mm extra room)

/* [Lid screws: M3 in corner ears] */
ear_r        = 4.6;
ear_off      = 1.4;    // ear centre offset outward from the outer corner (keeps the ear out of the cavity)
m3_pilot_d   = 2.6;    // self-tapping M3 in the base ear (use_lid_inserts=false)
use_lid_inserts = false; // true: M3 heat-set insert (4.2 hole) in the base ears
m3_insert_d  = 4.2;
m3_clear_d   = 3.4;
m3_head_d    = 6.4;    // counterbore for pan/cheese head
m3_head_depth= 3.0;
m3_pilot_depth = 12;

/* [J1 antenna SMA (on-board edge-launch)] */
j1_pcb       = [138.619, 53];
j1_axis_above_board_bottom = 2.245;  // centre line, from the SMA STEP model (0.7 mm above the board top)
j1_hole_d    = 7.0;                  // 1/4-36 thread = 6.35 mm
j1_recess_d  = 12;                   // outside pocket so the cable nut can reach the thread
j1_recess_depth = 1.0;               // thread is x=143.65..147.7; wall outer face would be 144.9 -> 143.9

/* [USB-C opening to the Pico] */
usb_on       = true;
usb_pcb_y    = 72.84;
usb_axis_above_board_bottom = 8.2;   // USB-C centre line (model: 6.6..9.84)
usb_w        = 15;
usb_h        = 9;

/* [Cable grommet in the base/lid split] */
// Keystone 739 rubber grommet (Buna-N): ID 6.4 mm (.250), mounting hole 9.5 mm (.375),
// panel 1.57 mm (.062), OD 14.3 mm (.562), height 6.4 mm (.250). Keystone catalog M65, "Rubber grommets".
// Half the hole is in the base wall and half in the lid skirt, centred on the joint, so a cable with its
// plug already fitted is laid in before the lid goes on. The wall is thinned to grommet_panel_t around it
// and the lap joint is replaced by a plain butt joint across the grommet band.
grommet_on     = true;
grommet_hole_d = 9.5;                // datasheet mounting hole (.375 in)
grommet_panel_t= 1.57;               // datasheet panel thickness (.062 in) = groove width
grommet_od     = 14.3;               // datasheet flange OD; sets the thinned pad size
grommet_wall   = "right";            // left | right | top | bottom
grommet_pos    = 82.75;              // PCB coord along that wall (y for left/right, x for top/bottom); J3 centre y

/* [GPS bulkhead SMA (pigtail from the GPS module u.FL)] */
// Female SMA bulkhead jack, rear mount: Amphenol RF 901-10850 (SMA rear-mount bulkhead jack, 1/4-36 UNS-2A,
// 8 mm hex nut). Recommended panel hole 6.5 mm (.256) with one D-flat 5.85 mm (.230); max panel 3.8 mm (.150).
// The 2.2 mm wall is inside that limit, so no thinning is needed here.
gps_sma_on   = true;
gps_sma_wall = "top";
gps_sma_pos  = 57;                   // PCB x (nut stays 1.6 mm clear of U6, wall-to-J2 depth 8.1 mm)
gps_sma_z_above_board_top = 7.5;
gps_sma_d    = 6.5;                  // datasheet hole
gps_sma_flat = 5.85;                 // datasheet D-flat (flat to opposite edge), flat at the bottom
gps_sma_dflat= true;
gps_sma_max_panel = 3.8;             // datasheet; local wall is thinned if `wall` exceeds this

/* [USB-C slot plug (separate part, for the sealed outdoor build)] */
// Friction fit by default: crush ribs give a snug press fit that survives printer tolerance;
// remove with a fingernail or a small screwdriver in the pry notch. Glue is optional.
plug_clear    = 0.15;   // body-to-slot clearance per side
plug_flange   = 1.25;   // flange overhang all round
plug_flange_t = 1.0;    // flange thickness
plug_ribs     = true;   // crush ribs on the body
plug_rib_d    = 0.8;    // rib diameter
plug_rib_interf = 0.2;  // how far each rib stands proud of the slot wall (crushed on insertion)
plug_grooves  = false;  // optional glue grooves around the body
plug_notch    = true;   // pry notch in the flange edge

/* [Printing helpers] */
teardrop       = false;              // true: 45-degree teardrop tops on round wall holes (default: truly round)
hole_tol       = 0.15;               // added to every datasheet hole diameter for FDM shrinkage

/* [Lid access holes] */
rv1_access     = false;              // off by default (Robert): no RV1 hole or tube in the lid
rv1_pcb        = [83.5, 90.5];       // RV1 centre (pads 81..86 x 88..93)
rv1_hole_d     = 4.0;
rv1_tube_od    = 7.0;
rv1_top_above_board_bottom = 7.0;    // RV1 body top (est.)
rv1_tube_gap   = 3.0;                // tube end stops this far above the trimmer
boot_access    = false;              // off by default (Robert): no BOOT/RESET pinholes or tubes
boot_pcb       = [[57.5,68.3],[57.5,77.3]];   // the two Pico buttons (BOOT / RESET), model data
boot_hole_d    = 3.0;
boot_tube_od   = 6.4;
boot_top_above_board_bottom = 9.1;
boot_tube_gap  = 3.0;

/* [Ventilation slots in the lid (optional)] */
vents_on     = false;   // off by default: solid lid for outdoor use
vent_w       = 1.8;
vent_pitch   = 3.8;
vents_pa     = [60, 38, 76, 60];     // x0,y0,x1,y1 PCB: over U3/U6 (PA), slots run along y
vents_reg    = [108, 84, 124, 96];   // over U5 + F1 (regulator/PTC)

/* [Preview] */
show_board_proxy = true;

// ====================== derived geometry ===========================
function pt(x,y) = [x,-y];

cav_x0 = board_x0 - clear_side;
cav_x1 = board_x1 + clear_right;
cav_y0 = board_y0 - clear_side;       // PCB y (top)
cav_y1 = board_y1 + clear_side;       // PCB y (bottom)
out_x0 = cav_x0 - wall;  out_x1 = cav_x1 + wall;
out_y0 = cav_y0 - wall;  out_y1 = cav_y1 + wall;

zb     = floor_t + standoff_h;        // board bottom
zt     = zb + board_t;                // board top
z_in   = zb + max_part_h + top_margin;// lid underside
z_top  = z_in + lid_t;                // case top

ccx = (out_x0+out_x1)/2;  ccy = -(out_y0+out_y1)/2;   // case centre (scad coords)

echo("FIT", ccx, ccy, zb, zt, z_in, z_top, split_z);
echo("CASE outer X/Y/Z mm", out_x1-out_x0, out_y1-out_y0, z_top);
echo("CAVITY X/Y mm", cav_x1-cav_x0, cav_y1-cav_y0, "board bottom z", zb, "board top z", zt);
echo("GROMMET", grommet_on, grommet_wall, grommet_pos, split_z, grommet_hole_d, grommet_panel_t);
echo("lid underside z", z_in, "split z", split_z, "lid skirt h", z_top-split_z);

// ---------- 2D shapes in scad coords (y flipped) -------------------
module cav2d()   { translate([cav_x0+corner_r, -cav_y1+corner_r]) offset(r=corner_r)
                     square([cav_x1-cav_x0-2*corner_r, cav_y1-cav_y0-2*corner_r]); }
module outer2d() { offset(r=wall) cav2d(); }
function ear_centre(sx,sy) = [ (sx<0 ? out_x0 : out_x1) + sx*ear_off,
                               (sy<0 ? -out_y1 : -out_y0) + sy*ear_off ];
module ears2d() {
    for (sx=[-1,1], sy=[-1,1]) {
        c = ear_centre(sx,sy);
        hull() {
            translate(c) circle(r=ear_r, $fn=40);
            translate([c[0]-sx*ear_r, c[1]-sy*ear_r]) square(1, center=true);
        }
    }
}
// band of wall around the grommet where the lap joint becomes a butt joint
module grommet_band2d() {
    h = grommet_od/2 + 1.5;
    if (grommet_on) {
        if (grommet_wall=="right")  translate([cav_x1-3, -grommet_pos-h]) square([wall+6, 2*h]);
        if (grommet_wall=="left")   translate([cav_x0-wall-3, -grommet_pos-h]) square([wall+6, 2*h]);
        if (grommet_wall=="top")    translate([grommet_pos-h, -cav_y0-3]) square([2*h, wall+6]);
        if (grommet_wall=="bottom") translate([grommet_pos-h, -cav_y1-wall-3]) square([2*h, wall+6]);
    }
}
module lip2d()    { difference() { offset(delta=lip_w) cav2d(); cav2d(); grommet_band2d(); } }
module groove2d() { difference() { offset(delta=lip_w+lip_tol) cav2d(); cav2d(); grommet_band2d(); } }
// grommet cut, shared by base and lid: round hole centred on the joint + inside pad thinning the wall
module grommet_cut() {
    if (grommet_on) {
        wall_cut(grommet_wall, grommet_pos, split_z) hole_round(grommet_hole_d);
        t = wall - grommet_panel_t;          // material removed from the inside face
        p = grommet_od + 1.5;                // pad square, a bit larger than the flange
        if (t > 0) {
            if (grommet_wall=="right")  translate([cav_x1-1, -grommet_pos-p/2, split_z-p/2]) cube([1+t, p, p]);
            if (grommet_wall=="left")   translate([cav_x0-t, -grommet_pos-p/2, split_z-p/2]) cube([1+t, p, p]);
            if (grommet_wall=="top")    translate([grommet_pos-p/2, -cav_y0-1, split_z-p/2]) cube([p, 1+t, p]);
            if (grommet_wall=="bottom") translate([grommet_pos-p/2, -cav_y1-t, split_z-p/2]) cube([p, 1+t, p]);
        }
    }
}

// ---------- wall hole cutters ---------------------------------------
// 2D hole shapes in the (u = along wall, v = height) plane
module hole_round(d0) {
    d = d0 + hole_tol;
    circle(d=d, $fn=96);
    if (teardrop)
        polygon([[-d/2*cos(45), d/2*sin(45)], [0, d/2/sin(45)], [d/2*cos(45), d/2*sin(45)]]);
}
// rounded opening with 45-degree chamfered top (prints without bridging a wide span)
module hole_usb(w,h) {
    c = 3;   // chamfer size
    offset(r=1, $fn=16) polygon([[-w/2+1,-h/2+1],[w/2-1,-h/2+1],[w/2-1,h/2-1-c],
                                 [w/2-1-c,h/2-1],[-w/2+1+c,h/2-1],[-w/2+1,h/2-1-c]]);
}

// place children (2D, extruded through the wall) at position `along` (PCB coord) and height z
module wall_cut(wall_name, along, z) {
    ext = wall + lip_w + 3;
    if (wall_name=="right")
        translate([cav_x1-1.5, -along, z]) rotate([90,0,90]) linear_extrude(ext) children();
    else if (wall_name=="left")
        translate([cav_x0-wall-1.5, -along, z]) rotate([90,0,90]) linear_extrude(ext) children();
    else if (wall_name=="top")      // PCB y = small = +Y in scad
        translate([along, -out_y0+1.5, z]) rotate([90,0,0]) linear_extrude(ext) children();
    else if (wall_name=="bottom")
        translate([along, -cav_y1+1.5, z]) rotate([90,0,0]) linear_extrude(ext) children();
}

// ---------- screws / standoffs --------------------------------------
module standoffs() {
    for (h = mount_holes)
        translate([h[0], -h[1], floor_t-0.01]) cylinder(d=standoff_od, h=standoff_h+0.01, $fn=40);
}
module standoff_holes() {
    for (h = mount_holes)
        translate([h[0], -h[1], zb - (use_inserts ? 4 : m2_pilot_depth)])
            cylinder(d = use_inserts ? m2_insert_d : m2_pilot_d, h=10, $fn=32);
}

// ============================ BASE ===================================
module base() {
    difference() {
        union() {
            difference() {
                union() {
                    linear_extrude(split_z) outer2d();
                    linear_extrude(split_z) ears2d();
                }
                translate([0,0,floor_t]) linear_extrude(split_z) cav2d();   // cavity
            }
            translate([0,0,split_z-0.01]) linear_extrude(lip_h+0.01) lip2d();
            standoffs();
        }
        standoff_holes();
        // M3 pilot holes in ears
        for (sx=[-1,1], sy=[-1,1]) {
            c = ear_centre(sx,sy);
            translate([c[0],c[1],split_z-m3_pilot_depth])
                cylinder(d = use_lid_inserts ? m3_insert_d : m3_pilot_d, h=m3_pilot_depth+1, $fn=32);
        }
        // J1 antenna SMA
        wall_cut("right", j1_pcb[1], zb + j1_axis_above_board_bottom) hole_round(j1_hole_d);
        // shallow pocket on the outside of the J1 wall: exposes >= 3.8 mm of the SMA thread
        translate([cav_x1 + wall - j1_recess_depth, -j1_pcb[1], zb + j1_axis_above_board_bottom])
            rotate([0,90,0]) cylinder(d=j1_recess_d, h=j1_recess_depth+1, $fn=64);
        // USB-C
        if (usb_on) wall_cut("left", usb_pcb_y, zb + usb_axis_above_board_bottom) hole_usb(usb_w + hole_tol, usb_h + hole_tol);
        // grommet: lower half-hole + thinned pad (the lid has the upper half)
        grommet_cut();
        // GPS bulkhead SMA
        if (gps_sma_on) wall_cut(gps_sma_wall, gps_sma_pos, zt + gps_sma_z_above_board_top)
            if (gps_sma_dflat) sma_d_hole(gps_sma_d, gps_sma_flat); else hole_round(gps_sma_d);
        // local thinning for the jack's maximum panel thickness (inactive while wall <= gps_sma_max_panel)
        if (gps_sma_on && wall > gps_sma_max_panel && gps_sma_wall=="top")
            translate([gps_sma_pos-7, -cav_y0-1, zt + gps_sma_z_above_board_top-7]) cube([14, 1+wall-gps_sma_max_panel, 14]);
    }
}
// round 1/4-36 hole with a single flat on the bottom (anti-rotation D)
module sma_d_hole(d0, flat0) {
    d = d0 + hole_tol; flat = flat0 + hole_tol;
    // flat-to-opposite-side distance is `flat` (e.g. 5.9 of a 6.5 circle)
    intersection() {
        hole_round(d0);
        translate([-d, d/2 - flat]) square([2*d, 3*d]);
    }
}

// ======================== CALLSIGN INLAY ==============================
// identical 2D text and depth to the engraving pocket in lid(): fills it exactly, flush with the lid top
module callsign2d() { text(callsign, size=callsign_size, font=callsign_font, halign="center", valign="center"); }
module callsign_inlay_solid() {
    translate([callsign_pos[0], -callsign_pos[1], z_top-engrave_depth]) linear_extrude(engrave_depth) callsign2d();
}

// ============================ USB PLUG ================================
// local frame: flange on z=0..plug_flange_t (prints flat on it), body z up to plug_flange_t+wall.
// u = along the wall, v = height; same 2D frame as the slot cut.
function usb_slot_w() = usb_w + hole_tol;
function usb_slot_h() = usb_h + hole_tol;
module usb_plug() {
    W = usb_slot_w(); H = usb_slot_h(); D = wall;         // body length = wall thickness: flush with the inside face
    rib_off = plug_clear + plug_rib_interf - plug_rib_d/2; // rib centre position outside the body face
    difference() {
        union() {
            // flange
            linear_extrude(plug_flange_t) offset(r=plug_flange, $fn=24) hole_usb(W, H);
            // body
            translate([0,0,plug_flange_t-0.01]) linear_extrude(D+0.01) offset(delta=-plug_clear) hole_usb(W, H);
            // crush ribs (2 per long side, 1 per short side), 0.4 mm lead-in taper at the tip
            if (plug_ribs) {
                ribs = [[-W/4, -H/2-rib_off+plug_clear], [W/4, -H/2-rib_off+plug_clear],
                        [-W/2-rib_off+plug_clear, -1], [W/2+rib_off-plug_clear, -1]];
                for (r = ribs) translate([r[0], r[1], plug_flange_t-0.01]) {
                    cylinder(d=plug_rib_d, h=D-0.4, $fn=16);
                    translate([0,0,D-0.41]) cylinder(d1=plug_rib_d, d2=0.2, h=0.4, $fn=16);
                }
                // top ribs on the chamfer-free top flat
                for (x = [-W/8, W/8]) translate([x, H/2+rib_off-plug_clear, plug_flange_t-0.01]) {
                    cylinder(d=plug_rib_d, h=D-0.4, $fn=16);
                    translate([0,0,D-0.41]) cylinder(d1=plug_rib_d, d2=0.2, h=0.4, $fn=16);
                }
            }
        }
        if (plug_grooves) for (z = [plug_flange_t+0.6, plug_flange_t+1.4])
            translate([0,0,z]) linear_extrude(0.4) difference() {
                offset(delta=1) hole_usb(W, H); offset(delta=-plug_clear-0.3) hole_usb(W, H); }
        // pry notch: 3 mm wide, cut 0.5 mm into the flange from its wall-facing (upper) side at the bottom edge
        if (plug_notch) translate([-1.5, -H/2-plug_flange-1, plug_flange_t-0.5]) cube([3, plug_flange+1.2, 1]);
    }
}
// plug as installed in the left-wall slot (flange on the outside face)
module usb_plug_installed() {
    translate([cav_x0-wall-plug_flange_t, -usb_pcb_y, zb + usb_axis_above_board_bottom])
        rotate([90,0,90]) usb_plug();
}

// ============================= LID ===================================
module tube(pcb, od, id, bottom_z) {
    translate([pcb[0], -pcb[1], bottom_z]) cylinder(d=od, h=z_in-bottom_z+0.02, $fn=40);
}
module vent_slots(r) {
    // slots run along PCB y; fill region r = [x0,y0,x1,y1]
    n = floor((r[2]-r[0]-vent_w)/vent_pitch)+1;
    for (i=[0:n-1])
        translate([r[0]+vent_w/2+i*vent_pitch, -(r[1]+r[3])/2, z_in-0.5])
            linear_extrude(lid_t+1) offset(r=vent_w/2, $fn=16)
                square([0.001, r[3]-r[1]-vent_w], center=true);
}
module lid() {
    difference() {
        union() {
            difference() {
                // skirt + top plate + ears
                translate([0,0,split_z]) linear_extrude(z_top-split_z) union(){ outer2d(); ears2d(); }
                // interior under the lid, with groove for the base lip
                translate([0,0,split_z-0.01]) linear_extrude(z_in-split_z+0.01) cav2d();
                translate([0,0,split_z-0.01]) linear_extrude(lip_h+0.4) union(){ cav2d(); groove2d(); }
            }
            // hanging access tubes (added after the interior cut so they stay attached to the plate)
            if (rv1_access)
                tube(rv1_pcb, rv1_tube_od, rv1_hole_d, zb + rv1_top_above_board_bottom + rv1_tube_gap);
            if (boot_access) for (b = boot_pcb)
                tube(b, boot_tube_od, boot_hole_d, zb + boot_top_above_board_bottom + boot_tube_gap);
        }
        // screw holes
        for (sx=[-1,1], sy=[-1,1]) {
            c = ear_centre(sx,sy);
            translate([c[0],c[1],split_z-1]) cylinder(d=m3_clear_d, h=z_top-split_z+2, $fn=32);
            translate([c[0],c[1],z_top-m3_head_depth]) cylinder(d=m3_head_d, h=m3_head_depth+1, $fn=32);
        }
        // access holes through tubes + plate
        if (rv1_access) translate([rv1_pcb[0], -rv1_pcb[1], zb]) cylinder(d=rv1_hole_d, h=z_top, $fn=32);
        if (boot_access) for (b = boot_pcb) translate([b[0], -b[1], zb]) cylinder(d=boot_hole_d, h=z_top, $fn=32);
        // vents
        if (vents_on) { vent_slots(vents_pa); vent_slots(vents_reg); }
        // grommet: upper half-hole + thinned pad
        grommet_cut();
        // engraved callsign (reads correctly from above)
        translate([callsign_pos[0], -callsign_pos[1], z_top-engrave_depth])
            linear_extrude(engrave_depth+0.01) callsign2d();
    }
}

// ===================== board proxy (preview only) ====================
// [x0,y0,x1,y1,top above board bottom, name]  heights from the KiCad 3D export
// (toroids, F1 and RV1 estimated: their 3D models are not exported)
parts_proxy = [
    [63.25,37.75,73.75,42.5,20.4,"U6"],
    [112.25,85,122.75,94,18.1,"U5"],
    [85.25,35.5,95.75,40.5,12.2,"C2"],
    [61.5,50.25,66.5,60.75,12.2,"C1"],
    [78.25,56,88.75,61.25,12.2,"C7"],
    [90.5,57.25,95.5,67.75,12.2,"C4"],
    [109.5,57.25,114.5,67.75,12.2,"C5"],
    [128.5,57.25,133.5,67.75,12.2,"C6"],
    [96.5,65.25,101.5,75.75,12.2,"C3"],
    [101,79.5,106,83.5,11.5,"D3"],
    [88.25,83,92.5,85.75,11.1,"R4"],
    [42.5,41.5,55.5,44.5,10.1,"J2"],
    [129.5,80,132.5,85.5,10.1,"J3"],
    [90,93.25,98,96,10.1,"JP1"],
    [99,93.25,104.5,96,10.1,"JP2"],
    [40.25,63.75,65.25,82,9.8,"RZ1"],
    [108,80,112.5,83,9,"D1"],
    [107,93,111.5,96,9,"D2"],
    [68.25,51.5,73.25,55.5,8.9,"U3"],
    [95,84.25,101.5,90.75,7.9,"C8"],
    [48.25,86.25,54,93,6.8,"C13,C12"],
    [124.75,89.25,130.5,96,6.8,"C11,C10"],
    [52.75,90,58.75,97,6.8,"C14,C15"],
    [137,49,148.75,57,6.2,"J1"],
    [60.5,85.75,76.75,90.25,6.2,"L1"],
    [103.75,87,107.75,90,5.5,"C9"],
    [67.25,58.5,70.75,72.25,4.8,"R1"],
    [84.25,62,87.75,75.75,4.8,"R3"],
    [77.9,44,89.4,53.7,14,"LP1,LS1"],
    [96.9,50.5,108.4,55.5,14,"L2"],
    [115.9,50.5,127.4,55.5,14,"L3"],
    [114.6,79.95,126.3,83.05,18.5,"F1"],
    [80.25,87.25,86.75,93.75,7,"RV1"],
];

module board_proxy() {
    color("seagreen") difference() {
        translate([board_x0,-board_y1,zb]) cube([board_x1-board_x0, board_y1-board_y0, board_t]);
        for (h = mount_holes) translate([h[0],-h[1],zb-1]) cylinder(d=2.2,h=board_t+2,$fn=24);
    }
    color("goldenrod") for (b = parts_proxy) if (b[5] != "J1")
        translate([b[0], -b[3], zt]) cube([b[2]-b[0], b[3]-b[1], b[4]-board_t]);
    // J1 edge-launch SMA from its STEP model: 7.93 mm flange, 6.35 mm threaded barrel, axis 0.7 mm above the board
    ja = zb + j1_axis_above_board_bottom;
    color("gold") {
        translate([140.5, -j1_pcb[1]-3.965, ja-3.965]) cube([142.37-140.5, 7.93, 7.93]);
        translate([142.37, -j1_pcb[1], ja]) rotate([0,90,0]) cylinder(d=6.35, h=147.7-142.37, $fn=40);
        translate([147.6, -j1_pcb[1], ja]) rotate([0,90,0]) cylinder(d=5.4, h=148.73-147.6, $fn=32);
    }
}

// ============================ dispatch ===============================
module center() { translate([-ccx,-ccy,0]) children(); }
module lid_flipped() { translate([0,ccy*0,z_top]) rotate([180,0,0]) lid(); }

if (part=="base")            center() base();
else if (part=="lid")        center() lid();
else if (part=="lid_print")  translate([-ccx, ccy, z_top]) rotate([180,0,0]) lid();
else if (part=="plate") {
    d = out_y1-out_y0 + 2*(ear_r+ear_off) + 6;   // centre spacing: both parts side by side with a 6 mm gap
    translate([0,-d/2,0]) center() base();
    translate([0, d/2,0]) translate([-ccx, ccy, z_top]) rotate([180,0,0]) lid();
    translate([(out_x1-out_x0)/2 + 2*(ear_r+ear_off) + 12, 0, 0]) usb_plug();
}
else if (part=="usb_plug")           usb_plug();
else if (part=="callsign_inlay")     { if (callsign_inlay) translate([-ccx, ccy, z_top]) rotate([180,0,0]) callsign_inlay_solid(); }
else if (part=="lid_two_color")      center() { color("lightgray") lid(); color("orangered") callsign_inlay_solid(); }
else if (part=="usb_plug_installed") center() usb_plug_installed();
else if (part=="usb_plug_view")      center() { color("lightgray") base(); if (show_board_proxy) board_proxy();
                                               color("tomato") usb_plug_installed(); }
else if (part=="open")       center() { color("lightgray") base(); if (show_board_proxy) board_proxy(); }
else if (part=="lid_top")    center() { color("lightgray") lid();
                                        color("dimgray") translate([callsign_pos[0], -callsign_pos[1], z_top-engrave_depth+0.02])
                                            linear_extrude(0.05) text(callsign, size=callsign_size, font=callsign_font, halign="center", valign="center"); }
else if (part=="exploded")   center() { color("lightgray") base(); if (show_board_proxy) board_proxy();
                                        color("silver") translate([0,0,28]) lid(); }
else                         center() { color("lightgray") base(); color("silver") lid();
                                        if (show_board_proxy) board_proxy(); }
