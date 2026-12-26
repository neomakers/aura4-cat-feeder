import math
import os
import json
import struct
import base64
import zlib
import FreeCAD
import Part
from FreeCAD import Vector

# =============================================================================
# AURA-4 — Architectural Fluted Semi-Canopy Variable 4-Bowl Cat Feeder
#   Design Lineage: Dieter Rams (Braun) x Verner Panton (Panthella) x Gantri
#   - 100% UNIFORM module envelope: ~186.3 x 196.3 x 204.0 mm (fits 200x220 bed!)
#   - Signature 2-Zone Detachable Outer Lampshade (lifts straight off vertically):
#       * Lower fluted barrel (Z=12..78.4 mm, 56 soft rounded vertical micro-flutes)
#       * Hairline architectural reveal groove at Z=78.4 mm
#       * Smooth silky matte vaulted semi-canopy brow (Z=78..204 mm) arching over
#         rear ~55% of bowl with wide ~38-deg oblique mouth & Morandi inner lining
#   - Exact user video bowl: 304 double-wall stainless steel (130 x 62 mm, 68 mm foot)
#     seated at ergonomic 15-deg forward tilt (front rim ~91 mm) for 3-9 kg adult cats
#   - Swappable Morandi 130 mm bowl adapter collar (reprint ring only for future bowls)
#   - Co-printed 3-point charcoal TPU anti-clank bowl pads + floating TPU shadow plinth
#   - Variable Modular Base Rail ("可变底座"):
#       * Rigid PETG dovetail receivers inside recessed plinth flanks
#       * Default Comfort Anti-Fight Bridges (+46 mm gap, 232 mm pitch, ~882 mm row)
#       * Included Tight Flush-Lock Keys (~3.6 mm hairline gap, 190 mm pitch, ~756 mm row)
#       * Tool-less split into 2+2 / 4 standalone pods!
# =============================================================================

NUM_BOWLS = 4

# Outer Pod Circular Footprint (required for 360-deg helical thread rotation, <= 200x220 bed!)
POD_RX = 93.0                 # Nominal outer radius (flute crests 94.25 -> Ø188.5 mm!)
POD_RY = 93.0
SUPER_EXP = 1.0               # True circle for jam-free rotational thread engagement

# Variable Base Pitch Options
PITCH_COMFORT = 232.0         # ~43.5 mm shell gap, ~17.2 mm nut-to-nut gap (9 kg cats never rub!)
PITCH_TIGHT = 218.0           # ~3.2 mm clearance even if two adjacent pods rotate Ø30 mm nuts tip-to-tip!

# Vertical Architecture (Z = 0 at floor)
PLINTH_H = 11.0               # Recessed charcoal TPU floating shadow plinth (Z = 0..11 mm)
PLINTH_RX = 80.0              # Ø160 mm inset floating shadow plinth
PLINTH_RY = 80.0
BRIDGE_TPU_H = 5.5            # Bottom half of spacer bridge is charcoal TPU grip
BRIDGE_PETG_TOP = 11.0        # Top half of spacer bridge is rigid warm alabaster PETG
BRIDGE_Y_WIDTH = 52.0         # Clean architectural rail width in Y (-26..+26 mm)

# Rigid PETG Dovetail Interlock (embedded at Z = 5.5..11.0 mm inside plinth/core flanks)
DOVE_NECK = 20.0
DOVE_TAIL = 28.0
DOVE_DEPTH = 13.0             # Depth into each pod flank from X = +/- PLINTH_RX
DOVE_CLR = 0.25               # Print-ready horizontal slip clearance

# 4-Start 45-deg FDM Zero-Support Trapezoidal Helical Thread (Shade <-> Core Twist-Lock)
THREAD_STARTS = 4
THREAD_PITCH = 7.0            # Axial distance between adjacent starts (mm)
THREAD_LEAD = THREAD_STARTS * THREAD_PITCH  # 28.0 mm lead (~225-deg twist to lock)
THREAD_R_ROOT = 82.8          # Male thread root / Core main barrel radius (mm)
THREAD_R_CREST = 84.6         # Male thread crest radius (1.8 mm radial depth, 45° flanks)
THREAD_CLR_R = 0.40           # Radial slip clearance (mm)
THREAD_CLR_Z = 0.75           # Total axial flank clearance (mm, ±0.35 mm per flank)
THREAD_Z0 = 10.0              # Helix sweep origin Z (mm)
THREAD_H_TOT = 24.0           # Helix sweep total height (mm)
THREAD_Z_BOT = 13.0           # Trimmed male thread engagement band bottom (mm)
THREAD_Z_TOP = 29.5           # Trimmed male thread engagement band top (mm)

# Hidden Rear Clocked Hard-Stop (locks every lampshade dead-straight facing -Y at 0°)
STOP_DEG_START = 84.0
STOP_DEG_END = 96.0
STOP_R_IN = 85.4
STOP_R_OUT = 88.2
STOP_Z_BOT = 11.8
STOP_Z_TOP = 14.0
STOP_RELIEF_DEG_START = 46.0
STOP_RELIEF_DEG_END = 96.8
STOP_RELIEF_R_IN = 83.0
STOP_RELIEF_R_OUT = 88.6
STOP_RELIEF_Z_BOT = 11.8
STOP_RELIEF_Z_TOP = 14.5

# AURA-4 V5: FDM-Optimized 2-Start Asymmetric Bottle-Cap Buttress Functional Thread + 5x 45° Sawtooth Teeth
#   Lower Collar carries lower half-stud (Z <= 78.4 mm) & 5 rear/side male 45° triangular alignment teeth.
#   Upper Dome carries upper half-stud (Z >= 78.4 mm) & 5 matching 45° V-notches (lining untouched -> 0 light leak!).
BOLT_ANGLES_DEG = (30.0, 150.0, 210.0, 330.0)  # Exact mirror symmetry left<->right AND front<->rear!
ALIGN_TEETH_DEG = (0.0, 60.0, 90.0, 120.0, 180.0)  # 3 bold rear teeth + 2 side teeth (clean front mouth!)
TOOTH_BASE_HALF = 6.0         # 12.0 mm wide 45° tooth base
TOOTH_H = 5.4                 # 5.4 mm tall -> blunted 1.2 mm flat apex at Z = 83.8 mm
TOOTH_TOP_HALF = 0.6
TOOTH_CLR = 0.30              # Perpendicular flank slip clearance (mm)
STUD_X_BASE_COL = 89.2        # Anchors deeply into Collar solid barrel (Z <= 78.4 mm)
STUD_X_BASE_DOME = 91.35      # Strictly outside 360° spigot recess (max R = 91.20 mm) & lining (max R = 90.0 mm)
STUD_X_SEAT = 94.4            # Dead-flat clamping shoulder strictly clears 94.25 mm flute crests!
STUD_SEAT_R = 9.4             # Beefy semicircular seating shoulder radius (Ø18.8 mm)
STUD_STARTS = 2               # 2 starts (0°/180°): exact 50/50 split load & volume symmetry across Z=78.4!
STUD_PITCH = 5.4              # Axial spacing between adjacent starts (mm)
STUD_LEAD = STUD_STARTS * STUD_PITCH  # 10.8 mm lead -> quick ~240° (0.67-turn) bottle-cap twist!
STUD_TWIST_DEG = 240.0        # Fast 2/3-turn wrist twist to lock (vs 720° metal screw)
STUD_LEN = 8.8                # x = 94.4 .. 103.2 mm
STUD_R_ROOT = 7.0             # Male root radius (Ø14.0 mm)
STUD_R_CREST = 8.8            # Male crest radius (Ø17.6 mm, 1.8 mm radial tooth depth)
STUD_HELIX_R = 8.6            # Proven OCCT 7.8.1 pipe helix radius (with 23° seam rotation!)
STUD_CLR_R = 0.40             # Generous bottle-cap FDM radial clearance (r_min_f=7.40, r_maj_f=9.20 -> 1.40 mm bite!)
STUD_CLR_AX_LOAD = 0.30       # Axial clearance on 38° pull-out load flank (mm)
STUD_CLR_AX_RAMP = 0.34       # Axial clearance on 45° self-supporting print/lead-in flank (mm)
NUT_BARREL_R = 12.4           # Ø24.8 mm barrel (3.20 mm solid wall outside female groove)
NUT_CAVITY_DEPTH = 9.3        # Blind cavity 0.08..9.30 mm (0.50 mm tip clearance past 8.80 mm stud tip)
NUT_FACE_X = 11.6             # Solid backing face 9.30..11.60 mm (2.30 mm solid wall)
SPIGOT_R_IN = 89.2            # 360° stepped locating spigot keeps perimeter sealed & centered
SPIGOT_R_OUT = 91.0
SPIGOT_H = 2.8                # Z = 78.4..81.2 mm (Dome recess R = 89.0..91.2, Z = 78.2..81.4 mm)

# Outer Fluted Semi-Canopy Lampshade (Split at Z = 78.4 mm into Plate 1A Collar + Plate 1B Canopy)
SHADE_Z_BOT = 12.0            # Sits squarely on Core stop ledge (Z = 12.0 mm)
SHADE_Z_REVEAL = 78.4         # Crisp horizontal split/reveal seam between fluted collar & smooth canopy
SHADE_Z_DOME0 = 122.0         # Ellipsoid dome equator Z
SHADE_Z_TOP = 208.0           # Overall crown height (dome vertical semi-axis = 86.0 mm)
SHADE_WALL_OUT = 3.0          # Alabaster-cream outer shell thickness
SHADE_LINING_T = 2.2          # Flush Morandi pastel satin inner lining thickness
SHADE_WALL_TOT = SHADE_WALL_OUT + SHADE_LINING_T  # 5.2 mm -> in_r = 87.8 mm
N_FLUTES = 48                 # 48 crisp Gantri-style soft vertical micro-flutes (~12 mm pitch)
FLUTE_AMP = 1.25              # Tactile light-catching pleat depth (+/-1.25 mm)

# Inner Tilted Cradle Core (restored full wall thickness — zero internal M3 bosses!)
CORE_RX = THREAD_R_ROOT       # 82.8 mm lower thread root cylinder (Z = 12..52 mm)
CORE_RY = THREAD_R_ROOT
CORE_UPPER_R = 82.4           # Beefy upper wall (5.15 mm around Ø154.5 ring pocket, 5.4 mm clear of dome!)
CORE_SEAT_RX = 88.5           # Bottom circular seating flange radius (Z = 11..12 mm)
CORE_SEAT_RY = 88.5
UNIFORM_CENTER_Z = 102.0      # Bowl plane center height (front rim ~91.0 mm, rear ~124.6 mm)
TILT_DEG = 15.0               # Ergonomic 15-deg forward tilt toward cat (-Y)

# Video Reference Bowl: 304 Double-Wall Stainless Steel (130 x 62 mm, 68 mm foot)
BOWL_TOP_OD = 130.0
BOWL_TOTAL_H = 62.0
BOWL_FOOT_OD = 68.0
BOWL_FOOT_H = 7.0
BOWL_WALL = 2.4

# Swappable Morandi Bowl Adapter Ring + Contoured Cup Pocket
RING_OD = 154.0               # Swappable Morandi beveled collar OD (r = 77.0 mm)
RING_RECESS_DEPTH = 4.5
RING_PROUD_H = 4.5
CRADLE_TOP_ID = 132.4         # r = 66.2 mm (+1.2 mm radial slip fit around 130 mm bowl)
CRADLE_MID_ID = 124.4         # r = 62.2 mm
CRADLE_FLOOR_ID = 90.0        # r = 45.0 mm
DRAIN_HOLE_ID = 42.0          # Central ventilation/drain bore

# AURA-4 Editorial Color Palette (RGB 0..1, matching flagship_aura_hero.png)
COLOR_ALABASTER    = (0.945, 0.922, 0.878)  # Matte Warm Alabaster-Cream PETG
COLOR_CORE_CREAM   = (0.922, 0.896, 0.848)  # Warm Sand-Cream Inner Core PETG
COLOR_TPU_CHARCOAL = (0.215, 0.215, 0.222)  # Matte Charcoal TPU Plinth, Pads & Bridge Grip
COLOR_BOWL_STEEL   = (0.835, 0.860, 0.895)  # Brushed 304 Stainless Steel Bowl
COLOR_BRASS        = (0.840, 0.680, 0.280)  # M3x5.7 Knurled Brass Heat-Set Inserts
COLOR_SCREW_SS     = (0.760, 0.790, 0.820)  # M3x12 Stainless Steel SHCS Bolts
MORANDI_COLORS = [
    (0.555, 0.655, 0.560),  # Bay 1: Muted Sage Green (灰豆绿)
    (0.765, 0.515, 0.420),  # Bay 2: Warm Terracotta-Clay (暖陶土)
    (0.515, 0.615, 0.695),  # Bay 3: Nordic Slate-Blue (雾霾蓝)
    (0.805, 0.680, 0.450),  # Bay 4: Warm Oat-Ochre (燕麦姜黄)
]


def tilted_placement(cx, center_z=UNIFORM_CENTER_Z):
    return FreeCAD.Placement(Vector(cx, 0.0, center_z), FreeCAD.Rotation(Vector(1, 0, 0), TILT_DEG))


def superellipse_pt(th, rx, ry, exp=SUPER_EXP):
    c, s = math.cos(th), math.sin(th)
    x = rx * math.copysign(abs(c) ** exp, c)
    y = ry * math.copysign(abs(s) ** exp, s)
    return x, y


def make_smooth_ring(cx, z_val, rx, ry, exp=SUPER_EXP, n_pts=48):
    pts = []
    for k in range(n_pts):
        th = (2.0 * math.pi * k) / n_pts
        x, y = superellipse_pt(th, rx, ry, exp)
        pts.append(Vector(cx + x, y, z_val))
    bs = Part.BSplineCurve()
    bs.interpolate(pts, PeriodicFlag=True)
    return Part.Wire([bs.toShape()])


def make_fluted_ring(cx, z_val, rx, ry, amp=FLUTE_AMP, n_flutes=N_FLUTES, exp=SUPER_EXP):
    """Smooth periodic ring with crisp architectural vertical micro-flutes (fast polygon extrude)."""
    n_pts = n_flutes * 4
    pts = []
    for k in range(n_pts):
        th = (2.0 * math.pi * k) / n_pts
        x0, y0 = superellipse_pt(th, rx, ry, exp)
        if abs(amp) > 1e-6:
            nx = x0 / (rx * rx)
            ny = y0 / (ry * ry)
            nl = math.hypot(nx, ny) or 1.0
            nx /= nl
            ny /= nl
            wave = amp * math.cos(n_flutes * th)
            x0 += nx * wave
            y0 += ny * wave
        pts.append(Vector(cx + x0, y0, z_val))
    pts.append(pts[0])
    return Part.makePolygon(pts)


def make_dome_loft(cx, z_base, z_dome0, rx, ry, rz, with_reveal=False):
    """Exact analytic revolved smooth dome (ZERO horizontal loft seam rings, silky smooth in SolidCraft!)."""
    pts = [Vector(cx, 0.0, z_base)]
    if with_reveal:
        pts.append(Vector(cx + rx - 1.6, 0.0, z_base))
        pts.append(Vector(cx + rx,       0.0, z_base + 2.4))
    else:
        pts.append(Vector(cx + rx,       0.0, z_base))
    pts.append(Vector(cx + rx, 0.0, z_dome0))
    e_pts = []
    for k in range(1, 25):
        ang = (math.pi / 2.0) * (k / 24.0)
        e_pts.append(Vector(cx + rx * math.cos(ang), 0.0, z_dome0 + rz * math.sin(ang)))
    e_pts[-1] = Vector(cx, 0.0, z_dome0 + rz)
    edges = [Part.makeLine(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    bs = Part.BSplineCurve()
    bs.interpolate([pts[-1]] + e_pts)
    edges.append(bs.toShape())
    edges.append(Part.makeLine(e_pts[-1], pts[0]))
    return Part.Face(Part.Wire(edges)).revolve(Vector(cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 360.0)


def make_cutter_egg(cx, cy, cz, rx, ry, rz, tilt_x_deg=-14.0):
    """True smooth 3D analytic ellipsoid cutter (zero loft rings, zero cheek notches!)."""
    s = Part.makeSphere(1.0)
    m = FreeCAD.Matrix()
    m.scale(rx, ry, rz)
    egg = s.transformGeometry(m)
    egg.Placement = FreeCAD.Placement(Vector(cx, cy, cz), FreeCAD.Rotation(Vector(1, 0, 0), tilt_x_deg))
    return egg


def make_helical_4start(cx, rz_pts, z_bot_trim=None, z_top_trim=None, r_in=81.0, r_out=84.8, chf=0.0):
    """4-start 45-deg FDM zero-support trapezoidal helical thread solid/cutter."""
    h = Part.makeHelix(THREAD_LEAD, THREAD_H_TOT, 83.0)
    h.translate(Vector(cx, 0.0, THREAD_Z0))
    pts = [Vector(cx + r, 0.0, THREAD_Z0 + dz) for (r, dz) in rz_pts] + [Vector(cx + rz_pts[0][0], 0.0, THREAD_Z0 + rz_pts[0][1])]
    w = Part.makePolygon(pts)
    s0 = Part.Wire(h).makePipeShell([w], True, True)
    parts = [s0]
    for deg in (90.0, 180.0, 270.0):
        c = s0.copy()
        c.rotate(Vector(cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), deg)
        parts.append(c)
    comp = parts[0].fuse(parts[1:])
    if chf > 0.0 and z_bot_trim is not None and z_top_trim is not None:
        env_pts = [
            Vector(cx + r_in,        0.0, z_bot_trim),
            Vector(cx + r_out - chf, 0.0, z_bot_trim),
            Vector(cx + r_out,       0.0, z_bot_trim + chf),
            Vector(cx + r_out,       0.0, z_top_trim - chf),
            Vector(cx + r_out - chf, 0.0, z_top_trim),
            Vector(cx + r_in,        0.0, z_top_trim),
            Vector(cx + r_in,        0.0, z_bot_trim),
        ]
        env = Part.Face(Part.makePolygon(env_pts)).revolve(Vector(cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 360.0)
        comp = comp.common(env)
    return comp


def make_annular_sector(cx, r_in, r_out, z_bot, z_top, deg_start, deg_end):
    """Exact annular arc sector revolved about Z axis passing through (cx, 0, 0)."""
    profile = Part.makePolygon([
        Vector(cx + r_in,  0.0, z_bot),
        Vector(cx + r_out, 0.0, z_bot),
        Vector(cx + r_out, 0.0, z_top),
        Vector(cx + r_in,  0.0, z_top),
        Vector(cx + r_in,  0.0, z_bot),
    ])
    span = deg_end - deg_start
    sec = Part.Face(profile).revolve(Vector(cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), span)
    sec.rotate(Vector(cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), deg_start)
    return sec


def make_stepped_shade_bore(cx, z_top_val, r_in_dome):
    """Stepped inner bore for threaded lampshade: 45° bottom chamfer, R=83.2 thread minor bore, 45° flare to dome bore."""
    r_minor_f = THREAD_R_ROOT + THREAD_CLR_R  # 83.2 mm
    z_flare_top = 31.0 + (r_in_dome - r_minor_f)  # 35.6 mm (exact 45-deg overhang!)
    pts = [
        Vector(cx,             0.0, SHADE_Z_BOT - 1.0),
        Vector(cx + 85.2,      0.0, SHADE_Z_BOT - 1.0),
        Vector(cx + 85.2,      0.0, SHADE_Z_BOT),
        Vector(cx + r_minor_f, 0.0, SHADE_Z_BOT + 2.0),
        Vector(cx + r_minor_f, 0.0, 31.0),
        Vector(cx + r_in_dome, 0.0, z_flare_top),
        Vector(cx + r_in_dome, 0.0, z_top_val),
        Vector(cx,             0.0, z_top_val),
        Vector(cx,             0.0, SHADE_Z_BOT - 1.0),
    ]
    return Part.Face(Part.makePolygon(pts)).revolve(Vector(cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 360.0)


def make_dovetail_prism(x_outer, direction_x, z_bot, z_top, neck, tail, depth, extra_out=0.0):
    """Trapezoidal horizontal dovetail tongue/pocket extending INWARD from x_outer along direction_x."""
    x0 = x_outer - direction_x * extra_out
    x_in = x_outer + direction_x * depth
    pts = [
        Vector(x0, -neck / 2.0, z_bot),
        Vector(x_outer, -neck / 2.0, z_bot),
        Vector(x_in, -tail / 2.0, z_bot),
        Vector(x_in, tail / 2.0, z_bot),
        Vector(x_outer, neck / 2.0, z_bot),
        Vector(x0, neck / 2.0, z_bot),
    ]
    wire = Part.Wire([Part.makeLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))])
    return Part.Face(wire).extrude(Vector(0.0, 0.0, z_top - z_bot))


def build_variable_bridge(x_left_cx, x_right_cx):
    """
    Build sleek low-profile Variable Spacing Bridge connecting two adjacent pods:
      - Bottom half (Z = 0..5.5 mm): Matte Charcoal TPU non-slip floor bar
      - Top half (Z = 5.5..11.0 mm): Rigid Warm Alabaster PETG bar with flared dovetail ends
        engaging into rigid PETG receiver pockets inside each pod's base!
    """
    x_l_edge = x_left_cx + PLINTH_RX
    x_r_edge = x_right_cx - PLINTH_RX
    span = x_r_edge - x_l_edge
    assert span > 8.0, f"Bridge span too small: {span}"

    bw = BRIDGE_Y_WIDTH
    y0 = -bw / 2.0
    tpu_bar = Part.makeBox(span + 16.0, bw, BRIDGE_TPU_H, Vector(x_l_edge - 8.0, y0, 0.0))
    petg_bar = Part.makeBox(span + 16.0, bw, BRIDGE_PETG_TOP - BRIDGE_TPU_H, Vector(x_l_edge - 8.0, y0, BRIDGE_TPU_H))

    # Subtract adjacent plinth outer footprints (+0.25 mm clearance) so bar hugs curve seamlessly!
    for adj_cx in (x_left_cx, x_right_cx):
        cut_prof = Part.makePolygon([
            Vector(adj_cx,                          0.0, -1.0),
            Vector(adj_cx + PLINTH_RX - 1.5 + DOVE_CLR, 0.0, -1.0),
            Vector(adj_cx + PLINTH_RX - 0.3 + DOVE_CLR, 0.0,  3.0),
            Vector(adj_cx + PLINTH_RX + 0.5 + DOVE_CLR, 0.0, PLINTH_H + 1.0),
            Vector(adj_cx,                          0.0, PLINTH_H + 1.0),
            Vector(adj_cx,                          0.0, -1.0),
        ])
        cut_ov = Part.Face(cut_prof).revolve(Vector(adj_cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 360.0)
        tpu_bar = tpu_bar.cut(cut_ov)
        petg_bar = petg_bar.cut(cut_ov)

    # Flared dovetail tenons engaging cleanly into left & right pod sockets
    tenon_l = make_dovetail_prism(x_l_edge + 1.0, -1.0, BRIDGE_TPU_H, BRIDGE_PETG_TOP, DOVE_NECK, DOVE_TAIL, DOVE_DEPTH + 1.0, extra_out=3.0)
    tenon_r = make_dovetail_prism(x_r_edge - 1.0, +1.0, BRIDGE_TPU_H, BRIDGE_PETG_TOP, DOVE_NECK, DOVE_TAIL, DOVE_DEPTH + 1.0, extra_out=3.0)
    petg_bar = petg_bar.fuse(tenon_l).fuse(tenon_r)

    tpu_l = make_dovetail_prism(x_l_edge + 1.0, -1.0, 0.0, BRIDGE_TPU_H, DOVE_NECK, DOVE_TAIL, DOVE_DEPTH + 1.0, extra_out=3.0)
    tpu_r = make_dovetail_prism(x_r_edge - 1.0, +1.0, 0.0, BRIDGE_TPU_H, DOVE_NECK, DOVE_TAIL, DOVE_DEPTH + 1.0, extra_out=3.0)
    tpu_bar = tpu_bar.fuse(tpu_l).fuse(tpu_r)

    return petg_bar.removeSplitter(), tpu_bar.removeSplitter()


def build_pod_plinth_and_core(cx):
    """
    Build Layer 1 (Charcoal TPU Floating Shadow Plinth) & Layer 2 (Smooth Inner Tilted Cradle Core +
    3 Charcoal TPU Anti-Clank Bowl Pads) with rigid PETG dovetail receivers on both flanks so every
    pod is 100% interchangeable (left, middle, right, or standalone!).
    """
    # --- Layer 1: Charcoal TPU Shadow Plinth (Z = 0..11.0 mm, exact analytic revolve!) ---
    p_prof = Part.makePolygon([
        Vector(cx + 52.0,            0.0, 0.0),
        Vector(cx + PLINTH_RX - 1.5, 0.0, 0.0),
        Vector(cx + PLINTH_RX - 0.3, 0.0, 3.0),
        Vector(cx + PLINTH_RX + 0.5, 0.0, PLINTH_H),
        Vector(cx + 52.0,            0.0, PLINTH_H),
        Vector(cx + 52.0,            0.0, 0.0),
    ])
    plinth_tpu = Part.Face(p_prof).revolve(Vector(cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 360.0)

    # Upper-half rigid PETG carrier lugs drop from Core into Z = 5.5..11.0 mm inside the plinth flanks
    c_prof = Part.makePolygon([
        Vector(cx + 56.0,            0.0, BRIDGE_TPU_H),
        Vector(cx + PLINTH_RX - 1.0, 0.0, BRIDGE_TPU_H),
        Vector(cx + PLINTH_RX - 0.2, 0.0, PLINTH_H + 0.5),
        Vector(cx + 56.0,            0.0, PLINTH_H + 0.5),
        Vector(cx + 56.0,            0.0, BRIDGE_TPU_H),
    ])
    carrier_band = Part.Face(c_prof).revolve(Vector(cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 360.0)
    rail_zone = Part.makeBox(220.0, 48.0, PLINTH_H - BRIDGE_TPU_H + 1.0, Vector(cx - 110.0, -24.0, BRIDGE_TPU_H))
    petg_receivers = carrier_band.common(rail_zone)
    plinth_tpu = plinth_tpu.cut(petg_receivers)

    # Identical left & right dovetail sockets (+DOVE_CLR clearance) cut into BOTH plinth TPU & PETG lugs
    sock_l = make_dovetail_prism(cx - PLINTH_RX - 1.0, +1.0, -0.5, PLINTH_H + 0.2,
                                 DOVE_NECK + 2.0 * DOVE_CLR, DOVE_TAIL + 2.0 * DOVE_CLR,
                                 DOVE_DEPTH + 1.0 + DOVE_CLR, extra_out=6.0)
    sock_r = make_dovetail_prism(cx + PLINTH_RX + 1.0, -1.0, -0.5, PLINTH_H + 0.2,
                                 DOVE_NECK + 2.0 * DOVE_CLR, DOVE_TAIL + 2.0 * DOVE_CLR,
                                 DOVE_DEPTH + 1.0 + DOVE_CLR, extra_out=6.0)
    sockets = sock_l.fuse(sock_r)
    plinth_tpu = plinth_tpu.cut(sockets)
    petg_receivers = petg_receivers.cut(sockets)

    # --- Layer 2: Smooth Inner Tilted Cradle Core (Z = 11.0..124.6 mm) with 4-Start Male Thread ---
    # Bottom circular stop flange ends cleanly at Z=12.0 mm (R=88.5 mm, seats lampshade rim flush!)
    flange = Part.makeCylinder(CORE_SEAT_RX, 1.0, Vector(cx, 0.0, PLINTH_H), Vector(0.0, 0.0, 1.0))
    cb_prof = Part.makePolygon([
        Vector(cx,                0.0, SHADE_Z_BOT),
        Vector(cx + CORE_RX,      0.0, SHADE_Z_BOT),
        Vector(cx + CORE_RX,      0.0, 52.0),         # Male thread zone (Z = 13..29.5 mm)
        Vector(cx + CORE_UPPER_R, 0.0, 55.0),         # 45° inward step -> 2.0 mm clear of R=82.6 M3 bosses!
        Vector(cx + CORE_UPPER_R, 0.0, 132.0),        # Preserves >= 3.35 mm solid wall around Ø154.5 ring pocket
        Vector(cx,                0.0, 132.0),
        Vector(cx,                0.0, SHADE_Z_BOT),
    ])
    core_body = Part.Face(cb_prof).revolve(Vector(cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 360.0)
    # 4-start 45-deg trapezoidal male thread (R_root=82.8 -> R_crest=84.6, Z=13.0..29.5 mm)
    m_rz = [(81.8, -2.4), (82.8, -2.4), (84.6, -0.6), (84.6, 0.6), (82.8, 2.4), (81.8, 2.4)]
    male_threads = make_helical_4start(cx, m_rz, z_bot_trim=THREAD_Z_BOT, z_top_trim=THREAD_Z_TOP, r_in=81.0, r_out=84.8, chf=1.8)
    # Hidden rear clocked hard-stop lug (+Y rear, 84°..96°, Z=11.8..14.0 mm)
    stop_lug = make_annular_sector(cx, STOP_R_IN, STOP_R_OUT, STOP_Z_BOT, STOP_Z_TOP, STOP_DEG_START, STOP_DEG_END)
    core = core_body.fuse(flange).fuse(petg_receivers).fuse(male_threads).fuse(stop_lug)

    # Clean 15-deg forward ergonomic deck trim
    pl = tilted_placement(cx, UNIFORM_CENTER_Z)
    top_trim = Part.makeBox(260.0, 260.0, 90.0, Vector(-130.0, -130.0, 0.0))
    top_trim.Placement = pl
    core = core.cut(top_trim)

    # Exact revolved clearance pocket for 130x62mm double-wall stainless steel bowl (+1.6 mm radial!)
    # Bowl profile: z_top=+6.0, z_foot_bot=-56.0, foot r=34.0 (-56..-49), belly r=41->52.5->60->63.8->65
    z_top_bowl = RING_PROUD_H + 1.5
    z_foot_bot = z_top_bowl - BOWL_TOTAL_H  # -56.0 mm
    z_belly0 = z_foot_bot + BOWL_FOOT_H     # -49.0 mm
    clr = 1.6
    p_pts = [
        Vector(0.0,              0.0, z_foot_bot - 90.0),
        Vector(DRAIN_HOLE_ID/2., 0.0, z_foot_bot - 90.0),
        Vector(DRAIN_HOLE_ID/2., 0.0, z_foot_bot - 0.5),
        Vector(BOWL_FOOT_OD/2.+3.0, 0.0, z_foot_bot - 0.5),
        Vector(BOWL_FOOT_OD/2.+3.0, 0.0, z_belly0 - 0.6),
        Vector(41.0 + clr,       0.0, z_belly0 - 0.4),
        Vector(52.5 + clr,       0.0, z_belly0 + 9.0),
        Vector(60.0 + clr,       0.0, z_belly0 + 21.0),
        Vector(63.8 + clr,       0.0, z_belly0 + 36.0),
        Vector(65.0 + 1.2,       0.0, -RING_RECESS_DEPTH - 0.1),
        Vector(RING_OD/2. + 0.25,0.0, -RING_RECESS_DEPTH - 0.1),
        Vector(RING_OD/2. + 0.25,0.0, 40.0),
        Vector(0.0,              0.0, 40.0),
    ]
    p_wire = Part.Wire([Part.makeLine(p_pts[i], p_pts[(i + 1) % len(p_pts)]) for i in range(len(p_pts))])
    pocket_cut = Part.Face(p_wire).revolve(Vector(0, 0, 0), Vector(0, 0, 1), 360.0)
    # Subtle front finger-lift scoop at front of pocket (-Y in tilted plane)
    finger_scoop = Part.makeCylinder(9.5, 22.0, Vector(0.0, -CRADLE_TOP_ID / 2.0 - 1.5, -10.0), Vector(0, 0, 1))
    pocket_cut = pocket_cut.fuse(finger_scoop)
    pocket_cut.Placement = pl
    core = core.cut(pocket_cut)

    # --- 3 Co-Printed Charcoal TPU Anti-Clank Bowl Pads (120-deg intervals along pocket rim) ---
    # Bowl outer radius at z=-18..-13 is ~62.6..63.8 mm; pad sits at r=64.6..68.6 mm -> >=0.8 mm gap!
    pad_solids = []
    for deg in (-30.0, 90.0, 210.0):
        ang = math.radians(deg)
        r_mid = 66.6
        px = r_mid * math.cos(ang)
        py = r_mid * math.sin(ang)
        pad = Part.makeBox(18.0, 4.0, 5.0, Vector(-9.0, -2.0, -18.0))
        pad.Placement = FreeCAD.Placement(Vector(px, py, 0.0), FreeCAD.Rotation(Vector(0, 0, 1), deg + 90.0))
        pad.Placement = pl.multiply(pad.Placement)
        pad_solids.append(pad)
        core = core.cut(pad)

    pads_tpu = Part.makeCompound(pad_solids)

    # Guarantee zero overlap between plinth_tpu and core
    plinth_tpu = plinth_tpu.cut(core)
    return plinth_tpu, core, pads_tpu


def build_swappable_bowl_ring(cx):
    """Swappable Morandi beveled 130 mm bowl adapter ring (fits tilted pocket cleanly; reprintable for any bowl!)."""
    pl = tilted_placement(cx, UNIFORM_CENTER_Z)
    r_in = CRADLE_TOP_ID / 2.0       # 66.2 mm (+1.2 mm radial clearance vs 65.0 mm bowl)
    r_out = RING_OD / 2.0            # 77.0 mm
    pts = [
        Vector(r_in,        0.0, -RING_RECESS_DEPTH),
        Vector(r_out - 0.1, 0.0, -RING_RECESS_DEPTH),
        Vector(r_out - 0.1, 0.0,  0.6),
        Vector(r_out - 1.8, 0.0,  RING_PROUD_H - 1.2),
        Vector(r_out - 5.0, 0.0,  RING_PROUD_H),
        Vector(r_in  + 3.5, 0.0,  RING_PROUD_H),
        Vector(r_in  + 0.8, 0.0,  RING_PROUD_H - 1.8),
        Vector(r_in,        0.0,  0.0),
    ]
    wire = Part.Wire([Part.makeLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))])
    ring = Part.Face(wire).revolve(Vector(0, 0, 0), Vector(0, 0, 1), 360.0)
    scoop = Part.makeSphere(11.0, Vector(0.0, -r_in - 1.5, RING_PROUD_H + 8.0))
    ring = ring.cut(scoop)
    ring.Placement = pl
    return ring


def make_stud_helix_start(r_pts, length, lead, ang_deg=0.0):
    """Single start of FDM 2-start bottle-cap buttress helix along local +Z (hr=8.6 proven OCCT 7.8.1 safe!)."""
    h = Part.makeHelix(lead, length + 8.0, STUD_HELIX_R)
    pts = [Vector(r, 0.0, dz) for (r, dz) in r_pts] + [Vector(r_pts[0][0], 0.0, r_pts[0][1])]
    sw = Part.Wire(h).makePipeShell([Part.makePolygon(pts)], True, True)
    sw.translate(Vector(0.0, 0.0, -4.0))
    if ang_deg:
        sw.rotate(Vector(0.0, 0.0, 0.0), Vector(0.0, 0.0, 1.0), ang_deg)
    return sw


def make_align_tooth(cx, deg, clearance=0.0):
    """
    45-deg triangular sawtooth alignment lug (clearance=0.0 on Collar) or matching V-notch cutter
    (clearance=TOOTH_CLR on Dome outer shell; strictly outside R=90.0 lining -> 0 light leak!).
    """
    if clearance <= 0.0:
        # Male tooth anchored 2.0 mm down into Collar top_skirt (Z = 76.4..83.8 mm), clipped flush to R = 92.95 mm
        pts = [
            Vector(90.35, -TOOTH_BASE_HALF, SHADE_Z_REVEAL - 2.0),
            Vector(90.35, +TOOTH_BASE_HALF, SHADE_Z_REVEAL - 2.0),
            Vector(90.35, +TOOTH_BASE_HALF, SHADE_Z_REVEAL),
            Vector(90.35, +TOOTH_TOP_HALF,  SHADE_Z_REVEAL + TOOTH_H),
            Vector(90.35, -TOOTH_TOP_HALF,  SHADE_Z_REVEAL + TOOTH_H),
            Vector(90.35, -TOOTH_BASE_HALF, SHADE_Z_REVEAL),
            Vector(90.35, -TOOTH_BASE_HALF, SHADE_Z_REVEAL - 2.0),
        ]
        prism = Part.Face(Part.makePolygon(pts)).extrude(Vector(3.2, 0.0, 0.0))
        clip_cyl = Part.makeCylinder(92.95, 16.0, Vector(0.0, 0.0, SHADE_Z_REVEAL - 4.4))
        tooth = prism.common(clip_cyl)
    else:
        # Female V-notch cutter expanded by +0.30 mm perpendicular (base ±6.42 at Z=78.2, apex Z=84.45)
        b_half = TOOTH_BASE_HALF + clearance * math.sqrt(2.0)
        z_top = SHADE_Z_REVEAL + TOOTH_H + 0.65
        pts = [
            Vector(90.10, -b_half,         SHADE_Z_REVEAL - 0.20),
            Vector(90.10, +b_half,         SHADE_Z_REVEAL - 0.20),
            Vector(90.10, +TOOTH_TOP_HALF, z_top),
            Vector(90.10, -TOOTH_TOP_HALF, z_top),
            Vector(90.10, -b_half,         SHADE_Z_REVEAL - 0.20),
        ]
        tooth = Part.Face(Part.makePolygon(pts)).extrude(Vector(5.4, 0.0, 0.0))
    tooth.rotate(Vector(0.0, 0.0, 0.0), Vector(0.0, 0.0, 1.0), deg)
    tooth.translate(Vector(cx, 0.0, 0.0))
    return tooth


def build_split_stud_proto():
    """
    Build one FDM-optimized 2-start asymmetric bottle-cap buttress external split-threaded stud along +X at Z = 0:
      - Lower half (Z <= 0.0, flat top face at Z = 0.0): fuses into Collar (Plate 1A)
      - Upper half (Z >= 0.0, flat bottom face at Z = 0.0): fuses into Dome (Plate 1B)
    2 starts (0°/180°): exact 50/50 split load & volume symmetry; P=5.4, Lead=10.8 mm (~240° quick twist!);
    38° pull-out flank (52° overhang = 0-support PETG!) + 45° lead-in flank + wide 0.86 mm blunt crest.
    """
    m_rz = [(6.0, -1.84), (STUD_R_ROOT, -1.84), (STUD_R_CREST, -0.43),
            (STUD_R_CREST, 0.43), (STUD_R_ROOT, 2.23), (6.0, 2.23)]
    m_chamf_env = Part.Face(Part.makePolygon([
        Vector(0.0, 0.0, 0.0),
        Vector(STUD_R_CREST + 0.6, 0.0, 0.0),
        Vector(STUD_R_CREST + 0.6, 0.0, STUD_LEN - 1.6),
        Vector(STUD_R_ROOT, 0.0, STUD_LEN),
        Vector(0.0, 0.0, STUD_LEN),
        Vector(0.0, 0.0, 0.0),
    ])).revolve(Vector(0.0, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 360.0)
    # Rotate core 23.0° around Z so cylindrical seam edge never coincides with 0°/180° helix starts (OCCT 7.8.1!)
    m_core = Part.makeCylinder(STUD_R_ROOT, STUD_LEN, Vector(0.0, 0.0, 0.0))
    m_core.rotate(Vector(0.0, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 23.0)
    c0 = make_stud_helix_start(m_rz, STUD_LEN, STUD_LEAD, 0.0).common(m_chamf_env)
    c1 = make_stud_helix_start(m_rz, STUD_LEN, STUD_LEAD, 180.0).common(m_chamf_env)
    stud_thr_z = m_core.fuse(c0).fuse(c1)
    assert stud_thr_z.isValid() and len(stud_thr_z.Solids) == 1 and stud_thr_z.Volume > 1600.0, (
        f"V5 stud_thr_z invalid or dropped start: valid={stud_thr_z.isValid()} solids={len(stud_thr_z.Solids)} vol={stud_thr_z.Volume:.1f}"
    )

    # Rotate +90° around Y so local +Z -> +X, placed at (STUD_X_SEAT, 0, 0)
    pl_x = FreeCAD.Placement(Vector(STUD_X_SEAT, 0.0, 0.0), FreeCAD.Rotation(Vector(0.0, 1.0, 0.0), 90.0))
    stud_thr_x = stud_thr_z.copy(); stud_thr_x.Placement = pl_x

    # Separate seat lengths so Collar anchors deep (89.2) while Dome stays clear of spigot recess (91.35)
    seat_col = Part.makeCylinder(STUD_SEAT_R, STUD_X_SEAT - STUD_X_BASE_COL, Vector(STUD_X_BASE_COL, 0.0, 0.0), Vector(1.0, 0.0, 0.0))
    seat_dom = Part.makeCylinder(STUD_SEAT_R, STUD_X_SEAT - STUD_X_BASE_DOME, Vector(STUD_X_BASE_DOME, 0.0, 0.0), Vector(1.0, 0.0, 0.0))
    # Beefy upward reinforcing rib inside Dome wall behind x=94.4 so stud root merges seamlessly across curved reveal
    rib_dom = Part.makeBox(STUD_X_SEAT - STUD_X_BASE_DOME, 15.2, 6.8, Vector(STUD_X_BASE_DOME, -7.6, 0.0))

    lo_clip = Part.makeBox(44.0, 44.0, 34.0, Vector(STUD_X_BASE_COL - 1.0, -22.0, -34.0))
    hi_clip = Part.makeBox(44.0, 44.0, 34.0, Vector(STUD_X_BASE_DOME - 1.0, -22.0, 0.0))
    stud_lo = stud_thr_x.fuse(seat_col).common(lo_clip)
    stud_hi = stud_thr_x.fuse(seat_dom).fuse(rib_dom).common(hi_clip)
    return stud_lo, stud_hi


def build_decorative_nut_proto(variant="flower"):
    """
    Build one beefy, seamless zero-hardware female threaded decorative wing-nut cap along +X at Z = 0
    (local x = 0 at STUD_X_SEAT = 94.4 mm, outer motif facing +X):
      - Pure makeCylinder (rotated 23°!) female bore + 2-start bottle-cap buttress grooves cut sequentially
      - 'flower': Ø30.0 mm 5-petal rounded daisy blossom + warm alabaster button center
      - 'paw': Ø28.8 mm smooth continuous flared cat-paw knob (no stepped groove!) + cream palm & 4 toe beans
    Returns (nut_body, nut_accent) both valid closed solids with ZERO mutual overlap.
    """
    r_min_f = STUD_R_ROOT + STUD_CLR_R   # 7.40 mm
    r_maj_f = STUD_R_CREST + STUD_CLR_R  # 9.20 mm
    f_rz = [(6.0, -2.14), (r_min_f, -2.14), (r_maj_f, -0.73),
            (r_maj_f, 0.47), (r_min_f, 2.27), (6.0, 2.27)]

    # Start nut collar at x_local = 0.08 mm (0.08 mm axial clearance from STUD_X_SEAT = 94.4 mm)
    f_cyl = Part.makeCylinder(NUT_BARREL_R, NUT_FACE_X - 0.08, Vector(0.0, 0.0, 0.08)).cut(
        Part.makeCylinder(r_min_f, NUT_CAVITY_DEPTH + 0.28, Vector(0.0, 0.0, -0.2))
    )
    f_cyl.rotate(Vector(0.0, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 23.0)
    fs0 = make_stud_helix_start(f_rz, NUT_CAVITY_DEPTH, STUD_LEAD, 0.0)
    fs1 = make_stud_helix_start(f_rz, NUT_CAVITY_DEPTH, STUD_LEAD, 180.0)
    f_leadin = Part.makeCone(r_maj_f + 0.35, r_min_f, 1.5, Vector(0.0, 0.0, 0.08))
    barrel_z = f_cyl.cut(fs0).cut(fs1).cut(f_leadin)

    # Rotate +90° around Y so local +Z -> +X (matches stud orientation exactly!)
    pl_x = FreeCAD.Placement(Vector(STUD_X_SEAT, 0.0, 0.0), FreeCAD.Rotation(Vector(0.0, 1.0, 0.0), 90.0))

    if variant == "flower":
        # Ø30.0 mm 5 plump rounded petals around outer rim (1 petal pointing straight UP +Z!)
        # Build cap on local Z with cav_keep=R 11.1 (1.3 mm solid radial bond, ZERO coincident R=12.4 faces!)
        cav_k = Part.makeCylinder(11.1, NUT_CAVITY_DEPTH + 0.20, Vector(0.0, 0.0, -0.10))
        flw_cap = Part.makeCylinder(NUT_BARREL_R + 0.05, 7.4, Vector(0.0, 0.0, 4.2))
        for k in range(5):
            ang = math.radians(90.0 + k * 72.0)
            py = 9.0 * math.cos(ang)
            pz = 9.0 * math.sin(ang)
            p_cyl = Part.makeCylinder(6.0, 6.5, Vector(py, pz, 4.2))
            p_dome = Part.makeCone(6.0, 5.0, 0.9, Vector(py, pz, 10.7))
            flw_cap = flw_cap.fuse(p_cyl.fuse(p_dome))
        body_z = barrel_z.fuse(flw_cap.cut(cav_k))
        # Dead-flush multi-color center inlay (10.20..11.60 mm coplanar with flat outer nut face Z=11.60 mm!)
        acc_z = Part.makeCylinder(4.3, 1.40, Vector(0.0, 0.0, NUT_FACE_X - 1.40))
        body_z = body_z.cut(acc_z)
        body = body_z.copy(); body.Placement = pl_x
        acc_core = acc_z.copy(); acc_core.Placement = pl_x
        return body, acc_core
    else:
        # 'paw': SINGLE continuous smooth flared outer cone solid FIRST (Ø24.8 -> Ø28.8 mm, NO skinny groove neck!)
        # Rotate 23° around Z before cutting bore + 2-start grooves so OCCT never drops the 2nd start!
        paw_outer_z = Part.makeCone(NUT_BARREL_R, 14.4, 10.72, Vector(0.0, 0.0, 0.08)).fuse(
            Part.makeCone(14.4, 13.2, 0.80, Vector(0.0, 0.0, 10.80))
        )
        paw_outer_z.rotate(Vector(0.0, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 23.0)
        paw_z = paw_outer_z.cut(Part.makeCylinder(r_min_f, NUT_CAVITY_DEPTH + 0.28, Vector(0.0, 0.0, -0.2))).cut(fs0).cut(fs1).cut(f_leadin)
        body = paw_z.copy(); body.Placement = pl_x

        # Contrasting Warm Alabaster main palm pad + 4 plump toe beans (in +X frame matching rotated paw!)
        def make_oval_pad(cy, cz, ry, rz, x0, x1):
            s = Part.makeCylinder(1.0, x1 - x0, Vector(0.0, 0.0, 0.0), Vector(1.0, 0.0, 0.0))
            m = FreeCAD.Matrix(); m.scale(1.0, ry, rz)
            ov = s.transformGeometry(m)
            ov.translate(Vector(x0, cy, cz))
            return ov

        x_pad0 = STUD_X_SEAT + (NUT_FACE_X - 1.40)
        x_pad1 = STUD_X_SEAT + NUT_FACE_X
        palm = make_oval_pad(0.0, -3.1, 5.8, 4.1, x_pad0, x_pad1)
        toe_specs = [
            (-6.8, 2.4, 2.20, 2.75),
            (-2.6, 5.9, 2.35, 2.95),
            (+2.6, 5.9, 2.35, 2.95),
            (+6.8, 2.4, 2.20, 2.75),
        ]
        acc_list = [palm]
        for ty, tz, ry, rz in toe_specs:
            acc_list.append(make_oval_pad(ty, tz, ry, rz, x_pad0, x_pad1))
        acc_union = acc_list[0].fuse(acc_list[1:])
        body = body.cut(acc_union)
        return body, Part.makeCompound(acc_list)


def build_split_bolted_lampshade(cx, nut_variant="flower"):
    """
    AURA-4 V4 Beefy Symmetric Zero-Hardware Split-Bolt + 5x 45° Triangular Sawtooth Alignment Lampshade:
      - Plate 1A (`collar_petg`, Z = 12.0..83.8 mm): Lower 48-flute barrel with verified 4-start
        45-deg base female thread, hidden rear clocked hard-stop, 360° stepped locating spigot
        (R = 89.2..91.0 mm), 4 symmetric (±30°) beefy lower half-studs (Z <= 78.4 mm), and
        5 rear/side 45° triangular male alignment teeth (0°, 60°, 90°, 120°, 180°).
      - Plate 1B (`dome_petg` + `lining_accent`, Z = 78.4..208.0 mm): Silky-smooth big-face
        horseshoe canopy (158–180 mm wide across cheek/whisker zone, brow pulled back to Y=+4.8 mm
        for zero ear pressure on 9 kg cats!), matching 360° spigot recess, 4 symmetric (±30°)
        upper half-studs (Z >= 78.4 mm), and 5 matching 45° V-notches (+0.30 mm clearance).
      - Plate 1C (`nut_body` + `nut_accent`): Ø30.0 mm 5-petal blossom / Ø28.4 mm seamless cat-paw
        threaded wing-nuts (0 metal hardware, 2-color flush/bevel multi-nozzle printing!).
    """
    t_out = SHADE_WALL_OUT       # 3.0 mm
    t_tot = SHADE_WALL_TOT       # 5.2 mm
    in_r = POD_RX - t_tot        # 87.8 mm
    dome_rz = SHADE_Z_TOP - SHADE_Z_DOME0  # 86.0 mm

    # --- 1A. Lower Fluted Hollow Collar (Z = 12.0 .. 78.4 mm) with Verified 4-Start Female Thread ---
    r_min_f = THREAD_R_ROOT + THREAD_CLR_R  # 83.2 mm
    f_ring = Part.makeCylinder(91.0, 20.0, Vector(cx, 0.0, SHADE_Z_BOT)).cut(
        Part.makeCylinder(r_min_f, 22.0, Vector(cx, 0.0, SHADE_Z_BOT - 1.0))
    )
    f_rz = [(81.8, -2.75), (83.2, -2.75), (85.0, -0.95), (85.0, 0.95), (83.2, 2.75), (81.8, 2.75)]
    female_groove = make_helical_4start(cx, f_rz)
    lead_in = Part.makeCone(85.2, r_min_f, 2.0, Vector(cx, 0.0, SHADE_Z_BOT), Vector(0.0, 0.0, 1.0))
    stop_relief = make_annular_sector(cx, STOP_RELIEF_R_IN, STOP_RELIEF_R_OUT, STOP_RELIEF_Z_BOT, STOP_RELIEF_Z_TOP, STOP_RELIEF_DEG_START, STOP_RELIEF_DEG_END)
    f_ring = f_ring.cut(female_groove).cut(lead_in).cut(stop_relief)

    # Upper smooth transition ring (Z=31..78.4, exact 45° inner flare 83.2 -> 87.8 mm)
    up_outer = Part.makeCylinder(91.0, SHADE_Z_REVEAL - 31.0, Vector(cx, 0.0, 31.0))
    up_inner = Part.makeCone(r_min_f, in_r, in_r - r_min_f, Vector(cx, 0.0, 31.0)).fuse(
        Part.makeCylinder(in_r, SHADE_Z_REVEAL - (31.0 + in_r - r_min_f) + 1.0, Vector(cx, 0.0, 31.0 + in_r - r_min_f - 0.1))
    )
    up_ring = up_outer.cut(up_inner)

    # Outer 48-flute skirt strictly at R >= 89.5 mm so ZERO interaction with inner female threads!
    bot_skirt = Part.Face(Part.makePolygon([
        Vector(cx + 89.5, 0.0, SHADE_Z_BOT),
        Vector(cx + 91.0, 0.0, SHADE_Z_BOT),
        Vector(cx + 92.4, 0.0, 17.0),
        Vector(cx + POD_RX - 0.1, 0.0, 21.5),
        Vector(cx + 89.5, 0.0, 21.5),
        Vector(cx + 89.5, 0.0, SHADE_Z_BOT),
    ])).revolve(Vector(cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 360.0)
    fluted_mid = Part.Face(make_fluted_ring(cx, 21.0, POD_RX, POD_RY, amp=FLUTE_AMP, n_flutes=N_FLUTES)).extrude(Vector(0.0, 0.0, 53.8))
    fluted_shell = fluted_mid.cut(Part.makeCylinder(89.5, 56.0, Vector(cx, 0.0, 20.0)))
    top_skirt = Part.Face(Part.makePolygon([
        Vector(cx + 89.5, 0.0, 74.5),
        Vector(cx + POD_RX - 0.1, 0.0, 74.5),
        Vector(cx + POD_RX - 0.5, 0.0, 76.6),
        Vector(cx + POD_RX - 1.6, 0.0, SHADE_Z_REVEAL),
        Vector(cx + 89.5, 0.0, SHADE_Z_REVEAL),
        Vector(cx + 89.5, 0.0, 74.5),
    ])).revolve(Vector(cx, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 360.0)

    # 360° stepped locating spigot on top of Collar (Z = 78.4..81.2 mm)
    spigot = Part.makeCylinder(SPIGOT_R_OUT, SPIGOT_H, Vector(cx, 0.0, SHADE_Z_REVEAL)).cut(
        Part.makeCylinder(SPIGOT_R_IN, SPIGOT_H + 0.4, Vector(cx, 0.0, SHADE_Z_REVEAL - 0.2))
    )
    collar_petg = f_ring.fuse(up_ring).fuse(bot_skirt).fuse(fluted_shell).fuse(top_skirt).fuse(spigot)

    # Fuse 4 external lower half-studs onto Collar (strictly Z <= 78.4 mm)
    stud_lo_proto, stud_hi_proto = build_split_stud_proto()
    for deg in BOLT_ANGLES_DEG:
        sl = stud_lo_proto.copy()
        sl.translate(Vector(0.0, 0.0, SHADE_Z_REVEAL))
        sl.rotate(Vector(0.0, 0.0, 0.0), Vector(0.0, 0.0, 1.0), deg)
        sl.translate(Vector(cx, 0.0, 0.0))
        collar_petg = collar_petg.fuse(sl)

    # Fuse 5 rear/side 45° triangular male alignment teeth onto Collar (0°/60°/90°/120°/180° -> clean front!)
    for deg in ALIGN_TEETH_DEG:
        collar_petg = collar_petg.fuse(make_align_tooth(cx, deg, clearance=0.0))

    # --- 1B. Upper Smooth Big-Face Canopy Shell (Z = 78.4 .. 208.0 mm) ---
    upper_full = make_dome_loft(cx, SHADE_Z_REVEAL, SHADE_Z_DOME0, POD_RX, POD_RY, dome_rz, with_reveal=True)
    # Start mid_vol flush at SHADE_Z_REVEAL (not +0.2) so ZERO 133 mm³ detached bottom ring sliver forms!
    mid_vol = make_dome_loft(cx, SHADE_Z_REVEAL, SHADE_Z_DOME0, POD_RX - t_out, POD_RY - t_out, dome_rz - t_out, with_reveal=False)
    inner_void = make_dome_loft(cx, SHADE_Z_REVEAL - 0.5, SHADE_Z_DOME0, in_r, in_r, dome_rz - t_tot, with_reveal=False)

    upper_alabaster = upper_full.cut(mid_vol).cut(inner_void)
    upper_morandi = mid_vol.cut(inner_void)

    # Big-Face Open Horseshoe Ellipsoid Cutout (Z=105..165 mm width 158–180 mm, top brow Y=+4.8 mm)
    arch_cutter = make_cutter_egg(cx, -92.0, 174.0, 132.0, 114.0, 89.0, tilt_x_deg=-18.0)
    bevel_cutter = make_cutter_egg(cx, -92.0, 174.0, 135.5, 117.5, 92.5, tilt_x_deg=-18.0)

    morandi_lip = upper_alabaster.common(bevel_cutter).cut(arch_cutter)
    upper_alabaster_cut = upper_alabaster.cut(bevel_cutter).cut(arch_cutter)
    lining_accent = upper_morandi.cut(arch_cutter).fuse(morandi_lip)

    # Fuse 4 external upper half-studs onto Dome (strictly Z >= 78.4 mm, R >= 91.35 mm -> 0 spigot/lining touch!)
    dome_petg = upper_alabaster_cut
    for deg in BOLT_ANGLES_DEG:
        sh = stud_hi_proto.copy()
        sh.translate(Vector(0.0, 0.0, SHADE_Z_REVEAL))
        sh.rotate(Vector(0.0, 0.0, 0.0), Vector(0.0, 0.0, 1.0), deg)
        sh.translate(Vector(cx, 0.0, 0.0))
        dome_petg = dome_petg.fuse(sh)

    # Cut 360° female locating spigot recess (+0.20 mm radial & axial clearance) from Dome & Lining
    spigot_recess = Part.makeCylinder(SPIGOT_R_OUT + 0.20, SPIGOT_H + 0.40, Vector(cx, 0.0, SHADE_Z_REVEAL - 0.20)).cut(
        Part.makeCylinder(SPIGOT_R_IN - 0.20, SPIGOT_H + 0.80, Vector(cx, 0.0, SHADE_Z_REVEAL - 0.40))
    )
    dome_petg = dome_petg.cut(spigot_recess)
    lining_accent = lining_accent.cut(spigot_recess)

    # Cut 5 matching 45° triangular V-notches from Dome outer shell ONLY (lining untouched -> 0 light leak!)
    for deg in ALIGN_TEETH_DEG:
        dome_petg = dome_petg.cut(make_align_tooth(cx, deg, clearance=TOOTH_CLR))

    return collar_petg, dome_petg, lining_accent, stud_lo_proto, stud_hi_proto


def build_reference_video_bowl(cx):
    """Exact 304 double-wall stainless steel bowl matching user's video (130 x 62 mm, 68 mm foot)."""
    z_top = RING_PROUD_H + 1.5                # +6.0 mm in tilted frame (+1.5 mm proud above Morandi ring)
    z_foot_bot = z_top - BOWL_TOTAL_H         # -56.0 mm
    z_belly0 = z_foot_bot + BOWL_FOOT_H       # -49.0 mm

    bands = [
        (z_belly0,        41.0, z_belly0 + 9.0,  52.5),
        (z_belly0 + 9.0,  52.5, z_belly0 + 21.0, 60.0),
        (z_belly0 + 21.0, 60.0, z_belly0 + 36.0, 63.8),
        (z_belly0 + 36.0, 63.8, z_top,           65.0),
    ]
    outer = Part.makeCylinder(BOWL_FOOT_OD / 2.0, BOWL_FOOT_H + 1.5, Vector(0, 0, z_foot_bot), Vector(0, 0, 1))
    for z0, r0, z1, r1 in bands:
        outer = outer.fuse(Part.makeCone(r0, r1, z1 - z0 + 0.2, Vector(0, 0, z0), Vector(0, 0, 1)))
    t = BOWL_WALL
    in_bands = [
        (z_belly0 + 5.0,  36.0, z_belly0 + 13.0, 48.0),
        (z_belly0 + 13.0, 48.0, z_belly0 + 24.0, 57.2),
        (z_belly0 + 24.0, 57.2, z_belly0 + 38.0, 61.4),
        (z_belly0 + 38.0, 61.4, z_top + 2.5,     65.0 - t),
    ]
    inner = None
    for z0, r0, z1, r1 in in_bands:
        seg = Part.makeCone(r0, r1, z1 - z0 + 0.2, Vector(0, 0, z0), Vector(0, 0, 1))
        inner = seg if inner is None else inner.fuse(seg)
    bowl_local = outer.cut(inner)
    bowl_local.Placement = tilted_placement(cx, UNIFORM_CENTER_Z)
    return bowl_local


# =============================================================================
# Pure-NumPy High-Contrast Z-Buffered Studio Renderer + Section/Exploded Renderer
# =============================================================================
def save_rgb_png(rgb_float, out_png_path):
    import numpy as np
    arr = np.clip(rgb_float * 255.0 + 0.5, 0, 255).astype(np.uint8)
    h, w, _ = arr.shape
    raw_rows = b"".join(b"\x00" + arr[y].tobytes() for y in range(h))
    def chunk(tag, data):
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    with open(out_png_path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw_rows, 6)) + chunk(b"IEND", b""))


def rasterize_views(colored_solids, view_specs, W=600, H=380, lin_def=0.9, ang_def=0.35):
    import numpy as np
    import MeshPart
    mesh_list = []
    for item in colored_solids:
        m = MeshPart.meshFromShape(Shape=item["shape"], LinearDeflection=lin_def, AngularDeflection=ang_def, Relative=False)
        pts, facets = m.Topology
        if not pts or not facets:
            continue
        v_arr = np.array([[p.x, p.y, p.z] for p in pts], dtype=np.float32)
        t_arr = np.array(facets, dtype=np.int32)
        mesh_list.append((v_arr, t_arr, np.array(item["rgb"], dtype=np.float32), item.get("metallic", 0.0)))

    def render_cam(cam_pos, target, up_vec):
        cam_pos, target, up_vec = [np.array(a, dtype=np.float32) for a in (cam_pos, target, up_vec)]
        fwd = target - cam_pos; fwd /= np.linalg.norm(fwd)
        right = np.cross(fwd, up_vec); right /= np.linalg.norm(right)
        up = np.cross(right, fwd)
        xs = np.concatenate([(v - target) @ right for v, _, _, _ in mesh_list])
        ys = np.concatenate([(v - target) @ up for v, _, _, _ in mesh_list])
        cx_c, cy_c = 0.5 * (xs.min() + xs.max()), 0.5 * (ys.min() + ys.max())
        span = max((xs.max() - xs.min()) / W, (ys.max() - ys.min()) / H) * 1.14
        img = np.ones((H, W, 3), dtype=np.float32) * np.array([0.968, 0.960, 0.946], dtype=np.float32)
        zbuf = np.full((H, W), -1e9, dtype=np.float32)
        l1 = np.array([-0.48, -0.68, 0.56], dtype=np.float32); l1 /= np.linalg.norm(l1)
        l2 = np.array([0.65, 0.32, 0.68], dtype=np.float32); l2 /= np.linalg.norm(l2)
        for v_arr, t_arr, rgb, metallic in mesh_list:
            rel = v_arr - target
            px = ((rel @ right) - cx_c) / span + W * 0.5
            py = H * 0.5 - ((rel @ up) - cy_c) / span
            pz = -(rel @ fwd)
            p0, p1, p2 = v_arr[t_arr[:, 0]], v_arr[t_arr[:, 1]], v_arr[t_arr[:, 2]]
            normals = np.cross(p1 - p0, p2 - p0)
            nlen = np.linalg.norm(normals, axis=1, keepdims=True)
            valid = (nlen[:, 0] > 1e-6)
            normals = normals[valid] / nlen[valid]
            t_v = t_arr[valid]
            if len(t_v) == 0:
                continue
            flip = -(normals @ fwd) < 0
            normals[flip] = -normals[flip]
            ndotl1 = np.clip(normals @ l1, 0.0, 1.0)
            ndotl2 = np.clip(normals @ l2, 0.0, 1.0)
            half1 = l1 - fwd; half1 /= np.linalg.norm(half1)
            spec = np.power(np.clip(normals @ half1, 0.0, 1.0), 30.0) * (0.55 if metallic > 0.5 else 0.08)
            shade = 0.38 + 0.50 * ndotl1 + 0.22 * ndotl2
            cols = np.clip(rgb[None, :] * shade[:, None] + spec[:, None], 0.0, 1.0)
            x0, y0, z0 = px[t_v[:, 0]], py[t_v[:, 0]], pz[t_v[:, 0]]
            x1, y1, z1 = px[t_v[:, 1]], py[t_v[:, 1]], pz[t_v[:, 1]]
            x2, y2, z2 = px[t_v[:, 2]], py[t_v[:, 2]], pz[t_v[:, 2]]
            for k in range(len(t_v)):
                ax, ay, az, bx, by, bz, cx2, cy2, cz = x0[k], y0[k], z0[k], x1[k], y1[k], z1[k], x2[k], y2[k], z2[k]
                minx, maxx = max(0, int(math.floor(min(ax, bx, cx2)))), min(W - 1, int(math.ceil(max(ax, bx, cx2))))
                miny, maxy = max(0, int(math.floor(min(ay, by, cy2)))), min(H - 1, int(math.ceil(max(ay, by, cy2))))
                if minx > maxx or miny > maxy:
                    continue
                area = (bx - ax) * (cy2 - ay) - (cx2 - ax) * (by - ay)
                if abs(area) < 1e-4:
                    continue
                inv_area = 1.0 / area
                gx = np.arange(minx, maxx + 1, dtype=np.float32)[None, :]
                gy = np.arange(miny, maxy + 1, dtype=np.float32)[:, None]
                w0 = ((bx - gx) * (cy2 - gy) - (cx2 - gx) * (by - gy)) * inv_area
                w1 = ((cx2 - gx) * (ay - gy) - (ax - gx) * (cy2 - gy)) * inv_area
                w2 = 1.0 - w0 - w1
                inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
                if not np.any(inside):
                    continue
                z_interp = w0 * az + w1 * bz + w2 * cz
                sub_z = zbuf[miny:maxy + 1, minx:maxx + 1]
                upd = inside & (z_interp > sub_z)
                if np.any(upd):
                    sub_z[upd] = z_interp[upd]
                    img[miny:maxy + 1, minx:maxx + 1][upd] = cols[k]
        return img

    return [render_cam(c, t, u) for (c, t, u) in view_specs]


def export_bin_stl(shp, path, lin_def=0.45, ang_def=0.28):
    import MeshPart
    m = MeshPart.meshFromShape(Shape=shp, LinearDeflection=lin_def, AngularDeflection=ang_def, Relative=False)
    m.write(path)


def write_colored_glb_mm(colored_solids, glb_path):
    buffer_data = bytearray()
    buffer_views, accessors, meshes, nodes, materials = [], [], [], [], []
    def add_bv(raw_bytes, target):
        while len(buffer_data) % 4 != 0:
            buffer_data.append(0)
        off = len(buffer_data); buffer_data.extend(raw_bytes)
        idx = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": off, "byteLength": len(raw_bytes), "target": target})
        return idx
    import MeshPart
    for item in colored_solids:
        if item.get("role") in ("shade", "lining"):
            ld, ad = 0.45, 0.22
        else:
            ld, ad = 0.75, 0.32
        m = MeshPart.meshFromShape(Shape=item["shape"], LinearDeflection=ld, AngularDeflection=ad, Relative=False)
        pts_m, tris = m.Topology
        if not pts_m or not tris:
            continue
        pts = [(v.x, v.z, -v.y) for v in pts_m]
        pos_b, norm_b = bytearray(), bytearray()
        min_p, max_p, vc = [1e9]*3, [-1e9]*3, 0
        for t0, t1, t2 in tris:
            p0, p1, p2 = pts[t0], pts[t1], pts[t2]
            e_max = max(math.dist(p0, p1), math.dist(p1, p2), math.dist(p2, p0))
            assert e_max < 110.0, f"GLB SPIKE in {item['name']}: e_max={e_max:.2f}"
            ux, uy, uz = p1[0]-p0[0], p1[1]-p0[1], p1[2]-p0[2]
            vx, vy, vz = p2[0]-p0[0], p2[1]-p0[1], p2[2]-p0[2]
            nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
            nl = math.sqrt(nx*nx+ny*ny+nz*nz)
            if nl < 1e-9:
                continue
            nx /= nl; ny /= nl; nz /= nl
            for p in (p0, p1, p2):
                pos_b.extend(struct.pack("<fff", *p))
                norm_b.extend(struct.pack("<fff", nx, ny, nz))
                for k in range(3):
                    if p[k] < min_p[k]: min_p[k] = p[k]
                    if p[k] > max_p[k]: max_p[k] = p[k]
                vc += 1
        if vc == 0:
            continue
        bv_p, bv_n = add_bv(pos_b, 34962), add_bv(norm_b, 34962)
        ap, an = len(accessors), len(accessors) + 1
        accessors.append({"bufferView": bv_p, "componentType": 5126, "count": vc, "type": "VEC3", "min": min_p, "max": max_p})
        accessors.append({"bufferView": bv_n, "componentType": 5126, "count": vc, "type": "VEC3"})
        mi = len(materials)
        r, g, b = item["rgb"]
        materials.append({"name": f"m_{item['name']}", "pbrMetallicRoughness": {"baseColorFactor": [r,g,b,1.0], "metallicFactor": item.get("metallic",0.0), "roughnessFactor": item.get("roughness",0.5)}, "doubleSided": True})
        mxi = len(meshes)
        meshes.append({"name": item["name"], "primitives": [{"attributes": {"POSITION": ap, "NORMAL": an}, "material": mi}]})
        nodes.append({"name": item["name"], "mesh": mxi})
    while len(buffer_data) % 4 != 0:
        buffer_data.append(0)
    gltf = {
        "asset": {"version": "2.0", "generator": "FreeCAD-AURA4"},
        "scene": 0,
        "scenes": [{"name": "AURA4_CatFeeder", "nodes": list(range(len(nodes)))}],
        "nodes": nodes, "meshes": meshes, "materials": materials,
        "accessors": accessors, "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(buffer_data)}],
    }
    jb = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(jb) % 4 != 0:
        jb += b" "
    with open(glb_path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12+8+len(jb)+8+len(buffer_data)))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A)); f.write(jb)
        f.write(struct.pack("<II", len(buffer_data), 0x004E4942)); f.write(buffer_data)


# =============================================================================
# Build, Audit & Export AURA-4 Complete Parametric Assembly
# =============================================================================
out_dir = r"C:\Users\ufo00\.gemini\antigravity\scratch\cat_feeder_4bowl\aura4"
os.makedirs(out_dir, exist_ok=True)

plinth_0, core_0, pads_0 = build_pod_plinth_and_core(0.0)
print("[PROGRESS] plinth+core done", flush=True)
ring_0 = build_swappable_bowl_ring(0.0)
collar_0, dome_0, lining_0, stud_lo_proto, stud_hi_proto = build_split_bolted_lampshade(0.0)
assert len(dome_0.Solids) == 1, f"Expected single solid dome_0, got {len(dome_0.Solids)}"
print("[PROGRESS] collar+dome+lining done | dome_solids:", len(dome_0.Solids), flush=True)
nut_flw_body_p, nut_flw_acc_p = build_decorative_nut_proto("flower")
nut_paw_body_p, nut_paw_acc_p = build_decorative_nut_proto("paw")
print("[PROGRESS] decorative nuts done", flush=True)
bowl_0 = build_reference_video_bowl(0.0)

def place_4nuts(nb_p, na_p, cx=0.0):
    b_list, a_list = [], []
    for deg in BOLT_ANGLES_DEG:
        b = nb_p.copy(); b.translate(Vector(0.0, 0.0, SHADE_Z_REVEAL)); b.rotate(Vector(0,0,0), Vector(0,0,1), deg); b.translate(Vector(cx, 0.0, 0.0))
        a = na_p.copy(); a.translate(Vector(0.0, 0.0, SHADE_Z_REVEAL)); a.rotate(Vector(0,0,0), Vector(0,0,1), deg); a.translate(Vector(cx, 0.0, 0.0))
        b_list.append(b); a_list.append(a)
    return Part.makeCompound(b_list), Part.makeCompound(a_list)

nuts_flw_b0, nuts_flw_a0 = place_4nuts(nut_flw_body_p, nut_flw_acc_p, 0.0)
nuts_paw_b0, nuts_paw_a0 = place_4nuts(nut_paw_body_p, nut_paw_acc_p, 0.0)

bridge_comfort_petg_0, bridge_comfort_tpu_0 = build_variable_bridge(-PITCH_COMFORT / 2.0, +PITCH_COMFORT / 2.0)
bridge_tight_petg_0, bridge_tight_tpu_0 = build_variable_bridge(-PITCH_TIGHT / 2.0, +PITCH_TIGHT / 2.0)

bay_cxs = [(i - (NUM_BOWLS - 1) / 2.0) * PITCH_COMFORT for i in range(NUM_BOWLS)]

assembly_items = []
validity_report = []

def register_part(name, role, bay, cx, shp, rgb, metallic=0.0, roughness=0.52, add_to_assembly=True):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shp
    all_s_valid = all(s.isValid() and s.isClosed() for s in shp.Solids) if shp.Solids else False
    rec = {
        "name": name,
        "valid": bool(shp.isValid() and all_s_valid),
        "closed": bool(all(s.isClosed() for s in shp.Solids)) if shp.Solids else False,
        "solids": len(shp.Solids),
        "volume_cm3": round(shp.Volume / 1000.0, 2),
        "bbox_mm": [round(shp.BoundBox.XLength, 2), round(shp.BoundBox.YLength, 2), round(shp.BoundBox.ZLength, 2)],
    }
    validity_report.append(rec)
    if add_to_assembly:
        assembly_items.append({"name": name, "role": role, "bay": bay, "cx": cx, "shape": shp, "rgb": rgb, "metallic": metallic, "roughness": roughness})
    return obj

for i, cx in enumerate(bay_cxs):
    b = i + 1
    tv = Vector(cx, 0.0, 0.0)
    p_shp = plinth_0.copy();   p_shp.translate(tv)
    c_shp = core_0.copy();     c_shp.translate(tv)
    d_shp = pads_0.copy();     d_shp.translate(tv)
    r_shp = ring_0.copy();     r_shp.translate(tv)
    cl_shp = collar_0.copy();  cl_shp.translate(tv)
    dm_shp = dome_0.copy();    dm_shp.translate(tv)
    l_shp = lining_0.copy();   l_shp.translate(tv)
    # Bays 1 & 3: 5-Petal Daisy Blossom twist-nuts; Bays 2 & 4: 4-Toe Cat-Paw twist-nuts!
    is_flower = (b % 2 == 1)
    nb_shp = (nuts_flw_b0 if is_flower else nuts_paw_b0).copy(); nb_shp.translate(tv)
    na_shp = (nuts_flw_a0 if is_flower else nuts_paw_a0).copy(); na_shp.translate(tv)
    nut_tag = "Flower" if is_flower else "CatPaw"
    w_shp = bowl_0.copy();     w_shp.translate(tv)

    register_part(f"Bay{b}_Plinth_TPU",         "plinth",     b, cx, p_shp,  COLOR_TPU_CHARCOAL, 0.0,  0.88)
    register_part(f"Bay{b}_Core_PETG",          "core",       b, cx, c_shp,  COLOR_CORE_CREAM,   0.0,  0.55)
    register_part(f"Bay{b}_BowlPads_TPU",       "pads",       b, cx, d_shp,  COLOR_TPU_CHARCOAL, 0.0,  0.90)
    register_part(f"Bay{b}_BowlRim_Accent",     "ring",       b, cx, r_shp,  MORANDI_COLORS[i],  0.0,  0.36)
    register_part(f"Bay{b}_Collar_Fluted_PETG", "collar",     b, cx, cl_shp, COLOR_ALABASTER,    0.0,  0.48)
    register_part(f"Bay{b}_Dome_Canopy_PETG",   "dome",       b, cx, dm_shp, COLOR_ALABASTER,    0.0,  0.46)
    register_part(f"Bay{b}_Lining_Accent",      "lining",     b, cx, l_shp,  MORANDI_COLORS[i],  0.0,  0.38)
    register_part(f"Bay{b}_TwistNuts_{nut_tag}","nut_body",   b, cx, nb_shp, MORANDI_COLORS[i],  0.0,  0.40)
    register_part(f"Bay{b}_NutInlays_Cream",    "nut_accent", b, cx, na_shp, COLOR_ALABASTER,    0.0,  0.46)
    register_part(f"Bay{b}_RefBowl_130x62",     "bowl",       b, cx, w_shp,  COLOR_BOWL_STEEL,   0.88, 0.16)

for i in range(NUM_BOWLS - 1):
    mid_x = 0.5 * (bay_cxs[i] + bay_cxs[i + 1])
    tv = Vector(mid_x, 0.0, 0.0)
    bp = bridge_comfort_petg_0.copy(); bp.translate(tv)
    bt = bridge_comfort_tpu_0.copy();  bt.translate(tv)
    register_part(f"Bridge{i+1}{i+2}_Comfort_PETG", "bridge_petg", i + 1, mid_x, bp, COLOR_ALABASTER,    0.0, 0.52)
    register_part(f"Bridge{i+1}{i+2}_Comfort_TPU",  "bridge_tpu",  i + 1, mid_x, bt, COLOR_TPU_CHARCOAL, 0.0, 0.88)

tk_p = bridge_tight_petg_0.copy(); tk_p.translate(Vector(0.0, -170.0, 0.0))
tk_t = bridge_tight_tpu_0.copy();  tk_t.translate(Vector(0.0, -170.0, 0.0))
register_part("Optional_TightKey_PETG", "tight_petg", 0, 0.0, tk_p, COLOR_ALABASTER,    0.0, 0.52, add_to_assembly=False)
register_part("Optional_TightKey_TPU",  "tight_tpu",  0, 0.0, tk_t, COLOR_TPU_CHARCOAL, 0.0, 0.88, add_to_assembly=False)

doc.recompute()

print("[PROGRESS] doc recomputed, starting audits...", flush=True)
# =============================================================================
# Pairwise OpenCASCADE Exact Volumetric Interference Audits
# =============================================================================
# Audit Bay 1 full pairwise + Bay1 vs Bay2 cross-bay check (fast, zero redundant helical Bay2 internal repeats!)
overlaps = []
bay1_items = [it for it in assembly_items if it["bay"] == 1 and it["role"] not in ("nut_body", "nut_accent")]
for a in range(len(bay1_items)):
    bb_a = bay1_items[a]["shape"].BoundBox
    for b in range(a + 1, len(bay1_items)):
        bb_b = bay1_items[b]["shape"].BoundBox
        if not bb_a.intersect(bb_b):
            continue
        vol = bay1_items[a]["shape"].common(bay1_items[b]["shape"]).Volume
        if vol > 0.25:
            overlaps.append({"a": bay1_items[a]["name"], "b": bay1_items[b]["name"], "overlap_mm3": round(vol, 3)})

# Single-clasp exact checks in unrotated +X frame (Flower & CatPaw body vs Inlay & both Stud halves!)
for nlbl, nb, na in [("Flower", nut_flw_body_p, nut_flw_acc_p), ("CatPaw", nut_paw_body_p, nut_paw_acc_p)]:
    v_acc = nb.common(na).Volume
    if v_acc > 0.25:
        overlaps.append({"a": f"{nlbl}_Nut", "b": f"{nlbl}_Inlay", "overlap_mm3": round(v_acc, 3)})
    v_s_lo = nb.common(stud_lo_proto).Volume
    v_s_hi = nb.common(stud_hi_proto).Volume
    if v_s_lo > 0.25:
        overlaps.append({"a": f"{nlbl}_Nut", "b": "Stud_Lo", "overlap_mm3": round(v_s_lo, 3)})
    if v_s_hi > 0.25:
        overlaps.append({"a": f"{nlbl}_Nut", "b": "Stud_Hi", "overlap_mm3": round(v_s_hi, 3)})
print("[PROGRESS] static overlaps done:", len(overlaps), flush=True)

# Check Bay 1 <-> Bridge 12 <-> Bay 2 (plinth/core/bridge dovetail clearances!)
b1_pl = [it for it in assembly_items if it["name"] in ("Bay1_Plinth_TPU", "Bay1_Core_PETG", "Bridge12_Comfort_PETG", "Bridge12_Comfort_TPU", "Bay2_Plinth_TPU", "Bay2_Core_PETG")]
for a in range(len(b1_pl)):
    for b in range(a + 1, len(b1_pl)):
        if b1_pl[a]["bay"] == b1_pl[b]["bay"]:
            continue
        if b1_pl[a]["shape"].BoundBox.intersect(b1_pl[b]["shape"].BoundBox):
            vol = b1_pl[a]["shape"].common(b1_pl[b]["shape"]).Volume
            if vol > 0.25:
                overlaps.append({"a": b1_pl[a]["name"], "b": b1_pl[b]["name"], "overlap_mm3": round(vol, 3)})

tight_overlaps = []
p_tl = plinth_0.copy(); p_tl.translate(Vector(-PITCH_TIGHT / 2.0, 0, 0))
c_tl = core_0.copy();   c_tl.translate(Vector(-PITCH_TIGHT / 2.0, 0, 0))
p_tr = plinth_0.copy(); p_tr.translate(Vector(+PITCH_TIGHT / 2.0, 0, 0))
c_tr = core_0.copy();   c_tr.translate(Vector(+PITCH_TIGHT / 2.0, 0, 0))
tight_pairs = [
    ("TightKey_PETG", bridge_tight_petg_0), ("TightKey_TPU", bridge_tight_tpu_0),
    ("Left_Plinth", p_tl), ("Left_Core", c_tl),
    ("Right_Plinth", p_tr), ("Right_Core", c_tr),
]
for a in range(len(tight_pairs)):
    for b in range(a + 1, len(tight_pairs)):
        if not tight_pairs[a][1].BoundBox.intersect(tight_pairs[b][1].BoundBox):
            continue
        vol = tight_pairs[a][1].common(tight_pairs[b][1]).Volume
        if vol > 0.25:
            tight_overlaps.append({"a": tight_pairs[a][0], "b": tight_pairs[b][0], "overlap_mm3": round(vol, 3)})
# Exact radial clearance check for adjacent pods with decorative nuts in Tight mode
max_nut_r = max(math.hypot(STUD_X_SEAT + NUT_FACE_X, 15.0), math.hypot(STUD_X_SEAT + NUT_FACE_X, 14.4))
tight_nut_gap_mm = round(PITCH_TIGHT - 2.0 * max_nut_r, 2)
if tight_nut_gap_mm < 0.0:
    tight_overlaps.append({"a": "Left_Nuts", "b": "Right_Nuts", "overlap_mm3": round(abs(tight_nut_gap_mm), 3)})
print("[PROGRESS] tight overlaps done:", len(tight_overlaps), "nut_gap_mm:", tight_nut_gap_mm, flush=True)

# Decorative Nut Screw-On Trajectory Audit (2-start bottle-cap lead = 10.8 mm across 0°..360°!)
nut_screw_overlaps = []
for deg in (0.0, 30.0, 60.0, 120.0, 180.0, 240.0, 300.0, 360.0):
    dx = STUD_LEAD * deg / 360.0
    ns = nut_flw_body_p.copy()
    ns.rotate(Vector(STUD_X_SEAT, 0.0, 0.0), Vector(1.0, 0.0, 0.0), deg)
    ns.translate(Vector(dx, 0.0, 0.0))
    v_lo = ns.common(stud_lo_proto).Volume
    v_hi = ns.common(stud_hi_proto).Volume
    if v_lo > 0.25 or v_hi > 0.25:
        nut_screw_overlaps.append({"variant": "Flower/CatPaw", "deg": deg, "dx_mm": round(dx, 2), "lo_mm3": round(v_lo, 3), "hi_mm3": round(v_hi, 3)})

# Split-stud 50/50 volume symmetry check strictly inside threaded band (x >= STUD_X_SEAT)
thr_band_lo = Part.makeBox(STUD_LEN + 1.0, 30.0, 20.0, Vector(STUD_X_SEAT, -15.0, -20.0))
thr_band_hi = Part.makeBox(STUD_LEN + 1.0, 30.0, 20.0, Vector(STUD_X_SEAT, -15.0, 0.0))
stud_thr_lo_vol = round(stud_lo_proto.common(thr_band_lo).Volume, 2)
stud_thr_hi_vol = round(stud_hi_proto.common(thr_band_hi).Volume, 2)
stud_split_symmetry_pct = round(100.0 * abs(stud_thr_lo_vol - stud_thr_hi_vol) / max(stud_thr_lo_vol, stud_thr_hi_vol, 1e-6), 3)

# Vertical Lift-Off Lock of Dome Upper Half-Stud inside Seated Decorative Nut (proves real clamping!)
hi_lift_test = stud_hi_proto.copy(); hi_lift_test.translate(Vector(0.0, 0.0, 3.0))
dome_nut_lift_lock_mm3 = round(nut_flw_body_p.common(hi_lift_test).Volume, 2)
nut_pull_test = nut_flw_body_p.copy(); nut_pull_test.translate(Vector(STUD_PITCH * 0.5, 0.0, 0.0))
nut_radial_lock_mm3 = round(stud_lo_proto.common(nut_pull_test).Volume + stud_hi_proto.common(nut_pull_test).Volume, 2)
# Rotational anti-twist lock of 5x 45° triangular alignment teeth (rotating Dome +3.0° vs Collar)
dome_rot_test = dome_0.copy(); dome_rot_test.rotate(Vector(0.0, 0.0, 0.0), Vector(0.0, 0.0, 1.0), 3.0)
dome_align_twist_lock_mm3 = round(collar_0.common(dome_rot_test).Volume, 2)
print("[PROGRESS] nut screw+lock done:", len(nut_screw_overlaps), dome_nut_lift_lock_mm3, nut_radial_lock_mm3, "sym_diff_pct:", stud_split_symmetry_pct, "align_twist_lock:", dome_align_twist_lock_mm3, flush=True)

# Helical Unscrewing Trajectory Audit (Collar/Dome/Lining vs Core/Ring/Bowl; Nuts sit at R>=94.48 > Core R=82.8!)
helical_overlaps = []
for deg in (0.0, 15.0, 31.0, 90.0, 180.0, 240.0):
    dz_hel = THREAD_LEAD * deg / 360.0
    for hname, base_shp in [("Collar", collar_0), ("Dome", dome_0), ("Lining", lining_0)]:
        hshp = base_shp.copy()
        hshp.rotate(Vector(0, 0, 0), Vector(0, 0, 1), deg)
        hshp.translate(Vector(0, 0, dz_hel))
        targets = [("Core", core_0)] if hname == "Collar" else [("Core", core_0), ("Ring", ring_0), ("Bowl", bowl_0)]
        for cname, cshp in targets:
            if hshp.BoundBox.intersect(cshp.BoundBox):
                v = hshp.common(cshp).Volume
                if v > 0.25:
                    helical_overlaps.append({"deg": deg, "dz_mm": round(dz_hel, 2), "hood": hname, "part": cname, "overlap_mm3": round(v, 3)})
print("[PROGRESS] helical unscrew done:", len(helical_overlaps), flush=True)

liftoff_overlaps = []
for dz in (30.0, 60.0, 90.0):
    for hname, base_shp in [("Collar", collar_0), ("Dome", dome_0), ("Lining", lining_0)]:
        hshp = base_shp.copy(); hshp.translate(Vector(0, 0, dz))
        for cname, cshp in [("Core", core_0), ("Ring", ring_0), ("Bowl", bowl_0)]:
            if hshp.BoundBox.intersect(cshp.BoundBox):
                v = hshp.common(cshp).Volume
                if v > 0.25:
                    liftoff_overlaps.append({"dz_mm": dz, "hood": hname, "part": cname, "overlap_mm3": round(v, 3)})

c_pull = collar_0.copy(); c_pull.translate(Vector(0, 0, 3.0))
straight_pull_lock_mm3 = round(core_0.common(c_pull).Volume, 2)

# Big-Face Cat Opening Metrology Audit
big_face_opening = {}
hood_all = dome_0.fuse(lining_0)
for zq in (95, 105, 115, 125, 135, 150, 165, 180):
    sl = hood_all.slice(Vector(0, 0, 1), zq)
    pts = [(p.x, p.y) for w in sl for e in w.Edges for p in e.discretize(24)]
    lp = [p for p in pts if p[0] < -5.0]; rp = [p for p in pts if p[0] > 5.0]
    if lp and rp:
        lf = min(lp, key=lambda p: p[1]); rf = min(rp, key=lambda p: p[1])
        big_face_opening[f"Z_{zq}mm"] = {"width_mm": round(rf[0] - lf[0], 1), "rim_y_mm": round(lf[1], 1)}
sl_x0 = hood_all.slice(Vector(1, 0, 0), 0.0)
x0_pts = [(p.y, p.z) for w in sl_x0 for e in w.Edges for p in e.discretize(24)]
top_brow = min([p for p in x0_pts if p[1] > 120.0], key=lambda p: p[0])
big_face_opening["top_brow_y_mm"] = round(top_brow[0], 1)
big_face_opening["top_brow_z_mm"] = round(top_brow[1], 1)

# =============================================================================
# Export Print-Ready Plates (Centered on Z=0 Bed, Verified <= 200 x 220 mm!)
# =============================================================================
print_plates = {}

def export_plate(tag, parts_dict, z_zero=True):
    all_shps = list(parts_dict.values())
    bb = Part.makeCompound(all_shps).optimalBoundingBox()
    shift = Vector(-0.5 * (bb.XMin + bb.XMax), -0.5 * (bb.YMin + bb.YMax), -bb.ZMin if z_zero else 0.0)
    shifted = []
    stl_files = []
    for suf, shp in parts_dict.items():
        sc = shp.copy(); sc.translate(shift)
        shifted.append(sc)
        sp = os.path.join(out_dir, f"print_aura4_{tag}_{suf}.stl")
        export_bin_stl(sc, sp, lin_def=0.20, ang_def=0.20)
        stl_files.append(sp)
    comp = Part.makeCompound(shifted)
    step_p = os.path.join(out_dir, f"print_aura4_{tag}.step")
    comp.exportStep(step_p)
    bb2 = comp.optimalBoundingBox()
    fits = (min(bb2.XLength, bb2.YLength) <= 200.0 and max(bb2.XLength, bb2.YLength) <= 220.0)
    print_plates[tag] = {
        "step": step_p,
        "stls": stl_files,
        "bbox_mm": [round(bb2.XLength, 2), round(bb2.YLength, 2), round(bb2.ZLength, 2)],
        "fits_200x220_bed": fits,
    }

print("[PROGRESS] exporting plates...", flush=True)
export_plate("plate1a_fluted_collar_x4", {"collar_alabaster_petg": collar_0})
export_plate("plate1b_canopy_dome_x4", {"dome_alabaster_petg": dome_0, "lining_morandi_petg": lining_0})
# Plate 1C: Print decorative twist-nuts flat face-down on bed (0 support, 2-color DEAD-FLUSH multi-nozzle!)
def orient_nut_facedown(nb, na, dx, dy):
    b = nb.copy(); b.rotate(Vector(0.0, 0.0, 0.0), Vector(0.0, 1.0, 0.0), 90.0); b.translate(Vector(dx, dy, STUD_X_SEAT + NUT_FACE_X))
    a = na.copy(); a.rotate(Vector(0.0, 0.0, 0.0), Vector(0.0, 1.0, 0.0), 90.0); a.translate(Vector(dx, dy, STUD_X_SEAT + NUT_FACE_X))
    return b, a
nf_b, nf_a = orient_nut_facedown(nut_flw_body_p, nut_flw_acc_p, -28.0, 0.0)
np_b, np_a = orient_nut_facedown(nut_paw_body_p, nut_paw_acc_p, +28.0, 0.0)
export_plate("plate1c_twist_nuts_x16", {
    "flower_nut_morandi_petg": nf_b, "flower_center_cream_petg": nf_a,
    "catpaw_nut_morandi_petg": np_b, "catpaw_pads_cream_petg": np_a,
})
export_plate("plate2_core_base_x4", {"core_cream_petg": core_0, "plinth_charcoal_tpu": plinth_0, "bowl_pads_tpu": pads_0})
ring_flat = ring_0.copy()
ring_flat.Placement = FreeCAD.Placement(Vector(0, 0, 0), FreeCAD.Rotation(Vector(1, 0, 0), 0.0))
export_plate("plate3_bowl_ring_x4", {"collar_morandi_petg": ring_flat})
export_plate("plate4a_comfort_bridge_x3", {"bridge_alabaster_petg": bridge_comfort_petg_0, "bridge_charcoal_tpu": bridge_comfort_tpu_0})
export_plate("plate4b_tight_key_x3", {"key_alabaster_petg": bridge_tight_petg_0, "key_charcoal_tpu": bridge_tight_tpu_0})

# =============================================================================
# Visual Renders: 4-View Studio Sheet + YZ Cross-Section & Exploded Sheet
# =============================================================================
import numpy as np
studio_png = os.path.join(out_dir, "aura4_studio_4view.png")
W, H = 600, 380
center_all = [0.0, 0.0, 98.0]
views_4 = rasterize_views(assembly_items, [
    ([-520.0, -860.0, 440.0], center_all, [0, 0, 1]),
    ([0.0, -1180.0, 112.0],   center_all, [0, 0, 1]),
    ([-640.0, 0.0, 112.0],    [bay_cxs[0], 0.0, 108.0], [0, 0, 1]),
    ([0.0, -40.0, 1180.0],    center_all, [0, 1, 0]),
], W=W, H=H, lin_def=0.9, ang_def=0.35)
grid4 = np.zeros((H * 2 + 4, W * 2 + 4, 3), dtype=np.float32) + 0.88
grid4[0:H, 0:W] = views_4[0]
grid4[0:H, W + 4:2 * W + 4] = views_4[1]
grid4[H + 4:2 * H + 4, 0:W] = views_4[2]
grid4[H + 4:2 * H + 4, W + 4:2 * W + 4] = views_4[3]
save_rgb_png(grid4, studio_png)

cut_box = Part.makeBox(260.0, 300.0, 300.0, Vector(0.0, -150.0, -20.0))
sec_items = []
for nm, shp, rgb, met in [
    ("Plinth",  plinth_0,    COLOR_TPU_CHARCOAL, 0.0),
    ("Core",    core_0,      COLOR_CORE_CREAM,   0.0),
    ("Pads",    pads_0,      COLOR_TPU_CHARCOAL, 0.0),
    ("Ring",    ring_0,      MORANDI_COLORS[0],  0.0),
    ("Collar",  collar_0,    COLOR_ALABASTER,    0.0),
    ("Dome",    dome_0,      COLOR_ALABASTER,    0.0),
    ("Lining",  lining_0,    MORANDI_COLORS[0],  0.0),
    ("NutsB",   nuts_flw_b0, MORANDI_COLORS[0],  0.0),
    ("NutsA",   nuts_flw_a0, COLOR_ALABASTER,    0.0),
    ("Bowl",    bowl_0,      COLOR_BOWL_STEEL,   0.88),
]:
    cs = shp.common(cut_box)
    if cs.Volume > 0.1:
        sec_items.append({"name": nm, "shape": cs, "rgb": rgb, "metallic": met})

# Exploded Bay 1 (5-petal daisy nuts pulled radially outward + Dome lifted above Collar!)
nut_flw_b_exp = []
nut_flw_a_exp = []
for deg in BOLT_ANGLES_DEG:
    ang = math.radians(deg)
    rv = Vector(28.0 * math.cos(ang), 28.0 * math.sin(ang), 0.0)
    b = nut_flw_body_p.copy(); b.translate(Vector(0.0, 0.0, SHADE_Z_REVEAL)); b.rotate(Vector(0,0,0), Vector(0,0,1), deg); b.translate(rv)
    a = nut_flw_acc_p.copy();  a.translate(Vector(0.0, 0.0, SHADE_Z_REVEAL)); a.rotate(Vector(0,0,0), Vector(0,0,1), deg); a.translate(rv)
    nut_flw_b_exp.append(b); nut_flw_a_exp.append(a)

exp_items = []
for nm, shp, dz, dx, rgb, met in [
    ("Dome",    dome_0,      175.0,   0.0, COLOR_ALABASTER,    0.0),
    ("Lining",  lining_0,    175.0,   0.0, MORANDI_COLORS[0],  0.0),
    ("NutsB",   Part.makeCompound(nut_flw_b_exp), 118.0, 0.0, MORANDI_COLORS[0], 0.0),
    ("NutsA",   Part.makeCompound(nut_flw_a_exp), 118.0, 0.0, COLOR_ALABASTER,   0.0),
    ("Collar",  collar_0,    118.0,   0.0, COLOR_ALABASTER,    0.0),
    ("Bowl",    bowl_0,       66.0,   0.0, COLOR_BOWL_STEEL,   0.88),
    ("Ring",    ring_0,       42.0,   0.0, MORANDI_COLORS[0],  0.0),
    ("Core",    core_0,       16.0,   0.0, COLOR_CORE_CREAM,   0.0),
    ("Pads",    pads_0,       16.0,   0.0, COLOR_TPU_CHARCOAL, 0.0),
    ("Plinth",  plinth_0,    -12.0,   0.0, COLOR_TPU_CHARCOAL, 0.0),
    ("KeyP",    bridge_tight_petg_0,   -12.0, -142.0, COLOR_ALABASTER,    0.0),
    ("KeyT",    bridge_tight_tpu_0,    -12.0, -142.0, COLOR_TPU_CHARCOAL, 0.0),
    ("BrgP",    bridge_comfort_petg_0, -12.0, +154.0, COLOR_ALABASTER,    0.0),
    ("BrgT",    bridge_comfort_tpu_0,  -12.0, +154.0, COLOR_TPU_CHARCOAL, 0.0),
]:
    sc = shp.copy(); sc.translate(Vector(dx, 0.0, dz))
    exp_items.append({"name": nm, "shape": sc, "rgb": rgb, "metallic": met})

W2, H2 = 600, 440
v_sec = rasterize_views(sec_items, [([-420.0, -140.0, 130.0], [10.0, 0.0, 102.0], [0, 0, 1])], W=W2, H=H2, lin_def=0.55, ang_def=0.25)[0]
v_exp = rasterize_views(exp_items, [([-340.0, -700.0, 315.0], [0.0, 0.0, 165.0], [0, 0, 1])], W=W2, H=H2, lin_def=0.60, ang_def=0.26)[0]
sec_exp_png = os.path.join(out_dir, "aura4_section_and_exploded.png")
grid2 = np.zeros((H2, W2 * 2 + 4, 3), dtype=np.float32) + 0.88
grid2[:, 0:W2] = v_sec
grid2[:, W2 + 4:2 * W2 + 4] = v_exp
save_rgb_png(grid2, sec_exp_png)

# Dedicated Top-Front Verification Camera (shows Bay 1 Daisy Blossom + Bay 2 Cat-Paw nuts side-by-side!)
topfront_png = os.path.join(out_dir, "aura4_topfront_check.png")
bay1_and_2 = [it for it in assembly_items if it["bay"] in (1, 2)]
v_tf = rasterize_views(bay1_and_2, [([0.5 * (bay_cxs[0] + bay_cxs[1]) - 60.0, -680.0, 260.0], [0.5 * (bay_cxs[0] + bay_cxs[1]), 0.0, 108.0], [0, 0, 1])], W=860, H=500, lin_def=0.45, ang_def=0.22)[0]
save_rgb_png(v_tf, topfront_png)

# Dedicated V4 Rear Seam Verification Camera (shows 3 rear 45° triangular alignment teeth + symmetric ±30° cat-paw nuts!)
rear_sawtooth_png = os.path.join(out_dir, "aura4_v4_rear_sawtooth.png")
bay2_only = [it for it in assembly_items if it["bay"] == 2]
v_rear = rasterize_views(bay2_only, [([bay_cxs[1], 460.0, 115.0], [bay_cxs[1], 0.0, 96.0], [0, 0, 1])], W=760, H=520, lin_def=0.35, ang_def=0.20)[0]
save_rgb_png(v_rear, rear_sawtooth_png)

print("[PROGRESS] dome solids vols:", [round(s.Volume, 2) for s in dome_0.Solids], flush=True)
# Dedicated V4 Split-Bolt + Rotating Nut + 4-Start Base Thread Engineering Section Close-Up (sliced at θ = 30°!)
bolt_thread_png = os.path.join(out_dir, "aura4_v3_nut_and_thread_closeup.png")
bolt_deg = BOLT_ANGLES_DEG[0]  # 30.0 deg
box_nut = Part.makeBox(40.0, 44.0, 40.0, Vector(78.0, 0.0, 58.0))
box_thr = Part.makeBox(30.0, 40.0, 38.0, Vector(72.0, 0.0, 0.0))
nut_sec_items, thr_sec_items = [], []
for nm, shp, rgb, met in [
    ("Plinth", plinth_0,    COLOR_TPU_CHARCOAL, 0.0),
    ("Core",   core_0,      COLOR_CORE_CREAM,   0.0),
    ("Collar", collar_0,    COLOR_ALABASTER,    0.0),
    ("Dome",   dome_0,      COLOR_ALABASTER,    0.0),
    ("Lining", lining_0,    MORANDI_COLORS[0],  0.0),
    ("NutB",   nuts_paw_b0, MORANDI_COLORS[1],  0.0),
    ("NutA",   nuts_paw_a0, COLOR_ALABASTER,    0.0),
]:
    sr = shp.copy(); sr.rotate(Vector(0, 0, 0), Vector(0, 0, 1), -bolt_deg)
    cn = sr.common(box_nut)
    if cn.Volume > 0.01:
        nut_sec_items.append({"name": nm, "shape": cn, "rgb": rgb, "metallic": met})
    ct = sr.common(box_thr)
    if ct.Volume > 0.01:
        thr_sec_items.append({"name": nm, "shape": ct, "rgb": rgb, "metallic": met})
# Left panel: External split-threaded stud + hollow threaded terracotta cat-paw nut + 360° spigot (Z=60..96 mm)
v_bolt = rasterize_views(nut_sec_items, [([94.0, -90.0, 78.4], [94.0, 0.0, 78.4], [0, 0, 1])], W=560, H=440, lin_def=0.10, ang_def=0.14)[0]
# Right panel: 4-start 45° helical base thread + TPU plinth (Z=0..38 mm)
v_thr = rasterize_views(thr_sec_items, [([84.0, -95.0, 19.0], [84.0, 0.0, 19.0], [0, 0, 1])], W=560, H=440, lin_def=0.12, ang_def=0.16)[0]
grid_bt = np.zeros((440, 560 * 2 + 4, 3), dtype=np.float32) + 0.88
grid_bt[:, 0:560] = v_bolt
grid_bt[:, 564:1124] = v_thr
save_rgb_png(grid_bt, bolt_thread_png)

# =============================================================================
# Deduplicated Quantized (0.15 mm) WebGL Payload + Colored GLB for CAD Viewport
# =============================================================================
def pack_proto(shp, lin_def=0.85, ang_def=0.32):
    import MeshPart
    attempts = [(lin_def, ang_def), (max(lin_def, 0.90), max(ang_def, 0.35)), (1.25, 0.45), (1.8, 0.55)]
    scale = 1.0 / 0.15
    for ld, ad in attempts:
        m = MeshPart.meshFromShape(Shape=shp, LinearDeflection=ld, AngularDeflection=ad, Relative=False)
        pts, facets = m.Topology
        v_map = {}
        verts_q = []
        tris_q = []
        for f0, f1, f2 in facets:
            ids = []
            for idx in (f0, f1, f2):
                p = pts[idx]
                key = (int(round(p.x * scale)), int(round(p.y * scale)), int(round(p.z * scale)))
                vid = v_map.get(key)
                if vid is None:
                    vid = len(verts_q) // 3
                    v_map[key] = vid
                    verts_q.extend(key)
                ids.append(vid)
            if ids[0] != ids[1] and ids[1] != ids[2] and ids[0] != ids[2]:
                tris_q.extend(ids)
        vc = len(verts_q) // 3
        tc = len(tris_q) // 3
        if vc <= 65535:
            vb = struct.pack(f"<{len(verts_q)}h", *verts_q)
            tb = struct.pack(f"<{len(tris_q)}H", *tris_q)
            return {
                "v": base64.b64encode(zlib.compress(vb, 9)).decode("ascii"),
                "t": base64.b64encode(zlib.compress(tb, 9)).decode("ascii"),
                "vc": vc,
                "tc": tc,
            }
    raise ValueError(f"Prototype exceeds uint16 vertex limit even after coarsening: {vc}")

webgl_payload = {
    "q": 0.15,
    "stud_x_seat": STUD_X_SEAT,
    "stud_starts": STUD_STARTS,
    "stud_pitch": STUD_PITCH,
    "stud_lead": STUD_LEAD,
    "stud_twist_deg": STUD_TWIST_DEG,
    "bolt_angles_deg": list(BOLT_ANGLES_DEG),
    "shade_z_reveal": SHADE_Z_REVEAL,
    "pitch_comfort": PITCH_COMFORT,
    "pitch_tight": PITCH_TIGHT,
    "thread_lead": THREAD_LEAD,
    "plinth":      pack_proto(plinth_0,  0.90, 0.35),
    "core":        pack_proto(core_0,    0.90, 0.35),
    "pads":        pack_proto(pads_0,    0.60, 0.35),
    "ring":        pack_proto(ring_0,    0.75, 0.32),
    "collar":      pack_proto(collar_0,  0.70, 0.28),
    "dome":        pack_proto(dome_0,    0.70, 0.28),
    "lining":      pack_proto(lining_0,  0.80, 0.30),
    # Single decorative nut prototypes centered at local (STUD_X_SEAT, 0, 0) for exact radial spin animation!
    "nut_flw_b":   pack_proto(nut_flw_body_p, 0.35, 0.25),
    "nut_flw_a":   pack_proto(nut_flw_acc_p,  0.30, 0.22),
    "nut_paw_b":   pack_proto(nut_paw_body_p, 0.35, 0.25),
    "nut_paw_a":   pack_proto(nut_paw_acc_p,  0.30, 0.22),
    "bowl":        pack_proto(bowl_0,    0.85, 0.32),
    "brg_cp":      pack_proto(bridge_comfort_petg_0, 0.70, 0.35),
    "brg_ct":      pack_proto(bridge_comfort_tpu_0,  0.70, 0.35),
    "brg_tp":      pack_proto(bridge_tight_petg_0,   0.70, 0.35),
    "brg_tt":      pack_proto(bridge_tight_tpu_0,    0.70, 0.35),
    "sec_col":     pack_proto(collar_0.common(cut_box),    0.75, 0.30),
    "sec_dom":     pack_proto(dome_0.common(cut_box),      0.80, 0.30),
    "sec_lin":     pack_proto(lining_0.common(cut_box),    0.85, 0.32),
    "sec_cor":     pack_proto(core_0.common(cut_box),      0.85, 0.32),
    "sec_rng":     pack_proto(ring_0.common(cut_box),      0.75, 0.32),
    "sec_bwl":     pack_proto(bowl_0.common(cut_box),      0.85, 0.32),
    "sec_pln":     pack_proto(plinth_0.common(cut_box),    0.85, 0.35),
    "sec_nut_b":   pack_proto(nuts_flw_b0.common(cut_box), 0.38, 0.26),
    "sec_nut_a":   pack_proto(nuts_flw_a0.common(cut_box), 0.35, 0.24),
}
payload_path = os.path.join(out_dir, "aura4_webgl_payload.json")
with open(payload_path, "w", encoding="utf-8") as f:
    json.dump(webgl_payload, f, separators=(",", ":"))

glb_path = os.path.join(out_dir, "aura4_4bowl_showcase.glb")
write_colored_glb_mm(assembly_items, glb_path)

pod_no_nuts_bb = Part.makeCompound([plinth_0, core_0, collar_0, dome_0, lining_0]).BoundBox
pod_bb = Part.makeCompound([plinth_0, core_0, collar_0, dome_0, lining_0, nuts_flw_b0, nuts_flw_a0]).BoundBox
full_bb = Part.makeCompound([it["shape"] for it in assembly_items]).BoundBox
audit_path = os.path.join(out_dir, "aura4_audit.json")
with open(audit_path, "w", encoding="utf-8") as f:
    json.dump({
        "design_name": "AURA-4 V5 (FDM优化2头瓶盖锯齿功能螺纹 · 240°快拧 · ±30°全对称 · 无缝锥面花朵/猫爪螺母 · 5×45°三角对位齿 · 4头旋合底座)",
        "glb_path": glb_path,
        "studio_png": studio_png,
        "section_exploded_png": sec_exp_png,
        "topfront_check_png": topfront_png,
        "rear_sawtooth_png": rear_sawtooth_png,
        "nut_and_thread_closeup_png": bolt_thread_png,
        "webgl_payload": payload_path,
        "webgl_payload_bytes": os.path.getsize(payload_path),
        "big_face_opening_audit": big_face_opening,
        "alignment_teeth_spec": {
            "type": "5x 45-deg triangular sawtooth interlocking lugs (Collar male) & V-notches (Dome female, lining intact)",
            "teeth_angles_deg": list(ALIGN_TEETH_DEG),
            "base_width_mm": round(2.0 * TOOTH_BASE_HALF, 2),
            "height_mm": TOOTH_H,
            "top_flat_width_mm": round(2.0 * TOOTH_TOP_HALF, 2),
            "flank_clearance_mm": TOOTH_CLR,
            "twist_lock_3deg_mm3": dome_align_twist_lock_mm3,
        },
        "dome_collar_fastener_spec": {
            "type": "4x symmetric (±30°) FDM 2-start asymmetric bottle-cap buttress split-threaded studs (0 metal hardware) + Ø30.0mm 5-petal blossom / Ø28.8mm seamless cat-paw wing-nuts + 360° stepped spigot",
            "bolt_angles_deg": list(BOLT_ANGLES_DEG),
            "stud_x_seat_mm": STUD_X_SEAT,
            "stud_len_mm": STUD_LEN,
            "stud_starts": STUD_STARTS,
            "stud_pitch_mm": STUD_PITCH,
            "stud_lead_mm": STUD_LEAD,
            "stud_root_dia_mm": round(2.0 * STUD_R_ROOT, 2),
            "stud_crest_dia_mm": round(2.0 * STUD_R_CREST, 2),
            "tooth_profile": "Asymmetric FDM zero-support buttress (38° pull-out flank = 52° overhang, 45° print/lead-in flank, 0.86 mm blunt crest, dead-flush face-down inlay)",
            "radial_clearance_mm": STUD_CLR_R,
            "axial_clearance_load_flank_mm": STUD_CLR_AX_LOAD,
            "axial_clearance_ramp_flank_mm": STUD_CLR_AX_RAMP,
            "axial_clearance_total_mm": round(STUD_CLR_AX_LOAD + STUD_CLR_AX_RAMP, 2),
            "twist_deg_to_tighten": STUD_TWIST_DEG,
            "turns_to_tighten": round(STUD_TWIST_DEG / 360.0, 2),
            "stud_thr_lo_vol_mm3": stud_thr_lo_vol,
            "stud_thr_hi_vol_mm3": stud_thr_hi_vol,
            "stud_split_symmetry_diff_pct": stud_split_symmetry_pct,
            "nut_variants": ["Ø30.0mm 5-petal daisy blossom (Bays 1 & 3)", "Ø28.8mm seamless tapered 4-toe cat paw (Bays 2 & 4)"],
            "spigot_radial_mm": [SPIGOT_R_IN, SPIGOT_R_OUT],
            "spigot_z_mm": [SHADE_Z_REVEAL, round(SHADE_Z_REVEAL + SPIGOT_H, 2)],
        },
        "thread_spec": {
            "type": "4-start 45-deg FDM trapezoidal helical twist-lock",
            "starts": THREAD_STARTS,
            "pitch_mm": THREAD_PITCH,
            "lead_mm": THREAD_LEAD,
            "male_root_r_mm": THREAD_R_ROOT,
            "male_crest_r_mm": THREAD_R_CREST,
            "radial_clearance_mm": THREAD_CLR_R,
            "axial_clearance_mm": THREAD_CLR_Z,
            "engagement_z_mm": [THREAD_Z_BOT, THREAD_Z_TOP],
            "clocked_stop_deg": [STOP_DEG_START, STOP_DEG_END],
            "stop_relief_deg": [STOP_RELIEF_DEG_START, STOP_RELIEF_DEG_END],
        },
        "single_pod_no_nuts_bbox_mm": [round(pod_no_nuts_bb.XLength, 2), round(pod_no_nuts_bb.YLength, 2), round(pod_no_nuts_bb.ZLength, 2)],
        "single_pod_bbox_mm": [round(pod_bb.XLength, 2), round(pod_bb.YLength, 2), round(pod_bb.ZLength, 2)],
        "comfort_row_bbox_mm": [round(full_bb.XLength, 2), round(full_bb.YLength, 2), round(full_bb.ZLength, 2)],
        "tight_row_length_mm": round(3 * PITCH_TIGHT + pod_bb.XLength, 2),
        "tight_nut_to_nut_gap_mm": tight_nut_gap_mm,
        "front_bowl_rim_z_mm": round(UNIFORM_CENTER_Z + (RING_PROUD_H + 1.5) * math.cos(math.radians(TILT_DEG)) - (BOWL_TOP_OD / 2.0) * math.sin(math.radians(TILT_DEG)), 2),
        "rear_bowl_rim_z_mm": round(UNIFORM_CENTER_Z + (RING_PROUD_H + 1.5) * math.cos(math.radians(TILT_DEG)) + (BOWL_TOP_OD / 2.0) * math.sin(math.radians(TILT_DEG)), 2),
        "all_valid": all(v["valid"] and v["closed"] for v in validity_report),
        "overlap_count": len(overlaps),
        "overlaps": overlaps,
        "tight_overlap_count": len(tight_overlaps),
        "tight_overlaps": tight_overlaps,
        "nut_screw_overlap_count": len(nut_screw_overlaps),
        "nut_screw_overlaps": nut_screw_overlaps,
        "dome_nut_lift_lock_mm3": dome_nut_lift_lock_mm3,
        "nut_radial_lock_mm3": nut_radial_lock_mm3,
        "dome_align_twist_lock_mm3": dome_align_twist_lock_mm3,
        "helical_unscrew_overlap_count": len(helical_overlaps),
        "helical_overlaps": helical_overlaps,
        "straight_pull_lock_mm3": straight_pull_lock_mm3,
        "liftoff_overlap_count": len(liftoff_overlaps),
        "liftoff_overlaps": liftoff_overlaps,
        "print_plates": print_plates,
        "solids_audit": validity_report,
    }, f, indent=2)

print(
    "AURA4_V5_DONE:",
    len(validity_report), "parts | all_valid:", all(v["valid"] and v["closed"] for v in validity_report),
    "| overlaps:", len(overlaps),
    "| tight_overlaps:", len(tight_overlaps),
    "| nut_screw_overlaps:", len(nut_screw_overlaps),
    "| sym_diff_pct:", stud_split_symmetry_pct,
    "| dome_lift_lock_mm3:", dome_nut_lift_lock_mm3,
    "| nut_radial_lock_mm3:", nut_radial_lock_mm3,
    "| align_twist_lock_mm3:", dome_align_twist_lock_mm3,
    "| helical_overlaps:", len(helical_overlaps),
    "| pull_lock_mm3:", straight_pull_lock_mm3,
    "| liftoff_overlaps:", len(liftoff_overlaps),
    "| payload_KB:", round(os.path.getsize(payload_path) / 1024.0, 1),
)
