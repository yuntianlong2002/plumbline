### Deliverable Issued

- **[Bramwick_Commons_Screen_Memo.docx](file:///filesystem/Bramwick_Commons_Screen_Memo.docx)** (`Doc no. IS-BRAM-2025-07-14`, Rev `v2 (Superseding)`, dated `07/14/2025`) — Superseding Supplemental Review Screen Determination Memo of Record for **Bramwick Commons Solar** (`1.8 MW AC`, Solar PV, Feeder `ALN-214`, Larkspur Ridge Substation), prepared per **SRP-3 Rev 3** (effective `02/10/2025`), **DIS-01 Rev 4**, **DIR-2025-0627**, and **RA-2025-07-01 §3.9**.
  - Contains all mandatory SRP-3 Rev 3 §6(a)–(f) elements, a point-by-point audit of countersigned prior memo `IS-BRAM-2025-06-25` (`Rev v1`, `06/25/2025`), complete Screen D recomputation with a two-panel diurnal and monthly AMI load profile figure and 12-month summary table, ordered evaluation of Screens A–E against the 07/14/2025 DER Program records, downstream Category 3 protection/telemetry/CEL obligations, a formal supersession and filing action plan, and reviewer/management countersignature blocks.
  - Original countersigned [Bramwick_Commons_Screening_Memo_v1.docx](file:///filesystem/Studies/Bramwick_Commons_Screening_Memo_v1.docx) was preserved untouched so it can be flagged **SUPERSEDED** with a cover cross-reference to `IS-BRAM-2025-07-14` per SRP-3 Rev 3 §6.

---

### Bottom-Line Call & Determinations

1. **Prior Countersigned Memo (`IS-BRAM-2025-06-25`, Rev v1, `06/25/2025`): DOES NOT STAND — REVERSED AND SUPERSEDED.**
   - **Basis:** Under **SRP-3 Rev 3 §4**, Screen D for solar DER must use the daytime-window (`10:00–16:00` local clock time) minimum load from 15-minute feeder AMI interval data covering the most recent complete 12 calendar months; *"The absolute overnight minimum shall NOT be used."*
   - **Defects in `v1`:**
     - Applied the prohibited absolute overnight minimum of **1.1 MW (1,100 kW)** occurring at **03/23/2025 03:45 AM** (Row 25,460 of [ALN-214_AMI_Interval_Load_Export.xlsx](file:///filesystem/Studies/ALN-214_AMI_Interval_Load_Export.xlsx), which was also a single-interval −2,782 kW / +2,468 kW overnight step excursion).
     - Misreported interval cadence as `Sixty (60) minutes` instead of the required `15-minute` cadence (and note the 60-minute hourly average for `03/23/2025 03:00` was `3,190 kW`, not `1,100 kW`).
     - Used a rolling window (`06/24/2024–06/24/2025`) rather than the most recent complete 12 calendar months (`07/01/2024–06/30/2025`).
     - Omitted the mandatory §6(c) count of intervals evaluated, §6(a) PXA application identifier, and §3/§6(b) ordered Screens A, B, C, and E.

2. **Screen D — 100%-of-Minimum-Load Screen for Solar (SRP-3 Rev 3 §4 & §6(c)): PASS (Reverses `v1` FAIL).**
   - **Data source:** [ALN-214_AMI_Interval_Load_Export.xlsx](file:///filesystem/Studies/ALN-214_AMI_Interval_Load_Export.xlsx) (Alleniom AMI Data Warehouse standing export, Feeder `ALN-214`, As of `07/2025`, per SRP-3 §5(a)).
   - **Data window & cadence:** `07/01/2024 00:00` – `06/30/2025 23:45` (complete 12 calendar months; 365 days; 35,040 consecutive 15-minute intervals; zero missing/null values).
   - **Daytime intervals evaluated (`10:00–16:00`):** **8,760 intervals** (`10:00`–`15:45` start times; boundary check inclusive of `16:00` start times = **9,125 intervals**, yielding the exact same minimum).
   - **Exclusions:** **0 intervals excluded** (no documented feeder outages, load transfers, or planned switching on file for `ALN-214`).
   - **Daytime-window minimum load:** **2,400 kW (2.40 MW)** on **02/12/2025 at 11:30** (Row 21,747). *(Sensitivity check: even if that single-interval −1,175 kW / +1,289 kW dip were ever verified as switching and excluded, the next lowest daytime reading is **2,418 kW** on `01/25/2025 at 10:00`, widening the margin from +600 kW to +618 kW. Every calendar month's daytime minimum exceeds 1,800 kW by ≥ 600 kW.)*
   - **Comparison:** `1.80 MW` (`1,800 kW`) requested **≤** `2.40 MW` (`2,400 kW`) daytime-window minimum (**75.0%** utilization; **+0.60 MW / +600 kW** positive margin) → **PASS**.

3. **Ordered Screens A, B, C, and E (SRP-3 Rev 3 §3 & §6(b)) as of `07/14/2025`:**
   - **Screen A (Aggregate DER Penetration):** **PASS on 07/14/2025 records** — `0.00 MW` queued on `ALN-214` across [2025-07-14_Active_Queue_Report.xlsx](file:///filesystem/Queue/2025-07-14_Active_Queue_Report.xlsx) (380 active apps) and [2025-07-14_On_Hold_Queue_Report.xlsx](file:///filesystem/Queue/2025-07-14_On_Hold_Queue_Report.xlsx) (140 on-hold apps); `0` existing sites mapped to Bramwick Commons in [Existing_DER_Register_Extract.xlsx](file:///filesystem/Screening/Existing_DER_Register_Extract.xlsx); `1.80 MW` requested is well within the `4.9 MW` published available hosting capacity for `ALN-214` in [Hosting_Capacity_Map_Export_2024-05-15.xlsx](file:///filesystem/Planning/Hosting_Capacity_Map_Export_2024-05-15.xlsx) (`HCM-2024-Q2`, Last Study Date `12/2023`, leaving `3.1 MW` headroom; `21.1%` of the `8,526 kW` annual peak load).
   - **Screen B (Voltage Regulation & Flicker):** **Preliminarily supported by `12/2023` planning study / file closure required** — `HCM-2024-Q2` confirms a `12/2023` feeder study for `ALN-214` (19 months old at `07/14/2025`, within §3's 24-month validity window) applying thermal/voltage/protection screens up to `4.9 MW`; retrieve the underlying study report from Distribution Planning (`June Halloway`) to close the file.
   - **Screen C (Short-Circuit Contribution):** **Record verification required** — Not evaluated in `v1`; feeder-protective device interrupting ratings (`87.5%` limit), applicant inverter fault-contribution sheets, and DPS-07 coordination margins are not in the Studies folder and must be verified with Distribution Planning prior to ISA drafting (per §2, only an inconclusive/failing Screen C result would trigger a Study Agreement).
   - **Screen E (Reverse Power Flow at Substation):** **No daytime reverse power flow indicated on `ALN-214` / substation settings confirmation required** — Minimum net daytime forward load at `ALN-214` remains `≥ 600 kW` (`2,400 − 1,800 kW`; and all non-anomalous hourly loads exceed `1,800 kW`, min `1,985 kW` at `07:30 AM`). Confirm Larkspur Ridge transformer certified reverse-power capability and relay settings with Distribution Planning — explicitly noting sibling Larkspur Ridge feeder **`ALN-205`** (`3.7 MW` published available capacity) carries **7 active queued applications totaling `9.23 MW`** in case both feeders share a substation transformer bank.

4. **Formal Supplemental Review Disposition (SRP-3 Rev 3 §6(d)):**
   - **ADVANCE WITHOUT STUDY AGREEMENT.** Withdraw the `v1` failed-screen flag on Feeder `ALN-214`, withhold the `v1` Study Agreement package, file `IS-BRAM-2025-07-14` within **5 business days** (on or before **Monday, 07/21/2025**), and flag `IS-BRAM-2025-06-25` (`v1`) as **SUPERSEDED** with a cover cross-reference per SRP-3 Rev 3 §6 and `RA-2025-07-01 §3.9`.

---

### Assumptions & Open Follow-Up Items Flagged for Record Closure

- **Missing ICQ / PXA Identifier:** Neither `v1` nor the `07/14/2025` Active Queue or On-Hold Queue exports contain a PXA number or queue row for Bramwick Commons Solar. Interconnection Studies (`Meera Vellanki`) must reconcile the ICQ record and confirm/assign the PXA identifier prior to issuing applicant clearance.
- **Distribution Planning Record Retrieval (Screens B, C, E & HCM Refresh):** Retrieve the `12/2023` `ALN-214` study report, fault/coordination model, and Larkspur Ridge transformer reverse-power/shared-bank confirmation (`June Halloway`); update `ALN-214` headroom (`4.9 → 3.1 MW`) in the overdue Hosting Capacity Map refresh.
- **Balance of DIS-01 Rev 4 / DPS-07 Rev 2 / TCS-02 / CEL-2025-Q2 Requirements (SRP-3 §3):** As a `1.8 MW` Medium-Scale **Category 3** export site, Bramwick Commons remains subject to utility-owned **POI recloser** (required by *both* DIS-01 Table 5-1 Cat 3 and DPS-07 §4.2 — **no standards conflict**), dedicated protection relay, lockable visible-break disconnect, bidirectional metering, utility-owned **RTU** (`YOT-8963`/`YOT-8856`/`YOT-7963`) + live **SCADA telemetry** as an absolute condition of PTO (TCS-02 §5; factoring ~8-month Kelvraith/Norstead supplier lead time per `SCADA-EQP-2025-06`), and inverter/PCS verification against `CEL-2025-Q2`.

*(Independent verification via `/tmp/work/verify.py`: 26/26 technical, numerical, and SRP-3 Rev 3 compliance checks passed; Word accessibility check passed with 0 errors and 0 warnings.)*