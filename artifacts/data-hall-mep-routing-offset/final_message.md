### Deliverables

1. **[solution.py](file:///app/files/dc_model__hall_seed005_d100__mep_routing/output/solution.py)** — Self-contained, deterministic Python script (`ifcopenshell==0.8.4` + `numpy` + stdlib only, no runtime PNG reads, ~2.5 s runtime) that builds the coordinated IFC4 model and writes to `sys.argv[1]` (default `output/model.ifc`) plus `reconciliation.json` alongside it.
2. **[model.ifc](file:///app/files/dc_model__hall_seed005_d100__mep_routing/output/model.ifc)** — Validated IFC4 coordination model (`express_rules=True`: 0 issues; 398 triangulated `IfcElement`s; millimetre project units; 2D profile points only; spatial hierarchy `IfcProject → IfcSite → IfcBuilding → IfcBuildingStorey → IfcSpace`; full `Pset_DCM_*` metadata).
3. **[reconciliation.json](file:///app/files/dc_model__hall_seed005_d100__mep_routing/output/reconciliation.json)** — Drawing-note reconciliation log covering all 7 sheets (`A-101`, `A-301`, `A-601`, `A-602`, `M-101`, `E-101`, `F-101`) and design-quality diagnostics.

---

### Reconciled Hall Geometry & Background Fit-Out

- **Envelope & Vertical Datums (`A-101`, `A-301`, `A-602`)**: L-shaped interior footprint `[(0,0), (27000,0), (27000,15600), (18600,15600), (18600,24000), (0,24000)]` mm (`27000 × 24000` mm minus `8400 × 8400` mm NE cutout). Structural slab top `-600` mm, access floor panel `35` mm (`-35 .. 0` mm), ceiling soffit `+3050` mm, minimum clear height `+2600` mm, perimeter walls `200` mm outside the clear interior boundary.
- **Structural Columns (`A-101`, `A-301`, `F-101`)**: 8 interior `600 × 600` mm columns at `7050 + 7200k` mm (grid `A–C × 1–3`, excluding `C3` outside the NE cutout), spanning `Z = [0, 3050]` mm (FF to soffit per A-301 Note 4, avoiding any clash with the `-35..0` mm access floor panel).
- **Cabinets (`A-101`, `A-601`)**: 94 `IfcFurniture` (`USERDEFINED` / `"Rack"`) cabinets across Rows A–D (`26 + 21 + 20 + 27 = 94`; 44 `C1` `600×1200`, 44 `C2` `600×1070`, 2 `N1` `800×1200`, 4 `N2` `800×1070`, all 42U `H=2000` mm, `8.0 kW`, `1363 kg`), accumulated from `X = 1800` mm with common cross-aisle east edge at `X = 12600` mm, omitted `2—600` bays clear of Columns A1/B1/C1, and facing rotations about footprint centres (Rows A/C South `-Y`, Rows B/D North `+Y`).
- **CRAHs & PDUs (`A-101`, `A-601`, `M-101`, `E-101`)**: 16 `IfcUnitaryEquipment` CRAHs — 4 perimeter units along the South wall (`CRAH-01..04`, `1200×900×2000`, `100 kW`, North) and 12 in-row units (`CRAH-A01..D03`, `50 kW`, facing per row). 4 `IfcElectricDistributionBoard` PDUs (`PDU-01..04`, `762×813×1959`, `225 kVA`) along the East line flush with each served row's front face.
- **Cold-Aisle Containment (`A-101`, `A-301`, `A-602`)**: `CAC-BC` over Cold Aisle B/C (`1330` mm clear) — 4 roof panels (`IfcCovering`, `1530` mm wide × `55.5` mm thick at underside `+2000` mm, split clear of columns A1/B1 and cross-aisle) and 4 end doors (`IfcDoor`, `60 × 2055.5` mm).
- **Sprinklers (`A-301`, `F-101`)**: 104 `IfcFireSuppressionTerminal` heads — 94 ceiling pendent heads at deflector `+3024.6` mm (2500×2500 grid with the 7 NE-cutout wall and Col C2 relocations from F-101) and 10 in-aisle heads at deflector `+1890` mm beneath the 4 `CAC-BC` roof panels (`> 1200` mm obstruction rule, NFPA 13 10.2.7.4.2).

---

### Coordinated MEP Routing & Verification Results

- **Vertical Budget Decision (`A-602 Detail 4`, `A-301 Note 3`, `F-101 Note 7`)**: Ceiling sprinkler standoff (`3024.6 - 460 = +2564.6` mm) falls below the `+2600` mm minimum clear height (`"NO OVERHEAD PATHWAY ZONE IN THIS HALL"` on A-602). All three services are therefore routed 100% within the `545` mm usable under-floor plenum (`Z = [-600, -55]` mm, preserving `≥ 20` mm below the `-35` mm access floor panel per ANSI/TIA-942-B B.6.2):
  - **Telecom Cable Tray (`CT-1`, `683 × 127` mm, `IfcCableCarrierSegment/CABLELADDERSEGMENT`)**: Upper tier `Z = [-197, -70]` mm (`35` mm clear below panel). Planar S-route serving hot aisles C/D (`Y = 10200`) and A/B (`Y = 4800`) with **zero plan crossings** against busway — **45.30 m** (5 segments).
  - **Power Busway (`BW-1`, `128 × 147` mm, `IfcCableSegment/BUSBARSEGMENT`)**: Upper tier `Z = [-217, -70]` mm (`35` mm clear below panel). West-spine two-header comb serving hot aisles C/D (`Y = 9450`) and A/B (`Y = 4050`) — **46.18 m** (4 segments).
  - **Chilled Water (`CHW-1`, DN100 bare OD `114.3` mm, ASTM C585 jacket OD `168.3` mm, `IfcPipeSegment/RIGIDSEGMENT`)**: Lower tier `Z_center = -450` mm (`Z_jacket = [-534.15, -365.85]` mm: `65.85` mm above subfloor slab, `148.85` mm below busway, `168.85` mm below tray). West-spine three-header comb serving C/D (`Y = 9870`), A/B (`Y = 4470`), and perimeter CRAHs (`Y = 1500` to `X = 24800`) — **73.02 m** (5 segments).
  - **Grand total length**: **164.51 m** (100% under-floor, 0.00 m overhead, 0.00 m in clear-height band).

- **Independent Verification Summary (30/30 checks PASS)**:
  - **Schema & Modelling**: 0 EXPRESS rule issues; millimetre units; 2D profile points only; exact element classes, counts, and facing rotations.
  - **Zero Hard Clashes**: `0` clashes (`max overlap = 0.00 mm <= 2.0 mm`) across all 398 solids at bare dimensions, with `+25.4` mm pipe insulation, and with full `168.3` mm ASTM C585 pipe jacket; all elbows/tees use flush butt-joints (`0.0` mm overlap, `0.0` mm gap).
  - **Connectivity & Coverage**: 1 connected component per service reaching `(0, 12470)` within `5`–`356` mm; row coverage `85.4%`–`95.3%` (`>= 80%`) across all 4 rows for all 3 services; CHW within `1412.9` mm 2D (`1984.3` mm 3D) of all 16 CRAHs (`<= 2500` mm).
  - **Code Compliance & Diagnostics**: `0` headroom violations (`2600` mm); `>= 1960.0` mm vertical clearance to all 104 sprinklers (`>= 460` mm); `344.5` mm minimum Tray–Busway separation (`>= 300` mm); `0` CHW pipes in the `1800` mm PDU dedicated space (`>= 815.9` mm horizontal clearance to all PDUs); `>= 758.5` mm horizontal clearance to all 8 columns even in the plenum; 93 clash-free supports (`35` `BuswaySupport` at `<= 1400` mm max span `<= 1500` mm, `22` `TraySupport`, `36` `PipeSupport`) and 48 clash-free drops/taps/terminations (`16` `CHWTermination`, `16` `BuswayTap`, `16` `TrayDrop`).

### Assumptions & Notes
- Pipe solids (`IfcPipeSegment`) are modelled at bare steel OD (`114.3` mm) per A-602 with `25.4` mm insulation and `168.3` mm ASTM C585 jacket OD stored in `Pset_DCM_Pathway` and enforced with full clash clearance (`0.00` mm overlap even at `168.3` mm OD).
- Structural subfloor (`-800..-600` mm), ceiling (`+3050..+3250` mm), and perimeter walls (`200` mm outside clear interior bounds) are modelled to standard construction thicknesses as background coordination geometry.