The Building A2 lateral design submittal has been completed, independently verified, and packaged to:

* [`submission.zip`](file:///filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip) — containing the exact five required submittal files:
  1. `lateral_schedule.xlsx` — all nine worksheets matching the template headings (`DeckZones`, `ChordSchedule`, `Piers`, `ShearWalls`, `Diaphragm`, `Chords`, `Drift`, `Convergence`, `Cost`) with zero blank or placeholder cells.
  2. `diaphragm_plan.dxf` — plan drawings on the building grid in feet with all seven required layers (`S-DIAP-SHEAR`, `S-DIAP-ZONE`, `S-WALL-REAC`, `S-CHRD`, `S-COLL`, `S-ANNO-TEXT`, `S-GRID`), both `TRANSVERSE` (W01) and `LONGITUDINAL` (W07) views labelled, and an explicit ASD (`0.6W`) load basis statement on its face.
  3. `constraint_register.xlsx` — worksheet `Register` (121 rows, `<= 150` limit, 1 document and 1 clause per row, `<= 8` numeric tokens across all columns, zero superseded or Building A1 citations, 100% corpus-audited precision).
  4. `calculations.pdf` — 5-page `8-1/2 x 11` portrait calculation package stating ASD (`0.6W`) on its cover and running headers, covering wind pressures, parapet/screen wall cantilever transfer, DIAPH-MT 1.0 VE-1 verification and L1/L2/L3 mesh convergence, diaphragm reactions and shears, chord/collector design, precast pier/connection/stability checks, serviceability, and installed cost, including shear contour and drift figures.
  5. `design_basis.md` — governing design basis narrative containing the exact 9-item parameter table, the 6-wall-line governing scenario table, and prose documenting every resolved conflict across the issued and archived documents.

---

### Key Design Basis, Analysis & Verification Results

* **Governing Wind Parameters (`NDDC-AHJ-014`, `TS-2026-02`, `ALTA-2025-77`, `EOR-NDDC-A2-S01 Rev 2`):**
  * 2021 IBC (ARM 24.301.131), ASCE/SEI 7-16, Risk Category III, $V = 115\text{ mph}$ (3-s gust), Exposure C, $K_d = 0.85$.
  * $K_{zt} = 1.19$ over the entire footprint (`TS-2026-02 §4`); $z_g = 3940.0\text{ ft}$ NAVD 88 (`ALTA-2025-77 §1`) $\Rightarrow K_e = 0.8671$; $q_h(28\text{ ft}) = 28.75\text{ psf}$, $q_p(31\text{ ft}) = 29.37\text{ psf}$, $q_p(36\text{ ft}) = 30.31\text{ psf}$ (strength level). Internal pressure ($GC_{pi} = \pm 0.18$) cancels in net MWFRS lateral loads (`EOR-NDDC-A2-S01 §4.1`).
  * All reported quantities are **ASD (`0.6W`)**; panel overturning stability uses **`0.6D + 0.6W`**.
* **As-Built Geometry (`NDDC-A2_Federated_Model_2026.ifc`, `SR-2026-118`, `Roof_Line_Scan_2026-08-14.ply`):**
  * Roof deck at EL `+28.00 ft`, L-shaped outline with `60 ft × 40 ft` NE generator-yard notch and `40 ft × 30 ft` mechanical well opening (net roof area `39,600 sf`; `Z43 = 1,200 sf`).
  * Integral solid precast north mechanical screen wall (`N108–N111`, `x = 96..168 ft`) at EL `+36.00 ft` (`8.00 ft` above deck; lever ratio $z/h = 32/28 = 1.1429$).
  * Field-cut opening `S14-O1` (`194.5–202.5 ft`, `8 ft × 12 ft`) in panel **`S14`** leaves a `2.5 ft` west leg (`S14-L1`, included) and a `1.5 ft` east leg (`< 2.0 ft`, neglected per `EOR-NDDC-A2-S01 §5.4`), yielding **73 active piers** across the 63 panels.
* **DIAPH-MT 1.0 Verification & Mesh Convergence (`EOR-NDDC-A2-S01 §9.7–9.8`):**
  * **VE-1 benchmark** reproduced exactly (`240` elements / `273` nodes, `20.00 kips` resultant, `10.00 kips` each reaction, `185.23 plf` vs `185.2 plf`, `2.571 kips` vs `2.57 kips`, `0.16690 in` vs `0.1669 in`).
  * **Mesh convergence (W01 Wall Line W reaction):** L1 (`H = 10.0 ft`, 396 elems) = `49.420 kips`; L2 (`H = 5.0 ft`, 1,584 elems) = `49.562 kips`; L3 (`H = 2.5 ft`, 6,336 elems) = `49.638 kips` $\Rightarrow$ L2-to-L3 change = **`0.153%`** (`<= 5.0%` limit). All submitted quantities are reported at Level **L2**.
* **Governing Wind Scenarios by Wall Line (Max ASD Reaction):**
  * `S`: `W06` (`32.89 k`), `E`: `W05` (`19.91 k`), `N2`: `W08` (`25.97 k`), `E2`: `W01` (`46.51 k`), `N1`: `W07` (`24.48 k`), `W`: `W01` (`49.56 k`).

---

### Final Optimized Design & Acceptance Margins

* **Roof Deck (`CDS-B36`, $\Omega_d = 2.35$, 4 distinct types `<= 4` cap):**
  * `D22-36/4-2` (`417.0 plf` ASD, `$3.05/sf`): `Z11, Z13, Z22` ($G' = 17.8 \times 1.15 = 20.47\text{ kip/in}$ for 4 ft span, strength unchanged), `Z31, Z32, Z41`.
  * `D22-36/4-4` (`527.7 plf` ASD, `$3.34/sf`): `Z21, Z42`.
  * `D22-36/7-4` (`842.6 plf` ASD, `$3.95/sf`): `Z23, Z33, Z43`.
  * `D16-36/9-5` (`2153.2 plf` ASD, `$6.38/sf`): `Z12`.
  * Peak deck zone shear utilization: **`90.83%`** (`Z33`: `765.3 / 842.6 plf`, margin `9.17%`).
* **Chords & Collectors (`KRS-CH`, ASTM A572 Gr 50, `$2.85/lb`):**
  * `C-E2`: **`PL12x1`** (`40 ft`) to distribute re-entrant corner drag shear across `E201–E204` and hold panel `E201` shear below its fixed `14.0 kip` B1 base capacity.
  * All other 11 chord and collector lines: **`PL3x3/8`**. Peak chord utilization: **`57.97%`**.
* **Connections & Panel Stability (`KRS-CN`, `EOR-NDDC-A2-S01 §5.7–5.8`):**
  * **B1 base shear (`1.40 kips/ft`):** max utilization **`96.22%`** (`E201 = 13.47 / 14.00 kips`), zero exceedances across all 63 panels.
  * **E1 deck-to-panel embeds (`4.20 kips` ASD, `<= 8 ft` o.c., min 2/panel):** **`148` embeds** across 63 panels (`$27,380.00`), including 4 embeds on each 24 ft opened panel (`S06, S08, S10, N203, N107–N109`).
  * **T1 base tie-downs (`88 kips` ASD, lever arm = panel length):** **`9` panels** (`N201, N202, N204, E201–E204, N110, N112`; max utilization `38.8%`; `$22,050.00`). All 54 remaining panels satisfy `0.6D + 0.6W` self-weight stability with max `M_ot / M_res = 96.3%` (`W09`, `3.7%` margin).
* **Serviceability (`OBD-NDDC-A2 §4.4`, `EOR-NDDC-A2-S01 §8.2–8.3`):**
  * Max roof diaphragm relative deflection: **`0.4027 in` (X)** and **`0.5359 in` (Y)** (`<= 0.55 in` limit).
  * Max precast pier drift: **`0.0402 in`** (`<= h/400 = 0.84 in`).
* **Installed Package Cost (`OBD-NDDC-A2 §4.7`):**
  * **`$209,890.73`** (`$142,056.00` deck + `$18,404.73` chords/collectors + `$27,380.00` E1 embeds + `$22,050.00` T1 tie-downs) — **`$100,109.27` below** the `$310,000` cap, matching schedule subtotals to `$0.00`.

---

### Assumptions & Notes
* **Wall Line E2 Orientation:** Consistent with the issued digital dataset (`NDDC-A2_Federated_Model_2026.ifc` wall extrusion `x = 179.33..180.00 ft`, `Roof_Line_Scan_2026-08-14.ply` exterior face `x ~ 179.63 ft`, and `WT-2026-07_Cp_by_azimuth.csv` windward/leeward `Cp` and `GCpn` signs), Wall Line `E2` is oriented with outward normal `(-1, 0)` and inward normal `(+1, 0)`, ensuring physically consistent wind force summation in all east–west wind scenarios.
* **Independent Verification:** A standalone verification script (`/tmp/work/verify.py`, independent of all builder scripts) unpacked `output/submission.zip` from disk, independently re-parsed all raw project documents and solved DIAPH-MT 1.0 at L1/L2/L3, and passed **32/32** checks with zero failures.