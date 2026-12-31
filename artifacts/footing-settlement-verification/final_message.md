I have completed the independent geotechnical review for **Package A Verification Register Item 051 (Block C Spread Footings — Long-Term Settlement)** against the project record and issued the signed verification memorandum using the Thelbridge memorandum template.

### Deliverable
- **[Thelbridge_Verification_Memo_Item051_BlockC.docx](file:///filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx)** — Formatted on `Thelbridge_Verification_Memo_TEMPLATE_v1.docx` preserving its letterhead, borders, and exact five sections (`1. PURPOSE`, `2. DOCUMENTS REVIEWED`, `3. BASIS OF REVIEW`, `4. FINDINGS`, `5. CONCLUSION AND RECOMMENDATION`), written from **Rahul Nimkar, Geotechnical Reviewer** to **Adrian Vance, Project Engineer**, copied to **Rachel Marlbeck**, dated `07/17/2026` ahead of the `07/20/2026` due date. Includes four structured technical tables and an embedded two-panel settlement trajectory and tolerance-comparison figure.

---

### Disposition and Key Findings

- **Recommended Thelbridge Disposition:** **`NOT VERIFIED`** (Register Status remains **`Open`**; cannot be closed by `07/20/2026`).
- **Immediate Contractual Trigger:** **Specification Section 31 20 00 Rev.3, Article 3.6.B** mandates immediate written notification to the Structural Engineer of Record (**Gregory Nash, PE — Calloway Braddock**) and prohibits applying **any additional load** to Block C (or podium areas transferring load to Block C footings) until a written engineering disposition is issued.

1. **Omission of Clay Consolidation Settlement in `CB-GEO-007 Rev.0` (`09/30/2025`):**
   - Although Sheet 5 accurately transcribes all ASTM D2435 consolidation parameters from Vantree Report `VMT-2025-0109-CON` (`01/09/2025`) and Kelbrook GIR `KGI-2024-0417 Rev.2` (`02/14/2025`, Table 5-1), **Sheet 4 (Consolidation)** leaves every input and result blank (`—`) and notes *"Not computed. Serviceability taken from the immediate settlement result on Sheet 3."*
   - Sheet 3 computes only short-term elastic settlement via the Schmertmann (1978) sand method ($S_i = 0.90\text{ in}$ max at `F-C6`, already consuming 90% of the 1.0 in tolerance), directly contravening `KGI-2024-0417 Rev.2` §§8.1 and 9.1, `VMT-2025-0109-CON` (Design Statement of Applicability), and `CB-DBM-001 Rev.2` §7.3.

2. **Severe Exceedance of Total and Differential Settlement Tolerances:**
   - Using the governing project parameters ($C_c = 0.28$, $C_r = 0.045$, $e_0 = 0.92$, $H = 18.0\text{ ft} = 216\text{ in}$, $\sigma'_0 = 1,850\text{ psf}$, $\sigma'_p = 1,900\text{ psf}$ [$\text{OCR} = 1.03$], $\Delta\sigma = 900\text{ psf}$ at mid-clay El. 729.0):
     - **Primary consolidation (GIR §8.1 NC equation):** $S_c = \frac{0.28 \times 216}{1.92}\log_{10}\!\left(\frac{1,850+900}{1,850}\right) = \mathbf{5.42\text{ in}}$ (consistent with GIR Table 8-1: 3.8 in at 600 psf, 5.9 in at 1,000 psf).
     - **Primary consolidation (bilinear $C_r + C_c$):** $S_c = 0.06 + 5.06 = \mathbf{5.12\text{ in}}$.
     - **Combined total settlement ($S_i + S_c$):** $\mathbf{6.32\text{ in}}$ (NC) / $\mathbf{6.02\text{ in}}$ (bilinear) — **6.0× to 6.3×** the **1.0 in** maximum total tolerance (`Spec 31 20 00` Art. 3.6.A).
     - **Sensitivity robustness:** Even under sustained dead load alone ($\Delta\sigma_{\text{DL}} \approx 671\text{ psf}$), $S_c = 4.23\text{ in}$ (NC) / $3.93\text{ in}$ (bilinear). Even if footings were founded at Drawing `S-201` Detail 3 elevation (El. 746.0 instead of El. 740.5), $S_c$ still exceeds 3.4 in. Secondary compression (creep) is omitted and would add further settlement.
   - **Differential settlement & angular distortion:** Independent Boussinesq superposition (`F-C6` interior $\Delta\sigma \approx 1,100$–$1,170\text{ psf}$ vs. `F-C12` corner $\Delta\sigma \approx 739$–$771\text{ psf}$) indicates long-term differential consolidation of **~1.5–1.9 in** (empirical clay footing range **1.8–2.7 in**), exceeding the **0.5 in over 30 ft** limit (`Spec 31 20 00` Art. 3.6.A) by 3×–5× and driving angular distortion to ~1/150–1/200 (vs. **1/500** limit on `CB-GEO-007` Cover).

3. **Time-Rate Correlation with Accelerating Field Monitoring (`SM-BLKC-2026-Rev14.xlsx`):**
   - With $c_v = 4.4 \times 10^{-4}\text{ cm}^2/\text{s} = 0.0409\text{ ft}^2/\text{day}$ (`VMT-2025-0109-CON` mean) and double drainage ($H_{dr} = 9.0\text{ ft}$), Terzaghi 1D consolidation requires **$t_{50} = 390\text{ days}\;(\approx 1.07\text{ yr})$** and **$t_{90} = 1,679\text{ days}\;(\approx 4.60\text{ yr})$**.
   - Over the 196-day monitoring window (`12/12/2025`–`06/26/2026`, Rounds 1–15), all 12 pins are settling (-0.31 in at `MP-12` to **-0.61 in at `MP-7` / `FTG-C7`** and -0.58 in at `MP-6`), with the 14-day increment at `MP-7` **accelerating** from -0.03 in/14 days to **-0.07 in/14 days** (-0.0050 in/day = 1.83 in/yr) under partial construction dead load alone.
   - At the latest observed rate, `MP-7` is projected to reach **~0.73 in by `07/20/2026`** and **breach the 1.00 in tolerance near `09/12/2026`** (~78 days post-Round 15). Observed adjacent differential is already **0.23 in over 24 ft** (`MP-7` vs. `MP-3`; `MP-8` vs. `MP-12`) and **0.30 in overall** (`MP-7` vs. `MP-12`). Round 16 (nominally due `07/10/2026`) is overdue.

4. **Record Coordination Discrepancies Noted:**
   - Footing underside elevation & sizing conflict between `S-201 Rev.4` Detail 3 (`7'-6" × 7'-6" × 2'-0"`, Underside El. 746.0) and `CB-GEO-007` Sheet 2 / as-built monitoring log (`8.5×8.5` to `10.5×10.5` ft, Underside El. 740.5 — 1.5 ft below design water table El. 742.0).
   - `CB-GEO-007` Sheet 3 Sublayer 2 assigns sand modulus ($E_s = 130\text{ tsf}$) 2.75 ft into the CL clay below El. 738.0; governing footing differs between `CB-GEO-007` (`F-C6`) and monitoring (`MP-7` / `FTG-C7`); and `B-09` direct unit-weight integration yields $\sigma'_0 \approx 1,685$–$1,810\text{ psf}$ vs. adopted $1,850\text{ psf}$.

---

### Required Deliverables and Responsible Parties Before Closure

1. **Gregory Nash, PE — Structural Engineer of Record (Calloway Braddock Structural Engineers, LLC, OH PE #E-63421):**
   - Immediate written disposition and Block C load-hold direction per **Spec 31 20 00 Art. 3.6.B**, plus written confirmation whether the `07/22/2026` Block A/B Level-3 concrete placement transfers any load onto Block C footings.
   - Revised, signed, and sealed **`CB-GEO-007 Rev.1`** completing Sheet 4 consolidation (primary + secondary), per-footing Boussinesq/Newmark stress distributions, differential/angular distortion checks, time-rate calibration to survey rounds, and structural framing/podium interface assessment.
   - **Sealed remedial foundation / underpinning design package** (e.g., micropiles or jacked pipe piles bearing in dense SW-GW below El. 720.0 with positive aquitard sealing through the CL clay per `KGI-2024-0417 Rev.2` §9.6) and reconciled drawings (`S-101`, `S-201` Detail 3, `CB-DBM-001`), coordinated with **Keil & Draycott Architects, LLC (AOR)** for any finish/cladding movement interface.
2. **Alden Roscombe, PE — Principal-in-Charge (Kelbrook Geotechnical, Inc., OH PE #E-54118):**
   - Geotechnical review and concurrence memorandum on `CB-GEO-007 Rev.1`, verification of Boring `B-09` in-situ stress basis, geotechnical bearing/downdrag/aquitard-sealing parameters for underpinning elements penetrating Stratum 2, and updated monitoring action/stop-work thresholds.
3. **Steven Kendrow (Project Executive), Marcus Whitfield (Superintendent), and Dennis Halloran, PLS (Survey Party Chief) — General Contractor (Rowan Bay Constructors, Inc.):**
   - Immediate transmission of overdue **Round 16** (due `07/10/2026`) and shift to **weekly** settlement monitoring (`SM-BLKC-2026`), as-built footing underside elevation/dimension verification, construction loading chronology, written Block C load-hold compliance confirmation, and subsequent remedial execution submittals.
4. **Rachel Marlbeck — University Program Director (Thornbury State University, Owner):**
   - Direction on `07/22/2026` hold-point release vs. deferral (pending EOR structural isolation confirmation) and authorization of remedial foundation scope/schedule.
5. **Rahul Nimkar (Geotechnical Reviewer), Elena Prokopiou (Structural Reviewer), and Adrian Vance (Project Engineer) — Thelbridge Project Management Services:**
   - Immediate written Art. 3.6.B notice to EOR and `NOT VERIFIED` escalation in the `07/20/2026` Owner package, followed by independent verification of the sealed remediation package before closing Item 051 (`VERIFIED`).

### Assumptions & Open Issues
- **Assumptions stated explicitly:** Linear rate extrapolation (`-0.0050 in/day` from Round 15) is used as a short-term indicator of imminent tolerance breach (`~09/12/2026`), noting that actual consolidation is non-linear and sensitive to staged loading; dead-load-only consolidation sensitivity assumes `F-C6` dead-load fraction (`322 / 432 = 74.5%`); secondary compression (creep) is omitted from $S_c$ values and is conservative to flag as additive.
- **Open issues:** Overdue Round 16 monitoring data (`07/10/2026`), unconfirmed as-built footing bearing elevation (`El. 740.5` vs. `El. 746.0`), and confirmation of structural load isolation between the `07/22/2026` Block A/B Level-3 pour and Block C spread footings.