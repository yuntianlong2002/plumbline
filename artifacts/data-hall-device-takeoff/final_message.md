The electrical device takeoff and priced bill of materials for Meridian Data Center — Phase 1, Data Hall 1 (`ec_0205_d100`) has been completed and delivered to [`output/submission.zip`](file:///filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip).

### Deliverables Packaged in `output/submission.zip`
- `takeoff.csv` — Exact device quantities for all 17 `E-001`/`E-002` type marks (15 active marks totaling **242** scheduled devices; unused legend entries `R8 = 0`, `F6 = 0`; zero quantity for non-legend symbols).
- `locations.csv` — 141 aggregated rows by `(sheet, type_mark, grid_bay, condition)` across `E-201`–`E-204`, `E-211`, and `E-231`–`E-233`, reconciling exactly with `takeoff.csv` and `bom.csv`.
- `bom.csv` — Priced bill of materials with **83 attribution rows** (work required per `(type_mark, condition)` pair) and **17 `(PURCHASE)/(STOCK)` rows** (one per catalogue item used, including 5% owner spare stock rounded up to whole cartons).
- `register.csv` — Full compliance register covering all **23 clauses** (`E-01` through `E-22`, including `E-04b`) from [`takeoff_criteria_manual.md`](file:///filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/criteria/takeoff_criteria_manual.md).
- `basis.md` — Complete basis of estimate detailing conventions `C1`–`C9`, governing issues and `ADD-02`, sheet-by-sheet counts, keyed-note censuses, unresolved symbols, condition split, chosen assemblies with permitting clauses, mounting heights, while-in-use hood omission note, fire-rated separation note, spare-stock/carton method, and Basket Total.

---

### Key Results and Engineering Basis

#### 1. Governing Issue & Counting Summary
- **Addendum No. 02 (`2026-08-07`)** postdates `E-201` Rev 2 (`2026-07-27`) and governs the Rev 2 clouded location in Grid Bay `A1` on `E-201`: **4 `R1` duplex receptacles deleted** and **2 `R2` quadraplex receptacles added** at the 1st and 2nd deleted positions measured from the south (both nearest to south masonry wall `W-S` → `DRY-MASONRY`).
- **Match lines (`C1`, `E-05`):** Across Match Lines A and B on `E-201`–`E-204`, only solid dark symbols on each sheet's scheduled side were counted; screened grey reference symbols beyond the match lines were excluded (zero cross-sheet duplicates).
- **Enlarged plans (`C7`, `E-08`):** 60 scheduled devices in `ELECTRICAL / ENTRY` (Details 1–7) and `PDU GALLERY` (Details 8–14) were counted exclusively from `E-231` (22), `E-232` (18), and `E-233` (20).
- **Keyed-note census (`C5`, `E-06`):**
  - Keynote `<1>` (`F1`): **8** visible notification appliances on North/South wall structural column bays (`A1`–`A4`, `D1`–`D4` on `A-102`; walls `W-N`/`W-S` = `P2` `DRY-MASONRY`), counted once on `E-211`.
  - Keynote `<2>` (`R5`): **28** weather-resistant receptacles within 7.6 m of each CRAH unit (4 perimeter `CRAH-01`–`CRAH-04` + 24 in-row `CRAH-A01..F04` drawn and clouded Rev 2 on `A-101`/`M-101`, consistent with the `D1` duct detector layout on `E-211`/`E-231`/`E-232`); names no wall → condition `DRY-STUD`.
  - Keynote `<3>` (`R7`): **6** two-gang recessed access-floor boxes at `PDU-01`–`PDU-06` (`A-601`, `A-101`, `E-101`) → `ACCESS-FLOOR`.
  - Keynote `<4>` (`F1`): **4** visible notification appliances at egress doors (`A-102` Door Schedule: `D-01`, `D-02` in `P-R1` → 2 `RATED-2HR`; `D-04` in `W-W` and `D-05` in `W-E` → 2 `DRY-STUD`; non-egress `D-03` excluded), counted on `E-211`.

| Type Mark | Qty | Condition Split |
|---|---:|---|
| `R1` | 51 | `DRY-STUD`: 19, `DRY-MASONRY`: 19, `RATED-2HR`: 10, `DAMP`: 3 |
| `R2` | 8 | `DRY-STUD`: 6, `DRY-MASONRY`: 2 |
| `R3` | 8 | `DRY-STUD`: 7, `DAMP`: 1 |
| `R4` | 6 | `IG`: 6 |
| `R5` | 32 | `DRY-STUD`: 28, `DAMP`: 4 |
| `R6` | 4 | `EMERGENCY`: 4 |
| `R7` | 6 | `ACCESS-FLOOR`: 6 |
| `R8` | 0 | — (unused legend entry) |
| `J1` | 38 | `DRY-MASONRY`: 18, `RATED-2HR`: 13, `DRY-STUD`: 5, `DAMP`: 2 |
| `P1` | 7 | `DRY-STUD`: 3, `DAMP`: 3, `RATED-2HR`: 1 |
| `F1` | 12 | `DRY-MASONRY`: 8, `DRY-STUD`: 2, `RATED-2HR`: 2 |
| `F2` | 4 | `RATED-2HR`: 2, `DRY-STUD`: 1, `DAMP`: 1 |
| `F3` | 3 | `DRY-STUD`: 1, `DRY-MASONRY`: 1, `RATED-2HR`: 1 |
| `F4` | 6 | `CEILING`: 6 |
| `F5` | 30 | `ACCESS-FLOOR`: 30 |
| `F6` | 0 | — (unused legend entry) |
| `D1` | 27 | `CEILING`: 27 (Div 23 furnished; Div 26 install/wiring/interlock only) |
| **Total** | **242** | — |

#### 2. Unresolved Symbols (`C3`, `E-04`, `E-04b`)
- **Square with inscribed diamond** (not in `E-001` legend): 2 instances found — **`E-232`** Detail 9 (`PDU GALLERY — 2 OF 7`, Grid Bay **`A4`**) and **`E-233`** Detail 13 (`PDU GALLERY — 6 OF 7`, Grid Bay **`C4`**). Carried at zero quantity everywhere and documented in `basis.md`.

#### 3. Assemblies, Pricing, and Basket Total (`E-12`–`E-21`)
- Lowest-cost specification-permitted catalogue items selected throughout (`BOX-4SQ-15`, `RING-1G-58`, `BOX-MAS-4KO`, `BOX-FLOOR-2G`, `BOX-PULL-12`, `CVR-4SQ-BLANK`, `DEV-DUP-20`, `DEV-GFCI-20`, `DEV-IG-20`, `ACC-IG-CONDUCTOR`, `ACC-FIRESTOP-PAD`, `APP-STROBE-120`, `APP-BS-120`, `APP-PULL`, `DET-PHOTO`, `DET-PHOTO-UF`, `INS-DUCT-DET`).
- Every `DAMP` receptacle (`R1` DAMP: 3, `R3` DAMP: 1, `R5` DAMP: 4) and `R5` receptacle (`DRY-STUD`: 28) uses wet-location GFCI weather-resistant `DEV-GFCI-20`; the extra-duty while-in-use hood and wet-location gasketed plate required by `UFGS 26 20 00 2.12.2 & 2.9 h` are absent from the catalogue and noted in `basis.md` with no BOM line.
- Every `RATED-2HR` box (29 total) includes `ACC-FIRESTOP-PAD`, with no back-to-back placement and 300 mm (12 in) minimum opposite-face separation stated in `basis.md` (`UFC 3-520-01 3-6.1`).
- Unit prices on all attribution and `(PURCHASE)/(STOCK)` rows reflect the `price_list_2026Q2.md` rate for each item's own total **required** quantity band.
- **Basket Total (sum of attribution rows):** **`$17,933.05`** (informational total purchase commitment including 5% spare stock and whole-carton rounding: `$21,116.30`).

### Verification & Open Items
- An independent verification script ([`/tmp/work/verify.py`](file:///tmp/work/verify.py)) checked `output/submission.zip` directly against the parsed catalogue, price list, `E-002`, and all 23 criteria clauses: **27/27 checks PASSED, 0 FAILED** (exact `$0.00` total diff, minimum spare margin `+0.25%`).
- **Open items for RFI (noted in `basis.md`):**
  1. Clarification of the 2 unscheduled square-with-inscribed-diamond symbols (`E-232` Bay `A4` and `E-233` Bay `C4`).
  2. Schedule coordination discrepancy: `A-601` CRAH Schedule and `M-101` Chilled-Water Consumers summary table still show the Rev 1 count of 12 in-row units, whereas `A-101` and `M-101` Rev 2 (`2026-07-27`) plans show 24 in-row units (+ 4 perimeter = 28 total, governed by Rev 2 per Convention `C6`).
  3. Procurement source for extra-duty while-in-use hoods and wet-location gasketed plates absent from `device_catalogue_2026.md`.