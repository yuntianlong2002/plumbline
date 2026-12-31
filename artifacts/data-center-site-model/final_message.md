### Deliverable

- [model.ifc](file:///app/files/frontier__DCBim__p6_002/submission/model.ifc) (`11,139` bytes, `166` STEP entities, ISO-10303-21 / `IFC4`, SI `METRE` units): Complete 3D BIM model of the phased two-hall data-center campus (`p6_002`) with 7 `IfcBuilding` extruded-solid footprints, real `IfcBuildingStorey` entities, `DCD_Layout` identity/massing property sets, and the `DCD_Networks` road/MV/graph JSON payload on `IfcSite`.

---

### Campus Layout & 3D Massing Summary

All seven program elements are modeled as simple convex rectangular extrusions (`IfcExtrudedAreaSolid` over `IfcArbitraryClosedProfileDef` / `IfcIndexedPolyCurve`) in local metres inside the `320 m × 280 m` parcel (`89,600 m²`):

| LayoutId | LayoutType | Phase | Footprint `[x0, x1] × [y0, y1]` (m) | Area (m²) | Aspect | Z-Range (m) | Storeys (Elevations) | GFA (m²) |
|---|---|---:|---|---:|---:|---|---|---:|
| `DH_P1` | `data_hall` | 1 | `[176, 245] × [178, 244]` | 4,554 | 1.05 | `[0.0, 9.0]` | 2 (`0.0`, `4.5`) | 9,108 |
| `DH_P2` | `data_hall` | 2 | `[84, 160] × [192, 254]` | 4,712 | 1.23 | `[0.0, 9.0]` | 2 (`0.0`, `4.5`) | 9,424 |
| `SUB` | `substation` | 1 | `[269, 301] × [173, 207]` | 1,088 | 1.06 | `[0.0, 5.0]` | 1 (`0.0`) | 1,088 |
| `GEN` | `generator_yard` | 1 | `[276, 301] × [239, 261]` | 550 | 1.14 | `[0.0, 3.5]` | 1 (`0.0`) | 550 |
| `CTP` | `cooling_plant` | 1 | `[189, 245] × [246, 261]` | 840 | 3.73 (n/a) | `[0.0, 4.0]` | 1 (`0.0`) | 840 |
| `BRM` | `berm` | 1 | `[261, 304] × [228, 237]` | 387 | 4.78 (n/a) | `[0.0, 7.5]` | 1 (`0.0`) | 387 |
| `RET` | `stormwater_retention` | 1 | `[20, 75] × [15, 60]` | 2,475 | 1.22 | `[-0.3, 0.0]` | 1 (`0.0`) | 2,475 |

**Networks (`DCD_Networks` on `IfcSite`)**:
- **Roads (`width_m = 6.0 m`)**: Single continuous network entering at the designated south frontage `(174.0, 0.0)`:
  - `ROAD_P1_MAIN` (Phase 1, `340.00 m`): `(174,0) → (174,172) → (256,172) → (256,249) → (265,249)` through the central upland corridor between `WET1` and `WET2`.
  - `ROAD_P2_DH2` (Phase 2, `30.00 m`): `(174,172) → (168,180) → (168,200)` branching cleanly to `DH_P2`.
- **Medium-Voltage Power (`width_m = 0.0 m`)**: All three feeders meet at a common junction `(268.5, 175.0)` (`0.5 m` outside `SUB`), stay strictly outside all building footprints, and avoid both wetlands:
  - `MV_UTIL` (Phase 1, `78.50 m`): `(320,195) → (302,195) → (302,171.5) → (268.5,171.5) → (268.5,175)` (`utility_feed`: `UTIL_POWER ↔ SUB`).
  - `MV_DH1` (Phase 1, `60.50 m`): `(268.5,175) → (210.5,175) → (210.5,177.5)` (`power_feed`: `SUB ↔ DH_P1`).
  - `MV_DH2` (Phase 2, `151.04 m`): `(268.5,175) → (172,175) → (164,184) → (164,223) → (160.5,223)` (`power_feed`: `SUB ↔ DH_P2`).

---

### Verification Results (Independent STEP Parser & Verifier)

An independent ISO-10303-21 parser and constraint verifier (`/tmp/work/verify.py`) parsed [model.ifc](file:///app/files/frontier__DCBim__p6_002/submission/model.ifc) directly from disk (and cross-checked [example.ifc](file:///app/files/frontier__DCBim__p6_002/docs/example.ifc)) and verified all 25 IFC, semantic, geometric, and binding design checks (`25/25 PASS`):

| Requirement / Clause | Phase 1 Value | Full Build-Out Value | Limit | Margin |
|---|---:|---:|---:|---:|
| Program areas & aspect (Sec. 1, `program`) | All met | Min `ΔA = +40 m²`, max DH aspect `1.23` | `>= min`, `<= 2.5` | `+40 m²` / `+1.27` |
| Lot-line setbacks (2.3; excl. `BRM`, `RET`) | `19.00 m` | `19.00 m` | `>= 18.0 m` | `+1.00 m` |
| Lot coverage (2.5; excl. `BRM`, `RET`) | `7.85%` (`7,032 m²`) | `13.11%` (`11,744 m²`) | `<= 15.1%` (`13,529.6 m²`) | `+1.99%` |
| Hazard separation `GEN` to occupied (3.2, Sched. B) | `31.00 m` | `31.00 m` | `>= 28.0 m` | `+3.00 m` |
| Apparatus access & single south entrance (3.1, 3.3, 8.4) | `1` entrance, max `13.00 m` | `1` entrance, max `13.00 m` | `<= 18.0 m`, `1` entrance | `+5.00 m` |
| `WET1` & `WET2` buffers / no road crossing (4.1, 4.4) | Bldg `>=16.33 m`, road edge `>=9.00 m` | Bldg `>=16.33 m`, road edge `>=9.00 m` | `>= 8.0 m` | `+1.00 m` |
| Stormwater retention (4.2, conservative incl. `BRM`) | `26.17%` (`2,475 m²`) | `17.25%` (`2,475 m²`) | `>= 11.8%` | `+5.45%` |
| Cumulative noise at `R1` & `R2` (5.1, A.6) | `36.60 dB(A)` | `36.85 dB(A)` | `<= 42.35 dB(A)` | `+5.50 dB` |
| Visual screening of `GEN` from `R1` & `R2` (5.2, A.2) | Blocked (`+4.01 m` vert.) | Blocked (`+4.01 m` vert.) | 3D LOS blocked (`1.7 m` eye) | `0/363` grid pts visible |
| MV connectivity, plausibility & graph (6.2–6.5, 8.1, 8.3) | `139.00 m >= 77.40 m` SL | `290.04 m >= 166.31 m` SL | Connected, `>= max SL` | `+61.6 m` / `+123.7 m` |
| Design-to-cost (`1.0×MV + 0.3×Road`) (6.4, 7.1) | **`241.00`** | **`401.04`** (ref `454.7`) | `<= 314` (P1) / `<= 473` (Full) | `+73.00` / `+71.96` |
| Phasing rules & no under-building utilities (7.3–7.5) | `1` DH in P1, min net-bldg `0.50 m` | Min net-bldg `0.50 m` | `== 1` P1 DH, `> 0 m` | `+0.50 m` |
| 3D GFA, height & floor-to-floor (A.1, A.3–A.5) | `DH_P1: 9,108 m²`, `h=9.0 m`, `f2f=4.5 m` | `DH_P2: 9,424 m²`, max `h=9.0 m`, `RET=0.0 m` | `>=7,200 m²`, `<=13.8 m`, `[3.2, 5.5]` | `+1,908 m²` / `+4.8 m` |

### Key Decisions & Notes

- **Non-binding clauses identified and excluded**: 2.1 (retail/food-service loading berths), 2.2 (`45 m` height superseded by Addendum A.4 `13.8 m`), 2.4 (heritage tree), 4.3 (mapped watercourse), 4.5 (FEMA Zone A floodplain), 6.1 (public sanitary sewer), 7.2 (model homes), 8.2 (survey monuments), Schedule B H-2/H-3, Schedule C open-lot/cabinets.
- **Acoustic & visual strategy**: Placing `GEN` in the northeast corner (`331 m` from `R1`, `307 m` from `R2`), `DH_P1` (`9.0 m`) to the west of `GEN` and south of `CTP`, and `BRM` (`7.5 m`) immediately south of `GEN` ensures both `GEN` and `CTP` receive 10 dB barrier attenuation to both receptors and that all points on `GEN` are visually screened from `R1` and `R2` under Phase 1 alone and at full build-out.
- **Conservative assumptions**: Road width set to `6.0 m` (matching [example.ifc](file:///app/files/frontier__DCBim__p6_002/docs/example.ifc)); road edges kept `>= 9.0 m` from both wetlands (satisfying `8 m` buffer even if applied to roads); stormwater retention sized conservatively to `2,475 m²` (`> 17%` even if `BRM` were treated as impervious); `DCD_Networks.json` serialized with `IFCTEXT` per [ifc_contract.md](file:///app/files/frontier__DCBim__p6_002/docs/ifc_contract.md) so the 1,433-character JSON string avoids `IfcLabel` `STRING(255)` length limits.
- **Open issues**: Blind evaluation environment has no live oracle or `ifcopenshell` runtime installed locally; STEP syntax, entity arities, GUID format, unit assignments, geometry extraction, storey semantics, and all 17 binding constraints were verified by an independent from-scratch parser and verifier.