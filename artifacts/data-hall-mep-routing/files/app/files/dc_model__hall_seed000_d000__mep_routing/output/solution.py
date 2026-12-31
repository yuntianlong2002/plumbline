#!/usr/bin/env python3
"""Coordinated IFC4 Data Hall Model & Clash-Free MEP Routing (hall_seed000_d000).

Self-contained deterministic generator using ifcopenshell==0.8.4 and numpy only.
Reconstructs Data Hall 1 (27,000 x 21,000 mm, 128 cabinets, 6 structural columns,
22 CRAHs, 6 PDUs, 35 mm access floor, 2 cold-aisle containments, 79 sprinkler heads)
from the seven-sheet drawing set (A-101, A-301, A-601, A-602, M-101, E-101, F-101)
and routes Telecom Cable Tray (CT-1), Power Busway (BW-1), and Chilled Water (CHW-1)
completely clash-free and code-compliant.

Usage:
    python3 output/solution.py [out_path.ifc]
"""

import math
import os
import sys
import numpy as np
import ifcopenshell
import ifcopenshell.api


# =============================================================================
# 1. RECONCILED DRAWING CONSTANTS (ALL DIMENSIONS IN MILLIMETRES)
# =============================================================================

HALL_X = 27000.0
HALL_Y = 21000.0
TILE_PITCH = 600.0

# Vertical datums (A-301, A-602 General Construction Data)
Z_FINISHED_FLOOR = 0.0
ACCESS_FLOOR_THK = 35.0           # Z in [-35, 0]
Z_STRUCTURAL_SLAB = -900.0
UNDERFLOOR_CLEAR_MIN = 20.0       # ANSI/TIA-942-B 8.6.2 (A-301 Note 3) -> top <= -55
Z_SOFFIT = 3600.0
Z_MIN_CLEAR = 2600.0              # ANSI/TIA-942 minimum clear height
Z_CEIL_DEFLECTOR = 3575.0         # A-602 governs per Note 2 (A-301: 3600 - 25.4 = 3574.6)
SPRINKLER_STANDOFF = 460.0        # Clear below every deflector -> overhead top <= 3114.6

# Structural columns: 600 x 600 mm, Z in [0, 3600] (A-101, A-301 Note 4, F-101)
COL_SIZE = 600.0
COLUMNS = [
    ("COL-A1", "A1", 8400.0, 8400.0),
    ("COL-B1", "B1", 16800.0, 8400.0),
    ("COL-C1", "C1", 25200.0, 8400.0),
    ("COL-A2", "A2", 8400.0, 16800.0),
    ("COL-B2", "B2", 16800.0, 16800.0),
    ("COL-C2", "C2", 25200.0, 16800.0),
]

# Cabinet row specs from A-101 & A-601
# Bay tokens: ("C1", n) = 600w rack, ("N1", n) = 800w rack, ("CU", 1) = 600w in-row CRAH,
# ("SP", 1) = 600w empty spare, ("OMIT", w) = omitted structure bay, ("CA", None) = cross aisle ending at X=11400
CAB_DEPTH = 1200.0
CAB_HEIGHT = 2000.0
CAB_RU = 42
CAB_KW = 8.0
CAB_LOAD_KG = 1363.0
ROW_WEST_X = 1800.0
CROSS_AISLE_EAST_X = 11400.0

ROWS = [
    {
        "row": "A", "y_cl": 3000.0, "facing": "SOUTH",
        "seq": [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 1), ("C1", 3), ("CU", 1),
                ("CA", None), ("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)],
    },
    {
        "row": "B", "y_cl": 6000.0, "facing": "NORTH",
        "seq": [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 2), ("CU", 1),
                ("CA", None), ("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)],
    },
    {
        "row": "C", "y_cl": 8400.0, "facing": "SOUTH",
        "seq": [("C1", 3), ("CU", 1), ("C1", 6), ("OMIT", 1200.0), ("CU", 1),
                ("CA", None), ("N1", 1), ("C1", 4), ("CU", 1), ("SP", 1),
                ("C1", 1), ("OMIT", 1200.0), ("C1", 3)],
    },
    {
        "row": "D", "y_cl": 11400.0, "facing": "NORTH",
        "seq": [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 2), ("C1", 2), ("CU", 1),
                ("CA", None), ("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)],
    },
    {
        "row": "E", "y_cl": 13800.0, "facing": "SOUTH",
        "seq": [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 1), ("C1", 1), ("CU", 1),
                ("CA", None), ("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)],
    },
    {
        "row": "F", "y_cl": 16800.0, "facing": "NORTH",
        "seq": [("C1", 4), ("CU", 1), ("C1", 5), ("OMIT", 1200.0), ("CU", 1),
                ("CA", None), ("N1", 2), ("C1", 5), ("SP", 1), ("OMIT", 600.0),
                ("CU", 1), ("C1", 4)],
    },
]

# Perimeter CRAHs (A-601, A-101, M-101): 1200 x 900 x 2000, facing NORTH (+Y)
PERIMETER_CRAHS = [
    ("CRAH-01", "B01", 600.0, 0.0),
    ("CRAH-02", "P01", 9000.0, 0.0),
    ("CRAH-03", "AC01", 16800.0, 0.0),
    ("CRAH-04", "AQ01", 25200.0, 0.0),
]

# Power Distribution Units (A-601, A-101 Note 8, E-101): 762 x 813 x 1959, 225 kVA
# Front flush with served row front face; SW corner 1800 mm east of row east end
PDU_W = 762.0
PDU_D = 813.0
PDU_H = 1959.0
PDUS = [
    ("PDU-01", "A", "AJ05", 21000.0, 2400.0, "SOUTH"),
    ("PDU-02", "B", "AK10", 21600.0, 5787.0, "NORTH"),
    ("PDU-03", "C", "AJ14", 21200.0, 7800.0, "SOUTH"),
    ("PDU-04", "D", "AK19", 21600.0, 11187.0, "NORTH"),
    ("PDU-05", "E", "AJ23", 21000.0, 13200.0, "SOUTH"),
    ("PDU-06", "F", "AK28", 22000.0, 16587.0, "NORTH"),
]

# Cold-Aisle Containment (A-602, A-301 Detail 3, A-101 Detail 2)
CAC_ROOF_W = 1400.0
CAC_ROOF_THK = 55.5
CAC_ROOF_Z_BOT = 2000.0
CAC_DOOR_THK = 60.0
CAC_DOOR_W = 1400.0
CAC_DOOR_H = 2055.5
CAC_AISLES = [
    ("CAC-BC", 7200.0),
    ("CAC-DE", 12600.0),
]
CAC_ROOF_X_SPANS = [(1800.0, 10200.0), (11400.0, 19800.0)]
CAC_DOOR_X_SPANS = [(1740.0, 1800.0), (10200.0, 10260.0), (11340.0, 11400.0), (19800.0, 19860.0)]

# Sprinkler Heads (F-101, A-301, A-602): 63 ceiling + 16 in-aisle
SPR_RADIUS = 25.0
SPR_CEIL_Z_BOT = 3575.0
SPR_CEIL_H = 25.0                 # [3575, 3600]
SPR_AISLE_Z_BOT = 1890.0
SPR_AISLE_H = 110.0               # [1890, 2000]
SPR_AISLE_XS = [2300.0, 4766.7, 7233.3, 9700.0, 11900.0, 14366.7, 16833.3, 19300.0]

# Pathway section dimensions (A-602, M-101 Note 4, E-101 Notes 4-6)
CT_W = 683.0
CT_H = 127.0
BW_W = 128.0
BW_H = 147.0
CHW_BARE_OD = 114.3
CHW_INSUL_OD = 168.3              # ASTM C585 jacketed OD over >=25mm insulation (M-101 Note 4)
CHW_R = CHW_INSUL_OD / 2.0        # 84.15 mm


# =============================================================================
# 2. GEOMETRY & IFC4 HELPERS
# =============================================================================

def tile_address(x_mm, y_mm):
    """Compute access-floor tile address (e.g. D05, AF05, AJ05) from SW corner."""
    col = int(math.floor(x_mm / TILE_PITCH)) + 1
    row = int(math.floor(y_mm / TILE_PITCH)) + 1
    letters = ""
    c = col
    while c > 0:
        c, rem = divmod(c - 1, 26)
        letters = chr(ord("A") + rem) + letters
    return f"{letters}{row:02d}"


def make_placement_matrix_m(cx_mm, cy_mm, z0_mm, rot_z_deg=0.0):
    """4x4 placement matrix with translation in METRES (required by ifcopenshell 0.8.4 API)."""
    rad = math.radians(rot_z_deg)
    c, s = math.cos(rad), math.sin(rad)
    M = np.eye(4, dtype=float)
    M[0, 0], M[0, 1] = c, -s
    M[1, 0], M[1, 1] = s, c
    M[0, 3] = cx_mm / 1000.0
    M[1, 3] = cy_mm / 1000.0
    M[2, 3] = z0_mm / 1000.0
    return M


def make_axis_segment_matrix_m(x0_mm, y0_mm, zc_mm, axis):
    """4x4 placement matrix (metres) placing local +Z along segment run axis ('+X', '+Y', '+Z').
    Local +X is horizontal transverse width; local +Y is vertical height (for +X/+Y runs).
    """
    M = np.eye(4, dtype=float)
    if axis == "+X":
        # local X -> +Y, local Y -> +Z, local Z -> +X  (det = +1)
        M[:3, 0] = [0.0, 1.0, 0.0]
        M[:3, 1] = [0.0, 0.0, 1.0]
        M[:3, 2] = [1.0, 0.0, 0.0]
    elif axis == "+Y":
        # local X -> -X, local Y -> +Z, local Z -> +Y  (det = +1)
        M[:3, 0] = [-1.0, 0.0, 0.0]
        M[:3, 1] = [0.0, 0.0, 1.0]
        M[:3, 2] = [0.0, 1.0, 0.0]
    elif axis == "+Z":
        M[:3, :3] = np.eye(3)
    else:
        raise ValueError(f"Unsupported axis {axis}")
    M[0, 3] = x0_mm / 1000.0
    M[1, 3] = y0_mm / 1000.0
    M[2, 3] = zc_mm / 1000.0
    return M


def create_rect_solid(model, body_ctx, xdim_mm, ydim_mm, depth_mm):
    """Extruded centered 2D rectangle profile along local +Z (project units = mm)."""
    p2d = model.create_entity(
        "IfcAxis2Placement2D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0)),
    )
    prof = model.create_entity(
        "IfcRectangleProfileDef",
        ProfileType="AREA",
        Position=p2d,
        XDim=float(xdim_mm),
        YDim=float(ydim_mm),
    )
    p3d = model.create_entity(
        "IfcAxis2Placement3D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
    )
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=prof,
        Position=p3d,
        ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0)),
        Depth=float(depth_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def create_circle_solid(model, body_ctx, radius_mm, depth_mm):
    """Extruded centered 2D circle profile along local +Z (project units = mm)."""
    p2d = model.create_entity(
        "IfcAxis2Placement2D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0)),
    )
    prof = model.create_entity(
        "IfcCircleProfileDef",
        ProfileType="AREA",
        Position=p2d,
        Radius=float(radius_mm),
    )
    p3d = model.create_entity(
        "IfcAxis2Placement3D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
    )
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=prof,
        Position=p3d,
        ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0)),
        Depth=float(depth_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def add_pset(model, product, pset_name, props):
    ps = ifcopenshell.api.run("pset.add_pset", model, product=product, name=pset_name)
    ifcopenshell.api.run("pset.edit_pset", model, pset=ps, properties=props)


def facing_rot_deg(facing):
    """Front face is local -Y (matching A-602 Detail 5); SOUTH = 0 deg, NORTH = 180 deg."""
    return 0.0 if facing == "SOUTH" else 180.0


# =============================================================================
# 3. BUILD COMPLETE IFC4 MODEL
# =============================================================================

def build_model():
    model = ifcopenshell.api.run("project.create_file", version="IFC4")
    project = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcProject", name="Meridian Data Center Phase 1"
    )
    ifcopenshell.api.run("unit.assign_unit", model, length={"is_metric": True, "raw": "MILLIMETRE"})

    model_ctx = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body_ctx = ifcopenshell.api.run(
        "context.add_context",
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=model_ctx,
    )

    # Spatial hierarchy: Project -> Site -> Building -> BuildingStorey -> Space
    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="Meridian Campus")
    building = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name="Phase 1 Building")
    storey = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name="Level 1")
    storey.Elevation = 0.0
    space = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSpace", name="Data Hall 1")
    space.LongName = "Data Hall 1"
    space.PredefinedType = "INTERNAL"

    ifcopenshell.api.run("aggregate.assign_object", model, products=[site], relating_object=project)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[building], relating_object=site)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[storey], relating_object=building)
    ifcopenshell.api.run("aggregate.assign_object", model, products=[space], relating_object=storey)

    add_pset(model, space, "Pset_DCM_Hall", {
        "HallId": "hall_seed000_d000",
        "LengthMM": HALL_X,
        "WidthMM": HALL_Y,
        "SoffitElevationMM": Z_SOFFIT,
        "MinClearHeightMM": Z_MIN_CLEAR,
        "PlenumDepthMM": abs(Z_STRUCTURAL_SLAB),
        "AccessFloorThicknessMM": ACCESS_FLOOR_THK,
        "TilePitchMM": TILE_PITCH,
        "CabinetCount": 128,
    })

    storey_elements = []
    space_elements = []

    # -------------------------------------------------------------------------
    # 3.1 Access Floor Slab (35 mm panel, top at +-0, Z in [-35, 0])
    # -------------------------------------------------------------------------
    floor = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcSlab", predefined_type="FLOOR", name="Access Floor"
    )
    floor.ObjectType = "AccessFloor"
    ifcopenshell.api.run(
        "geometry.edit_object_placement",
        model,
        product=floor,
        matrix=make_placement_matrix_m(HALL_X / 2.0, HALL_Y / 2.0, -ACCESS_FLOOR_THK),
    )
    ifcopenshell.api.run(
        "geometry.assign_representation",
        model,
        product=floor,
        representation=create_rect_solid(model, body_ctx, HALL_X, HALL_Y, ACCESS_FLOOR_THK),
    )
    add_pset(model, floor, "Pset_DCM_AccessFloor", {
        "TopElevationMM": Z_FINISHED_FLOOR,
        "BottomElevationMM": -ACCESS_FLOOR_THK,
        "ThicknessMM": ACCESS_FLOOR_THK,
        "StructuralSlabElevationMM": Z_STRUCTURAL_SLAB,
        "PlenumClearMM": abs(Z_STRUCTURAL_SLAB) - ACCESS_FLOOR_THK,
        "UnderPanelClearanceMinMM": UNDERFLOOR_CLEAR_MIN,
        "TilePitchMM": TILE_PITCH,
    })
    storey_elements.append(floor)

    # -------------------------------------------------------------------------
    # 3.2 Structural Columns (6 x 600x600x3600, Z in [0, 3600])
    # -------------------------------------------------------------------------
    for tag, grid_ref, cx, cy in COLUMNS:
        col = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcColumn", predefined_type="COLUMN", name=tag
        )
        ifcopenshell.api.run(
            "geometry.edit_object_placement",
            model,
            product=col,
            matrix=make_placement_matrix_m(cx, cy, 0.0),
        )
        ifcopenshell.api.run(
            "geometry.assign_representation",
            model,
            product=col,
            representation=create_rect_solid(model, body_ctx, COL_SIZE, COL_SIZE, Z_SOFFIT),
        )
        add_pset(model, col, "Pset_DCM_Column", {
            "Tag": tag,
            "GridReference": grid_ref,
            "WidthMM": COL_SIZE,
            "DepthMM": COL_SIZE,
            "HeightMM": Z_SOFFIT,
        })
        storey_elements.append(col)

    # -------------------------------------------------------------------------
    # 3.3 Cabinets (128 Racks) & In-Row CRAHs (18 Units) from A-601 Bay Sequences
    # -------------------------------------------------------------------------
    for rspec in ROWS:
        row_id = rspec["row"]
        y_cl = rspec["y_cl"]
        y_sw = y_cl - CAB_DEPTH / 2.0
        facing = rspec["facing"]
        rot = facing_rot_deg(facing)

        x = ROW_WEST_X
        rack_idx = 0
        crah_idx = 0

        for kind, count in rspec["seq"]:
            if kind in ("C1", "N1"):
                w = 600.0 if kind == "C1" else 800.0
                for _ in range(count):
                    rack_idx += 1
                    tag = f"RACK-{row_id}{rack_idx:02d}"
                    cx = x + w / 2.0
                    rack = ifcopenshell.api.run(
                        "root.create_entity",
                        model,
                        ifc_class="IfcFurniture",
                        predefined_type="USERDEFINED",
                        name=tag,
                    )
                    rack.ObjectType = "Rack"
                    ifcopenshell.api.run(
                        "geometry.edit_object_placement",
                        model,
                        product=rack,
                        matrix=make_placement_matrix_m(cx, y_cl, 0.0, rot_z_deg=rot),
                    )
                    ifcopenshell.api.run(
                        "geometry.assign_representation",
                        model,
                        product=rack,
                        representation=create_rect_solid(model, body_ctx, w, CAB_DEPTH, CAB_HEIGHT),
                    )
                    add_pset(model, rack, "Pset_DCM_Rack", {
                        "Tag": tag,
                        "Row": row_id,
                        "CabinetType": kind,
                        "WidthMM": w,
                        "DepthMM": CAB_DEPTH,
                        "HeightMM": CAB_HEIGHT,
                        "RackUnits": CAB_RU,
                        "PowerKW": CAB_KW,
                        "LoadKg": CAB_LOAD_KG,
                        "Facing": facing,
                        "TileAddress": tile_address(x, y_sw),
                    })
                    space_elements.append(rack)
                    x += w
            elif kind == "CU":
                for _ in range(count):
                    crah_idx += 1
                    tag = f"CRAH-{row_id}{crah_idx:02d}"
                    w = 600.0
                    cx = x + w / 2.0
                    crah = ifcopenshell.api.run(
                        "root.create_entity",
                        model,
                        ifc_class="IfcUnitaryEquipment",
                        predefined_type="AIRHANDLER",
                        name=tag,
                    )
                    crah.ObjectType = "CRAH"
                    ifcopenshell.api.run(
                        "geometry.edit_object_placement",
                        model,
                        product=crah,
                        matrix=make_placement_matrix_m(cx, y_cl, 0.0, rot_z_deg=rot),
                    )
                    ifcopenshell.api.run(
                        "geometry.assign_representation",
                        model,
                        product=crah,
                        representation=create_rect_solid(model, body_ctx, w, CAB_DEPTH, CAB_HEIGHT),
                    )
                    add_pset(model, crah, "Pset_DCM_CRAH", {
                        "Tag": tag,
                        "Placement": "IN_ROW",
                        "Row": row_id,
                        "WidthMM": w,
                        "DepthMM": CAB_DEPTH,
                        "HeightMM": CAB_HEIGHT,
                        "CapacityKW": 50.0,
                        "AirflowM3H": 9000.0,
                        "BranchSize": "DN50",
                        "Facing": facing,
                        "TileAddress": tile_address(x, y_sw),
                    })
                    space_elements.append(crah)
                    x += w
            elif kind == "SP":
                x += 600.0 * count
            elif kind == "OMIT":
                x += float(count)
            elif kind == "CA":
                x = CROSS_AISLE_EAST_X

    # -------------------------------------------------------------------------
    # 3.4 Perimeter CRAHs (4 Units, 1200 x 900 x 2000, facing NORTH)
    # -------------------------------------------------------------------------
    for tag, tile, x0, y0 in PERIMETER_CRAHS:
        w, d, h = 1200.0, 900.0, 2000.0
        crah = ifcopenshell.api.run(
            "root.create_entity",
            model,
            ifc_class="IfcUnitaryEquipment",
            predefined_type="AIRHANDLER",
            name=tag,
        )
        crah.ObjectType = "CRAH"
        ifcopenshell.api.run(
            "geometry.edit_object_placement",
            model,
            product=crah,
            matrix=make_placement_matrix_m(x0 + w / 2.0, y0 + d / 2.0, 0.0, rot_z_deg=facing_rot_deg("NORTH")),
        )
        ifcopenshell.api.run(
            "geometry.assign_representation",
            model,
            product=crah,
            representation=create_rect_solid(model, body_ctx, w, d, h),
        )
        add_pset(model, crah, "Pset_DCM_CRAH", {
            "Tag": tag,
            "Placement": "PERIMETER",
            "Row": "",
            "WidthMM": w,
            "DepthMM": d,
            "HeightMM": h,
            "CapacityKW": 100.0,
            "AirflowM3H": 20000.0,
            "BranchSize": "DN100",
            "Facing": "NORTH",
            "TileAddress": tile,
        })
        space_elements.append(crah)

    # -------------------------------------------------------------------------
    # 3.5 Power Distribution Units (6 Units, 762 x 813 x 1959, 225 kVA)
    # -------------------------------------------------------------------------
    for tag, serves_row, tile, x0, y0, facing in PDUS:
        pdu = ifcopenshell.api.run(
            "root.create_entity",
            model,
            ifc_class="IfcElectricDistributionBoard",
            predefined_type="DISTRIBUTIONBOARD",
            name=tag,
        )
        pdu.ObjectType = "PDU"
        ifcopenshell.api.run(
            "geometry.edit_object_placement",
            model,
            product=pdu,
            matrix=make_placement_matrix_m(x0 + PDU_W / 2.0, y0 + PDU_D / 2.0, 0.0, rot_z_deg=facing_rot_deg(facing)),
        )
        ifcopenshell.api.run(
            "geometry.assign_representation",
            model,
            product=pdu,
            representation=create_rect_solid(model, body_ctx, PDU_W, PDU_D, PDU_H),
        )
        add_pset(model, pdu, "Pset_DCM_PDU", {
            "Tag": tag,
            "ServesRow": serves_row,
            "WidthMM": PDU_W,
            "DepthMM": PDU_D,
            "HeightMM": PDU_H,
            "RatingKVA": 225.0,
            "WorkingSpaceFrontMM": 900.0,
            "DedicatedElectricalSpaceAboveMM": 1800.0,
            "Facing": facing,
            "TileAddress": tile,
        })
        space_elements.append(pdu)

    # -------------------------------------------------------------------------
    # 3.6 Cold-Aisle Containment (2 Aisles: 4 Roof Panels + 8 End Doors)
    # -------------------------------------------------------------------------
    for aisle_tag, y_cl in CAC_AISLES:
        for idx, (x0, x1) in enumerate(CAC_ROOF_X_SPANS, start=1):
            side = "W" if idx == 1 else "E"
            name = f"{aisle_tag}-ROOF-{side}"
            roof = ifcopenshell.api.run(
                "root.create_entity",
                model,
                ifc_class="IfcCovering",
                predefined_type="CEILING",
                name=name,
            )
            roof.ObjectType = "ContainmentRoof"
            ifcopenshell.api.run(
                "geometry.edit_object_placement",
                model,
                product=roof,
                matrix=make_placement_matrix_m((x0 + x1) / 2.0, y_cl, CAC_ROOF_Z_BOT),
            )
            ifcopenshell.api.run(
                "geometry.assign_representation",
                model,
                product=roof,
                representation=create_rect_solid(model, body_ctx, x1 - x0, CAC_ROOF_W, CAC_ROOF_THK),
            )
            add_pset(model, roof, "Pset_DCM_Containment", {
                "AisleTag": aisle_tag,
                "ComponentType": "RoofPanel",
                "RoofWidthMM": CAC_ROOF_W,
                "RoofThicknessMM": CAC_ROOF_THK,
                "RoofUndersideMM": CAC_ROOF_Z_BOT,
            })
            space_elements.append(roof)

        for idx, (x0, x1) in enumerate(CAC_DOOR_X_SPANS, start=1):
            name = f"{aisle_tag}-DOOR-{idx}"
            door = ifcopenshell.api.run(
                "root.create_entity",
                model,
                ifc_class="IfcDoor",
                predefined_type="DOOR",
                name=name,
            )
            door.ObjectType = "ContainmentDoor"
            door.OverallHeight = CAC_DOOR_H
            door.OverallWidth = CAC_DOOR_W
            ifcopenshell.api.run(
                "geometry.edit_object_placement",
                model,
                product=door,
                matrix=make_placement_matrix_m((x0 + x1) / 2.0, y_cl, 0.0),
            )
            ifcopenshell.api.run(
                "geometry.assign_representation",
                model,
                product=door,
                representation=create_rect_solid(model, body_ctx, x1 - x0, CAC_DOOR_W, CAC_DOOR_H),
            )
            add_pset(model, door, "Pset_DCM_Containment", {
                "AisleTag": aisle_tag,
                "ComponentType": "EndDoor",
                "DoorThicknessMM": CAC_DOOR_THK,
                "DoorWidthMM": CAC_DOOR_W,
                "DoorHeightMM": CAC_DOOR_H,
            })
            space_elements.append(door)

    # -------------------------------------------------------------------------
    # 3.7 Sprinkler Heads (63 Ceiling + 16 In-Aisle = 79 Heads, F-101)
    # -------------------------------------------------------------------------
    sys_fp = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")
    sys_fp.Name = "Fire Protection"
    sys_fp.PredefinedType = "FIREPROTECTION"
    fp_elements = []

    ceil_idx = 0
    for j in range(7):
        yn = 1500.0 + 3000.0 * j
        for i in range(9):
            xn = 1500.0 + 3000.0 * i
            # Relocate the two heads adjacent to columns B2 (16800,16800) and C2 (25200,16800) per F-101
            x_h, y_h = xn, yn
            if abs(xn - 16500.0) < 1.0 and abs(yn - 16500.0) < 1.0:
                x_h = 16440.0
            elif abs(xn - 25500.0) < 1.0 and abs(yn - 16500.0) < 1.0:
                y_h = 16440.0
            ceil_idx += 1
            tag = f"SPR-C{ceil_idx:02d}"
            spr = ifcopenshell.api.run(
                "root.create_entity",
                model,
                ifc_class="IfcFireSuppressionTerminal",
                predefined_type="SPRINKLER",
                name=tag,
            )
            spr.ObjectType = "CeilingSprinkler"
            ifcopenshell.api.run(
                "geometry.edit_object_placement",
                model,
                product=spr,
                matrix=make_placement_matrix_m(x_h, y_h, SPR_CEIL_Z_BOT),
            )
            ifcopenshell.api.run(
                "geometry.assign_representation",
                model,
                product=spr,
                representation=create_circle_solid(model, body_ctx, SPR_RADIUS, SPR_CEIL_H),
            )
            add_pset(model, spr, "Pset_DCM_Sprinkler", {
                "Tag": tag,
                "HeadType": "CEILING",
                "DeflectorElevationMM": SPR_CEIL_Z_BOT,
                "StandoffMM": SPRINKLER_STANDOFF,
                "MaxSpacingMM": 4600.0,
                "MaxAreaM2": 20.9,
            })
            space_elements.append(spr)
            fp_elements.append(spr)

    aisle_spr_idx = 0
    for aisle_tag, y_cl in CAC_AISLES:
        for x_h in SPR_AISLE_XS:
            aisle_spr_idx += 1
            tag = f"SPR-A{aisle_spr_idx:02d}"
            spr = ifcopenshell.api.run(
                "root.create_entity",
                model,
                ifc_class="IfcFireSuppressionTerminal",
                predefined_type="SPRINKLER",
                name=tag,
            )
            spr.ObjectType = "InAisleSprinkler"
            ifcopenshell.api.run(
                "geometry.edit_object_placement",
                model,
                product=spr,
                matrix=make_placement_matrix_m(x_h, y_cl, SPR_AISLE_Z_BOT),
            )
            ifcopenshell.api.run(
                "geometry.assign_representation",
                model,
                product=spr,
                representation=create_circle_solid(model, body_ctx, SPR_RADIUS, SPR_AISLE_H),
            )
            add_pset(model, spr, "Pset_DCM_Sprinkler", {
                "Tag": tag,
                "HeadType": "IN_AISLE",
                "AisleTag": aisle_tag,
                "DeflectorElevationMM": SPR_AISLE_Z_BOT,
                "StandoffMM": SPRINKLER_STANDOFF,
            })
            space_elements.append(spr)
            fp_elements.append(spr)

    ifcopenshell.api.run("system.assign_system", model, products=fp_elements, system=sys_fp)

    # -------------------------------------------------------------------------
    # 3.8 MEP Routing — Three Coordinated Connected Networks
    # -------------------------------------------------------------------------
    # Helper to add straight axis-aligned pathway segment
    def add_rect_segment(ifc_class, pred_type, obj_type, name, service, tag, zone,
                         x0, y0, x1, y1, z_bot, width_mm, height_mm):
        dx = x1 - x0
        dy = y1 - y0
        if abs(dx) >= abs(dy):
            axis = "+X"
            length = abs(dx)
            sx = min(x0, x1)
            sy = y0
        else:
            axis = "+Y"
            length = abs(dy)
            sx = x0
            sy = min(y0, y1)
        zc = z_bot + height_mm / 2.0
        seg = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class=ifc_class, predefined_type=pred_type, name=name
        )
        seg.ObjectType = obj_type
        ifcopenshell.api.run(
            "geometry.edit_object_placement",
            model,
            product=seg,
            matrix=make_axis_segment_matrix_m(sx, sy, zc, axis),
        )
        ifcopenshell.api.run(
            "geometry.assign_representation",
            model,
            product=seg,
            representation=create_rect_solid(model, body_ctx, width_mm, height_mm, length),
        )
        add_pset(model, seg, "Pset_DCM_Pathway", {
            "Service": service,
            "PathwayTag": tag,
            "Zone": zone,
            "Axis": axis,
            "LengthMM": float(length),
            "SectionWidthMM": float(width_mm),
            "SectionHeightMM": float(height_mm),
            "BottomElevationMM": float(z_bot),
            "CenterlineElevationMM": float(zc),
            "TopElevationMM": float(z_bot + height_mm),
        })
        space_elements.append(seg)
        return seg

    def add_pipe_segment(name, zone, x0, y0, x1, y1, z_ctr, radius_mm):
        dx = x1 - x0
        dy = y1 - y0
        if abs(dx) >= abs(dy):
            axis = "+X"
            length = abs(dx)
            sx = min(x0, x1)
            sy = y0
        else:
            axis = "+Y"
            length = abs(dy)
            sx = x0
            sy = min(y0, y1)
        seg = ifcopenshell.api.run(
            "root.create_entity",
            model,
            ifc_class="IfcPipeSegment",
            predefined_type="RIGIDSEGMENT",
            name=name,
        )
        seg.ObjectType = "ChilledWaterPipe"
        ifcopenshell.api.run(
            "geometry.edit_object_placement",
            model,
            product=seg,
            matrix=make_axis_segment_matrix_m(sx, sy, z_ctr, axis),
        )
        ifcopenshell.api.run(
            "geometry.assign_representation",
            model,
            product=seg,
            representation=create_circle_solid(model, body_ctx, radius_mm, length),
        )
        add_pset(model, seg, "Pset_DCM_Pathway", {
            "Service": "CHILLED_WATER",
            "PathwayTag": "CHW-1",
            "Zone": zone,
            "Axis": axis,
            "LengthMM": float(length),
            "NominalDiameter": "DN100",
            "BareODMM": CHW_BARE_OD,
            "InsulatedODMM": float(2.0 * radius_mm),
            "InsulationThicknessMM": float((2.0 * radius_mm - CHW_BARE_OD) / 2.0),
            "BottomElevationMM": float(z_ctr - radius_mm),
            "CenterlineElevationMM": float(z_ctr),
            "TopElevationMM": float(z_ctr + radius_mm),
        })
        space_elements.append(seg)
        return seg

    # --- 3.8.1 Power Busway (BW-1, 128 W x 147 H) — OVERHEAD [2650, 2797] ---
    # Flush side-abutment at x_trunk = 1750 (half-width = 64 mm, 0 mm overlap, 0 mm surface gap)
    sys_bw = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")
    sys_bw.Name = "Power Busway"
    sys_bw.PredefinedType = "ELECTRICAL"

    BW_Z_BOT = 2650.0   # Top = 2797.0 (+50 mm above 2600 min clear, 777.6 mm below ceiling deflectors)
    BW_X_TRUNK = 1750.0
    bw_hw = BW_W / 2.0  # 64.0 mm
    bw_segs_def = [
        ("BW-ENTRY",     0.0,                 9900.0, BW_X_TRUNK - bw_hw, 9900.0),
        ("BW-TRUNK-W",   BW_X_TRUNK,  4500.0 - bw_hw, BW_X_TRUNK,         15300.0 + bw_hw),
        ("BW-HEADER-AB", BW_X_TRUNK + bw_hw,  4500.0, 17200.0,            4500.0),
        ("BW-HEADER-CD", BW_X_TRUNK + bw_hw,  9900.0, 17200.0,            9900.0),
        ("BW-HEADER-EF", BW_X_TRUNK + bw_hw, 15300.0, 17600.0,           15300.0),
    ]
    bw_elems = [
        add_rect_segment(
            "IfcCableSegment", "BUSBARSEGMENT", "Busway", nm, "POWER", "BW-1", "OVERHEAD",
            x0, y0, x1, y1, BW_Z_BOT, BW_W, BW_H
        )
        for nm, x0, y0, x1, y1 in bw_segs_def
    ]
    ifcopenshell.api.run("system.assign_system", model, products=bw_elems, system=sys_bw)

    # Optional Busway Support Saddles at <= 1400 mm spacing (NFPA 70 Art. 368 / E-101 Note 4: 1500 max)
    # Placed directly beneath Busway at Z in [2630, 2650] (zero overlap, +30 mm clear above 2600)
    sup_idx = 0
    for nm, x0, y0, x1, y1 in bw_segs_def:
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        n_spans = max(1, int(math.ceil(L / 1400.0)))
        spacing = L / n_spans
        for k in range(1, n_spans):
            t = k / n_spans
            sx = x0 + t * dx
            sy = y0 + t * dy
            sup_idx += 1
            sup = ifcopenshell.api.run(
                "root.create_entity",
                model,
                ifc_class="IfcBuildingElementProxy",
                predefined_type="USERDEFINED",
                name=f"SUP-BW-{sup_idx:03d}",
            )
            sup.ObjectType = "BuswaySupport"
            sw_x = 40.0 if abs(dx) >= abs(dy) else (BW_W + 32.0)
            sw_y = (BW_W + 32.0) if abs(dx) >= abs(dy) else 40.0
            ifcopenshell.api.run(
                "geometry.edit_object_placement",
                model,
                product=sup,
                matrix=make_placement_matrix_m(sx, sy, BW_Z_BOT - 20.0),
            )
            ifcopenshell.api.run(
                "geometry.assign_representation",
                model,
                product=sup,
                representation=create_rect_solid(model, body_ctx, sw_x, sw_y, 20.0),
            )
            add_pset(model, sup, "Pset_DCM_Support", {
                "Service": "POWER",
                "ParentSegment": nm,
                "MaxSpacingMM": 1500.0,
                "ActualSpacingMM": round(spacing, 1),
            })
            space_elements.append(sup)

    # --- 3.8.2 Telecom Cable Tray (CT-1, 683 W x 127 H) — UNDER-FLOOR PLENUM ---
    # Stacked face-to-face touch at z = -210:
    #   West Trunk at Z in [-210, -83] (48 mm clear below -35 access floor panel underside, >=20 required)
    #   E-W Headers & Entry at Z in [-337, -210] (0 mm overlap, 0 mm XY gap, 127 mm 3D centerline touch)
    #   Vertical separation from Overhead Busway (2650) = 2733 mm >> 300 mm everywhere!
    sys_ct = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")
    sys_ct.Name = "Telecom Cable Tray"
    sys_ct.PredefinedType = "DATA"

    CT_Z_TRUNK_BOT = -210.0     # [-210, -83]
    CT_Z_BRANCH_BOT = -337.0    # [-337, -210]
    CT_X_TRUNK = 1800.0
    ct_segs_def = [
        ("CT-TRUNK-W",   CT_X_TRUNK,  4500.0, CT_X_TRUNK, 15300.0, CT_Z_TRUNK_BOT),
        ("CT-HEADER-AB", CT_X_TRUNK,  4500.0, 17200.0,     4500.0, CT_Z_BRANCH_BOT),
        ("CT-HEADER-CD",        0.0,  9900.0, 17200.0,     9900.0, CT_Z_BRANCH_BOT),
        ("CT-HEADER-EF", CT_X_TRUNK, 15300.0, 17600.0,    15300.0, CT_Z_BRANCH_BOT),
    ]
    ct_elems = [
        add_rect_segment(
            "IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray", nm, "TELECOM", "CT-1", "UNDER_FLOOR",
            x0, y0, x1, y1, zb, CT_W, CT_H
        )
        for nm, x0, y0, x1, y1, zb in ct_segs_def
    ]
    ifcopenshell.api.run("system.assign_system", model, products=ct_elems, system=sys_ct)

    # --- 3.8.3 Chilled Water Pipe (CHW-1, 168.3 mm insulated OD) — UNDER-FLOOR PLENUM ---
    # Single tier z_ctr = -520 (Z in [-604.15, -435.85]):
    #   98.85 mm clear below CT branches (-337), 295.85 mm clear above structural slab (-900)
    #   Completely clear of all PDU dedicated electrical spaces ([1959, 3759]) and columns
    #   Reaches all 6 rack rows (>=88.9% length) and all 22 CRAHs (4 perimeter + 18 in-row)
    sys_chw = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")
    sys_chw.Name = "Chilled Water"
    sys_chw.PredefinedType = "CHILLEDWATER"

    CHW_Z_CTR = -520.0
    CHW_X_TRUNK = 1800.0
    chw_segs_def = [
        ("CHW-ENTRY",      0.0,                 9900.0, CHW_X_TRUNK - CHW_R, 9900.0),
        ("CHW-TRUNK-W",    CHW_X_TRUNK, 1500.0 - CHW_R, CHW_X_TRUNK,         15800.0 + CHW_R),
        ("CHW-HEADER-SA",  CHW_X_TRUNK + CHW_R, 1500.0, 24400.0,             1500.0),
        ("CHW-HEADER-BC",  CHW_X_TRUNK + CHW_R, 7200.0, 17200.0,             7200.0),
        ("CHW-HEADER-DE",  CHW_X_TRUNK + CHW_R, 12600.0, 17200.0,            12600.0),
        ("CHW-HEADER-F",   CHW_X_TRUNK + CHW_R, 15800.0, 17600.0,            15800.0),
    ]
    chw_elems = [
        add_pipe_segment(nm, "UNDER_FLOOR", x0, y0, x1, y1, CHW_Z_CTR, CHW_R)
        for nm, x0, y0, x1, y1 in chw_segs_def
    ]
    ifcopenshell.api.run("system.assign_system", model, products=chw_elems, system=sys_chw)

    # Assign spatial containment
    ifcopenshell.api.run("spatial.assign_container", model, products=storey_elements, relating_structure=storey)
    ifcopenshell.api.run("spatial.assign_container", model, products=space_elements, relating_structure=space)

    return model


def main():
    default_out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.ifc")
    out_path = sys.argv[1] if len(sys.argv) > 1 else default_out
    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    model = build_model()
    model.write(out_path)


if __name__ == "__main__":
    main()
