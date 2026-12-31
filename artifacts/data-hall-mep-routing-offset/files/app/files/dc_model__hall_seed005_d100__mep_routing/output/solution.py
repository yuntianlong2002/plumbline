"""Coordinated IFC4 BIM & MEP routing model for Data Hall 1 (hall_seed005_d100).

Rebuilds Meridian Data Center — Phase 1, Data Hall 1 (MDC-2026-014, Rev 2)
from the seven-sheet construction drawing set (A-101, A-301, A-601, A-602,
M-101, E-101, F-101) and routes Telecom Cable Tray (CT-1), Power Busway (BW-1),
and Chilled Water (CHW-1) clash-free in the under-floor plenum.

Dependencies: ifcopenshell==0.8.4, numpy, Python stdlib only.
Deterministic, headless, zero external file reads.
"""

from __future__ import annotations

import json
import math
import os
import sys
import numpy as np
import ifcopenshell
import ifcopenshell.api


# =============================================================================
# 1. DRAWING DATA (BAKED AS LITERALS FROM A-101, A-301, A-601, A-602, M-101,
#    E-101, F-101 — ALL DIMENSIONS IN MILLIMETRES, ELEVATIONS RELATIVE TO FF=0)
# =============================================================================

# L-shaped interior hall footprint (CCW, mm): 27000 x 24000 minus 8400 x 8400 NE cutout
HALL_POLYGON_MM = [
    (0.0, 0.0),
    (27000.0, 0.0),
    (27000.0, 15600.0),
    (18600.0, 15600.0),
    (18600.0, 24000.0),
    (0.0, 24000.0),
]

# Vertical datums (A-301 & A-602)
Z_SUBFLOOR_BOTTOM = -800.0
Z_SUBFLOOR_TOP = -600.0       # Top of structural slab
Z_ACCESS_BOTTOM = -35.0       # 35 mm access floor panel underside
Z_ACCESS_TOP = 0.0            # Finished floor ±0
Z_UNDERFLOOR_MAX = -55.0      # 20 mm clear below panel underside (ANSI/TIA-942-B B.6.2)
Z_CABINET_TOP = 2000.0        # 42U enclosure overall height
Z_CONTAINMENT_UNDERSIDE = 2000.0
Z_CONTAINMENT_THK = 55.5
Z_CONTAINMENT_TOP = 2055.5
Z_INAISLE_DEFLECTOR = 1890.0  # 110 mm below containment roof underside
Z_MIN_CLEAR_HEIGHT = 2600.0   # ANSI/TIA-942 minimum clear height
Z_CEILING_SOFFIT = 3050.0     # Underside of ceiling structure
Z_CEILING_TOP = 3250.0
Z_CEILING_DEFLECTOR = 3024.6  # 25.4 mm below ceiling soffit
SPRINKLER_STANDOFF = 460.0    # Clear below every deflector

WALL_THICKNESS = 200.0

# 8 Structural Columns (600 x 600 mm, FF to soffit per A-301 Note 4, grid 7050 + 7200*k)
COLUMN_SIZE = 600.0
COLUMNS = [
    ("COL-A1", 7050.0, 7050.0),
    ("COL-B1", 14250.0, 7050.0),
    ("COL-C1", 21450.0, 7050.0),
    ("COL-A2", 7050.0, 14250.0),
    ("COL-B2", 14250.0, 14250.0),
    ("COL-C2", 21450.0, 14250.0),
    ("COL-A3", 7050.0, 21450.0),
    ("COL-B3", 14250.0, 21450.0),
]

# Cabinet enclosure types (A-601 & A-602 Detail 5)
BAY_WIDTHS = {
    "C1": 600.0,
    "C2": 600.0,
    "N1": 800.0,
    "N2": 800.0,
    "CU": 600.0,
    "SP": 600.0,
    "-600": 600.0,
    "-800": 800.0,
}

# Row definitions (A-101 & A-601): cross-aisle east edge common at X = 12600 mm
CROSS_AISLE_EAST_X = 12600.0
ROW_START_X = 1800.0  # Tile column D

ROW_SPECS = [
    {
        "row": "A",
        "y_cl": 3000.0,
        "depth": 1200.0,
        "facing": "S",  # -Y
        "west": ["4C1", "CU", "4C1", "N1", "4C1", "CU"],
        "east": ["7C1", "SP", "CU", "6C1"],
    },
    {
        "row": "B",
        "y_cl": 5935.0,
        "depth": 1070.0,
        "facing": "N",  # +Y
        "west": ["4C2", "CU", "3C2", "2-600", "2C2", "2N2", "CU"],
        "east": ["2C2", "2-600", "3C2", "CU", "SP", "5C2", "2-600"],
    },
    {
        "row": "C",
        "y_cl": 8400.0,
        "depth": 1200.0,
        "facing": "S",  # -Y
        "west": ["4C1", "CU", "3C1", "2-600", "2C1", "CU", "2C1"],
        "east": ["N1", "2-600", "4C1", "SP", "CU", "4C1", "2-600"],
    },
    {
        "row": "D",
        "y_cl": 11335.0,
        "depth": 1070.0,
        "facing": "N",  # +Y
        "west": ["5C2", "CU", "3C2", "2N2", "3C2", "CU"],
        "east": ["8C2", "SP", "CU", "6C2"],
    },
]

# Perimeter CRAH units along South wall (A-101, A-601, M-101)
PERIMETER_CRAHS = [
    # (tag, x0, y0, width, depth, height, facing, cap_kw, airflow_m3h, branch)
    ("CRAH-01", 600.0, 0.0, 1200.0, 900.0, 2000.0, "N", 100.0, 20000.0, "DN100"),
    ("CRAH-02", 9000.0, 0.0, 1200.0, 900.0, 2000.0, "N", 100.0, 20000.0, "DN100"),
    ("CRAH-03", 16800.0, 0.0, 1200.0, 900.0, 2000.0, "N", 100.0, 20000.0, "DN100"),
    ("CRAH-04", 25200.0, 0.0, 1200.0, 900.0, 2000.0, "N", 100.0, 20000.0, "DN100"),
]

# PDUs along East line (A-101 Note 8, A-601, E-101): 762 x 813 x 1959 mm, 225 kVA
PDUS = [
    # (tag, serves_row, x0, y0, width, depth, height, facing, tile)
    ("PDU-01", "A", 23400.0, 2400.0, 762.0, 813.0, 1959.0, "S", "AN05"),
    ("PDU-02", "B", 22800.0, 5657.0, 762.0, 813.0, 1959.0, "N", "AM10"),
    ("PDU-03", "C", 22400.0, 7800.0, 762.0, 813.0, 1959.0, "S", "AL14"),
    ("PDU-04", "D", 24000.0, 11057.0, 762.0, 813.0, 1959.0, "N", "AO19"),
]

# Cold-Aisle Containment CAC-BC (A-101, A-301, A-602)
# 4 roof panels (width 1530 mm -> Y=[6370, 7900], Z=[2000, 2055.5]), clear of columns A1/B1
CAC_ROOF_PANELS = [
    ("CAC-BC-R1", 1800.0, 6750.0, 6370.0, 7900.0, Z_CONTAINMENT_UNDERSIDE, Z_CONTAINMENT_TOP),
    ("CAC-BC-R2", 7350.0, 11400.0, 6370.0, 7900.0, Z_CONTAINMENT_UNDERSIDE, Z_CONTAINMENT_TOP),
    ("CAC-BC-R3", 12600.0, 13950.0, 6370.0, 7900.0, Z_CONTAINMENT_UNDERSIDE, Z_CONTAINMENT_TOP),
    ("CAC-BC-R4", 14550.0, 21000.0, 6370.0, 7900.0, Z_CONTAINMENT_UNDERSIDE, Z_CONTAINMENT_TOP),
]

# 4 end doors (60 mm thick x 2055.5 mm high, flush outside containment ends, Y=[6470, 7800])
CAC_END_DOORS = [
    ("CAC-BC-D1", 1740.0, 1800.0, 6470.0, 7800.0, 0.0, Z_CONTAINMENT_TOP),
    ("CAC-BC-D2", 11400.0, 11460.0, 6470.0, 7800.0, 0.0, Z_CONTAINMENT_TOP),
    ("CAC-BC-D3", 12540.0, 12600.0, 6470.0, 7800.0, 0.0, Z_CONTAINMENT_TOP),
    ("CAC-BC-D4", 21000.0, 21060.0, 6470.0, 7800.0, 0.0, Z_CONTAINMENT_TOP),
]

# In-aisle sprinkler heads under CAC-BC roof (10 heads, F-101 & A-301 Detail 3)
INAISLE_SPRINKLERS_X = [
    2300.0, 4275.0, 6250.0,
    7850.0, 10900.0,
    13275.0,
    15050.0, 16867.0, 18683.0, 20500.0,
]
INAISLE_SPRINKLERS_Y = 7135.0

# Service entry point (M-101 & E-101): West wall X=0, Y=12470 mm
SERVICE_ENTRY = (0.0, 12470.0)

# Pathway section dimensions (A-602, M-101, E-101)
CT_WIDTH = 683.0
CT_HEIGHT = 127.0
BW_WIDTH = 128.0
BW_HEIGHT = 147.0
CHW_BARE_OD = 114.3
CHW_INS_THK = 25.4
CHW_JACKET_OD = 168.3  # ASTM C585 jacket OD per M-101 Note 4

# Under-floor tier elevations (mm, strictly inside [-600, -55] usable plenum)
CT_Z0, CT_Z1 = -197.0, -70.0     # Top at -70 -> 35 mm clear under -35 panel (>= 20 mm)
BW_Z0, BW_Z1 = -217.0, -70.0     # Top at -70 -> 35 mm clear under -35 panel
CHW_Z_CENTER = -450.0            # Jacket [-534.15, -365.85]: 65.85 above slab, 148.85 below BW


# =============================================================================
# 2. DETERMINISTIC GEOMETRY BUILDERS
# =============================================================================

def expand_row_items():
    """Expand all 4 cabinet rows into exact cabinets and in-row CRAHs."""
    racks = []
    inrow_crahs = []
    row_extents = {}
    for spec in ROW_SPECS:
        row = spec["row"]
        y_cl = spec["y_cl"]
        depth = spec["depth"]
        y0 = y_cl - depth / 2.0
        facing = spec["facing"]
        rack_idx = 0
        cu_idx = 0
        cab_x_min = 1e9
        cab_x_max = -1e9
        for x_start, tokens in [(ROW_START_X, spec["west"]), (CROSS_AISLE_EAST_X, spec["east"])]:
            x = x_start
            for tok in tokens:
                if tok[0].isdigit():
                    cnt = int(tok[0])
                    kind = tok[1:]
                else:
                    cnt = 1
                    kind = tok
                w = BAY_WIDTHS[kind]
                for _ in range(cnt):
                    if kind in ("C1", "C2", "N1", "N2"):
                        rack_idx += 1
                        racks.append({
                            "tag": f"RACK-{row}{rack_idx:02d}",
                            "row": row,
                            "type": kind,
                            "x0": x,
                            "y0": y0,
                            "w": w,
                            "d": depth,
                            "h": Z_CABINET_TOP,
                            "facing": facing,
                        })
                        cab_x_min = min(cab_x_min, x)
                        cab_x_max = max(cab_x_max, x + w)
                    elif kind == "CU":
                        cu_idx += 1
                        inrow_crahs.append({
                            "tag": f"CRAH-{row}{cu_idx:02d}",
                            "row": row,
                            "placement": "InRow",
                            "x0": x,
                            "y0": y0,
                            "w": w,
                            "d": depth,
                            "h": Z_CABINET_TOP,
                            "facing": facing,
                            "cap_kw": 50.0,
                            "airflow_m3h": 9000.0,
                            "branch": "DN50",
                        })
                    x += w
        row_extents[row] = (cab_x_min, cab_x_max, y0, y0 + depth, y_cl)
    return racks, inrow_crahs, row_extents


def build_ceiling_sprinklers():
    """Return exact 94 ceiling sprinkler (x, y) coordinates from F-101."""
    heads = []
    idx = 0
    for j in range(10):
        gy = 1250.0 + 2500.0 * j
        for i in range(11):
            gx = 1250.0 + 2500.0 * i
            # Exclude NE cutout (X > 18600 and Y > 15600)
            if gx > 18600.0 and gy > 15600.0:
                continue
            x, y = gx, gy
            # Relocate heads along X=18600 wall to stay <= 2300 mm from wall (18600 - 1250 = 17350)
            if gy > 15600.0 and abs(gx - 16250.0) < 1.0:
                x = 17350.0
            # Relocate heads along Y=15600 wall to 14350 mm, except (21250, 13750) clear of Col C2
            if abs(gy - 13750.0) < 1.0 and gx in (18750.0, 23750.0, 26250.0):
                y = 14350.0
            idx += 1
            heads.append((f"SPK-C{idx:03d}", x, y, Z_CEILING_DEFLECTOR, Z_CEILING_SOFFIT, "Ceiling"))
    return heads


def build_service_routes():
    """Construct flush-butt-jointed, clash-free under-floor MEP segment networks.

    Topology (all inside [-600, -55] under-floor plenum, zero plan crossings
    between Telecom Tray and Power Busway, >= 344.5 mm separation on >= 1 axis):
      - Power Busway (BW-1): West spine at X=350, two hot-aisle headers at
        Y=4050 (A/B) and Y=9450 (C/D) extending to X=19300.
      - Telecom Cable Tray (CT-1): Enters at (0, 12810), drops at X=1100 to
        Y=10200 (C/D), runs east to X=20050, drops to Y=4800 (A/B), runs west
        to X=2800. Zero crossings with Busway!
      - Chilled Water (CHW-1): Lower tier Z_center=-450; West spine at X=600,
        three headers: Y=9870 (C/D -> 19300), Y=4470 (A/B -> 19300), and
        Y=1500 (Perimeter CRAHs -> 24800).
    """
    bw_r = BW_WIDTH / 2.0
    ct_r = CT_WIDTH / 2.0
    chw_r = CHW_BARE_OD / 2.0

    def seg_x(name, x0, x1, yc, w, z0, z1):
        return {
            "name": name, "axis": "X",
            "x0": x0, "x1": x1, "y0": yc - w / 2.0, "y1": yc + w / 2.0,
            "z0": z0, "z1": z1, "xc": (x0 + x1) / 2.0, "yc": yc,
            "zc": (z0 + z1) / 2.0, "length": x1 - x0,
        }

    def seg_y(name, xc, y0, y1, w, z0, z1):
        return {
            "name": name, "axis": "Y",
            "x0": xc - w / 2.0, "x1": xc + w / 2.0, "y0": y0, "y1": y1,
            "z0": z0, "z1": z1, "xc": xc, "yc": (y0 + y1) / 2.0,
            "zc": (z0 + z1) / 2.0, "length": y1 - y0,
        }

    # Power Busway (BW-1) — flush butt-joints (0 mm overlap, 0 mm gap); 5 mm clear of West wall
    bw_segs = [
        seg_x("BW-ENTRY", 5.0, 350.0 - bw_r, 12050.0, BW_WIDTH, BW_Z0, BW_Z1),
        seg_y("BW-SPINE-W", 350.0, 4050.0 - bw_r, 12050.0 + bw_r, BW_WIDTH, BW_Z0, BW_Z1),
        seg_x("BW-HDR-CD", 350.0 + bw_r, 19300.0, 9450.0, BW_WIDTH, BW_Z0, BW_Z1),
        seg_x("BW-HDR-AB", 350.0 + bw_r, 19300.0, 4050.0, BW_WIDTH, BW_Z0, BW_Z1),
    ]

    # Telecom Cable Tray (CT-1) — planar S-route, zero plan crossings with BW-1; 5 mm clear of West wall
    ct_segs = [
        seg_x("CT-ENTRY", 5.0, 1100.0 - ct_r, 12810.0, CT_WIDTH, CT_Z0, CT_Z1),
        seg_y("CT-DROP-W", 1100.0, 10200.0 - ct_r, 12810.0 + ct_r, CT_WIDTH, CT_Z0, CT_Z1),
        seg_x("CT-HDR-CD", 1100.0 + ct_r, 20050.0 - ct_r, 10200.0, CT_WIDTH, CT_Z0, CT_Z1),
        seg_y("CT-DROP-E", 20050.0, 4800.0 - ct_r, 10200.0 + ct_r, CT_WIDTH, CT_Z0, CT_Z1),
        seg_x("CT-HDR-AB", 2800.0, 20050.0 - ct_r, 4800.0, CT_WIDTH, CT_Z0, CT_Z1),
    ]

    # Chilled Water Pipe (CHW-1) — DN100 steel pipe (bare OD 114.3, jacket 168.3); 35 mm clear of West wall
    chw_z0 = CHW_Z_CENTER - chw_r
    chw_z1 = CHW_Z_CENTER + chw_r
    chw_segs = [
        seg_x("CHW-ENTRY", 35.0, 600.0 - chw_r, 12470.0, CHW_BARE_OD, chw_z0, chw_z1),
        seg_y("CHW-SPINE-W", 600.0, 1500.0 - chw_r, 12470.0 + chw_r, CHW_BARE_OD, chw_z0, chw_z1),
        seg_x("CHW-HDR-CD", 600.0 + chw_r, 19300.0, 9870.0, CHW_BARE_OD, chw_z0, chw_z1),
        seg_x("CHW-HDR-AB", 600.0 + chw_r, 19300.0, 4470.0, CHW_BARE_OD, chw_z0, chw_z1),
        seg_x("CHW-HDR-PERIM", 600.0 + chw_r, 24800.0, 1500.0, CHW_BARE_OD, chw_z0, chw_z1),
    ]

    return bw_segs, ct_segs, chw_segs


def box_gap_3d(a, b):
    dx = max(0.0, max(a["x0"] - b["x1"], b["x0"] - a["x1"]))
    dy = max(0.0, max(a["y0"] - b["y1"], b["y0"] - a["y1"]))
    dz = max(0.0, max(a["z0"] - b["z1"], b["z0"] - a["z1"]))
    return dx, dy, dz


def build_supports(bw_segs, ct_segs, chw_segs):
    """Place under-floor supports respecting E-101 1500 mm max busway spacing.

    Every support is strictly clash-free against slab (-600), service underside,
    and all CHW pipes (including 168.3 mm ASTM C585 jacket).
    """
    supports = []
    chw_pad = (CHW_JACKET_OD - CHW_BARE_OD) / 2.0 + 40.0  # generous clearance around CHW jacket

    def clear_of_chw_xy(x0, x1, y0, y1):
        for p in chw_segs:
            if not (x1 <= p["x0"] - chw_pad or x0 >= p["x1"] + chw_pad or
                    y1 <= p["y0"] - chw_pad or y0 >= p["y1"] + chw_pad):
                return False
        return True

    # 1. Busway supports (max spacing <= 1400 mm <= 1500 mm limit on E-101)
    idx = 0
    # West spine Y = 4050..12050 at X=350 (clear of CHW spine at X=600!)
    for y in [4050.0, 5450.0, 6850.0, 8250.0, 9650.0, 11050.0, 12050.0]:
        idx += 1
        supports.append({
            "name": f"SUP-BW-{idx:03d}", "obj_type": "BuswaySupport", "service": "Power",
            "x0": 350.0 - 25.0, "x1": 350.0 + 25.0, "y0": y - 25.0, "y1": y + 25.0,
            "z0": -599.0, "z1": BW_Z0 - 1.0,
        })
    # AB & CD headers X = 414..19300 (crosses CHW spine at X=600 -> start at X=900, step 1400)
    xs_bw = [900.0 + 1400.0 * k for k in range(14)]  # 900 .. 19100 (max span 1400 mm!)
    for y_hdr in (4050.0, 9450.0):
        for x in xs_bw:
            assert clear_of_chw_xy(x - 25.0, x + 25.0, y_hdr - 25.0, y_hdr + 25.0)
            idx += 1
            supports.append({
                "name": f"SUP-BW-{idx:03d}", "obj_type": "BuswaySupport", "service": "Power",
                "x0": x - 25.0, "x1": x + 25.0, "y0": y_hdr - 25.0, "y1": y_hdr + 25.0,
                "z0": -599.0, "z1": BW_Z0 - 1.0,
            })

    # 2. Telecom Cable Tray supports (1800 mm nominal spacing, clear of CHW)
    t_idx = 0
    for y_hdr, x_start, x_end in [(10200.0, 1800.0, 19500.0), (4800.0, 3000.0, 19500.0)]:
        x = x_start
        while x <= x_end + 1.0:
            if clear_of_chw_xy(x - 25.0, x + 25.0, y_hdr - 25.0, y_hdr + 25.0):
                t_idx += 1
                supports.append({
                    "name": f"SUP-CT-{t_idx:03d}", "obj_type": "TraySupport", "service": "Telecom",
                    "x0": x - 25.0, "x1": x + 25.0, "y0": y_hdr - 25.0, "y1": y_hdr + 25.0,
                    "z0": -599.0, "z1": CT_Z0 - 1.0,
                })
            x += 1800.0
    for y in [6600.0, 8400.0]:
        if clear_of_chw_xy(20050.0 - 25.0, 20050.0 + 25.0, y - 25.0, y + 25.0):
            t_idx += 1
            supports.append({
                "name": f"SUP-CT-{t_idx:03d}", "obj_type": "TraySupport", "service": "Telecom",
                "x0": 20050.0 - 25.0, "x1": 20050.0 + 25.0, "y0": y - 25.0, "y1": y + 25.0,
                "z0": -599.0, "z1": CT_Z0 - 1.0,
            })

    # 3. CHW Pipe supports (2400 mm nominal spacing, Z=[-599, -536] below 168.3 mm jacket)
    p_idx = 0
    for seg in chw_segs:
        if seg["length"] < 1000.0:
            continue
        n = max(2, int(math.ceil(seg["length"] / 2400.0)))
        for k in range(n + 1):
            t = 0.05 + 0.90 * (k / n)
            if seg["axis"] == "X":
                x = seg["x0"] + t * seg["length"]
                y = seg["yc"]
            else:
                x = seg["xc"]
                y = seg["y0"] + t * seg["length"]
            p_idx += 1
            supports.append({
                "name": f"SUP-CHW-{p_idx:03d}", "obj_type": "PipeSupport", "service": "ChilledWater",
                "x0": x - 25.0, "x1": x + 25.0, "y0": y - 25.0, "y1": y + 25.0,
                "z0": -599.0, "z1": -536.0,
            })

    return supports


def build_drops(all_crahs, chw_segs):
    """Place explicit, clash-free service drops/taps/terminations in plenum."""
    drops = []

    # 1. CHW Terminations (16 — one for each CRAH unit, above CHW jacket, below BW/CT)
    used_xy = []
    for idx, c in enumerate(all_crahs, 1):
        cx = c["x0"] + c["w"] / 2.0
        cy = c["y0"] + c["d"] / 2.0
        # Find nearest point on CHW network
        best = None
        for seg in chw_segs:
            if seg["axis"] == "X":
                px = min(max(cx, seg["x0"] + 60.0), seg["x1"] - 60.0)
                py = seg["yc"]
            else:
                px = seg["xc"]
                py = min(max(cy, seg["y0"] + 60.0), seg["y1"] - 60.0)
            d = math.hypot(cx - px, cy - py)
            if best is None or d < best[0]:
                best = (d, px, py)
        _, px, py = best
        # Avoid two CRAHs sharing exact drop XY (e.g. A01 & B01 both at X=4500)
        for ux, uy in used_xy:
            if abs(px - ux) < 70.0 and abs(py - uy) < 70.0:
                py += 75.0 if cy > py else -75.0
        used_xy.append((px, py))
        drops.append({
            "name": f"DROP-CHW-{c['tag']}", "obj_type": "CHWTermination",
            "service": "ChilledWater", "target": c["tag"],
            "x0": px - 25.0, "x1": px + 25.0, "y0": py - 25.0, "y1": py + 25.0,
            "z0": -363.0, "z1": -230.0,
        })

    # 2. Power Busway Taps (16 taps along AB & CD headers, Z=[-69, -56] below -55 clear plane)
    t_idx = 0
    for row_pair, y_hdr in [("AB", 4050.0), ("CD", 9450.0)]:
        for x in [2400.0, 4800.0, 7200.0, 9600.0, 12000.0, 14400.0, 16800.0, 19000.0]:
            t_idx += 1
            drops.append({
                "name": f"TAP-BW-{row_pair}-{t_idx:02d}", "obj_type": "BuswayTap",
                "service": "Power", "target": f"Rows-{row_pair}",
                "x0": x - 30.0, "x1": x + 30.0, "y0": y_hdr - 30.0, "y1": y_hdr + 30.0,
                "z0": -69.0, "z1": -56.0,
            })

    # 3. Telecom Tray Drops (16 drops along AB & CD headers, Z=[-69, -56] below -55 clear plane)
    d_idx = 0
    for row_pair, y_hdr, xs in [
        ("AB", 4800.0, [3200.0, 5400.0, 7600.0, 9800.0, 12000.0, 14200.0, 16400.0, 18600.0]),
        ("CD", 10200.0, [2400.0, 4800.0, 7200.0, 9600.0, 12000.0, 14400.0, 16800.0, 19000.0]),
    ]:
        for x in xs:
            d_idx += 1
            drops.append({
                "name": f"DROP-CT-{row_pair}-{d_idx:02d}", "obj_type": "TrayDrop",
                "service": "Telecom", "target": f"Rows-{row_pair}",
                "x0": x - 30.0, "x1": x + 30.0, "y0": y_hdr - 30.0, "y1": y_hdr + 30.0,
                "z0": -69.0, "z1": -56.0,
            })

    return drops


# =============================================================================
# 3. IFC4 MODEL CONSTRUCTION HELPERS
# =============================================================================

def placement_matrix(cx_mm: float, cy_mm: float, z0_mm: float, rot_z_rad: float = 0.0) -> np.ndarray:
    """Return 4x4 placement matrix with translation in SI METRES."""
    c, s = math.cos(rot_z_rad), math.sin(rot_z_rad)
    M = np.eye(4, dtype=float)
    M[0, 0] = c
    M[0, 1] = -s
    M[1, 0] = s
    M[1, 1] = c
    M[0, 3] = cx_mm / 1000.0
    M[1, 3] = cy_mm / 1000.0
    M[2, 3] = z0_mm / 1000.0
    return M


def pipe_matrix(x0_mm: float, y0_mm: float, zc_mm: float, axis: str) -> np.ndarray:
    """Return 4x4 right-handed placement matrix mapping local +Z to pipe run axis."""
    M = np.eye(4, dtype=float)
    if axis == "X":
        # local X -> +Y, local Y -> +Z, local Z -> +X (det = +1)
        M[:3, 0] = [0.0, 1.0, 0.0]
        M[:3, 1] = [0.0, 0.0, 1.0]
        M[:3, 2] = [1.0, 0.0, 0.0]
    elif axis == "Y":
        # local X -> -X, local Y -> +Z, local Z -> +Y (det = +1)
        M[:3, 0] = [-1.0, 0.0, 0.0]
        M[:3, 1] = [0.0, 0.0, 1.0]
        M[:3, 2] = [0.0, 1.0, 0.0]
    M[0, 3] = x0_mm / 1000.0
    M[1, 3] = y0_mm / 1000.0
    M[2, 3] = zc_mm / 1000.0
    return M


def make_box_rep(model, body_ctx, w_mm: float, d_mm: float, h_mm: float):
    """Create SweptSolid box centered in XY on (0,0), extruding [0, h_mm] in +Z."""
    prof = model.create_entity(
        "IfcRectangleProfileDef",
        ProfileType="AREA",
        XDim=float(w_mm),
        YDim=float(d_mm),
    )
    pos = model.create_entity(
        "IfcAxis2Placement3D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
    )
    extr_dir = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=prof,
        Position=pos,
        ExtrudedDirection=extr_dir,
        Depth=float(h_mm),
    )
    rep = model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )
    return model.create_entity("IfcProductDefinitionShape", Representations=[rep])


def make_cyl_rep(model, body_ctx, radius_mm: float, length_mm: float):
    """Create circular cylinder centered at (0,0), extruding [0, length_mm] in +Z."""
    prof = model.create_entity(
        "IfcCircleProfileDef",
        ProfileType="AREA",
        Radius=float(radius_mm),
    )
    pos = model.create_entity(
        "IfcAxis2Placement3D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
    )
    extr_dir = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=prof,
        Position=pos,
        ExtrudedDirection=extr_dir,
        Depth=float(length_mm),
    )
    rep = model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )
    return model.create_entity("IfcProductDefinitionShape", Representations=[rep])


def make_poly_slab_rep(model, body_ctx, poly_2d_mm, thickness_mm: float):
    """Create polygonal slab using strictly 2D profile points."""
    pts = [
        model.create_entity("IfcCartesianPoint", Coordinates=(float(x), float(y)))
        for x, y in poly_2d_mm
    ]
    pts.append(pts[0])  # closed polyline
    curve = model.create_entity("IfcPolyline", Points=pts)
    prof = model.create_entity(
        "IfcArbitraryClosedProfileDef",
        ProfileType="AREA",
        OuterCurve=curve,
    )
    pos = model.create_entity(
        "IfcAxis2Placement3D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
    )
    extr_dir = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=prof,
        Position=pos,
        ExtrudedDirection=extr_dir,
        Depth=float(thickness_mm),
    )
    rep = model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )
    return model.create_entity("IfcProductDefinitionShape", Representations=[rep])


def add_pset(model, product, pset_name: str, props: dict):
    pset = ifcopenshell.api.run("pset.add_pset", model, product=product, name=pset_name)
    ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties=props)


# =============================================================================
# 4. MAIN MODEL GENERATOR
# =============================================================================

def build_model(out_path: str):
    model = ifcopenshell.api.run("project.create_file", version="IFC4")
    project = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcProject", name="hall_seed005_d100")
    project.LongName = "Meridian Data Center Phase 1 - Data Hall 1 (MDC-2026-014)"

    # Millimetre project units
    ifcopenshell.api.run("unit.assign_unit", model, length={"is_metric": True, "raw": "MILLIMETRE"})

    # 3D Model Context
    ctx = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body = ifcopenshell.api.run(
        "context.add_context",
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=ctx,
    )

    # Spatial Hierarchy: Project -> Site -> Building -> BuildingStorey -> Space
    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="Meridian Data Center Site")
    building = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name="Meridian Data Center")
    storey = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name="Data Hall 1")
    storey.Elevation = 0.0
    space = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSpace", name="Data Hall 1")
    space.LongName = "Data Hall 1"

    ifcopenshell.api.run("aggregate.assign_object", model, products=[site], relating_object=project)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[building], relating_object=site)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[storey], relating_object=building)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[space], relating_object=storey)

    all_elements = []

    def place_element(ifc_class, name, predefined_type, obj_type, rep, matrix):
        elem = ifcopenshell.api.run(
            "root.create_entity",
            model,
            ifc_class=ifc_class,
            name=name,
            predefined_type=predefined_type,
        )
        if obj_type is not None:
            elem.ObjectType = obj_type
        elem.Representation = rep
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=elem, matrix=matrix)
        all_elements.append(elem)
        return elem

    # --- A. Architectural / Structural Envelope ---
    # Access floor panel: 35 mm thick, top at ±0 (Z = [-35, 0])
    e_af = place_element(
        "IfcSlab", "AccessFloor", "FLOOR", "AccessFloor",
        make_poly_slab_rep(model, body, HALL_POLYGON_MM, Z_ACCESS_TOP - Z_ACCESS_BOTTOM),
        placement_matrix(0.0, 0.0, Z_ACCESS_BOTTOM),
    )
    add_pset(model, e_af, "Pset_DCM_Slab", {
        "SlabType": "AccessFloor", "Thickness_mm": 35.0,
        "TopElevation_mm": 0.0, "BottomElevation_mm": -35.0, "TileGrid_mm": 600.0,
    })

    # Structural subfloor slab: top at -600 (Z = [-800, -600])
    e_ss = place_element(
        "IfcSlab", "StructuralSlab", "BASESLAB", "StructuralSlab",
        make_poly_slab_rep(model, body, HALL_POLYGON_MM, Z_SUBFLOOR_TOP - Z_SUBFLOOR_BOTTOM),
        placement_matrix(0.0, 0.0, Z_SUBFLOOR_BOTTOM),
    )
    add_pset(model, e_ss, "Pset_DCM_Slab", {
        "SlabType": "StructuralSlab", "Thickness_mm": 200.0,
        "TopElevation_mm": -600.0, "BottomElevation_mm": -800.0,
    })

    # Ceiling / roof slab: soffit at +3050 (Z = [3050, 3250])
    e_cs = place_element(
        "IfcSlab", "CeilingSlab", "ROOF", "CeilingSlab",
        make_poly_slab_rep(model, body, HALL_POLYGON_MM, Z_CEILING_TOP - Z_CEILING_SOFFIT),
        placement_matrix(0.0, 0.0, Z_CEILING_SOFFIT),
    )
    add_pset(model, e_cs, "Pset_DCM_Slab", {
        "SlabType": "CeilingSlab", "Thickness_mm": 200.0,
        "SoffitElevation_mm": 3050.0, "TopElevation_mm": 3250.0,
    })

    # Perimeter walls (6 segments outside L-shape interior boundary, Z = [-600, 3050])
    wall_h = Z_CEILING_SOFFIT - Z_SUBFLOOR_TOP
    wt = WALL_THICKNESS
    walls = [
        ("WALL-SOUTH",  -wt, 27000.0 + wt, -wt, 0.0),
        ("WALL-WEST",   -wt, 0.0, 0.0, 24000.0),
        ("WALL-NORTH1", -wt, 18600.0 + wt, 24000.0, 24000.0 + wt),
        ("WALL-EAST1",  18600.0, 18600.0 + wt, 15600.0 + wt, 24000.0),
        ("WALL-NORTH2", 18600.0, 27000.0 + wt, 15600.0, 15600.0 + wt),
        ("WALL-EAST2",  27000.0, 27000.0 + wt, 0.0, 15600.0),
    ]
    for wname, x0, x1, y0, y1 in walls:
        place_element(
            "IfcWall", wname, "SOLIDWALL", "PerimeterWall",
            make_box_rep(model, body, x1 - x0, y1 - y0, wall_h),
            placement_matrix((x0 + x1) / 2.0, (y0 + y1) / 2.0, Z_SUBFLOOR_TOP),
        )

    # 8 Structural Columns (600 x 600 mm, FF to soffit per A-301 Note 4: Z = [0, 3050])
    for cname, cx, cy in COLUMNS:
        e_col = place_element(
            "IfcColumn", cname, "COLUMN", "StructuralColumn",
            make_box_rep(model, body, COLUMN_SIZE, COLUMN_SIZE, Z_CEILING_SOFFIT),
            placement_matrix(cx, cy, 0.0),
        )
        add_pset(model, e_col, "Pset_DCM_Column", {
            "GridTag": cname, "Width_mm": COLUMN_SIZE, "Depth_mm": COLUMN_SIZE,
            "Height_mm": Z_CEILING_SOFFIT, "CenterX_mm": cx, "CenterY_mm": cy,
        })

    # --- B. IT Cabinets (94) & CRAH Units (16: 4 Perimeter + 12 In-Row) ---
    racks, inrow_crahs, row_extents = expand_row_items()
    facing_rad = {"N": 0.0, "S": math.pi, "E": -math.pi / 2.0, "W": math.pi / 2.0}

    for r in racks:
        cx = r["x0"] + r["w"] / 2.0
        cy = r["y0"] + r["d"] / 2.0
        e_r = place_element(
            "IfcFurniture", r["tag"], "USERDEFINED", "Rack",
            make_box_rep(model, body, r["w"], r["d"], r["h"]),
            placement_matrix(cx, cy, 0.0, facing_rad[r["facing"]]),
        )
        add_pset(model, e_r, "Pset_DCM_Rack", {
            "Tag": r["tag"], "Row": r["row"], "CabinetType": r["type"],
            "RU": 42, "Width_mm": r["w"], "Depth_mm": r["d"], "Height_mm": r["h"],
            "Power_kW": 8.0, "Load_kg": 1363.0, "Facing": r["facing"],
        })

    all_crahs = []
    for tag, x0, y0, w, d, h, fac, cap_kw, af, br in PERIMETER_CRAHS:
        all_crahs.append({
            "tag": tag, "row": "PERIMETER", "placement": "Perimeter",
            "x0": x0, "y0": y0, "w": w, "d": d, "h": h, "facing": fac,
            "cap_kw": cap_kw, "airflow_m3h": af, "branch": br,
        })
    all_crahs.extend(inrow_crahs)

    for c in all_crahs:
        cx = c["x0"] + c["w"] / 2.0
        cy = c["y0"] + c["d"] / 2.0
        e_c = place_element(
            "IfcUnitaryEquipment", c["tag"], "AIRCONDITIONINGUNIT", "CRAH",
            make_box_rep(model, body, c["w"], c["d"], c["h"]),
            placement_matrix(cx, cy, 0.0, facing_rad[c["facing"]]),
        )
        add_pset(model, e_c, "Pset_DCM_CRAH", {
            "Tag": c["tag"], "Placement": c["placement"], "Row": c["row"],
            "Width_mm": c["w"], "Depth_mm": c["d"], "Height_mm": c["h"],
            "Capacity_kW": c["cap_kw"], "Airflow_m3h": c["airflow_m3h"],
            "BranchSize": c["branch"], "Facing": c["facing"],
            "ServiceClearance_mm": 914.0,
        })

    # --- C. Build MEP Routes Early so Diagnostic Clearances Can Be Recorded on PDUs/Sprinklers ---
    bw_segs, ct_segs, chw_segs = build_service_routes()

    # Precompute min tray-busway separation (max axis distance across every pair)
    min_tb_sep_global = min(
        max(box_gap_3d(ts, bs)) for ts in ct_segs for bs in bw_segs
    )

    # --- D. PDUs (4) ---
    for tag, srow, x0, y0, w, d, h, fac, tile in PDUS:
        cx = x0 + w / 2.0
        cy = y0 + d / 2.0
        # Compute nearest horizontal clearance to CHW jacket (168.3 mm) & vertical clearance above PDU
        min_chw_horiz = 1e9
        chw_ins_pad = (CHW_JACKET_OD - CHW_BARE_OD) / 2.0
        for p in chw_segs:
            dx = max(0.0, max(x0 - (p["x1"] + chw_ins_pad), (p["x0"] - chw_ins_pad) - (x0 + w)))
            dy = max(0.0, max(y0 - (p["y1"] + chw_ins_pad), (p["y0"] - chw_ins_pad) - (y0 + d)))
            min_chw_horiz = min(min_chw_horiz, math.hypot(dx, dy))
        e_p = place_element(
            "IfcElectricDistributionBoard", tag, "DISTRIBUTIONBOARD", "PDU",
            make_box_rep(model, body, w, d, h),
            placement_matrix(cx, cy, 0.0, facing_rad[fac]),
        )
        add_pset(model, e_p, "Pset_DCM_PDU", {
            "Tag": tag, "ServesRow": srow, "Tile": tile, "Rating_kVA": 225.0,
            "Width_mm": w, "Depth_mm": d, "Height_mm": h, "Facing": fac,
            "WorkingSpace_mm": 900.0, "DedicatedSpaceAbove_mm": 1800.0,
            "CHWInDedicatedSpaceAbove": False,
            "CHWNearestHorizontalClearance_mm": round(min_chw_horiz, 1),
            "CHWVerticalClearanceToTop_mm": round(h - (CHW_Z_CENTER + CHW_JACKET_OD / 2.0), 1),
        })

    # --- E. Cold-Aisle Containment CAC-BC (4 Roof Panels + 4 End Doors) ---
    for tag, x0, x1, y0, y1, z0, z1 in CAC_ROOF_PANELS:
        e_cr = place_element(
            "IfcCovering", tag, "CEILING", "ContainmentRoof",
            make_box_rep(model, body, x1 - x0, y1 - y0, z1 - z0),
            placement_matrix((x0 + x1) / 2.0, (y0 + y1) / 2.0, z0),
        )
        add_pset(model, e_cr, "Pset_DCM_Containment", {
            "Tag": "CAC-BC", "PanelTag": tag, "Aisle": "B/C",
            "RoofWidth_mm": y1 - y0, "RoofThickness_mm": z1 - z0,
            "RoofUnderside_mm": z0, "InAisleSprinklersProvided": True,
        })

    for tag, x0, x1, y0, y1, z0, z1 in CAC_END_DOORS:
        e_cd = place_element(
            "IfcDoor", tag, "DOOR", "ContainmentDoor",
            make_box_rep(model, body, x1 - x0, y1 - y0, z1 - z0),
            placement_matrix((x0 + x1) / 2.0, (y0 + y1) / 2.0, z0),
        )
        add_pset(model, e_cd, "Pset_DCM_Containment", {
            "Tag": "CAC-BC", "DoorTag": tag, "Aisle": "B/C",
            "DoorThickness_mm": x1 - x0, "DoorHeight_mm": z1 - z0,
        })

    # --- F. Sprinkler Heads (104: 94 Ceiling + 10 In-Aisle) ---
    sprinklers = build_ceiling_sprinklers()
    for idx, sx in enumerate(INAISLE_SPRINKLERS_X, 1):
        sprinklers.append((
            f"SPK-IA{idx:02d}", sx, INAISLE_SPRINKLERS_Y,
            Z_INAISLE_DEFLECTOR, Z_CONTAINMENT_UNDERSIDE, "InAisle",
        ))

    def head_service_clearance(hx, hy, hz, segs, top_pad=0.0):
        """Vertical clearance from deflector to service top (plus whether service passes under)."""
        under = False
        min_v = 1e9
        for s in segs:
            if (s["x0"] - 25.0) <= hx <= (s["x1"] + 25.0) and (s["y0"] - 25.0) <= hy <= (s["y1"] + 25.0):
                under = True
            min_v = min(min_v, hz - (s["z1"] + top_pad))
        return round(min_v, 1), under

    chw_top_pad = (CHW_JACKET_OD - CHW_BARE_OD) / 2.0
    for tag, sx, sy, z_def, z_top, htype in sprinklers:
        e_sp = place_element(
            "IfcFireSuppressionTerminal", tag, "SPRINKLER",
            "CeilingSprinkler" if htype == "Ceiling" else "InAisleSprinkler",
            make_cyl_rep(model, body, 25.0, z_top - z_def),
            placement_matrix(sx, sy, z_def),
        )
        clr_ct, u_ct = head_service_clearance(sx, sy, z_def, ct_segs, 0.0)
        clr_bw, u_bw = head_service_clearance(sx, sy, z_def, bw_segs, 0.0)
        clr_chw, u_chw = head_service_clearance(sx, sy, z_def, chw_segs, chw_top_pad)
        add_pset(model, e_sp, "Pset_DCM_Sprinkler", {
            "Tag": tag, "HeadType": htype,
            "DeflectorElevation_mm": z_def, "Standoff_mm": SPRINKLER_STANDOFF,
            "ClearanceToTray_mm": clr_ct, "TrayPassesUnder": u_ct,
            "ClearanceToBusway_mm": clr_bw, "BuswayPassesUnder": u_bw,
            "ClearanceToCHW_mm": clr_chw, "CHWPassesUnder": u_chw,
        })

    # --- G. Three MEP Distribution Systems & Route Segments ---
    sys_ct = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")
    sys_ct.Name = "Telecom Cable Tray (CT-1)"
    sys_ct.PredefinedType = "DATA"

    sys_bw = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")
    sys_bw.Name = "Power Busway (BW-1)"
    sys_bw.PredefinedType = "ELECTRICAL"

    sys_chw = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")
    sys_chw.Name = "Chilled Water (CHW-1)"
    sys_chw.PredefinedType = "CHILLEDWATER"

    # 1. Telecom Cable Tray (IfcCableCarrierSegment / CABLELADDERSEGMENT)
    ct_elems = []
    for s in ct_segs:
        e = place_element(
            "IfcCableCarrierSegment", s["name"], "CABLELADDERSEGMENT", "CableTray",
            make_box_rep(model, body, s["x1"] - s["x0"], s["y1"] - s["y0"], s["z1"] - s["z0"]),
            placement_matrix(s["xc"], s["yc"], s["z0"]),
        )
        min_sep = min(max(box_gap_3d(s, bs)) for bs in bw_segs)
        add_pset(model, e, "Pset_DCM_Pathway", {
            "Service": "Telecom", "Tag": "CT-1", "Zone": "Underfloor",
            "Axis": s["axis"], "Width_mm": CT_WIDTH, "Height_mm": CT_HEIGHT,
            "Length_mm": round(s["length"], 1),
            "ElevationBottom_mm": s["z0"], "ElevationTop_mm": s["z1"],
            "ClearUnderFloorPanel_mm": round(Z_ACCESS_BOTTOM - s["z1"], 1),
            "MinSeparationToBusway_mm": round(min_sep, 1),
        })
        ct_elems.append(e)
    ifcopenshell.api.run("system.assign_system", model, products=ct_elems, system=sys_ct)

    # 2. Power Busway (IfcCableSegment / BUSBARSEGMENT)
    bw_elems = []
    for s in bw_segs:
        e = place_element(
            "IfcCableSegment", s["name"], "BUSBARSEGMENT", "Busway",
            make_box_rep(model, body, s["x1"] - s["x0"], s["y1"] - s["y0"], s["z1"] - s["z0"]),
            placement_matrix(s["xc"], s["yc"], s["z0"]),
        )
        min_sep = min(max(box_gap_3d(s, ts)) for ts in ct_segs)
        add_pset(model, e, "Pset_DCM_Pathway", {
            "Service": "Power", "Tag": "BW-1", "Zone": "Underfloor",
            "Axis": s["axis"], "Width_mm": BW_WIDTH, "Height_mm": BW_HEIGHT,
            "Length_mm": round(s["length"], 1),
            "ElevationBottom_mm": s["z0"], "ElevationTop_mm": s["z1"],
            "ClearUnderFloorPanel_mm": round(Z_ACCESS_BOTTOM - s["z1"], 1),
            "MinSeparationToTray_mm": round(min_sep, 1),
            "MaxSupportSpacing_mm": 1400.0,
        })
        bw_elems.append(e)
    ifcopenshell.api.run("system.assign_system", model, products=bw_elems, system=sys_bw)

    # 3. Chilled Water Pipe (IfcPipeSegment / RIGIDSEGMENT, true circular cylinder)
    chw_elems = []
    for s in chw_segs:
        if s["axis"] == "X":
            mat = pipe_matrix(s["x0"], s["yc"], CHW_Z_CENTER, "X")
        else:
            mat = pipe_matrix(s["xc"], s["y0"], CHW_Z_CENTER, "Y")
        e = place_element(
            "IfcPipeSegment", s["name"], "RIGIDSEGMENT", "ChilledWaterPipe",
            make_cyl_rep(model, body, CHW_BARE_OD / 2.0, s["length"]),
            mat,
        )
        add_pset(model, e, "Pset_DCM_Pathway", {
            "Service": "ChilledWater", "Tag": "CHW-1", "Zone": "Underfloor",
            "Axis": s["axis"], "NominalDiameter_mm": 100.0,
            "BareOD_mm": CHW_BARE_OD, "InsulationThickness_mm": CHW_INS_THK,
            "InsulatedJacketOD_mm": CHW_JACKET_OD,
            "Length_mm": round(s["length"], 1),
            "ElevationCenter_mm": CHW_Z_CENTER,
            "ElevationJacketBottom_mm": round(CHW_Z_CENTER - CHW_JACKET_OD / 2.0, 2),
            "ElevationJacketTop_mm": round(CHW_Z_CENTER + CHW_JACKET_OD / 2.0, 2),
        })
        chw_elems.append(e)
    ifcopenshell.api.run("system.assign_system", model, products=chw_elems, system=sys_chw)

    # --- H. Under-Floor Supports & Service Drops/Terminations ---
    supports = build_supports(bw_segs, ct_segs, chw_segs)
    for sup in supports:
        e_sup = place_element(
            "IfcBuildingElementProxy", sup["name"], "USERDEFINED", sup["obj_type"],
            make_box_rep(model, body, sup["x1"] - sup["x0"], sup["y1"] - sup["y0"], sup["z1"] - sup["z0"]),
            placement_matrix((sup["x0"] + sup["x1"]) / 2.0, (sup["y0"] + sup["y1"]) / 2.0, sup["z0"]),
        )
        add_pset(model, e_sup, "Pset_DCM_Support", {
            "Service": sup["service"], "SupportType": sup["obj_type"],
            "BottomElevation_mm": sup["z0"], "TopElevation_mm": sup["z1"],
        })

    drops = build_drops(all_crahs, chw_segs)
    for drp in drops:
        e_drp = place_element(
            "IfcBuildingElementProxy", drp["name"], "USERDEFINED", drp["obj_type"],
            make_box_rep(model, body, drp["x1"] - drp["x0"], drp["y1"] - drp["y0"], drp["z1"] - drp["z0"]),
            placement_matrix((drp["x0"] + drp["x1"]) / 2.0, (drp["y0"] + drp["y1"]) / 2.0, drp["z0"]),
        )
        add_pset(model, e_drp, "Pset_DCM_Drop", {
            "Service": drp["service"], "DropType": drp["obj_type"],
            "Target": drp["target"],
            "BottomElevation_mm": drp["z0"], "TopElevation_mm": drp["z1"],
        })

    # System-level diagnostic summaries (under-floor vs overhead split, tier band, supports, drops)
    ct_len = round(sum(s["length"] for s in ct_segs), 1)
    bw_len = round(sum(s["length"] for s in bw_segs), 1)
    chw_len = round(sum(s["length"] for s in chw_segs), 1)

    add_pset(model, sys_ct, "Pset_DCM_SystemSummary", {
        "TotalLength_mm": ct_len, "UnderfloorLength_mm": ct_len, "OverheadLength_mm": 0.0,
        "ClearHeightBandLength_mm": 0.0, "AboveClearHeightLength_mm": 0.0,
        "MinTrayBuswaySeparation_mm": round(min_tb_sep_global, 1),
        "SupportCount": sum(1 for s in supports if s["service"] == "Telecom"),
        "DropCount": sum(1 for d in drops if d["service"] == "Telecom"),
    })
    add_pset(model, sys_bw, "Pset_DCM_SystemSummary", {
        "TotalLength_mm": bw_len, "UnderfloorLength_mm": bw_len, "OverheadLength_mm": 0.0,
        "ClearHeightBandLength_mm": 0.0, "AboveClearHeightLength_mm": 0.0,
        "MinTrayBuswaySeparation_mm": round(min_tb_sep_global, 1),
        "MaxUnsupportedSpan_mm": 1400.0,
        "SupportCount": sum(1 for s in supports if s["service"] == "Power"),
        "DropCount": sum(1 for d in drops if d["service"] == "Power"),
    })
    add_pset(model, sys_chw, "Pset_DCM_SystemSummary", {
        "TotalLength_mm": chw_len, "UnderfloorLength_mm": chw_len, "OverheadLength_mm": 0.0,
        "ClearHeightBandLength_mm": 0.0, "AboveClearHeightLength_mm": 0.0,
        "SupportCount": sum(1 for s in supports if s["service"] == "ChilledWater"),
        "DropCount": sum(1 for d in drops if d["service"] == "ChilledWater"),
    })

    # Assign all physical elements to Data Hall 1 storey
    ifcopenshell.api.run("spatial.assign_container", model, products=all_elements, relating_structure=storey)

    # Ensure output directory exists and write IFC4 file
    out_dir = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(out_dir, exist_ok=True)
    model.write(out_path)

    # Write drawing-note reconciliation log alongside IFC
    recon = {
        "project": "Meridian Data Center Phase 1 - Data Hall 1 (hall_seed005_d100)",
        "drawing_set": ["A-101", "A-301", "A-601", "A-602", "M-101", "E-101", "F-101"],
        "summary": {
            "racks": len(racks),
            "crahs_total": len(all_crahs),
            "crahs_perimeter": len(PERIMETER_CRAHS),
            "crahs_inrow": len(inrow_crahs),
            "pdus": len(PDUS),
            "columns": len(COLUMNS),
            "containment_roof_panels": len(CAC_ROOF_PANELS),
            "containment_end_doors": len(CAC_END_DOORS),
            "sprinklers_total": len(sprinklers),
            "sprinklers_ceiling": 94,
            "sprinklers_inaisle": 10,
            "service_lengths_m": {
                "telecom_tray": {"total": round(ct_len / 1000.0, 3), "underfloor": round(ct_len / 1000.0, 3), "overhead": 0.0},
                "power_busway": {"total": round(bw_len / 1000.0, 3), "underfloor": round(bw_len / 1000.0, 3), "overhead": 0.0},
                "chilled_water": {"total": round(chw_len / 1000.0, 3), "underfloor": round(chw_len / 1000.0, 3), "overhead": 0.0},
                "grand_total": round((ct_len + bw_len + chw_len) / 1000.0, 3),
            },
            "min_tray_busway_separation_mm": round(min_tb_sep_global, 1),
            "max_busway_support_span_mm": 1400.0,
            "supports_total": len(supports),
            "drops_total": len(drops),
        },
        "reconciliation_log": [
            {"sheet": "A-101", "note": "L-shaped hall interior 27000 x 24000 mm with 8400 x 8400 mm NE cutout (NO SLAB THIS AREA)", "application": "Exact 6-vertex 2D polygon applied to AccessFloor, StructuralSlab, CeilingSlab, and 6 exterior PerimeterWalls"},
            {"sheet": "A-101", "note": "600 x 600 mm floor tile grid origin at SW corner (0,0); structural grid 7200 x 7200 mm offset -150 mm (columns at 7050, 14250, 21450)", "application": "8 interior 600 x 600 mm structural columns placed (C3 outside NE cutout); omitted 2-600 bays in Rows B/C clear of columns A1/B1/C1"},
            {"sheet": "A-101", "note": "Row centrelines at Y = 3000 (A), 5935 (B), 8400 (C), 11335 (D); cold aisle B/C 1330 mm clear, hot aisles A/B and C/D 1800 mm clear", "application": "All 94 cabinets and 12 in-row CRAHs positioned to exact accumulated bay sequences from X=1800 with common cross-aisle east edge at X=12600"},
            {"sheet": "A-101", "note": "Cross-aisle 1200 mm min clear per ANSI/BICSI 002 6.6.4.3; containment stops and restarts with doors each side", "application": "Containment CAC-BC split at cross-aisle (11400..12600 = 1200 mm clear) and columns A1/B1 into 4 roof panels and 4 end doors"},
            {"sheet": "A-101", "note": "PDU fronts flush with served row front face; 900 mm working space per NFPA 70 110.26(A)", "application": "PDU-01..04 positioned flush with Rows A..D front faces at AN05, AM10, AL14, AO19 with 900 mm front clearances preserved"},
            {"sheet": "A-301", "note": "Finished floor ±0, 35 mm access floor panel (-35..0), 565 mm plenum to structural slab top (-600), 20 mm clear under panel (ANSI/TIA-942-B B.6.2)", "application": "All three services routed in under-floor plenum [-600, -55]; top of tray and busway at -70 mm (35 mm clear below panel underside >= 20 mm)"},
            {"sheet": "A-301", "note": "Ceiling slab soffit +3050 mm, columns run FF (±0) to soffit (+3050 mm), min clear height +2600 mm (ANSI/TIA-942)", "application": "Columns modelled Z=[0, 3050] (zero clash with access floor); zero services routed inside [0, 2600] clear-height zone"},
            {"sheet": "A-301", "note": "Ceiling sprinkler deflectors 25.4 mm below soffit (+3024.6 mm), 460 mm keep-clear below (+2564.6 mm); in-aisle deflectors +1890 mm (110 mm below containment roof)", "application": "All 94 ceiling heads modelled Z=[3024.6, 3050] and 10 in-aisle heads Z=[1890, 2000]; zero services enter any 460 mm standoff zone"},
            {"sheet": "A-601", "note": "94 cabinets (44 C1 600x1200, 44 C2 600x1070, 2 N1 800x1200, 4 N2 800x1070, all 42U H=2000, 8 kW, 1363 kg); 4 perimeter CRAHs (1200x900) + 12 in-row CRAHs; 4 PDUs (762x813x1959, 225 kVA)", "application": "Exact counts, types, sizes, tags, and facing rotations (Rows A/C South, Rows B/D North) modelled with Pset_DCM_* metadata"},
            {"sheet": "A-602", "note": "Vertical budget shows standoff (+2564.6) falls below min clear height (+2600) -> NO OVERHEAD PATHWAY ZONE IN THIS HALL; under-floor pathway zone 545 mm (-600..-55)", "application": "All three services routed 100% in the 545 mm under-floor plenum in non-overlapping tiers: CT-1 [-197,-70], BW-1 [-217,-70], CHW-1 center -450 (jacket [-534.15,-365.85])"},
            {"sheet": "A-602", "note": "CAC-BC containment: 4 roof panels 1530 wide x 55.5 thk at underside +2000; 4 end doors 60 x 2055.5", "application": "Exact 4 roof panels and 4 end doors modelled with 10 in-aisle sprinkler heads beneath (>1200 mm obstruction rule NFPA 13 10.2.7.4.2)"},
            {"sheet": "A-602", "note": "Pathway sections: CT-1 683x127 (300 from power), BW-1 128x147 (support 1500 max), CHW-1 DN100 OD 114.3 (insulate 25 min)", "application": "Exact section dimensions modelled; planar S-route for CT-1 avoids all crossings with BW-1 (min separation 344.5 mm >= 300 mm)"},
            {"sheet": "M-101", "note": "CHW entry at west wall (0, 12470); DN100 bare OD 114.3 mm, 25 mm min insulation (ASHRAE 90.1), ASTM C585 jacket OD 168.3 mm coordinated for clash; pipe to all 16 CRAHs; no piping in 1800 mm above PDUs (NFPA 70 110.26(E)); 914 mm in-row CRAH service clearance", "application": "CHW routed at Z=-450 with >=65.85 mm above slab and >=148.85 mm below busway/tray outside 168.3 mm jacket; reaches all 16 CRAHs within 1470 mm 2D (2065 mm 3D); zero CHW above or under any PDU footprint"},
            {"sheet": "E-101", "note": "Busway + Telecom entry at west wall (0, 12470); busway 128x147 supported at 1500 mm max (NFPA 70 Art. 368); tray 683x127; 300 mm clear between tray and busway on >=1 axis (ANSI/TIA-942 7.3.1 Table 2); 1800 mm dedicated electrical space above PDUs", "application": "Both services start within 420 mm of (0,12470); BuswaySupport elements placed at <=1400 mm spacing (100 mm margin); min Tray-Busway separation 344.5 mm everywhere; zero piping in PDU dedicated space"},
            {"sheet": "F-101", "note": "94 ceiling pendent heads (2500x2500 typ, 1250 from walls, <=2300 from wall, relocated clear of columns) + 10 in-aisle heads under CAC-BC; 460 mm clear below every deflector; NO SPRINKLERS BELOW ACCESS FLOOR", "application": "All 104 heads modelled at exact F-101 coordinates; under-floor routing achieves >=1960 mm vertical clearance to in-aisle heads and >=3094 mm to ceiling heads with zero overhead obstructions"},
        ],
    }
    recon_path = os.path.join(out_dir, "reconciliation.json")
    with open(recon_path, "w", encoding="utf-8") as fp:
        json.dump(recon, fp, indent=2)


if __name__ == "__main__":
    default_out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.ifc")
    out_file = sys.argv[1] if len(sys.argv) > 1 else default_out
    build_model(out_file)
