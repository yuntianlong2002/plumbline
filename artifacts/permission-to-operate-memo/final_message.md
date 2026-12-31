### Deliverable Completed

- **[Corwyn_PTO_Memo.docx](file:///filesystem/Corwyn_PTO_Memo.docx)** (7 pages, formatted engineering review memorandum for signature by the DER Program Office reviewing engineer, P.E., addressed to Lena Kovalchuk as of `07/14/2025`; verified `31/31` checks passing and Word accessibility passing with `0` errors / `0` warnings).

---

### Key Determination & Engineering Basis (As of `07/14/2025`)

- **Determination:** **HOLD Permission to Operate — PTO CANNOT issue on `08/04/2025` on the record as it stands on `07/14/2025`.**
- **Sole Blocking Defect on the Record — RTU Station AC Service Wired on the DER Side of the POI Recloser:**
  - **What it is:** Customer-provided `120 V` station AC service to the utility RTU enclosure on the POI pole (`PP-1`, Circuit 1, `20 A`, through the `1.5 kVA` online UPS rated `5.5 h` at the RTU load) is fed via auxiliary transformer `TX-1` (`15 kVA`, `480 V` to `120/240 V`) from a `40 A` two-pole breaker in PV switchboard `SWBD-PV` — downstream of the Company's POI recloser, primary switch `PSW-1`, step-up transformer `T-1`, and the `SWBD-PV` `1,200 A` main breaker.
  - **Record basis:**
    - `PXA-2023-0629_Corwyn_Equipment_Schedule.xlsx` (Drawing `E-101 Rev C`, `06/24/2025`), Equipment tab, Rows 2–6 (`T-1`, `PSW-1`, `SWBD-PV`, `TX-1`, `PP-1`);
    - `PXA-2023-0629_Corwyn_Witness_Test_Record_WT-0629-01.pdf` (`07/08/2025`, p. 1): POI recloser closed at `08:10` and **opened at `15:35`** locally by Distribution Operations under switching order `DO-2025-0677`;
    - `PXA-2023-0629_Corwyn_Commissioning_Checklist.pdf` (`CX-CW-01 Rev 2`, `07/14/2025`, pp. 1–2): SOC live-telemetry confirmation by L. Kovalchuk is dated `07/08/2025` (during temporary switching-order energization);
    - `ISA-Corwyn-Office-Complex_Executed_Agreement.docx` (`09/12/2024`): `§5.2` (customer station-service responsibility), `§6.1` (POI recloser kept open at all times before PTO), `§6.2` & `§7.2` (live telemetry required for PTO), `§6.3` (SCADA supervision of initial parallel operation), `§8.3`–`§8.7`, `§12.1`–`§12.2`, `Exhibit A`, `Exhibit B.2`;
    - `TCS-02 Rev 1` (`06/01/2021`): `§3.1`, `§3.4`, `§4.3` (99.5% monthly availability), `§5(c)` (RTU must present valid points at SCADA **at the moment PTO is issued**; no interim/conditional PTO);
    - `DPS-07 Rev 2` (`09/15/2023`): `§4.2(4)`, `§5.1(b)`, `§6.3`;
    - `PXA-2023-0629_Corwyn_Monitoring_and_Communications_Schedule.xlsx` (Drawing `E-401 Rev C`, `06/24/2025`): confirms an independent, continuously energized building service already exists on site (`office building panel LP-2`, feeding `DAS-1` on Circuit 14, `20 A`).
  - **Operational consequence:** When Distribution Operations opened the POI recloser at `15:35` on `07/08/2025`, `PP-1` lost AC power and the `5.5 h` UPS depleted around `21:05` on `07/08/2025`. With the POI recloser required to remain open until PTO (`ISA §6.1`), the RTU is unpowered on `07/14/2025` and cannot provide live telemetry at PTO (`TCS-02 §5(c)`). Post-PTO, any opening of the POI recloser (`DPS-07 §5.1`, `ISA §8.3`) or of `PSW-1`/`SWBD-PV` main (`ISA §8.5`, `§8.6`) cuts RTU AC power and drops SCADA after `5.5 h`.
  - **Contractual / witness-test impact:** Relocating the RTU station AC feed does **not** alter executed capacity (`700 kW ac`) or the POI (`ALN-072`), so `DIS-01 Rev 4 §7` / `Tariff §12.6` withdrawal and reapplication is **not** triggered (any change to `SWBD-PV`/`TX-1`/`PP-1` is handled by written consent / change order under `ISA §8.7`, `§12.1`–`§12.2`). The passed inverter witness test (`WT-0629-01`) does **not** need to be repeated.

---

### Required Actions, Owners & Feasibility Before `08/04/2025`

1. **Corwyn Realty Partners (Nadia Ferreira-Holt) & Brantley Electric Company (K. Osei, Lic. #EC-12306):** Redesign RTU station AC service to a dedicated `120 V`, `20 A` branch circuit from a continuously energized independent source (e.g., office building panel `LP-2`), sized for voltage drop, routed in dedicated conduit separate from Class 2 RS-485 comms (`NEC 725.136`) with `600 mm` cover under parking-lot pavement (`NEC Table 300.5`); submit `E-101 Rev D`; obtain a new/amended City of Wrenford electrical permit, rewire/disconnect `PP-1` Circuit 1 from the RTU enclosure, and obtain a new City of Wrenford Certificate of Final Approval (`ISA §6.2`; Dolores Achebe).
2. **Alleniom SCADA/EMS Engineering (Marcus Deele):** Approve `E-101 Rev D` (`TCS-02 §3.1`, `§3.4`); verify the re-fed `120 V` supply, UPS recharge/battery health (following deep discharge after `07/08/2025`, confirming `≥4 h` ride-through at Wrenford's `-24 °C` design low), and valid RTU/POI/meter/diagnostic SCADA points **with the POI recloser OPEN** (`TCS-02 §3.6`, `§6`).
3. **Alleniom DER Program Office — Contracts & Commissioning (S. Rennick / Contracts):** Issue formal written notice of PTO hold and cure path to Corwyn; process written consent/change order under `ISA §8.7`, `§12.1`–`§12.2` if `SWBD-PV`/`TX-1`/`PP-1` changes; file `E-101 Rev D`, new AHJ final approval, and updated SCADA/EMS acceptance; issue `CX-CW-01 Rev 3`.
4. **Alleniom System Operations Center (Lena Kovalchuk):** Hold PTO until all items above and the four separate-review tracks are cleared; confirm live, valid telemetry at SCADA at the moment PTO is issued (`TCS-02 §5(c)`) with the POI recloser open; issue written PTO and observe initial parallel operation under active SCADA supervision (`ISA §6.3`, `DPS-07 §6.3`).
- **Schedule vs. `08/04/2025`:** There are `15` business days (`21` calendar days, no federal holidays) from `07/14/2025` to `08/04/2025`. Estimated critical path is `11–18` business days (design/review `2–3`, Wrenford permit `2–5`, field work/trenching `3–5`, Wrenford inspections `2–3`, SCADA/EMS + SOC sign-off `2`). Completion before `08/04/2025` is **tight and at substantial risk** (achievable only with immediate mobilization, no extended trenching delays, and expedited municipal permitting/inspections); a realistic target is **mid-August 2025 (`08/08–08/15/2025`)**.

---

### Other In-Scope Items Audited & Cleared (Outside the Four Separate-Review Tracks)

- **Cleared:** Executed ISA (`09/12/2024`, `700 kW ac`); revenue meter `RM-0629` (`07/08/2025`); `CEL-2025-Q2` Inverters tab row 18 (`Vexlar VX-140C`); CoC `VX-CC-25-0522` (`05/22/2025`, all 5 serial numbers, firmware `4.2 build 4.2.7`, UL 1741-SB / IEEE 1547-2018 Cat III); Witness Test `WT-0629-01` (`07/08/2025`, calibrated instruments, all trip/ride-through/disconnect/anti-islanding/enter-service tests passed); original City of Wrenford Certificate of Final Approval `WEP-25-0317` (`07/02/2025`, NEC 2023 — supplemental permit/approval needed for rewire); full NEC 2023 verification of `E-101`/`E-201`/`E-301`/`E-401 Rev C` (`Voc(-24 °C) = 958.6 V ≤ 1,000 V`, `SWBD-PV` breakers excluding main `1,165 A ≤ 1,200 A` per `NEC 705.12(B)(3)(3)`, `15.7 kA ≤ 35 kA`, tray intervals per `NEC 690.31(C)(2)`, AC/DC conductor sizing & grounding); and no open payment-ledger balance or on-hold status.
- **Non-blocking verification/housekeeping notes recorded in Section 5:** Confirm in field/as-built that each canopy combiner circuit (`E-301`) uses its own `2 in.` RMC down the east column rather than sharing one `2 in.` RMC; advise Corwyn that `PP-1` Circuit 2 (`SWBD-PV` enclosure heaters) also loses power when `SWBD-PV` is isolated; optionally request `$2,000,000` CGL insurance certificate under `ISA §11.3`.
- **Excluded (under separate review, explicitly documented in Section 1):** RTU/POI recloser installation, configuration, and commissioning tests (`SCADA/EMS` & `DPE`); POI recloser settings and protection coordination study (`DPE`); queue position (`Meera Vellanki`); and SIS and its conditions (`Ivo Grantham`).

---

### Open Issue — OpenProject Work Package Creation Blocked by Missing MCP Tool

- I verified OpenProject project **`DER Program Backlog Review`** exists as **Project ID `3`** (identifier `der-backlog-review`), currently holding work packages `#37`–`#46` (none for Corwyn `PXA-2023-0629`).
- However, **`openproject_mcp_create_work_package` is not exposed in the available MCP toolset** (only read/comment/assign/project/version tools are declared). In accordance with environment guidelines, I did not attempt any undocumented workaround or alter unrelated work packages.
- **Ready-to-create OpenProject Work Package payload** (once `create_work_package` is enabled):
  - **Project:** `DER Program Backlog Review` (ID `3`, `der-backlog-review`)
  - **Type:** `Task` (ID `1`) | **Priority:** `High` (ID `9`) | **Status:** `On hold` (ID `13`) or `New` (ID `1`) | **Due Date:** `2025-08-04`
  - **Subject:** `Hold PTO for Corwyn Office Complex PV (PXA-2023-0629) — Rewire RTU Station AC Service`
  - **Description:**
    - **Determination (as of 07/14/2025):** **HOLD Permission to Operate.** PTO cannot issue on `08/04/2025` on the current record (`Corwyn_PTO_Memo.docx`).
    - **Blocking Defect:** Customer-provided `120 V`, `20 A` station AC service to the utility RTU enclosure (`PP-1` Circuit 1, via `TX-1`) is fed from a `40 A` breaker in `SWBD-PV` (`E-101 Rev C` Rows 2–6), downstream of the POI recloser, `PSW-1`, `T-1`, and `SWBD-PV` main. Opening the POI recloser at `15:35` on `07/08/2025` (`WT-0629-01`) cut AC power; the `5.5 h` UPS depleted ~`21:05` on `07/08/2025`, invalidating the `07/08/2025` SOC live-telemetry confirmation (`CX-CW-01`) and violating `TCS-02 §5(c)`, `§3.4`, `§4.3`, `ISA §6.1`–`§6.3`, `§7.2`, and `DPS-07 §5.1(b)`, `§6.3`.
    - **Actions to Settle Before PTO:**
      1. **Corwyn Realty Partners (Nadia Ferreira-Holt) & Brantley Electric Company (K. Osei, Lic. #EC-12306):** Redesign RTU station AC service (`E-101 Rev D`) to a dedicated `120 V`, `20 A` circuit from an independent continuously energized source (e.g., office building panel `LP-2` per `E-401`), separated from Class 2 RS-485 conduits (`NEC 725.136`) with `600 mm` cover under pavement (`NEC Table 300.5`); pull a new/amended City of Wrenford electrical permit, rewire/disconnect `PP-1` Circuit 1 from the RTU enclosure, and obtain City of Wrenford final approval (`ISA §6.2`). *(No `DIS-01 §7` withdrawal triggered; `WT-0629-01` does not need to be repeated.)*
      2. **Alleniom SCADA/EMS Engineering (Marcus Deele):** Approve `E-101 Rev D`; inspect re-fed `120 V` supply, verify UPS recharge/battery health (`≥4 h` at `-24 °C` per `TCS-02 §3.4`), and re-confirm valid SCADA points with the POI recloser OPEN (`TCS-02 §3.6`, `§6`).
      3. **Alleniom DER Program Office — Contracts & Commissioning (S. Rennick / Contracts):** Issue PTO hold notice to Corwyn; execute `ISA §8.7` / `§12.1` consent/change order if `SWBD-PV`/`TX-1`/`PP-1` changes; file `E-101 Rev D`, new Wrenford final approval, and SCADA/EMS acceptance; issue `CX-CW-01 Rev 3` (also verify separate `2 in.` RMCs per canopy combiner circuit on `E-301` and optionally request `$2M` CGL certificate under `ISA §11.3`).
      4. **Alleniom SOC (Lena Kovalchuk):** Hold PTO; upon closure of all items above and clearance of the four separate-review tracks (RTU/recloser commissioning, recloser settings/coordination study, queue position, SIS conditions), confirm live valid telemetry at SCADA at the moment PTO is issued (`TCS-02 §5(c)`), issue written PTO, and supervise initial parallel operation (`ISA §6.3`, `DPS-07 §6.3`).
    - **Schedule:** `11–18` business days required vs. `15` business days before `08/04/2025` (tight/at-risk; realistic target `08/08–08/15/2025`).