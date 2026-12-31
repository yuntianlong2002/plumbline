The roof deck design for **Building A of the DC-2 Helena Data Centre** (Lewis and Clark County, Montana) has been completed, verified independently against all governing structural, serviceability, detailing, zoning, and procurement criteria, and packaged at:

- [submission.zip](file:///filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip) containing at its root:
  1. `deck_design.xlsx` — complete design schedules (`Zones`, `DesignBasis`, `Drifts`, `CalcSummary`, `Diaphragm`, `BOM`) matching the project template.
  2. `roof_deck_plan.dxf` — roof deck zoning plan in feet (grid origin `1-A`, `x = 0–240 ft`, `y = 0–180 ft`) with closed `LWPOLYLINE` zone rectangles on `S-DECK-ZONE`, centered `TEXT` zone labels inside every rectangle on `S-DECK-TEXT`, joists/girders/edge angle/braced bays on `S-FRAMING`, and framed roof openings `RO-1`, `RO-2`, `RO-3` on `S-OPENING`.
  3. `constraint_register.xlsx` — 105 audited requirement rows on sheet `Register`, citing exclusively governing documents/clauses with verified values, zero superseded citations, `<= 3` clauses per row, and `<= 8` numbers per row.
  4. `design_basis.md` — full engineering narrative covering document precedence, load bases, in-plane semi-rigid FE diaphragm analysis and classification, zoning drivers, and installed cost breakdown.

---

### 1. Document Precedence and Key Design Basis Values

Per **Transmittal T-118** (01 Aug 2026) and **OBD-DC2-A Rev A**, the governing documents are `DC2-A-STR Rev C` (IFC geometry of record), `EOR-DC-RD-01 Rev 2`, `LAT-2026-003 Rev 1`, `SNOW-2026-014 Rev 0`, `A-201 Rev C`, `M-401 Rev C`, `S-101 Rev 3`, `S-501 Rev 2`, `Joist_and_Joist_Girder_Schedule.xlsx`, `Rooftop_Equipment_Schedule.xlsx` (DC-2 Building A rows only), `NORDECK B-36` (2026 Manual), `Cost_Plan_CP-RD-2026_Roof_Deck.xlsx`, `Deck_Stock_Availability_2026-07.xlsx`, `USGS_ASCE7-22_RC-III_SiteClass-D`, `UFC 3-301-01` (Change 6), and `29 CFR 1926.754(e)(3)`. Superseded/archive documents (`EOR-DC-RD-01 Rev 1`, `A-201 Rev B`, `Hall_A_Deck_Design_2019_Butte.pdf`, 2019 preliminary ASCE 7-16 RC-II JSON, `Met_Station_Records_Canyon_Ferry.csv`, and DC-1 Building B equipment rows) were excluded.

| Parameter | Value | Governing Basis |
|---|---|---|
| `PG_PSF` / `CE` / `CT` / `IS` | `63 psf` / `0.90` / `1.0` / `1.10` | `SNOW-2026-014` Table 6-1 (RC-II); `EOR-DC-RD-01 Rev 2` cl. 2.1, 5.1 |
| `PF_PSF` / `GAMMA_PCF` / `hb` | `43.66 psf` / `22.19 pcf` / `1.968 ft` | `EOR-DC-RD-01 Rev 2` cl. 5.1–5.3 |
| `LR_PSF` | `20 psf` (unreduced) | `UFC 3-301-01` Table E-1 Item 51; `EOR-DC-RD-01 Rev 2` cl. 4.2 (`At = 18 sf <= 200 sf`) |
| `QH_PSF` / `A_ZONE_FT` | `29.93 psf` / `12.8 ft` | `EOR-DC-RD-01 Rev 2` cl. 6.1–6.2.1 (`V = 115 mph`, Exp. C, `h = 32 ft`) |
| `SDS` / `IE` / `R` / `Omega_0` | `0.44` / `1.25` / `3.25` / `2.0` | `USGS ASCE 7-22` RC-III Site Class D; `EOR-DC-RD-01 Rev 2` cl. 7.1 |
| `W_SEISMIC_PSF` | `26.73 psf` | `18.0 psf` dead + `0.20 × 43.66 = 8.73 psf` snow (`pf > 30 psf`, cl. 7.2) |
| `FPX_KIP` | `195.43 kip` | `Cs = 0.16923` within `[0.11, 0.22]` × `26.7318 psf × 43,200 sf` (`LAT-2026-003` cl. 5.1) |
| `WIND_X_KIP` / `WIND_Y_KIP` | `118.0 kip` / `152.0 kip` | `LAT-2026-003` Table 4-1 (with Case 2 torsional envelope per cl. 4.3) |
| `DIAPHRAGM_CLASS` | `semi-rigid` | Computed `delta_MDD / delta_ADVE = 0.52–1.11 <= 2.0` (`EOR-DC-RD-01 Rev 2` cl. 9.3) |

**Reported Snow Drifts (`Drifts` sheet, IFC Rev C geometry):**
- `MEP-PH-1` face `W`: `104.28 psf`, `60.00 ft` → `41.20 ft` (leeward `lu = 120 ft`)
- `SCR-N` face `S`: `89.46 psf`, `163.67 ft` → `147.54 ft` (windward `lu = 163.67 ft`, relocated Rev C screen)
- `PARAPET` face `N`: `34.01 psf`, `179.33 ft` → `167.07 ft` (windward, truncated at `hc = 1.53 ft`, width `8 hc = 12.26 ft`, inside face of 8 in parapet)
- `RTU-1` face `E`: `98.17 psf`, `36.00 ft` → `53.70 ft` (windward `lu = 204 ft`)

---

### 2. Selected Roof Deck Design & Governing Checks

Only ex-stock gages within the 9-week procurement allowance (`OBD-DC2-A` Sec. 5) were used (`16 ga` at 14 weeks is excluded; button-punch sidelaps restricted to `22 ga` per `NORDECK` cl. 6.4). All framed openings (`RO-1`, `RO-2`, `RO-3`, removing 28 cells / `1,008 sf`) receive no deck, leaving `42,192 sf` net deck area.

- **Constructability Summary:** **2 gages** (`18 ga`, `22 ga`), **3 attachment patterns**, **3 zones**, **14 axis-aligned rectangles** on the `6 ft × 6 ft` framing module (`<= 2` gages, `<= 3` patterns, `<= 12` zones, `<= 14` rectangles). Every zone touching the roof perimeter or a framed opening edge satisfies Clause 10.4 (`>= 36/7` and `>= 3` sidelaps/span).

| Zone | Spec (`NORDECK B-36`) | Rects / Area | Governing Scenario | Shear (`D / C`, plf) | Gravity (`D / C`, psf) | Net Uplift (`D / C`, psf) |
|---|---|---|---:|---:|---:|---:|
| **Z1** | `18 ga`, `36/9`, `SCREW-10`, `5/sp` (`G'=45.6`) | 2 / `8,640 sf` | `S04` | `1,017.1 / 1,225.7` (`0.830`) | `160.94 / 176.87` (`0.910`) | `94.90 / 119.75` (`0.792`) |
| **Z2** | `22 ga`, `36/9`, `BP`, `4/sp` (`G'=17.6`) | 4 / `15,768 sf` | `S04` | `489.0 / 521.5` (`0.938`) | `103.51 / 106.00` (`0.976`) | `68.74 / 74.50` (`0.923`) |
| **Z3** | `18 ga`, `36/7`, `SCREW-10`, `3/sp` (`G'=26.8`) | 8 / `17,784 sf` | `S02` | `648.8 / 742.7` (`0.874`) | `160.94 / 176.87` (`0.910`) | `67.93 / 93.14` (`0.729`) |

**In-Plane Diaphragm FE Results (`41 × 7` semi-rigid panel/bar/spring model):**

| Scenario | Dir | Max Shear (plf) | Max Defl. (in) | Limit (in) | Chord (kip) | Collector (kip) | Class |
|---|---|---:|---:|---:|---:|---:|---|
| `S05` | X | `396.3` | `0.515` | `1.60` | `11.74` (`<= 38.0`) | `15.68` | `semi-rigid` |
| `S06` | Y | `733.3` | `1.066` | `1.60` | `23.49` (`<= 38.0`) | `16.39` | `semi-rigid` |
| `S07` | X | `645.8` | `0.824` | `1.60` | `19.66` (`<= 38.0`) | `28.25` | `semi-rigid` |
| `S08` | Y | `1,017.1` | `1.362` | `1.60` | `30.66` (`<= 38.0`) | `21.01` (`2× = 42.03 <= 58.0`) | `semi-rigid` |
| `S10` | X (`2×` coll.) | `645.8` | `0.824` | `1.60` | `19.66` (`<= 38.0`) | **`56.50`** (`<= 58.0`, `1.50 kip` margin) | `semi-rigid` |

- **Stiffness Balancing & Cost Optimization:** Making the South perimeter strip (`[18, 210] × [0, 24]`) softer (`Z2: 22 ga 36/9 BP 4`, `G' = 17.6 kip/in`) shifts load away from the stiff South braced frames (`BF-X1/BF-X2`, `55 kip/in` each), holding the `Omega_0`-amplified South collector splice force (`56.50 kip`) below its `58.0 kip` capacity, while the stiff East strip (`Z1`, `G' = 45.6 kip/in`) and intermediate drift corridors (`Z3`, `G' = 26.8 kip/in`) keep Y-direction diaphragm deflection at `1.362 in` (`<= 1.60 in`).
- **Installed Cost (`Cost_Plan_CP-RD-2026`):** Direct `$197,988.36` (`26,424 sf` 18 ga + `15,768 sf` 22 ga + `19,120 ea` HX-12 support fasteners + `5,364 ea` SCREW-10 + `3,504 ea` BP) + Indirect `$20,140.00` (3 zones, 14 rects, 2 gages, 3 patterns) = **`$218,128.36`**.

---

### 3. Independent Verification & Assumptions

- An independent verification script (`verify.py`) read [submission.zip](file:///filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip) and raw project inputs (`DC2-A-STR Rev C` IFC, Cost Plan, Stock Availability, templates) from disk and passed **44/44 checks** (0 failures), including all 12 FE modeling sensitivity variants (gross vs. net `Fpx`, series-zero vs. partial-panel openings, polar/linear/edge torsion couples), gravity bending/deflection/end reaction, uplift, Clause 10.4, DXF geometry/labels, and register auditing.
- **Explicit assumptions / conventions noted:** `FPX_KIP` is computed on the gross `240 ft × 180 ft` roof plan area (`195.43 kip`, conservatively ~2% above net deck area `190.87 kip`); `uplift_demand_psf` and `uplift_capacity_psf` in `CalcSummary` follow LRFD `0.9D + 1.0W` net attachment demand versus `NORDECK` cl. 6.3 fastener tension capacity (`phi_t Pnov n / 18`); and `MEP-PH-1` is treated as a solid obstruction per its IFC `Pset_RoofObstruction` (`SolidObstruction = True`) and `EOR-DC-RD-01 Rev 2` cl. 5.4.4. No open issues remain.