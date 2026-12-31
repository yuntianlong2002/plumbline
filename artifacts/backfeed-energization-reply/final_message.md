### Deliverables Produced

1. **Formal Reply Letter (Word)**: [Halbray_Backfeed_Reply.docx](file:///filesystem/Halbray_Backfeed_Reply.docx)
   - Addressed to **Imogen Strathe**, Project Manager, Halbray Community Solar LP (`6120 Halbray Road, Kelloway Township, Alleron 07KT`), dated **07/14/2025**, responding to her **07/09/2025** request to energize **Halbray Field Solar Site 3 (`PXA-2024-0002`)** from feeder **ALN-159** on **07/29/2025** for pre-PTO backfeed under **ISA-Halbray-Field-Site-3**.
   - Validated visually across all 8 rendered pages, passed Word accessibility check (`0 errors, 0 warnings`), and verified independently against all source records (`27/27 PASS`).

2. **OpenProject Work Package (`DER Program Backlog Review`, Project ID 3) — Tool Limitation Note**:
   - Project **DER Program Backlog Review** (`id: 3`, identifier `der-backlog-review`) was inspected and confirmed to have no existing work package for Halbray (`PXA-2024-0002`).
   - **Blocker on tool execution**: The `openproject_mcp_create_work_package` tool is not exposed in this session's declared MCP toolset (only read/metadata/comment/member/project/version tools are available under `openproject_mcp`). Rather than probing undocumented endpoints, the exact work package fields and description ready to create in Project 3 are provided below.

---

### Engineering Determination (Records as of 07/14/2025)

**Alleniom Utilities cannot confirm energization for pre-PTO backfeed on 07/29/2025** on the records as they stand at `07/14/2025`, and cannot release the site to Distribution Operations for switching-order scheduling until the permit and **NFPA 70 (NEC) 2023** deficiencies below are resolved.

#### Items Standing in the Way of Backfeed

1. **No Kelloway Township Final Electrical Approval (`Permit EP-25-0418`)**
   - *Basis*: Permit `EP-25-0418` (issued `05/12/2025` by Electrical Inspector Graham Telford; adopts **NFPA 70, 2023 edition** via Township Ordinance 2024-03) explicitly states: *"No permitted work shall be energized before final approval."* Final inspection is only booked for `07/24/2025`; no approval is on file.
   - *Required Action & Owner*: Tamsworth Electrical Constructors Inc. (`#EC-11847`) and Halbray to remediate the NEC 2023 items below ahead of inspection (or re-inspection); Kelloway Township Building Department to issue written final approval; Halbray to transmit written approval to Alleniom Commissioning.

2. **CSB-1 Main Breaker (`2,000 A`) Undersized for 125% Continuous PV Output (`2,075 A`)**
   - *Basis*: Four 575 kW skids (`2,300 kW` at `800 V`, 3-ph) produce `1,659.9 A` (`4 × 415 A = 1,660 A`). Under **NEC 2023 §§690.8(A)(1)(c), 690.9(B), 705.28(A), 705.30(A), and 215.3**, minimum OCPD rating is `125% × 1,660 A = 2,075 A` (`2,074.9 A`) — `75 A` above the installed `2,000 A` main breaker on `E-201 Rev B`, which is not documented as a 100%-continuous-rated assembly (while all downstream breakers were sized at 125%).
   - *Required Action & Owner*: Tamsworth / R. Vance to either supply UL/manufacturer listing confirming 100%-continuous-rated assembly status for the `2,000 A` main breaker and CSB-1 switchboard, **or** replace with a `2,500 A` main breaker (matches CSB-1's `2,500 A` bus and complies with T-1 secondary protection per NEC Table 450.3(A) Note 1: `125% × 1,804 A = 2,255 A` → next standard size `2,500 A`), and revise `E-201`.

3. **Type USE-2 Conductors Installed Aboveground in Rigid Steel Conduit on All Four Inverter Skids (`E-301 Rev B`)**
   - *Basis*: All 12 inverter AC output circuits (`8 × 4/0 AWG Cu` and `4 × 1 AWG Cu`, `2 kV Type USE-2`) run aboveground in rigid steel conduit on the skid frame. **NEC 2023 §338.12(B)(2)** prohibits single-rated `Type USE-2` (non-flame-retardant) for aboveground installations except emerging from earth to an outdoor enclosure; `§690.31(C)(1)` applies only to outdoor exposed PV DC source circuits, not 800 V AC inverter output circuits in conduit.
   - *Required Action & Owner*: Tamsworth to verify jacket markings/cut sheets confirming dual-listed `2 kV Type USE-2/RHW-2` (UL 44) and revise `E-301`, **or** replace all 12 inverter-to-ACP AC circuits with listed `2 kV Type RHW-2` (or equivalent Table 310.4(1) 2 kV raceway conductor).

4. **Green Enamel-Finished Steel Strut Used Outdoors for `AUX-1` and `TC-1`–`TC-8` (`E-202 Rev B`)**
   - *Basis*: `E-202 Rev B` (`Mounting`) specifies `1-5/8 in. steel strut, green enamel finish` outdoors (`NEMA 3R`, array north edge). **NEC 2023 §300.6(A)(3)** limits ferrous supports protected solely by enamel to **indoor** locations only.
   - *Required Action & Owner*: Tamsworth to replace outdoor green enamel strut and enamel-only hardware with hot-dip galvanized steel, stainless steel, aluminum, or listed fiberglass/nonmetallic strut, and revise `E-202`.

5. **Plain `Type TC` Cable Run Exposed Along Tracker Row Piles for 96 Slew Drives (`E-203 Rev B`)**
   - *Basis*: All 96 drives (`48 V dc, 0.25 kW = 250 W`, `5.21 A`) exceed the `100 VA` Class 2 limit (`NEC 2023 Ch. 9 Table 11(B)`), so Chapter 3 wiring methods apply (`§725.46`). **NEC 2023 §336.12(2)** prohibits plain `Type TC` exposed outside a raceway or cable tray (even `TC-ER` per `§336.10(7)` applies only from a cable tray to utilization equipment), and `§336.12(3)` prohibits sunlight exposure unless marked sunlight-resistant.
   - *Required Action & Owner*: Tamsworth to install the drive wiring in an approved outdoor wet-location raceway or cable tray (`§336.10`), **or** replace with a Chapter 3 wiring method listed for exposed outdoor wet/sunlight-resistant use, and revise `E-203`.

6. **Panelboard `AUX-1` Separate-Structure Disconnecting Means (`8 > 6`), Missing Grounding Electrode, and `800 V` Branch-Circuit Verification (`E-201` / `E-202 Rev B`)**
   - *Basis*: Remote `AUX-1` at the array north edge is `100 A` main lugs only with **eight** 3-pole 15 A breakers — violating the six-disconnect maximum of **NEC 2023 §§225.31–225.33(A)** unless a single main disconnect is added (or AHJ approves `§225.32 Ex. 1` with documented safe switching procedures). No grounding electrode is shown at the `AUX-1` structure (`GND` covers only T-1 and skid pads), violating **NEC 2023 §250.32(A)**. The `800 V` branch circuits to `TC-1`–`TC-8` require **NEC 2023 §210.6(E)** qualified-persons-only maintenance/supervision and `§110.3(B)` 800 V listing documentation.
   - *Required Action & Owner*: Tamsworth to add a single main disconnect (or obtain AHJ `§225.32 Ex. 1` acceptance), install/bond a `§250.32(A)` grounding electrode at `AUX-1`, and supply 800 V equipment listings; Halbray to confirm qualified-persons-only O&M controls and switching procedures.

7. **CSB-1 Arc-Flash Label Uses Superseded 2020 NEC Format, Plus Missing NEC 705/690 Markings (`E-201 Rev B`)**
   - *Basis*: `E-201 Rev B` (`Labels`, `07/02/2025`) places the superseded 2020 NEC four-item label (`nominal voltage, available fault current, clearing time, calculation date`) on CSB-1. **NEC 2023 §110.16(B)** (equipment `≥ 1,000 A`) requires a permanent NFPA 70E `§130.5(H)` arc-flash label showing nominal voltage, **arc-flash boundary**, **available incident energy and working distance (or arc-flash PPE category)**, and assessment date (retaining available fault current/date separately per `§110.24(A)`). In addition, because CSB-1 carries the 30 A `AUX-1` load alongside `4 × 600 A` PV breakers and the `2,000 A` main, 100%/120% busbar rules fail (`4,075 A > 2,500 A / 3,000 A`) and sum-of-breakers compliance (`2,430 A ≤ 2,500 A`) requires the permanent multiple-source busbar warning label under **NEC 2023 §705.12(B)(3)(3)** (or relocating `AUX-1` off the collector busbar per `§705.12(B)(3)(6)` if AHJ limits `(3)` to panelboards). Missing **§§705.10 / 690.56(B)** power-source directory plaque and **§690.54** AC output rating markings must also be installed.
   - *Required Action & Owner*: Tamsworth / R. Vance.

8. **CSB-1 Ground-Fault Protection of Equipment (GFPE) and Arc Energy Reduction — Equipment & On-Site Performance Test Records Absent (`E-201 Rev B`, `CX-HB-03`)**
   - *Basis*: T-1 secondary is solidly grounded wye `800Y/462 V` (`462 V > 150 V` to ground, `800 V ≤ 1,000 V` L-L) with a `2,000 A` main (`≥ 1,000 A` GFPE threshold; `≥ 1,200 A` arc energy reduction threshold) and `31.4 kA` AFC. Mandatory **NEC 2023 §§240.13, 215.10, 230.95 & 230.95(C)** (GFPE + on-site performance test record) and **§240.87(A)–(C)** (arc energy reduction method, documentation, and on-site performance test record) are undocumented.
   - *Required Action & Owner*: Tamsworth and a qualified/NETA testing contractor to confirm/install both protections, execute on-site performance testing, and submit written test records to Kelloway Township AHJ and Alleniom Commissioning.

9. **Engineering Verifications Before Final Inspection**
   - **Collection trench mutual-heating ampacity (`NEC 2023 §310.14(B)` / Annex B)**: Submit PE-sealed Neher-McGrath calculation for the 9-duct trench (`8 × 4 in.` 350 kcmil Cu feeders + `1 × 1 in.` AUX-1 duct at 900 mm cover) confirming derated ampacity `≥ 518.75 A`.
   - **1,500 V DC trench burial depth (`NEC 2023 Table 305.15` vs. `Table 300.5`)**: Confirm with Kelloway Township AHJ whether the `600 mm` stub-up transition to trench for `1,500 V DC` PV wire is installed in raceway or meets Township enforcement for direct-buried `> 1,000 V` cables (`750 mm / 30 in.` per Table 305.15).

#### Items Not Blocking Pre-PTO Backfeed (Cleared, Separate Review, or PTO-Stage)
- **Cleared on record**: Executed ISA (`11/18/2024`), written backfeed request confirming inverters remain disabled (`07/09/2025`), revenue meter `RM-0002` set (`07/08/2025`), all inverters (`8 × NG-XT-225`, `4 × NG-XT-125`) confirmed on current `CEL-2025-Q2` (UL 1741-SB), and compliant ratings/grounding on T-1, PSW-1, ACP-1–4, AD-1–4, C-1–4 EGCs (`1 AWG Cu` per duct), and transformer/skid ground ring (`3.1 Ω`).
- **Under separate review**: RTU end-to-end test (accepted by Marcus Deele, `07/02/2025`), POI recloser settings/protection coordination study (issued by N. Achterberg, P.E., `06/16/2025`) and SAT items 1–7 (accepted `07/07/2025`), backfeed switching order (Distribution Operations), queue position (Meera Vellanki), and SIS/conditions (Interconnection Studies).
- **Deferred to PTO (not blocking backfeed)**: Standards Engineering written witness-test waiver disposition + manufacturer Certificates of Conformance (`ENG-PRC-014 Rev 3 §§4.1–4.3`), or on-site witness test (`§4.2`), and SOC Shift Supervisor confirmation of live telemetry (`TCS-02 §5`).

---

### Ready-to-Create OpenProject Work Package Specification (Project ID 3)

Because `openproject_mcp_create_work_package` is unavailable in the session's MCP toolset, enter the following work package in **DER Program Backlog Review** (`project_id: 3`, `der-backlog-review`):

- **Project**: `DER Program Backlog Review` (ID: `3`)
- **Type**: `Task` (ID: `1`)
- **Status**: `New` (ID: `1`)
- **Priority**: `High` (ID: `9`)
- **Start Date**: `2025-07-14`
- **Due Date**: `2025-07-29`
- **Subject**: `Track Halbray Field Solar Site 3 (PXA-2024-0002) pre-PTO backfeed clearance items`
- **Description**:
  > Halbray Community Solar LP (Imogen Strathe) requested a pre-PTO backfeed on 07/29/2025 from feeder ALN-159 under ISA-Halbray-Field-Site-3. As of 07/14/2025, Alleniom cannot confirm 07/29/2025 energization. Halbray and its contractor (Tamsworth Electrical Constructors Inc., Lic. #EC-11847; R. Vance) must settle the following items before Commissioning releases the site to Distribution Operations for switching:
  >
  > 1. **AHJ Final Approval (`Permit EP-25-0418`)**: Pass Kelloway Township final electrical inspection (booked 07/24/2025; re-inspect as needed after code remediation) and deliver written final approval from Electrical Inspector Graham Telford (permit prohibits energizing any permitted work before final approval; NFPA 70 2023 adopted via Township Ordinance 2024-03).
  > 2. **CSB-1 Main Breaker Sizing (`E-201 Rev B`, NEC 2023 §§690.9(B), 705.30(A), 215.3)**: Installed 2,000 A main breaker is below 125% continuous PV output (`1.25 × 1,660 A = 2,075 A`). Submit UL/manufacturer documentation confirming 100%-continuous-rated assembly listing or replace with a 2,500 A main breaker (consistent with 2,500 A bus and T-1 Table 450.3(A) Note 1); revise E-201.
  > 3. **Inverter Skid AC Conductors (`E-301 Rev B`, NEC 2023 §338.12(B)(2))**: Verify dual listing (`2 kV Type USE-2/RHW-2`, UL 44) via cable jacket markings/cut sheets and revise E-301, or replace all 12 inverter-to-ACP AC circuits (`8 × 4/0 AWG Cu`, `4 × 1 AWG Cu` in rigid steel conduit) with listed 2 kV `Type RHW-2` (or equivalent Table 310.4(1) 2 kV conductor).
  > 4. **Outdoor Strut Corrosion Protection (`E-202 Rev B`, NEC 2023 §300.6(A)(3))**: Replace green enamel-finished 1-5/8 in. steel strut and enamel-only hardware supporting AUX-1 and TC-1–TC-8 outdoors with hot-dip galvanized steel, stainless steel, aluminum, or listed fiberglass/nonmetallic strut; revise E-202.
  > 5. **Tracker Row Slew-Drive Wiring (`E-203 Rev B`, NEC 2023 Ch. 9 Table 11(B), §725.46, §§336.10, 336.12(2)–(3))**: Enclose the 96 `48 V dc, 250 W` `Type TC` drive circuits in an approved outdoor wet-location raceway or cable tray, or replace with a Chapter 3 wiring method listed for exposed wet/sunlight-resistant outdoor use; revise E-203.
  > 6. **AUX-1 Separate-Structure Disconnect, Grounding Electrode & 800 V Branch Circuits (`E-201`/`E-202 Rev B`, NEC 2023 §§225.31–225.33(A), 250.32(A), 210.6(E), 110.3(B))**: Install a single main disconnect at AUX-1 (currently 100 A MLO with 8 breakers > 6 limit) or obtain AHJ §225.32 Ex. 1 approval with documented switching procedures; install/connect a §250.32(A) grounding electrode at AUX-1; confirm §210.6(E) qualified-persons-only maintenance controls and 800 V UL listings for AUX-1, breakers, and TC-1–TC-8.
  > 7. **CSB-1 NEC 2023 Arc-Flash Label & NEC 705/690 Signage (`E-201 Rev B`, NEC 2023 §§110.16(B), 110.24(A), 705.12(B)(3)(3), 705.10, 690.54, 690.56(B))**: Replace superseded 2020-format CSB-1 label with a NEC 2023 §110.16(B) / NFPA 70E arc-flash label (retaining §110.24(A) AFC marking); add §705.12(B)(3)(3) multiple-source busbar warning label (or relocate AUX-1 off CSB-1 busbar), §705.10/§690.56(B) disconnect directory plaque, and §690.54 AC rating markings.
  > 8. **CSB-1 GFPE & Arc Energy Reduction Equipment and On-Site Tests (`E-201 Rev B`, NEC 2023 §§240.13, 215.10, 230.95(C), 240.87(A)–(C))**: Verify/document GFPE and a §240.87(B) arc energy reduction method on CSB-1's main breaker (or retrofit/replace), complete required on-site performance tests, and submit written test records to Kelloway Township AHJ and Alleniom Commissioning.
  > 9. **Engineering Verifications Before Inspection**: Submit PE-sealed Neher-McGrath ampacity calculation (§310.14(B) / Annex B) for the 9-duct collection trench confirming derated C-1–C-4 ampacity ≥ 518.75 A, and confirm AHJ acceptance of 1,500 V DC trench burial depth (600 mm stub-up vs. Table 305.15 750 mm for >1,000 V direct-buried cables).
  >
  > *(Items under separate review — RTU/POI recloser acceptance, recloser settings/protection coordination study, Distribution Operations switching order, queue position, and SIS conditions — and PTO-stage items under ENG-PRC-014 and TCS-02 §5 are tracked separately.)*