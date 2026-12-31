The Phase 1 foundation design and campus-wide optimisation package for the **Cattail Run Data Campus (`AV-CR-2604`)** has been delivered to `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip` (45,133 bytes).

### Delivered Archive Contents (`output/submission.zip`)
The archive contains the exact six required files at the archive root, independently verified (`45/45` checks passing via `/tmp/work/verify.py`):

1. **`foundation_geometry.json`** — Revit foundation geometry parameter file conforming to `AV-CR-2604_BIM_parameter_standard.md` (Rev. 2) for all 6 pads (`CR-P1`…`CR-P6`) and all 36 foundations (`F1`–`F5`, `W1`), zero `null` values, exact 3-in dimensioning grid, whole pier counts and depths, and shear-wall stability metrics (`sliding_fs`, `eccentricity_in`, `uplift_fs`).
2. **`ground_improvement_plan.json`** — Rammed aggregate pier programme (`ns = 10.0`, `d = 30 in`, `2` mobilised rigs at `$80,000`, `4` improved pads, `1` production modulus test per improved pad, pad-specific `kg`, maximum treatment depth, and total pier footage `2,202.0 LF`).
3. **`foundation_schedule.xlsx`** — Populated on `AV-CR-2604_foundation_schedule_TEMPLATE.xlsx` (36 rows × 19 columns), verified 100% consistent with `foundation_geometry.json`.
4. **`foundation_feasibility_matrix.md`** — Pad-by-pad and foundation-by-foundation engineering summary (demands, bearing checks, layered settlements, adjacent angular distortions, shear-wall stability checks, governing constraints, and side-by-side Spread-Only vs. Improved-Spread cost comparisons).
5. **`constraint_register.xlsx`** — Populated on `constraint_register_template.xlsx` with 85 rows (`<= 96` matching limit): 77 substantive live requirements citing real data-room documents/clauses/tables/equations across all governing requirement families, followed by 8 set-aside/cancelled/superseded records explicitly marked set aside in `resolution`.
6. **`design_basis.md`** — Opens with the required fenced `json` block followed by the full engineering narrative: governing criteria and all 8 rejected/set-aside documents, three-method bearing capacity derivation with a complete 36-foundation verification table (`RFI-021`), layered elastic & two-layer settlement methodology (`RFI-019`, `FHWA GEC 13` Eq. 5-11–5-14), tolerable movement criteria (`<= 1.0 in`, `<= 1/500`), ground-improvement authorities, resolution of every inter-document conflict, concrete durability & thick-footing detailing, and campus rig-mobilisation economics.

---

### Key Engineering Decisions & Results

* **Frost Protection & Bearing Elevation**: Station `USC00444909` (Lincoln, VA) gives a 100-year Air-Freezing Index of **`556 °F-days`** in the governing **1981–2010** NOAA NCEI product (`> 500 °F-days`, superseding the **1951–1980** value of `416 °F-days`), establishing a mandatory frost depth of **`42 in` (`3.50 ft`)** per Loudoun County AHJ Letter `LC-BD-26-0774` Amendment 3, `UFC 3-220-01` 2-4.8.4, and `RFI-007`. All six pads bear at **`42 in`** (`Stratum I`), eliminating both construction dewatering (`0 days` on all pads) and open-cut side slopes (`Df <= 4.0 ft`).
* **Occupancy, Bearing FS, Concrete Durability & Exposure**:

| Pad | Building | Occupancy (`FS`) | Max `SO4` / Class | Exposures | Concrete (`f'c` / `max w/cm`) | Spread-Only Cost (excl. mob) | Improved Cost (excl. mob) | Adopted Decision | Pad Governing Constraint |
|---|---|---|---:|---|---|---:|---:|---|---|
| **CR-P1** | Data Hall 1 | Light Industrial, Public (`3.5`) | `0.14%` (`S1`) | `F1, S1, W1, C1` | `4,000 psi` / `0.50` | `$238,639.46` | `$55,109.84` | **`IMPROVED_SPREAD`** | `SETTLEMENT` |
| **CR-P2** | Data Hall 2 | Light Industrial, Public (`3.5`) | `0.23%` (`S2`) | `F1, S2, W1, C1` | `4,500 psi` / `0.45` | `$253,445.52` | `$66,106.87` | **`IMPROVED_SPREAD`** | `SETTLEMENT` |
| **CR-P3** | Electrical Yard Bldg | Light Industrial, Public (`3.5`) | `0.07%` (`S0`) | `F1, S0, W1, C1` | `4,000 psi` / `0.50` | `$33,216.64` | `$40,763.32` | **`SPREAD`** | `BEARING` |
| **CR-P4** | Admin & Ops Bldg | Apartments, Office (`3.0`) | `0.11%` (`S1`) | `F1, S1, W1, C1` | `4,000 psi` / `0.50` | `$57,045.03` | `$36,354.99` | **`IMPROVED_SPREAD`** | `ANGULAR_DISTORTION` |
| **CR-P5** | Logistics Warehouse | Warehouse (`2.5`) | `0.05%` (`S0`) | `F3, S0, W1, C1` | `5,000 psi` / `0.40` | `$18,056.02` | `$33,430.29` | **`SPREAD`** | `BEARING` |
| **CR-P6** | Data Hall 3 | Light Industrial, Public (`3.5`) | `0.26%` (`S2`) | `F1, S2, W1, C1` | `4,500 psi` / `0.45` | `$200,380.29` | `$60,577.68` | **`IMPROVED_SPREAD`** | `SETTLEMENT` |

* **Campus-Wide Optimisation & Rig Mobilisation**:
  * Improving the three heavy data halls (`CR-P1`, `CR-P2`, `CR-P6`) saves `$139.8k–$187.3k` per pad and requires **2 mobilised rigs** (`$80,000`, at max 2 pads/rig per `KGS-26-0917` Sec. 4).
  * Assigning **`CR-P4`** to the open 4th slot on Rig 2 (`RIG-1: CR-P1, CR-P2`; `RIG-2: CR-P4, CR-P6`) incurs `$0` marginal mobilisation and saves an additional **`$20,690.04`** over spread-only.
  * `CR-P3` and `CR-P5` remain shallow spread footings (`$7.5k` and `$15.4k` cheaper than improved-spread even before mobilisation).
  * **Total Optimised Campus Programme Cost**: **`$349,422.05`** (vs. `$800,782.96` all-spread baseline).
* **Verification Margins**:
  * Bearing capacity: Brinch Hansen (`UFC 3-220-20` Table 5-8 & Eq. 5-14, least of Meyerhof/Hansen/Vesic) with groundwater correction (`Fig. 5-6`) and top-of-pier stress cap (`18,000 psf`); all 36 units satisfy `q_net <= 0.990 * q_allow_net`.
  * Total settlement: max **`0.9898 in`** (`<= 1.000 in` limit) across all 36 units.
  * Angular distortion: max **`1/523.7`** (`0.001910 <= 1/500 = 0.002000` limit) across all 30 adjacent unit pairs under both exact and approximate `q_net`.
  * Aggregate piers: `Ra` in `[0.3442, 0.4512]` (inside `[0.33, 0.4627]`, explicit `(x,y)` coordinates verified strictly inside every footing with clear spacing `>= 1.0 ft`), `Hp` in `8–10 ft`, max `qg = 17,794.9 psf <= 18,000 psf`.
  * Shear-wall (`W1`) stability: `FS_sliding >= 2.53 >= 2.00`, `e <= 7.36 in << L/6 >= 48 in`, `FS_uplift >= 2.93 >= 1.00`.
  * Structural concrete: all 36 footings satisfy two-way punching and one-way beam shear at `phi = 0.75` (`EM 1110-2-2104` / ACI 318), `rho >= max(rho_flex, 0.0018)`, and thick-footing criteria (`h > 36 in` on `CR-P1 F3`, `CR-P2 F3`, `CR-P6 F3`) per `UFC 3-220-01` 2-4.7.7 and `UFC 3-301-01` 2-6.1.

### Key Assumptions & Construction Notes
* Composite shear strength of aggregate-pier-reinforced Stratum I uses a conservative pier friction angle `phi_pier = 45 deg` (lower end of `FHWA GEC 13` Sec. 4.2.1's `45°–50°` range), and reported `q_allow_net` for improved footings is additionally capped at the `18,000 psf` top-of-pier warranty limit.
* Isolated column footings (`F1`–`F5`) are kept square (`B = L`) for constructibility; closely spaced adjacent footings (`F5`–`W1` at `5.0 ft`) are sized and priced individually for Phase 1 per `RFI-017` and will be detailed as combined footings in construction documents.