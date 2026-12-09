# D.A.V.I.D Final Report: Improvement Tracker

These are the open changes to the final report, found by checking it against the MTE 481 Final Report rubric ([`MTE481 Final Report Rubric F26.pdf`](DAVID_Final_Report/MTE481%20Final%20Report%20Rubric%20F26.pdf)). The list was started on 2026-12-08.

## How to use this file

- **Taking an item:** put your name under **Owner** and set **Status** to *In progress*.
- **Finishing an item:** set **Status** to *Done* or *No change*. Fill in **Resolution** with what you changed, or explain why no change is needed. Keep finished items in the file, so the team can see what was decided and why.
- **Line numbers:** these are from 2026-12-08 and will move as the files change. If a line number is off, search for the quoted text.
- **Rebuilding:** after editing, go to `DAVID_Final_Report/` and run `pdflatex main.tex` two or three times. Then check `main.log` for `undefined` and `multiply defined`.

**Status values:**
- *Open*: nobody has started it.
- *In progress*: someone is working on it.
- *Decision needed*: the team has to agree before editing.
- *Done*: the change is made.
- *No change*: the team decided no edit is needed.

## Summary

| # | Item | Rubric section | Priority | Status | Owner |
|---|---|---|---|---|---|
| 1 | Replace the Gantt chart with an MTE 482 schedule | Project management (10%) | High | In progress (full chart in Appendix E; module-size mismatch open) | |
| 2 | Decision matrix in the report does not match the FDP matrix | Alternate solutions (15%) | High | Decision needed | |
| 3 | Concept 3 playability score (30) contradicts the scoring scale wording | Alternate solutions (15%) | Medium | Decision made; wording fix open | |
| 4 | Sentence on solenoid force vs. stroke is backwards | Detailed design (30%) | High | Redesign: No change. Sentence: Open | |
| 5 | Rail second moment of area is not conservative | Detailed design (30%) | High | No change | |
| 6 | Module assembly drawing | Supporting documents (10%) | High | In progress | |
| 7 | Push-rod detail drawing and Appendix D text | Supporting documents (10%) | Medium | Open | |
| 8 | Needs assessment paragraph describes the team, not the users | Introduction (15%) | Medium | Open | |
| 9 | 12,000 CAD cost objective has no stated basis | Introduction (15%) | Medium | Open | |
| 10 | Criteria metrics do not match the objective units | Introduction (15%) | Medium | Open | |
| 11 | Peak-voltage constraint wording vs. 48.5 V drain transient | Introduction (15%) | Low | Open | |
| 12 | Yamaha patent marked "Expired" with no date | Introduction (15%) | Low | Done | |
| 13 | Low-resolution figures | Report quality | Medium | In progress (schematic done; other figures open) | |
| 14 | Conclusions: informal paragraphs, missing key numbers, "timing met by design" | Conclusions (5%) | Medium | In progress (AI paragraph cut; rest open) | |
| 15 | Teamwork: informal wording; "voted, then consensus" | Teamwork (5%) | Low | Open | |
| 16 | King David line in the executive summary | Report quality | Optional | Open | |
| 17 | PCB3 cost contradiction: "20% less expensive" vs. the DigiKey quote | Detailed design (30%), Supporting documents (10%) | High | Done | |
| R1 | Reference and citation fixes | Report quality | n/a | Done | 2026-12-08 |

---

## Open items

### 1. The Gantt chart does not show the MTE 482 schedule

**Rubric:** Project management (10%). The rubric asks for a schedule that covers manufacturing, commissioning, system testing and data collection, and shows the dependencies between tasks.

**Where:**
- [06_project_management.tex:22](DAVID_Final_Report/sections/06_project_management.tex#L22)
- [figures/gantt_chart.png](DAVID_Final_Report/figures/gantt_chart.png)

**Problems:**
- The figure is a cropped spreadsheet screenshot (936 × 379 px) of the MTE 481 tasks (Oct–Dec 2026).
- The "Phase Two: Build (MTE 482)" rows have no bars, and the Software rows are cut off.
- The caption says "Project schedule for MTE 482", but the figure does not show that schedule.
- The text after the figure admits that commissioning and data collection are not in it.
- The "Depends on" column is mostly empty.

**Suggested fix:** make a new MTE 482 chart for January to March 2027 that shows dependencies. Suggested rows:

1. PCB order and fabrication
2. Board assembly and functional test (depends on 1)
3. Incoming inspection of the solenoids
4. One-key install and force–stroke test (depends on 2 and 3)
5. Pilot module of 30 keys (depends on 4)
6. Modules 2 and 3 (depends on 5)
7. Integration with the rail, wiring and Raspberry Pi (depends on 6)
8. Data collection: dB levels, thermocouple and playback timing (depends on 7)
9. User testing (depends on 8)
10. Symposium (Mar 19)

Show a contingency for the riskiest step, for example extra slack after step 4. You can build the chart in LaTeX with `pgfgantt`, or export the full spreadsheet as a PDF. Do not use a screenshot.

**Status:** in progress.

**Resolution:**
- **Full chart added as Appendix E, 2026-12-08.** The new appendix [appendix_e_gantt.tex](DAVID_Final_Report/sections/appendix_e_gantt.tex) shows the full Gantt chart on two landscape pages, one for each term, as vector PDFs:
  - Figure 39 (page 96): Sep 1 to Dec 31, 2026 (MTE 481). The today marker is on Dec 8, 2026.
  - Figure 40 (page 97): Jan 4 to Apr 30, 2027 (MTE 482). Jan 1 is a Friday holiday with no tasks, so the page starts on Monday Jan 4.
  - Both pages have the same task table on the left and are printed at the same scale.
  - The chart covers both terms up to the symposium on Mar 19, 2027. It has the "Depends on" column filled in for the MTE 482 rows (10.1–10.13), a contingency row (10.10) and milestones.
  - **How the pages are made:** the master chart is [figures/gantt_chart_full.tex](DAVID_Final_Report/figures/gantt_chart_full.tex), a copy of `Motor-Control/Gantt_Chart.tex`. The script [figures/split_gantt.py](DAVID_Final_Report/figures/split_gantt.py) writes `gantt_2026.tex` and `gantt_2027.tex`. Each page keeps the master task table and rebuilds the timeline (phases, weeks, days, grid, bars) from the start and due dates in the table.
    - Check: over the master's own date range, the script reproduces all 64 master bars exactly, including their colours.
    - Change from the master: bars that start before Oct 26 are no longer cut off. Tasks 1.1.1 and 4.2 (one day, Oct 22) now show a bar; the master chart had none because its axis started on Oct 26.
  - **To change the schedule:** edit `gantt_chart_full.tex`, run `python3 split_gantt.py` in `figures/`, run pdflatex on `gantt_2026.tex` and `gantt_2027.tex`, then rebuild the report.
  - [06_project_management.tex](DAVID_Final_Report/sections/06_project_management.tex) now says, after Figure 20: "Refer to Appendix E (Figures 39 and 40) for the full Gantt chart."
  - The report builds with no errors and no undefined references. It is 105 pages.
  - **Readability limit:** each page is limited by its height. All 83 task rows have to fit in about 5 in, so the table text prints at about 2 pt, the same size as on the single-page version. The text is sharp when zoomed in on screen. Larger print would need fewer rows per page.
- **Still open:**
  - **The chart and the report disagree on module size.** The chart says "11-key pilot module" (10.8), "Scale to 88 keys (modules 2 to 8)" (10.9) and "demo 3 to 4 middle modules" (10.10). The report says three 30-key modules, a 30-key pilot, and a fallback demo of one or two modules (30 or 60 keys) (Section 6.1, Appendix D). One of them must be changed so that they agree.
  - Figure 20 in Section 6.1 is still the cropped screenshot (936 × 379 px). It could be replaced by a crop of the MTE 482 rows of the new chart.

---

### 2. The decision matrix in the report does not match the FDP matrix

**Rubric:** Alternate solutions (15%)

**Where:** Section 2.2:
- [02_alternatives.tex:50-58](DAVID_Final_Report/sections/02_alternatives.tex#L50) (weights)
- the scoring scale at [line 74](DAVID_Final_Report/sections/02_alternatives.tex#L74)
- the decision matrix at [lines 90-98](DAVID_Final_Report/sections/02_alternatives.tex#L90)
- the discussion at [lines 120-126](DAVID_Final_Report/sections/02_alternatives.tex#L120)

**Team position (2026-12-08):** the advisor's feedback on the criterion was addressed and is shown in the FDP.

**Check:** the fix is in the FDP but not in the report. Before editing, the team needs to decide which version is final.

| | FDP (slides 4 and 20) and `Group 29 Design Decision Matrices.docx` | Final report (Section 2.2) |
|---|---|---|
| Third criterion (20%) | **Musicality** | **Design for assembly** |
| Concepts scored | 6: the report's four, plus pneumatic bellows and rotary servo/cam | 4 |
| Weighted totals | Under-key 84.0, wippen 78.0, pneumatic 64.0, servo-cam 62.5, gantry 52.0, plunger bank 43.0 (out of 100) | 7,600, 7,200, 5,700, 4,340 (out of 10,000) |
| Sensitivity analysis | Yes: the 6-point lead = 0.20 × (80 − 50) | No |

The FDP totals were checked by hand against the per-concept scores in the docx, and all six are correct.

The report also says the matrix "does not score teaching value, so it does not count the visible key motion of Concept 1". Musicality was added to the matrix to score exactly that.

**Suggested fix (recommended):** change Section 2.2 to the FDP matrix.
- In the scale table, replace the design-for-assembly row with a musicality row.
- Use the docx scores for the four concepts already in the report.
- Copy in the rationale and the sensitivity paragraph from the docx.
- Optionally, mention the pneumatic and servo-cam concepts in one sentence with their scores.

Concept 1 still wins, so Sections 2.3 and 3 do not change. If the team keeps design for assembly on purpose, add one sentence that explains why the report differs from the FDP.

**Resolution:**

---

### 3. The Concept 3 playability score (30) contradicts the scale wording

**Rubric:** Alternate solutions (15%)

**Where:**
- the scale at [02_alternatives.tex:74](DAVID_Final_Report/sections/02_alternatives.tex#L74)
- the text at [02_alternatives.tex:103-105](DAVID_Final_Report/sections/02_alternatives.tex#L103)

**Problem:** the text says Concept 3 received 30 "because the student must move the gantry away before each practice". The scoring scale defines exactly that situation as a score of **1**. A reader sees a score that contradicts the report's own scale.

**Team decision (2026-12-08): keep 30.**
- The gantry can be moved out of the way, but the plunger frame cannot, so Concept 3 is somewhat better than Concept 4 (score 1).
- The FDP matrix uses the same split: 30 for the gantry, 0 for the plunger bank.

**Remaining fix (wording only):** make the scale and the text say this.
- **Scale, "1 (Poor)" cell for student playability:** "Machine blocks the keyboard and cannot be moved aside". A score of 30 then falls between this cell and the 50 cell ("set up and remove once each week").
- **Text:** "Concept 3 received 30. The student must move the gantry aside before each practice, which is worse than a weekly setup, but unlike the Concept 4 frame it can be moved out of the way. Concept 4 received 1, the lowest score on the scale, because its fixed frame covers the keyboard."

If item 2 is adopted, use the same wording in the new matrix.

**Resolution:**

---

### 4. The sentence on solenoid force vs. stroke is backwards

**Rubric:** Detailed design (30%)

**Where:** [03_2_mechanical.tex:89-90](DAVID_Final_Report/sections/03_2_mechanical.tex#L89)

**Problem:** the report says "A small gap also keeps the push in the part of the stroke where the solenoid force is highest."
- The report's own numbers show that the plunger rests at full extension. The earlier layout had an 8.1 mm gap with 1.9 mm left for the push, and 8.1 + 1.9 = 10 mm, the full stroke.
- For a push/pull frame solenoid like the JF-1039B, force rises as the air gap closes. The highest force is therefore near the **end** of the 10 mm stroke.
- The push happens between 1.1 mm and 6.1 mm of travel, which is an air gap of about 8.9 mm down to 3.9 mm. That is the **weaker** part of the stroke, and the strongest last 3.9 mm is never used.

**Why it matters:** "4 dynamic levels" is the least certain result in the report, and this sentence argues for it the wrong way.

**Suggested fix:**
- **Minimum:** replace the sentence. For example: "The push takes place at an air gap of about 8.9 mm to 3.9 mm. This is not the highest-force part of the stroke, so the force–stroke test in MTE 482 will check that the force is enough for loud notes."
- **Better (a design change):** add a spacer or stop so that the plunger rests about 7–7.5 mm from closed. This moves the push into the high-force end and still leaves about 1 mm before the end stop. Check it against the JF-1039B force curve and the force–stroke test before committing to it.

**Resolution:**
- **Spacer or stop redesign: No change (2026-12-08).** The stroke design rests on assumptions about the solenoid force curve. The force–stroke test in MTE 482 will check those assumptions. The team will consider a redesign only if that test shows too little force for loud notes.
- **Sentence at lines 89–90: Open.** This sentence is not an assumption. The report's own numbers contradict it:
  - The old 8.1 mm gap put the push at an air gap of 1.9 mm to 0 mm, which is the highest-force region.
  - The 1.1 mm gap puts the push at 8.9 mm to 3.9 mm, which is a lower-force region.

  The real reasons for the small gap are already in the next two sentences: there is no impact, and the full 5.04 mm push is left. Suggested fix: delete the sentence.

---

### 5. The rail second moment of area is not conservative

**Rubric:** Detailed design (30%)

**Where:** [03_2_mechanical.tex:240-254](DAVID_Final_Report/sections/03_2_mechanical.tex#L240)

**Problem:** the report calls I = 2.0 × 10⁴ mm⁴ a "conservative" value for the weak axis of a 2040 profile. Vendor data gives a lower value, so the assumed I is about 65% too high and is not conservative:

| Axis | Vendor value (Chalco 2020/2040 profile) |
|---|---|
| Weak axis | Ix = 1.21 cm⁴ = 12,100 mm⁴ |
| Strong axis | Iy = 4.62 cm⁴ = 46,200 mm⁴ |

**Recalculated deflection:** using the report's own model, δ = 5wL⁴ / (384EI), with E = 69 GPa and a 200 N total load spread over the span:

| I (mm⁴) | Span (mm) | δ (mm) | Limit 0.1 mm |
|---|---|---|---|
| 20,000 (report, weak axis) | 400 | 0.12 | Fails (the report already says this) |
| 12,100 (vendor, weak axis) | 400 | 0.20 | Fails |
| 12,100 (vendor, weak axis) | 300 | 0.084 | Passes with a small margin (the report says 0.05) |
| 46,200 (vendor, strong axis) | 400 | 0.052 | Passes |

**Suggested fix:**
1. Remove the word "conservative". Use the vendor value with a citation, or better, the profile data for the rail the machine shop actually supplied.
2. Update the numbers.
3. Specify that the rail is mounted with its strong axis against the load (the 40 mm side in the load direction). Do this in the assembly drawing (item 6). With this orientation, the rail passes even at a 400 mm span.
4. Check the sentence about "a third screw point that cuts the span to 300 mm". A middle support on a 400 mm span gives two 200 mm spans.

**Sources:**
- [Chalco 2020/2040 aluminum profile](https://www.chalcoaluminum.com/product/aluminum-profile/2020-2040-aluminum-extrusion-2505-lyg)
- Values differ between vendors (see also [TNUTZ EXM-2040](https://www.tnutz.com/product/exm-2040/)), so use the data for the rail you actually have.

**Resolution: No change (2026-12-08).**
- I = 2.0 × 10⁴ mm⁴ is a stated assumption. The report calls it "a typical value for a 2040 profile" and says "the team will replace it with the manufacturer's value".
- The report already concludes that the weak axis fails at a 400 mm span. It gives two fixes (a shorter span, or the strong axis against the load) and says the loaded deflection will be measured in the pilot build.
- The vendor value does not change that conclusion: the strong axis gives 0.052 mm at a 400 mm span.
- Optional one-word fix: delete "conservative" at line 240. The vendor's weak-axis value (12,100 mm⁴) is lower than the assumed value, so the assumption is not conservative.

---

### 6. Module assembly drawing

**Rubric:** Supporting documents (10%)

**Status:** in progress.

**The drawing should fix:**
- the rail span and the support positions
- the rail orientation (item 5)
- the 1.1 mm rest gap
- the part list (mounting board, solenoids, push rods, rail)

When it is done, update the text in Appendix D (item 7). Also update the "rail deflection is not yet verified" wording in Section 3.2, because the supports will then be a design decision rather than an open question.

**Resolution:**

---

### 7. Push-rod detail drawing and Appendix D text

**Rubric:** Supporting documents (10%)

**Where:** [appendix_d_drawings.tex:19-22](DAVID_Final_Report/sections/appendix_d_drawings.tex#L19)

**Problem:** Appendix D says three drawings are not complete: the module assembly, the push-rod detail and the rail supports. Only the mounting board drawing is included.

**Suggested fix:**
- Draw the push rod. It is a simple part: length, diameter, material and end features, plus a length tolerance, because the length sets the 1.1 mm rest gap.
- Rewrite lines 19–22 to list the drawings that are included. Only the drawings that are still deferred should stay in that paragraph, each with its reason.

**Resolution:**

---

### 8. The needs assessment paragraph describes the team, not the users

**Rubric:** Introduction (15%), needs assessment

**Where:** [01_introduction.tex:38-41](DAVID_Final_Report/sections/01_introduction.tex#L38)

**Problem:** the paragraph is about the team: "non-musical members", "spent a lot of money on piano lessons", "something cool and meaningful". The rubric asks who the stakeholders are and what each one needs.

**Suggested fix:** replace it with a short stakeholder paragraph and link each need to an objective or constraint:
- **Students:** feedback between lessons, and hearing the correct rhythm and dynamics.
- **Parents:** a cost lower than extra lessons.
- **Teachers:** the system supports their lessons and does not replace them, and the piano still feels normal.

The team's motivation can move to Section 7 if you want to keep it.

**Resolution:**

---

### 9. The 12,000 CAD cost objective has no stated basis

**Rubric:** Introduction (15%)

**Where:** [01_introduction.tex:76](DAVID_Final_Report/sections/01_introduction.tex#L76) (objectives table)

**Problem:** the ceiling is never justified in the report. The matrices docx ties it to 624 h of use and the lesson-rate assumption from the PDP.

**Suggested fix:**
- State that basis in one sentence. Take the exact numbers from the PDP.
- Add one sentence that compares the actual cost with lessons: 1,840.74 CAD is about 28 h of lessons at 65 CAD/h, the Waterloo rate in Section 1.1. This answers the need for the system to "cost less per hour than a teacher" directly.

**Resolution:**

---

### 10. The criteria metrics do not match the objective units

**Rubric:** Introduction (15%)

**Where:** [01_introduction.tex:129-133](DAVID_Final_Report/sections/01_introduction.tex#L129) (criteria table)

**Problem and suggested fix:** several metrics use a different unit from the objective they are linked to (objectives table, lines 71–76).

| Criterion | Current metric | Linked objective target | Suggested metric |
|---|---|---|---|
| Tempo keeping | Tempo | Playback timing ≤ 200 ms | Onset error (ms) |
| Volume | Decibels (dB) | ≥ 3 repeatable intensity levels | Number of separable levels (measured in dB) |
| Timing feedback | Tempo (bpm) | Flag timing errors ≤ 0.125 s | Onset error flagged (ms) |
| Note feedback | Frequency (Hz) | ≥ 90% precision | Precision (%) |
| Key feedback | Separation of key presses from other noise | ≥ 70% detected | Detection rate (%) |

**Resolution:**

---

### 11. Peak-voltage constraint wording vs. the 48.5 V drain transient

**Rubric:** Introduction (15%) and consistency with Section 5

**Where:**
- [01_introduction.tex:100](DAVID_Final_Report/sections/01_introduction.tex#L100)
- the compliance table at [05_verification.tex:246](DAVID_Final_Report/sections/05_verification.tex#L246)

**Problem:**
- The constraint says "the piano must stay below the 30 V safety threshold".
- The drain node reaches 48.5 V, or about 53 V at the 28.8 V supply trim, for less than 1 ms during the clamp (Appendix B).
- The compliance table explains that the transient is "inside the board only" and marks the constraint Met. The constraint as written does not allow that exception.

**Suggested fix:**
- Reword the constraint as "Accessible voltage: any conductor a user can touch must stay below 30 V".
- Give the source of the 30 V limit. The likely basis is the IEC 62368-1 ES1 limits, but **verify these before citing them**.
- The compliance row then matches the constraint as written.

**Resolution:**

---

### 12. The Yamaha patent is marked "Expired" with no date

**Rubric:** Introduction (15%), patent review

**Where:** [01_introduction.tex:165](DAVID_Final_Report/sections/01_introduction.tex#L165)

**Suggested fix:** look up the status date of US7238868B2 on Google Patents and add it, as the Burgett row does ("Expired (2016)").

**Status:** done.

**Resolution (2026-12-08):**
- The table row in [01_introduction.tex](DAVID_Final_Report/sections/01_introduction.tex) now reads "Expired (2019)".
- The sentence in the US7238868B2 subsection now reads: "The patent lapsed in 2019, when its maintenance fees were not paid, so the team can use this layout freely."
- **Source:** [Google Patents, US7238868B2](https://patents.google.com/patent/US7238868B2/en), already cited as `us7238868`.
  - Status: "Expired - Fee Related". The patent was granted 2007-07-03.
  - Legal events: the maintenance fee was not paid; the lapse notice is dated 2019-08-05, effective 2019-07-03.
  - This matches the USPTO rule. The 11.5-year fee was due by 2019-01-03, and the 6-month grace period ended 2019-07-03, which is 12 years after the grant.
- **Why 2019 and not 2024:** Google Patents also lists "expires 2024-01-14". That is the adjusted end of the full 20-year term, which the patent would have reached only if all its fees had been paid. Do not use it as the expiry date.
- The report builds with no errors and no undefined references, and is still 105 pages.

---

### 13. Low-resolution figures

**Rubric:** Report quality

**Problem:** these figures will look blurry in print:

| Figure | Size (px) | Note |
|---|---|---|
| `system_overview.png` | 624 × 280 | Placed at 95% of the text width, so the labels are hard to read |
| `fea_results.png` | 624 × 308 | |
| `concept1.png` to `concept4.png` | about 485–560 wide | |
| `A14_pcb3_schematic.png` | about 1430 wide | Full schematic (Fig. B12) |

**Suggested fix:**
- Re-export each figure at 2000 px wide or more, or as a vector PDF. `\includegraphics` accepts `.pdf` files.
- KiCad can plot the schematic straight to PDF.

**Status:** in progress. The schematic and the system block diagram are done. `fea_results.png` and `concept1.png` to `concept4.png` are still open.

**Resolution:**
- **Schematic (Fig. B12), done 2026-12-08.** The figure is now a vector PDF, `figures/A14_pcb3_schematic.pdf`, plotted from the board's saved KiCad file: `Motor-Control/Motor_Control_Design1/Solenoid_Driver_PCB3/Solenoid_Driver_PCB3.kicad_sch` (title block "Solenoid Driver PCB3 (Rev C, SMD)", rev C2, saved 2026-11-23).
  - Command: `kicad-cli sch export pdf --no-background-color --exclude-pdf-property-popups --exclude-pdf-hierarchical-links` (KiCad 10.0.8). It was run on a copy of the files, so nothing in `Motor_Control_Design1` changed.
  - [appendix_b_electrical.tex](DAVID_Final_Report/sections/appendix_b_electrical.tex) now includes the `.pdf` file instead of the `.png`. The old PNG is still in `figures/`.
  - The report builds with no errors and is still 103 pages. The figure stays on page 80 at the same size, because the PDF has the same A3 aspect ratio as the old PNG.
  - The figure is the saved schematic. `Solenoid_Driver_PCB3/.history/` holds a later KiCad autosave from 2026-11-24 that was never saved to the project. In it, some wires and junctions are moved, and the parts list is the same (202 references). The PCB, netlist, ERC and BOM all come from the saved file, so the saved file is the right source.
- **System block diagram (Fig. 8), done 2026-12-08.** Redrawn in TikZ as a vector figure: [figures/system_overview_diagram.tex](DAVID_Final_Report/figures/system_overview_diagram.tex), input from [03_1_system_overview.tex](DAVID_Final_Report/sections/03_1_system_overview.tex). It replaces the 624 × 280 px PNG; the old PNG is still in `figures/` but no longer used.
  - Same blocks, links and labels as the old image: MIDI file → strike planner → USB serial (ON/OFF/PING) → Nano → I²C → PCA9685 `0x40` to `0x45` → IRL540NS → JF-1039B (keys 1, 2, 16, 81, 82, 88 drawn) → push rod → key → hammer → string → microphone → basic-pitch → Python evaluation (with reference notes from the MIDI file) → feedback display → student → plays keys. The 24 V supply feeds the solenoids.
  - Two additions: tinted panels group the blocks into the four parts that the text lists under the figure (actuation, evaluation, feedback, the piano), and each PCA9685 box names its keys (1 to 16, 81 to 88).
  - It is scaled to the text width (about 0.95), so the box text prints at about 7 pt. The figure is taller than before (about 13 cm), and the report is still 107 pages.

---

### 14. Conclusions

**Rubric:** Conclusions (5%)

**Where:** [08_conclusions.tex](DAVID_Final_Report/sections/08_conclusions.tex)

**Problems:**
- Line 8 says the design meets the timing target "by design". Timing was **measured**: 175/175 strikes heard, largest error 33.3 ms.
- Lines 19–20 ("proud of being able to get a piano") and line 27 ("hopes") are informal and are not conclusions.
- Lines 22–25 (the paragraph on AI use) reflect on teamwork, not on the design.
- The section does not give the key results.

**Suggested fix:**
- Change "by design" for timing to "measured".
- Add the key numbers: 92.3% precision on the real piano, 33.3 ms worst playback error, and 1,840.74 CAD total cost.
- Move the AI paragraph to Section 7, or cut it.
- Cut or shorten the "proud" and "hopes" paragraphs.

**Status:** in progress.

**Resolution:**
- **AI paragraph: cut (2026-12-08).** The paragraph starting "The team used AI tools during the project…" was deleted from [08_conclusions.tex](DAVID_Final_Report/sections/08_conclusions.tex) at the team's request. It was not moved to Section 7, and no other section mentions AI. The report builds with no errors and is still 105 pages.
- **Still open:** "by design" for timing (line 8), the key numbers, and the "proud" (lines 19–20) and "hopes" (line 22) paragraphs.

---

### 15. Teamwork

**Rubric:** Teamwork (5%)

**Where:**
- [07_teamwork.tex:18-19](DAVID_Final_Report/sections/07_teamwork.tex#L18) ("at restaurants")
- [07_teamwork.tex:23-24](DAVID_Final_Report/sections/07_teamwork.tex#L23) ("voted together on each decision and then worked toward a consensus")
- [07_teamwork.tex:41](DAVID_Final_Report/sections/07_teamwork.tex#L41) ("in love")

**Problem:** the wording is informal. "Voted, then worked toward a consensus" reads as two different decision methods.

**Suggested fix:**
- Remove "at restaurants" and "in love". For example, "talked about it openly and directly".
- Say which decision method was actually used, and give one real decision as an example, such as dropping the camera for sensing.

**Resolution:**

---

### 16. King David line in the executive summary (optional)

**Where:** [frontmatter.tex:14-15](DAVID_Final_Report/sections/frontmatter.tex#L14)

**Problem:** the name origin is fine for the presentation, but it uses space in a one-page technical summary.

**Suggested fix:** move the line to the introduction, or cut it. This is the team's choice.

**Resolution:**

---

### 17. PCB3 cost contradiction: "20% less expensive" against the DigiKey quote

**Rubric:** Detailed design (30%), Supporting documents (10%)

**Status:** done (2026-12-08).

**Problem:**
- Section 3.3 and Appendix B.11 said PCB3 makes the electrical parts "about 20% less expensive" than modules: PCB3 at 64.43 CAD against modules at 79.23 CAD per 16 keys.
- That estimate (`3.3_pcb_vs_modules/calc.py`) used 100-piece prices for the board parts.
- The report's own DigiKey quote (BOM V3, Table C1) gives 82.26 CAD of board parts. With connectors and the PCB share, PCB3 comes to 97.26 CAD, so PCB3 is the **more** expensive option.

**Decision (team):** keep PCB3. It costs more, but it is more reliable and quicker to assemble than hand-wired modules, and the team values that over price.

**Resolution:**
- **New Section 3.3.3 "Driver Board Cost against Off-the-Shelf Modules"** in [03_3_electrical.tex](DAVID_Final_Report/sections/03_3_electrical.tex).
  - Cost: PCB3 costs 108.58 CAD per 16 keys against 80.11 CAD for modules. That is +28.47 CAD (+36%), about 171 CAD for six boards, or 9% of the 1,932.61 CAD project cost. (First version: 99.39, +19.28, +24%, 116 CAD, 6%, with a 10.00 CAD PCB estimate. See the PCB fabrication update below.)
  - Reliability: 160 of 206 hand-made wire ends removed per group (880 for the piano); locking JST connectors instead of screw terminals and Dupont pins; the channel order is fixed in copper. The text cites the bench incident from Section 9.
  - Assembly time: the 880 fewer wire ends, stated honestly. The 118 board parts still have to be soldered, once, on the bench.
  - Protection: gate pull-downs, the Zener clamp, the fuse, the TVS diode and the output-enable pull-up. The module's product sheet lists none of these.
  - Supplier: with Mouser board parts, the gap falls to 12.21 CAD (it was 3.02 CAD with the old PCB estimate).
- **Sentence removed** from Section 3.3.2: "It also made the electrical parts about 20% less expensive…". It now points to Section 3.3.3.
- **Appendix B.11 cost part rewritten** in [appendix_b_electrical.tex](DAVID_Final_Report/sections/appendix_b_electrical.tex): new totals, a note that the first estimate used 100-piece prices, and a new result. The old break-even module prices (1.07 and 2.42 CAD) were removed.
- **New Appendix C.3 and Table C5** in [appendix_c_bom.tex](DAVID_Final_Report/sections/appendix_c_bom.tex): an itemized side-by-side price table for 16 keys.
  - Module build: the PCA9685 board (11.30), the MOSFET modules (1.92) and the SR560 diodes (0.527) use the prices the team actually paid on Amazon.ca (Table C4). They are 63% of the module total.
  - The terminal strips, fuse holder, 22/18 AWG wire, Dupont ends and M3 standoffs use Amazon.ca listing prices from 2026-12-08. The ASIN of each listing is given.
  - PCB3: the DigiKey quote (82.26), plus the connector estimate (5.00), the PCB share (19.19, quote), wire and standoffs.
  - Left out of both builds: the parts that are the same in both, shipping (free for a six-group order) and labour.
  - Robustness: the modules stay less expensive even if their wire, strips, Dupont ends and standoffs were free (50.45 CAD). So the conclusion does not depend on the listing prices.
- **Build check:** the report builds with no errors and no undefined references, and is now 107 pages. Section 3.3.3 is on page 26, and Table C5 is on pages 92–93.

**Update, PCB fabrication quote (2026-12-08):** the team's fabrication quote for 10 four-layer boards is US$136.08, before shipping. This replaces the 100.00 CAD estimate.
- Converted at the report's 1.41 CAD/USD: 191.87 CAD for 10 boards, or 19.19 CAD a board. (13.61 a board is USD, not CAD.)
- **Changed numbers:**

  | Quantity | Old | New |
  |---|---|---|
  | Fabrication line (Table C0, Table 6.x remaining costs) | 100.00 | 191.87 |
  | Total expected remaining | 1,144.09 | 1,235.96 |
  | Total expected project cost | 1,840.74 | 1,932.61 |
  | Remaining budget | 359.26 | 267.39 |
  | Driver-board kit (parts + connectors + PCB share) | 97.26 | 106.45 |
  | One 30-key module | ~409 | ~428 |
  | PCB3 per 16 keys (Table C5) | 99.39 | 108.58 |
  | PCB3 minus modules | 19.28 (24%) | 28.47 (36%) |
  | Six boards / share of project cost | ~116 / 6% | ~171 / 9% |
  | Mouser case | 83.13 (+3.02) | 92.32 (+12.21) |

- **Files:** appendix_c_bom.tex (Table C0 row and totals, a USD-rate sentence in the intro, Table C5 and the text after it, "the PCB quote does not include shipping"); 06_project_management.tex (remaining-cost table and the module paragraph); 05_verification.tex (three "about 1,933 CAD"); frontmatter.tex (summary bullet); 03_3_electrical.tex (Section 3.3.3); appendix_b_electrical.tex (B.11).
- **Caution:** the quote is for the **PCB2** gerbers (221 × 104 mm). PCB3 rev C2 is 140.6 × 84 mm, about half the area, so the real PCB3 price is probably lower: 191.87 CAD is an upper bound. Re-quote with `Motor_Control_Design1/Solenoid_Driver_PCB3/order/rev_C2/Solenoid_Driver_PCB3_revC2_gerbers.zip` and swap the number if it differs. Shipping is not included.
- Build check after the update: no errors or undefined references, 107 pages.

**Notes for the team:**
- **Check the listing prices.** They come from search-result snapshots on 2026-12-08, so check them on the live pages if you want exact figures. The wire listing (B09BFFJRST) is solid-core. Stranded wire is better for Dupont crimps but costs about the same per metre.
- **Same total, two meanings (resolved by the PCB update).** Table 3.6's "97.26" is 82.26 parts + 15.00 shipping for a one-board order. Section 6 used to give the same 97.26 for parts + connectors + PCB share; with the PCB quote that kit is now 106.45, so the two no longer look alike.
- **Old estimate still on file.** `3.3_pcb_vs_modules/calc.py` and its PDF still show the old 18.7% saving. They back the FDP slide claim ("25% cheaper"), which the new numbers replace. They were not changed.

### 18. Arduino Nano Every label in Figure 15 (bench-test wiring)

**Status:** done (2026-12-08).

**Problem:** the one-line title "Arduino Nano Every" was wider than its box in the TikZ wiring diagram ([03_3_electrical.tex](DAVID_Final_Report/sections/03_3_electrical.tex)).

**Resolution:** the title is now two lines ("Arduino / Nano Every"). The box is 0.5 units taller (top at 4.85) so the title clears the border, and "(ATmega4809)" sits above the 5V pin label. All pins and wires are unchanged. Checked on the rendered page (page 28).

---

## Done

### R1. Reference and citation fixes (2026-12-08)

**Resolution:** the report now compiles with no undefined citations or references. A script check confirmed that every figure and table is called out in the text and that the bibliography is in first-citation order.

**Bibliography** ([references.tex](DAVID_Final_Report/sections/references.tex)):
- Rebuilt in IEEE first-citation order (35 entries).
- **Entries added:**
  - `bittner2022`: the basic-pitch ICASSP 2022 paper
  - `irl540ns`: Infineon/IR data sheet PD-95234
  - `ipc2221`: IPC-2221B
  - `nxpi2c`: NXP UM10204 I²C specification
- **Entries corrected:**
  - `askenfelt`: author, title and publication number
  - `conklin`: title
  - `masoudi2014`: volume, issue and article number
  - `us5585582`: inventor and date
  - `lrs350`: URL
- Added "Accessed: Dec. 8, 2026" to every web source.

**Citations added in the text:**
- [03_3_electrical.tex](DAVID_Final_Report/sections/03_3_electrical.tex): PCA9685, IRL540NS, the JF-1039B listing and the LRS-350
- [03_6_components.tex](DAVID_Final_Report/sections/03_6_components.tex): the part-number cells

**Missing call-outs added:**
- [appendix_b_electrical.tex](DAVID_Final_Report/sections/appendix_b_electrical.tex): text references for Figs. B5, B6, B8–B11, B11b and B13–B16, and for Table B7
- [appendix_a_mechanical.tex](DAVID_Final_Report/sections/appendix_a_mechanical.tex): a reference to the nomenclature table in A.8

**Text fix:** [02_alternatives.tex](DAVID_Final_Report/sections/02_alternatives.tex): the sensing-matrix sentence now cites the table and its total (8,500).
