### Deliverables

- [solution.py](file:///app/files/dc_model__hall_seed000_d000__mep_routing/output/solution.py) — Self-contained, deterministic Python script (`ifcopenshell==0.8.4` + `numpy` only, ~3.3 s runtime, zero PNG/network reads) that rebuilds the entire data hall from baked drawing literals and writes an IFC4 model to `sys.argv[1]` (default `output/model.ifc`).
- [model.ifc](file:///app/files/dc_model__hall_seed000_d000__mep_routing/output/model.ifc) — Validated IFC4 coordination model (`ifcopenshell.validate(..., express_rules=True)` -> **0 errors**, millimetre project units, 2D profile points only, `IfcProject > IfcSite > IfcBuilding > IfcBuildingStorey > IfcSpace` spatial hierarchy, `Pset_DCM_*` property sets).
- [reconciliation.json](file:///app/files/dc_model__hall_seed000_d000__mep_routing/output/reconciliation.json) — Drawing-note reconciliation log documenting every extracted clearance, datum, equipment schedule, and spacing across all seven drawing sheets (`A-101`, `A-301`, `A-601`, `A-602`, `M-101`, `E-101`, `F-101`) and the achieved metrics.

---

### Rebuilt Hall Background (Reconciled from the Seven Sheets)

- **Envelope & Access Floor (`A-101`, `A-301`, `A-602`)**: `27,000 × 21,000 mm` (45 × 35 tiles at `600 mm` pitch), `35 mm` access-floor panel `IfcSlab` (`FLOOR`, `Z ∈ [-35, 0]`), structural slab datum `-900 mm`, ceiling soffit `+3600 mm`, minimum clear height `+2600 mm`.
- **Structural Columns (`A-101`, `A-301`, `F-101`)**: 6 `IfcColumn` (`COLUMN`), `600 × 600 × 3600 mm` (`Z ∈ [0, 3600]`) on the `8400 mm` grid at `X ∈ {8400, 16800, 25200} × Y ∈ {8400, 16800}`.
- **Cabinets (`A-101`, `A-601`, `A-602`)**: 128 `IfcFurniture` (`USERDEFINED` / `"Rack"`) — 119 × `C1` (`600 × 1200 × 2000 mm`) and 9 × `N1` (`800 × 1200 × 2000 mm`), 42 RU, 8.0 kW, 1363 kg, laid out by West-to-East bay accumulation from `X = 1800` with common cross-aisle east edge `X = 11400`, exact tile addresses (`D05..AF05`, `D10..AG10`, `D14..AF14`, `D19..AG19`, `D23..AF23`, `D28..AG28`), and facing rotations about footprint centre (Rows A/C/E `SOUTH`, Rows B/D/F `NORTH`).
- **CRAH Units (`A-601`, `A-101`, `M-101`)**: 22 `IfcUnitaryEquipment` (`AIRHANDLER` / `"CRAH"`) — 4 perimeter units (`CRAH-01..04`, `1200 × 900 × 2000 mm`, `B01/P01/AC01/AQ01`, facing `NORTH`, 100 kW) and 18 in-row units (`CRAH-A01..F03`, `600 × 1200 × 2000 mm`, 50 kW, facing with their rows).
- **PDUs (`A-601`, `A-101`, `E-101`)**: 6 `IfcElectricDistributionBoard` (`DISTRIBUTIONBOARD` / `"PDU"`), `762 × 813 × 1959 mm`, 225 kVA, front flush with served row front face and 1800 mm east of row ends (`AJ05`, `AK10`, `AJ14`, `AK19`, `AJ23`, `AK28`; `PDU-06` east face to east wall verified at `4238.0 mm`).
- **Cold-Aisle Containment (`A-602`, `A-301`, `A-101`)**: `CAC-BC` (`Y_CL = 7200`) and `CAC-DE` (`Y_CL = 12600`), 4 `IfcCovering` roof panels (`8400 × 1400 × 55.5 mm`, `Z ∈ [2000, 2055.5]`) and 8 `IfcDoor` end doors (`60 × 1400 × 2055.5 mm`, `Z ∈ [0, 2055.5]`).
- **Sprinkler Heads (`F-101`, `A-301`, `A-602`)**: 79 `IfcFireSuppressionTerminal` (`SPRINKLER`) — 63 ceiling heads on the `1500 + 3000 mm` grid with deflectors at `+3575 mm` (including the 2 heads relocated clear of columns `B2` and `C2` to `(16440, 16500)` and `(25500, 16440)`) and 16 in-aisle heads under `CAC-BC` / `CAC-DE` with deflectors at `+1890 mm`.

---

### Coordinated MEP Routing & Verification Summary

Because the overhead pathway zone height is `515 mm` (`2600..3115 mm`, which is less than `127 + 147 + 300 = 574 mm` needed for vertical tray–busway crossing separation) and `A-602` / `A-301 Note 3` permit both overhead and under-floor plenum routing (`845 mm` available below `-55 mm`), each service was assigned a dedicated, conflict-free tier from the West wall entry `(0, 9900)`:

| Service | IFC4 Class / PredefinedType | Section (mm) | Elevation Band (mm) | Zone | Segments | Length (m) |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| Power Busway (`BW-1`) | `IfcCableSegment` / `BUSBARSEGMENT` | `128 W × 147 H` | `Z ∈ [2650, 2797]` | Overhead | 5 (+39 supports ≤1400 mm) | `59.172` |
| Telecom Cable Tray (`CT-1`) | `IfcCableCarrierSegment` / `CABLETRAYSEGMENT` | `683 W × 127 H` | `Z ∈ [-337, -83]` | Under-floor | 4 | `59.200` |
| Chilled Water (`CHW-1`) | `IfcPipeSegment` / `RIGIDSEGMENT` | `OD 168.3` (ASTM C585 insulated) | `Z ∈ [-604.15, -435.85]` | Under-floor | 6 | `85.048` |
| **Total** | | | **0.0 m in clear band `(0..2600)`** | | **15 route segs** | **`203.420`** |

Independent verification (`/tmp/work/verify.py` against `output/model.ifc`) passed **35/35 checks** with **0 failures**:
- **Schema & Units**: `express_rules=True` -> `0 errors`; millimetre units (`scale = 0.001`); 2D profile points only; all 308 `IfcElement`s spatially contained.
- **Clashes**: `0` hard clashes across all solid pairs (`max overlap = 0.00 mm`, vs `2.0 mm` limit); CHW retains `+73.6 mm` minimum clearance to all non-CHW solids even with an extra `+25.4 mm` radial pad on top of the `168.3 mm` ASTM C585 jacketed OD.
- **Connectivity & Coverage**: 1 connected network per service (both bounding-box contact `≤ 5 mm` and 3D centreline `≤ 150 mm`), reaching `(0, 9900)` within `0.2 mm`; all 6 rows served `≥ 85.0%` orthogonally (`≥ 91.0%` in 3D, `≥ 85.0%` discrete racks, vs `80%` minimum); CHW reaches all 22 CRAHs within `1750 mm` 2D / `2318 mm` 3D (vs `2500 mm` limit).
- **Code Clearances**: Overhead headroom `2650.0 mm` MEP / `2630.0 mm` supports (`≥ 2600 mm`); ceiling sprinkler standoff `777.6 mm` against conservative `+3574.6 mm` deflector (`≥ 460 mm` and outside the `450 mm` NFPA 13 obstruction band); overhead pathway width `128.0 mm` (`≤ 1200 mm`); tray–busway separation `2733.0 mm` (`≥ 300 mm`); `0` CHW violations in the `1800 mm` dedicated electrical space above PDUs (`≥ 816 mm` horizontally and `≥ 2395 mm` below PDU tops); under-floor tray top `-83.0 mm` (`48.0 mm` clear below `-35 mm` panel underside, `≥ 20 mm` per ANSI/TIA-942-B 8.6.2); under-floor bottom `-604.0 mm` (`≥ -900 mm` slab).

### Assumptions & Notes
- Per `A-602 Note 2`, ceiling deflector elevation is modeled at `+3575 mm` (`Z ∈ [3575, 3600]`), while overhead clearance was conservatively verified against the `A-301` callout (`3600 − 25.4 = 3574.6 mm`).
- Per `M-101 Note 4`, `CHW-1` pipe solids are modeled directly at the clash-coordinated ASTM C585 insulated outer diameter of `168.3 mm` (`R = 84.15 mm`), with bare OD (`114.3 mm`) and insulation thickness recorded in `Pset_DCM_Pathway`.
- Local front orientation follows `A-602` Detail 5 (front rail at local `-Y`: `0°` for South-facing equipment, `180°` for North-facing equipment, rotated about each footprint centre).