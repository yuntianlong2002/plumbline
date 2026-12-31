The 95% construction document condenser water heat rejection replacement package for the Papago Federal Center (Phoenix, Arizona) has been completed, independently verified (`147 PASS, 0 FAIL`), and packaged at [submission.zip](file:///filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip).

### Delivered Files (inside `output/submission.zip`)
- `CT_SCHEDULE_CUP.dxf`, `CT_SCHEDULE_ANNEX.dxf`, `CT_SCHEDULE_LAB.dxf` — Schedule sheets and roof support-frame layouts in `M-401 Revision C` coordinates (feet), carrying `M-CTWR-SCHD` (`CT-1`..`CT-n` and `PLANT` fields), `M-CTWR-PLAN` (exact closed rectangular support-frame `LWPOLYLINE` per cell), and `G-TBLK` (title block with Revision C).
- `CT_CALC_CUP.xlsx`, `CT_CALC_ANNEX.xlsx`, `CT_CALC_LAB.xlsx` — Five-sheet calculation workbooks (`DesignPoint`, `OffDesign` with all 180 Phoenix POR scenario bins summing to 8,760.0 hours, `WaterBalance`, `Energy`, `LifeCycleCost`).
- `constraint_register.csv` — 126 atomic requirement entries across all adopted criteria, standards, drawings, submittals, RFIs, and site letters, with zero superseded or cancelled documents cited as authority.
- `design_basis.md` — Design basis memorandum containing the required `GOVERNING CONSTRAINT` and `CONFLICT` declarations, meteorological/evaporation/simulation/LCC methodology, and per-plant margin analysis.

---

### Governing Criteria & Conflict Resolutions
- **Conflict 1 (Tower Sizing WB):** `CONFLICT 1: ADOPTED UFC 3-410-01 2-4.2.4 | SET ASIDE GSA PBS-P100 5.3.1` — Open cooling towers are sized at the 1.0% annual WB (75.0 °F) + 5 °F adder = **80.0 °F** (`UFC 3-410-01 2-4.2.4`, `DC-02 2 & 5.2`, `RFI-031 Q1`). Cooling robustness / largest-cell-out redundancy is evaluated separately at the 0.4% annual WB (76.0 °F) + 5 °F adder = **81.0 °F** (`GSA PBS-P100 5.1.3`). Cancelled `UFC 3-400-02` is excluded.
- **Conflict 2 (Water Treatment Manual):** `CONFLICT 2: ADOPTED UFM 3-230-13 1-2 | SET ASIDE UFC 3-230-13 2023` — `UFM 3-230-13` (5 Feb 2026) and `WT-01` govern open condenser water chemistry; `GSA PBS-P100 5.3.5.3` TDS cap (1,500 ppm) does not apply to this reclaimed supply (`DC-02 2`), and Section `23 25 00` covers closed hydronic loops only.
- **Conflict 3 (Roof Mechanical Plan):** `CONFLICT 3: ADOPTED M-401 Revision C | SET ASIDE M-401 Revision B`.
- **Site & Program Amendments Applied:**
  - **Phoenix POR (`72278023183`, 2022–2024, `FM-15`/`FM-16` only):** 26,527 WB/DB pairs, mean station pressure **28.7221 inHg (97,264.08 Pa)**, 99.6% annual DB = **41.0 °F** (> 32 °F → `BASINHEATER = NO`).
  - **Water Quality (`WQP 2022-07-26` complete analysis):** Dissolved Ca = 109 mg/L (`CaH = 272.173 ppm as CaCO3`), ROE TDS = 1,720 ppm, dissolved SiO2 = 16.0 ppm (`COC_silica = 9.375`), acid-controlled circulating M-alkalinity = 120 ppm as CaCO3 (`WT-01 3`). Puckorius Scaling Index `PSI >= 5.60` at achieved design CWR controls allowable COC on all plants.
  - **Evaporation Formulation:** **`SATURATED-EXIT`** (EnergyPlus `calculateWaterUsage` moist-air routine with the `DC-02 7` water density polynomial), consistent between workbook water balance, allocation checks, and `EC-01` LCC water pricing.
  - **Reclaimed Water Amendment (`PW-LTR-019`):** ANNEX firm annual allocation reduced from 13,300 to **12,600 kgal/yr**.
  - **MCC-R3 Retained Load (`RFI-034`):** Three continuous 7.5 hp exhaust fans (91.7% motor, 97% VFD = 18.8576 kW) reduce LAB MCC-R3 spare capacity from 660.0 to **641.14 kW**.
  - **Federal LCC Basis (`10 CFR 436 Subpart A`, `EC-01`, `NISTIR 85-3273-40` 2025):** Base date 1 Oct 2025, 1-yr construction + 25-yr service = **26-yr study period**, DOE real discount rate **3.0%** (nominal 4.5%, implied inflation 1.5%), delayed-start factors `UPVStarElectricity = 15.335223` (West/Mountain/Commercial), `UPVStarWater = 21.777005` (`e_real = 1.97044%`), `UPVNonFuel = 16.905969`.

---

### Selected Plant Designs, Performance, and Life-Cycle Economics

| Parameter | CUP | ANNEX | LAB |
|---|---|---|---|
| Tower Selection | 4 × `CTX-0600-S` | 4 × `CTX-0600-S` | 3 × `CTX-0900-H` |
| Material / Eliminator / Motor | `SS-304` / `DE-2` (0.002%) / 20 hp TEFC 6P (91.7%) | `SS-304` / `DE-2` (0.002%) / 20 hp TEFC 6P (91.7%) | `SS-304` / `DE-2` (0.002%) / 20 hp TEFC 6P (91.7%) |
| Design CW Flow (`GPMTOTAL` / per cell / WFR) | 1,800 gpm / 450 gpm / 0.750 | 1,800 gpm / 450 gpm / 0.750 | 2,025 gpm / 675 gpm / 0.750 |
| Achieved Design CWS / CWR / Approach (°F) | 85.36 / 98.02 / 5.36 | 85.69 / 99.38 / 5.69 | 85.99 / 100.58 / 5.99 |
| Scheduled `CWSDESIGN` / `APPROACHDESIGN` | 86.0 °F / 6.0 °F | 86.5 °F / 6.5 °F | 87.0 °F / 7.0 °F |
| Reset Schedule (`CWSMIN` / `CWSOFFSET`) | 65.5 °F / 11.5 °F | 79.4 °F / 11.6 °F | 57.5 °F / 8.9 °F |
| Scheduled `COC` / `MaxAllowableCOC` / `PSI` | 4.14 / 4.1421 / 5.6004 | 4.00 / 4.0009 / 5.6002 | 3.87 / 3.8794 / 5.6019 |
| Redundancy (@ 81 °F, N−1) CWS / Capacity | 88.87 °F / 905.2 t (≥ 820 t) | 89.35 °F / 932.9 t (≥ 880 t) | 91.20 °F / 1,207.3 t (≥ 1,070 t) |
| Annual Plant Energy (kWh) | 2,127,902 | 3,596,569 | 3,171,944 |
| Peak Coincident Demand / MCC Limit (kW) | 515.07 / 528.00 | 571.10 / 590.00 | 634.70 / 641.14 |
| Annual Makeup / Allocation (kgal/yr) | 9,564.4 / 10,300 | 12,579.0 / 12,600 | 16,933.5 / 17,400 |
| Peak Day Makeup / Blowdown (gal/day) | 49,034 / 11,815 | 52,844 / 13,179 | 73,124 / 18,852 |
| Roof Siting (`M-401 Rev C` / `S-401`) | 2 in CUP-S1 (126 psf), 2 in CUP-S2 (120 psf); 117.0 psf; OAI ≥ 33.5 ft | 2 in ANNEX-S1 (128 psf), 2 in ANNEX-S2 (124 psf); 117.0 psf; OAI ≥ 35.4 ft | 3 in LAB-S1 (126 psf); 123.96 psf; OAI ≥ 40.3 ft |
| Investment (2025 USD) | $786,200 | $786,200 | $926,220 |
| Proposed LCC / Basic Design LCC (USD) | $5,645,535 / $5,891,248 | $7,639,571 / $7,900,808 | $7,770,429 / $8,064,176 |
| **Net Savings (USD)** | **$245,714** | **$261,237** | **$293,746** |
| **Governing Constraint (Relative Margin)** | **`electrical capacity` (0.0245)** | **`water allocation` (0.0017)** | **`electrical capacity` (0.0100)** |

### Key Engineering Judgements & Assumptions
- **Material, Eliminator, and Motor Optimality:** `SS-304` (25-year service life, zero replacement, $3,200/cell/yr O&M) yields $108k–$117k higher net savings than `FRP-PV` (20-year life requiring Year 21 replacement) and $42k–$51k higher net savings than `SS-316`; `DE-2` outperforms `DE-3` by $10.6k–$13.6k while meeting Section 23 65 00 2.3; 10 CFR 431.25(h) Table 5 mandates Premium efficiency motors (91.7% for 20 hp 6-pole TEFC).
- **LAB High-Efficiency Casing Requirement:** Standard-casing `CTX-0900-S × 3` exceeds the `RFI-034` reduced MCC-R3 spare capacity (minimum peak demand 645.7 kW > 641.14 kW); `CTX-0900-H × 3` reduces peak demand to 634.70 kW (6.44 kW margin) while fitting entirely within framing zone `LAB-S1` (126 psf).
- **ANNEX Water Allocation Buffer:** Raising `CWSMIN` to 79.4 °F with `CWSOFFSET = 11.6 °F` provides 21.0 kgal/yr positive margin under the amended 12,600 kgal/yr limit while staying within 0.69% of the unconstrained continuous net-savings optimum.
- **Conservative Scheduled Design Approach:** Scheduling `CWSDESIGN` 0.64–1.01 °F above achieved full-speed CWS (`86.0 / 86.5 / 87.0 °F`) gives practical thermal rating margin with zero impact on off-design energy, water balance, or LCC. No open issues remain.