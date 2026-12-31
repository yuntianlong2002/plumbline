The low-voltage conductor sizing and wire schedule package for **Building 4210, Consolidated Support Facility (Project P-4210)** has been completed, independently verified (39/39 checks passed), and packaged at:

- **[submission.zip](file:///filesystem/electrical__lv_cable_sizing__blind/output/submission.zip)** (46 KB, 5 top-level deliverables):
  1. `wire_schedule.csv` — Complete 32-circuit schedule with all 27 required columns, exact orthogonal DXF plan lengths plus E-618 rises and 16 ft (2 × 8 ft/end) termination allowances, ampacity, voltage drop, ambient temperature, CCC, and governing constraints.
  2. `E-621_wire_schedule.dxf` — Contract drawing Sheet E-621 (`PROJECT P-4210`) with border, title block, full 32-circuit schedule in TEXT entities matching `wire_schedule.csv` column order, general notes, and abbreviation list (visually verified via rendered preview).
  3. `calc_book.xlsx` — Stored-value-only workbook with exact three sheets: `front_sheet` (28 parameters covering all 17 required keys plus the rejected native soil resistivity row), `duct_assignment` (11 duct assignments for `SE-1`, `F-10`, and `F-05`), and `cost_ledger` (material, labor, and installed totals reconciling to $0.00).
  4. `design_basis.md` — Structured opening JSON block followed by the full engineering narrative covering codes of record, environmental provenance, cumulative voltage-drop allocation, service-entrance sizing, duct-bank thermal optimization, material/standardisation trade-offs, and cost ledger.
  5. `constraint_register.xlsx` — 109 atomic, single-requirement, single-clause compliance rows tracing all governing federal, installation, specification, schedule, drawing, site, and vendor criteria (with superseded/non-BOD documents explicitly marked as non-governing).

---

### Key Engineering Results & Decisions

1. **Codes of Record & Precedence (`G-001`, `UFC 1-200-01`, `EDS-26 Rev 4 §1.1–1.2`)**
   - **Adopting Document:** UFC 1-200-01 (Change 4, 17 Dec 2024), adopting **2024 IBC** (§1-6.1) and directing NFPA 70 references to UFC 3-501-01 (§1-6.2), with **2023 NFPA 70 (NEC)** fixed at start of design (14 Jul 2025).
   - **Precedence:** Where governing criteria differ, the **most restrictive requirement governs**. Superseded `EDS-26 Rev 2`, superseded `E-601 Rev A`, non-basis-of-design `Meridian Cable MC-BW-2025`, and power-limited `E-401` fire alarm circuits were excluded.

2. **Environmental & Thermal Basis (`NOAA USW00003145`, `GEO-4210-T`, `M-501-C`, `EDS-26 Rev 4 §5`)**
   - **Outdoor design dry-bulb / Roof ambient:** `ceil(106.8 °F = 41.56 °C)` = **42 °C**; roof tray `CT-R1` = **46 °C** (+4 K) with direct solar irradiance `S = 1030 W/m²`, `α_s = 0.6`, `h = 14.0 W/(m²·K)`, and tray grouping `k_t = 1.90` (`N = 18` CCC).
   - **Earth ambient:** Annual mean `DLY-TAVG-NORMAL` (`76.00 °F = 24.45 °C`) + 3 K = **27.45 °C** (April–June probe logs and Rev 2's 20 °C rejected).
   - **Thermal resistivities:** Fluidised thermal backfill **`ρ_e = 0.60 K·m/W`** (`GEO-4210-T §2.2`, full trench width; native SP-SM `0.95 K·m/W` rejected), concrete encasement **`ρ_c = 0.55 K·m/W`** (§2.3), XHHW-2 insulation `3.5 K·m/W`, PVC duct `6.0 K·m/W`, air space `0.40 K·m/W`, 100% load factor (`LF = 1.0`).
   - **Interior ambients (`M-501-C`):** **45 °C** for Mechanical Room 121 and Fire Pump Room 105 (`F-01`, `F-03`, `B-11`–`B-15`); **40 °C** for all other interior circuits on `E-611`, `E-612`, and `E-616`.
   - **Ampacity basis:** Calculated under engineering supervision per **NFPA 70 Article 310 (310.14(B))** using Cascadia Wire 2026-1 heat balance and simplified Neher-McGrath, capped by termination temperature ratings (`min(UFC OCPD rating, connected lug rating)` — notably capping `F-07` at **60 °C** due to `LP-1`'s 60 °C lugs). All 32 circuits satisfy ampacity under both Cascadia's published tables and §4.1 formula (minimum margin `+0.72%`).

3. **Service Entrance (`SE-1`) & Duct-Bank Thermal Optimization (`DB-1`, `DB-2`, `E-619`)**
   - **`SE-1`:** Sized to MSB-1's **2000 A** main bus ampacity (`UFC 3-501-01 §3-2.3.3`, `EDS-26 §2.2`) as **6 sets of 500 kcmil CU** (`4/0 CU` EGC per set) with `vd_load_a = 1600 A` (OCPD reading explicitly permitted and declared per `EDS-26 §2.3`), yielding `2088.7 A` (`+4.4%` margin) and `1.043%` voltage drop.
   - **`DB-1` (10 of 12 ducts available; `D11`, `D12` reserved):** `SE-1` assigned to the west 2×3 block (`D1, D2, D5, D6, D9, D10`) and `F-10` (**2 sets of 500 kcmil AL**, `#1 CU` EGC) isolated on the east perimeter (`D4, D8`), leaving column 3 (`D3, D7`) completely empty as a thermal barrier. Governing mutual heating rise is **`31.09 K`** at `D6` (`SE-1`) and **`23.53 K`** at `D8` (`F-10`, delivering `604.5 A ≥ 600 A` under both bank-center and per-duct `Re` depth definitions and even up to `28.0 °C` earth ambient).
   - **`DB-2` (3 of 4 ducts available; `E4` reserved):** `F-05` assigned to `E1, E2, E3` (**3 sets of 600 kcmil AL**, `250 kcmil CU` EGC upsized per NEC 250.122(B)), max `dT_m = 1.54 K`, `1.538%` VD.

4. **Voltage-Drop Allocation & No Transformer Reset (`UFC 3-501-01 §3-2.7`)**
   - Started at **T-1 secondary lugs** (0% initial drop, nominal taps), with **no reset** at low-voltage step-down transformers (`K-13`, `DP-3`). **13 branch circuits** (`B-01`–`B-10` under `LP-1`/`K-13`, `B-16`–`B-18` under `DP-3`) inherit upstream 480 V feeder drop across transformers; all 18 branch circuits and 6 branch-classified equipment feeders inherit upstream drop.
   - Maximum cumulative feeder drop: **2.78%** (`F-10` at `ATS-1`; `LP-1` chain = **2.75%**) `≤ 3.0%`.
   - Maximum branch own drop: **2.35%** (`B-17` at `CMP-1`, constrained by its `#6` max terminal lug) `≤ 3.0%`.
   - Maximum cumulative total drop: **4.93%** (`B-17`: `SE-1 1.043% + F-05 1.538% + B-17 2.347%`) `≤ 5.0%`, achieved without any termination reducers.
   - Fire pump `F-03` (`1 × #1 CU`, `#4 CU` EGC): **1.34%** cumulative running (`≤ 5%`) and **3.06%** worst-case cumulative locked rotor at 543 A (`≤ 15%`).

5. **Standardisation, Tray Fill, Conduit Fill & Installed Cost**
   - **Size standardisation (`EDS-26 §3.4.2`):** Only **4 distinct trade sizes > #1 AWG** (`4/0`, `300 kcmil`, `500 kcmil`, `600 kcmil`) and **5 distinct `(size, material)` pairs** (by standardizing short 36-ft `F-06` to `500 kcmil CU` with proportional `#2 CU` EGC).
   - **Roof tray `CT-R1`:** All 4 roof feeders standardized on `4/0 AL` (`F-04`/`F-12` 2 sets; `F-08`/`F-13` 1 set). Sum of cable ODs = **12.21 in** with EGCs (`10.40 in` phase only) `≤ 16.20 in` (90% of 18-in usable width).
   - **Interior RSC raceways:** Exact Cascadia §4.4 reference trade sizes (0.75 in–4.0 in), max fill `16.0% ≤ 40%`, min jam ratio `4.47` (outside `2.8–3.2`).
   - **Installed Cost Ledger (globally optimized via MILP):** Total conductor footage is **40,888 ft** (`≥ 38,000 ft`), earning the **6% campus quantity break** (`-$5,973.78`):
     - Conductors (gross): `$75,098.51` material + `$24,464.57` labor = `$99,563.08`
     - Campus quantity break (-6%): `-$4,505.91` material + `-$1,467.87` labor = `-$5,973.78`
     - Terminations (90 ends): `$5,140.92` material + `$4,530.78` labor = `$9,671.70`
     - Interior RSC raceway (4,257 ft): `$21,462.60` material + `$26,253.00` labor = `$47,715.60`
     - **Total Installed Cost:** **`$150,976.60`** (`$97,196.12` material + `$53,780.48` labor)

### Assumptions & Notes
- Where `EDS-26 §2.3` explicitly permits either 1600 A (OCPD) or 2000 A (bus ampacity) as `SE-1`'s voltage-drop load, **1600 A** was selected and declared on the schedule and design basis.
- Conservative choices with negligible cost impact were taken on edge cases: `B-15` uses `#4 CU` (rather than `#3 AL`, which sits at `64.7 A` under Cascadia's formula vs `65 A` design), `B-07` (`#8 CU` EGC) and `F-03` (`#4 CU` EGC) satisfy NEC 250.122(B) under both published tables and §4.1 formula, and `F-06` uses `500 kcmil CU` so standardisation holds under both trade-size (`4 ≤ 5`) and `(size, material)` (`5 ≤ 5`) counts. No open compliance issues remain.