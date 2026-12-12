# Why Does Bin Kwak's 154 km/h 4-Seam Fastball Get Hit Only After 'That Pitch'?

[한국어 README (Korean)](README.ko.md) · [Magazine Article (Korean Markdown)](KU_SDA_매거진_원고_곽빈볼배합시퀀싱.md) · [Web Preview (HTML)](KU_SDA_매거진_웹프리뷰.html) · [Print PDF (6 pages)](첨부자료_CMS/KU_SDA_매거진_곽빈볼배합시퀀싱.pdf)

> **KBO 3D Pitch Sequencing, 150ms Tunneling & Catcher Confounding Forensics (2026 Season)** — In 2026, Doosan Bears ace **Bin Kwak (`곽빈`)** led KBO starters in **ERA (`2.24`)**, **FIP (`2.68`)**, **WAR (`6.59`)**, and **K-BB% (`24.3%`)** across `161.0 IP`. Combining **221,606 tracked KBO regular-season pitches (`56,730 PA`)**, **2,664 3D tracked pitches by Kwak (`27 GS, 647 PA`)**, and starting catcher lineup logs, this study debunks the naive **"rookie catcher effect"** via confounding-controlled regression and uncovers a statistically significant **Markov pitch-sequencing trap (`Cutter → 4-Seam Fastball`)** validated league-wide across **56,661 sequential KBO fastballs** — along with a zero-velocity-cost **2027 Empirical-Bayes reallocation blueprint**.

![Bin Kwak on the mound for Doosan Bears](hero_대표사진_16x9.jpg)

---

## Key Findings

1. **Debunking the "Rookie Catcher Effect" via Time-Confounding Control (`p = 0.758`)**:
   - Contrary to fan assumptions that veteran **Eui-ji Yang (`양의지`)** guided Kwak's 2026 breakout, Yang started only **5 of Kwak's 27 starts** (`118 PA, .283 wOBA`), while rookie **Jun-ho Yun (`윤준호`)** caught **18 starts (`67%`, `432 PA, .235 wOBA`)** and Ki-yeon Kim caught **4 starts (`.318 wOBA`)**.
   - However, chronological auditing exposes severe **time confounding**: Yun caught **13 consecutive second-half starts (June 26–Oct 6)**, whereas all three catchers rotated in the first half (March 29–June 20). Restricting to the **same first-half window** erases the catcher gap completely (**Yang `.283` vs. Yun `.286`, Welch `p = 0.9555`**), and multivariate OLS controlling for second-half progression (`is_2H`), batter handedness, and venue shrinks the Yun-vs-Yang coefficient from `-0.048` to **`+0.019 (p = 0.758)`**.
   - The real breakthrough occurred *within* the Yun–Kwak battery from 1H to 2H: with identical fastball velocity (`153.65 → 153.96 km/h`), walk rate plummeted from **`12.2% → 4.2%` (Fisher `p = 0.0042`)**, and pitch-mix Shannon entropy climbed from **`1.974 → 2.110 bits`** as 4-seam usage dropped (`50.4% → 43.9%`) into a balanced 5-pitch distribution (`13–15%` each offspeed).

2. **19-Sequence Markov Run Value & 150ms 3D Tunneling Map**:
   - Computing 3D ball coordinates at the batter decision point (**`y = 23.8 ft`, ~150ms before plate arrival**) and home plate (`y = 1.417 ft`) across all `2,015` sequential pitches reveals Kwak's #1 hidden weapon: **`Cutter → Changeup` (`n = 46`, `RV/100 = -4.98` #1 of 19)**, which overlaps within **`23.1 cm`** at 150ms (tightest tunnel of all 19 pairs) before splitting opposite ways to **`49.3 cm`** at home plate (**`2.13x` Separation-to-Tunnel Ratio #1**; vs. LHB **`46.4%` Whiff, `43.2%` CSW, `-5.20` RV/100**).
   - Against RHB, **`Slider → 4-Seam` (`n = 127`, `RV/100 = -4.54` #2; vs. RHB `-5.38`, `17.9%` BIP Hit%, `0 HR`)** provides a `2.02x` tunnel-to-plate expansion with a `+16.0 km/h` speed jump.

3. **The Same `154 km/h` Fastball Collapses Only After a Cutter (`p = 0.0057`) — Validated Across 56,661 KBO Pitches**:
   - Across all five preceding pitch types, Kwak's 4-seam averages **`153.8–154.2 km/h`** (`< 0.4 km/h` spread). Yet its effectiveness diverges dramatically by the immediately preceding pitch:
     - **`Curveball → 4-Seam` (`n = 117`, `Δv = +30.7 km/h`)**: **`34.7%` Whiff%**, **`30.8%` CSW%**, `-2.32` RV/100 (vs. LHB `-6.22` RV/100, `12.5%` BIP Hit%).
     - **`Cutter → 4-Seam` (`n = 122`, `Δv = +6.4 km/h`)**: **Dead last (`#19/19`) at `+2.82` RV/100 (`+3.44` runs allowed)**, **`13.4%` Whiff%** (vs. `Curve → FF`, Fisher **`p = 0.0036`**), **`46.4%` BIP Hit%** (vs. all other `→ FF 25.2%`, Fisher **`p = 0.0370`**), and **`+5.84` RV/100 worse** than all other fastballs (10,000-run permutation **`p = 0.0057`**), including 2 HRs (one at `156 km/h`).
   - **League-Wide Timing-Priming Proof (`56,661` KBO sequential 4-seams)**: Across the entire 2026 KBO, `Cutter → 4-Seam` (`2,922 pitches`) has the **highest average velocity (`147.45 km/h`)** yet the **lowest Whiff% (`13.91%` vs. `Curve → FF 16.22%`, Fisher `p = 0.0493`)**. For Kwak specifically, throwing `Cutter → 4-Seam` below `3.15 ft` (`n = 77`) collapses Whiff% to **`8.0%`** (vs. `29.4%` above `3.15 ft`), and vs. LHB (`n = 96`) Whiff% sits at **`9.8%`**.

4. **2027 Counterfactual Reallocation Blueprint (Zero-Velocity-Cost Run Savings)**:
   - Even Kwak's dominant 2H battery (`13 GS, .215 wOBA`) still called **`56` pitches of `Cutter → 4-Seam`** (`122` full-season, tied for #1 post-cutter choice at `35.7%`, while #1 `Cutter → Changeup` was called just `13.5%`).
   - Reallocating **80% (`98 pitches`)** of `Cutter → 4-Seam` into `Cutter → Changeup` (`45%`), `Cutter → Cutter` (`30%`), and `Cutter → Curveball` (`25%`) saves **`2.94` runs/season (`ERA -0.16`, `2.24 → 2.08`)** under conservative **Empirical-Bayes Shrinkage (`N_0 = 100`)**, and **`6.05` runs/season (`ERA -0.34`, `2.24 → 1.90`)** under observed 2026 Run Values.

---

## Visualizations

| Figure | Description |
| :--- | :--- |
| ![Catcher Confounding & Battery Fingerprint](charts/fig1_catcher_confounding_timeline.png) | **Fig 1. Catcher Illusion vs. Time-Controlled Confounding & Pitch-Mix Fingerprints** — Naive `.235 vs .283` collapses to `.286 vs .283 (p=0.956)` in 1H; 2H Yun–Kwak battery locks in `BB% 4.2% (p=0.004)` and `2.11 bits` entropy. |
| ![19 Markov Sequences & 3D Tunneling](charts/fig2_markov_sequence_matrix_3d.png) | **Fig 2. 19-Sequence Markov RV/100 Ranking & 150ms 3D Tunneling Map** — `Cutter → Changeup` (`23.1 cm → 49.3 cm, 2.13x`, `-4.98`) leads all pairs; `Cutter → 4-Seam` ranks dead last (`+2.82`). |
| ![Same 154km/h Fastball Paradox](charts/fig3_same_fastball_paradox.png) | **Fig 3. The `154 km/h` Fastball Paradox & 56,661-Pitch KBO Cross-Validation** — Identical fastball drops from `34.7%` to `13.4%` Whiff% (`p=0.0036`); KBO-wide timing priming confirmed (`p=0.0493`). |
| ![2027 Counterfactual Reallocation Simulation](charts/fig4_2027_battery_prescription_sim.png) | **Fig 4. Post-Cutter Misallocation & 2027 Empirical-Bayes Run-Savings Simulation** — Shifting 98 pitches lowers projected ERA to `2.08` (conservative EB) / `1.90` (observed). |

---

## Repository Structure

```text
├── README.md                                        # English technical overview (this file)
├── README.ko.md                                     # Korean overview
├── compute_kwak_bin_sequencing_battery.py           # Full 221,606-pitch RV, 3D tunneling, OLS & EB simulation pipeline
├── generate_kwak_bin_sequencing_charts.py           # Publication-grade 4-figure generator (300 DPI PNG + SVG)
├── portfolio_demo.py                                # Zero-external-data standalone CLI verification script
├── KU_SDA_매거진_원고_곽빈볼배합시퀀싱.md               # Editorial feature article (Korean CMS Markdown)
├── KU_SDA_매거진_웹프리뷰.html                        # Responsive web preview HTML
├── hero_대표사진_16x9.jpg                            # 16:9 hero photo (Wikimedia Commons, CC BY-SA 3.0)
├── hero_대안1_잠실야구장_16x9.jpg                      # Alternate 16:9 Jamsil Stadium photo (CC)
├── charts/                                          # 4 figures in 300 DPI PNG and vector SVG
└── 첨부자료_CMS/
    ├── KU_SDA_매거진_곽빈볼배합시퀀싱.pdf              # 6-page print-ready PDF report
    ├── kwak_bin_sequencing_battery_summary.json     # Verified statistical test & simulation master JSON
    ├── csv1_catcher_confounding.csv                 # Battery splits & confounding breakdown
    ├── csv1b_game_by_game_battery.csv               # All 27 starts chronological log
    ├── csv2_markov_sequences_3d.csv                 # Full Markov 2-pitch sequences & 3D tunneling metrics
    ├── csv3_fastball_by_prev_pitch.csv              # Kwak Bin vs. KBO 56,661-pitch fastball sequence table
    └── csv4_after_cutter_and_2027_sim.csv           # Observed vs. Empirical-Bayes post-cutter values
```

---

## Quick Verification (Zero External Raw Data Required)

```bash
pip install -r requirements.txt
python3 portfolio_demo.py
```

`portfolio_demo.py` reads the exported CSVs and verified summary JSON directly from `첨부자료_CMS/` to reproduce every core table, statistical test, and 2027 counterfactual projection cleanly without requiring raw KBO `.parquet` archives.

---

## Author & License

* **Author**: Chang Min James Hui (`허창민`, KU-SDA — Korea University Sports Data Analytics)
* **License**: MIT License (see [LICENSE](LICENSE)). Hero photography credited to Wikimedia Commons contributors under CC BY-SA 3.0.
