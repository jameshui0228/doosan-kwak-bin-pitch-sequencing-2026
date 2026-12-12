#!/usr/bin/env python3
"""
Standalone verification & summary demo for the Bin Kwak (2026) Pitch Sequencing,
3D Tunneling & Catcher Confounding Forensics study.
Reads only exported CSVs and JSON under 첨부자료_CMS/ with zero external raw-data dependencies.
"""
from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
CMS_DIR = ROOT / "첨부자료_CMS"
SUMMARY_JSON = CMS_DIR / "kwak_bin_sequencing_battery_summary.json"


def main() -> None:
    s = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    df_c = pd.read_csv(CMS_DIR / "csv1_catcher_confounding.csv")
    df_seq = pd.read_csv(CMS_DIR / "csv2_markov_sequences_3d.csv")
    df_ff = pd.read_csv(CMS_DIR / "csv3_fastball_by_prev_pitch.csv")
    df_fc = pd.read_csv(CMS_DIR / "csv4_after_cutter_and_2027_sim.csv")

    print("=" * 84)
    print("BIN KWAK (2026) PITCH SEQUENCING, 3D TUNNELING & CATCHER CONFOUNDING — VERIFICATION")
    print("=" * 84)
    kb = s["kwak_bin_2026"]
    print(
        f"League Baseline: {s['league_2026_pitches']:,} pitches ({s['league_2026_PA']:,} PA, wOBA .{int(round(s['league_avg_woba']*1000)):03d}) | "
        f"Kwak Bin: {kb['games']} GS, {kb['IP']:.1f} IP, {kb['pitches']:,} pitches, ERA {kb['ERA']:.2f}, FIP {kb['FIP']:.2f}, WAR {kb['WAR']:.2f}"
    )
    print()

    print("[1] CATCHER CONFOUNDING CONTROL (NAIVE vs 1H SAME-WINDOW vs 2H BREAKOUT)")
    cols_c = ["group", "games", "PA", "wOBA", "RV100", "K_pct", "BB_pct", "Entropy_bits", "FF_pct", "FC_pct"]
    print(df_c[cols_c].to_string(index=False))
    ct = s["confounding_tests"]
    print(
        f"  -> 1H Yang vs Yun Welch p = {ct['1H_yang_vs_yun_p']:.4f} | "
        f"Controlled OLS Yun coef = {ct['ctrl_yun_vs_yang_woba_diff']:+.3f} (p = {ct['ctrl_yun_vs_yang_p']:.4f}) | "
        f"Yun 1H->2H BB% Fisher p = {ct['yun_1H_vs_2H_BB_p']:.4f}"
    )
    print()

    print("[2] TOP 5 & BOTTOM 3 MARKOV 2-PITCH SEQUENCES (n >= 35, WITH 150ms 3D TUNNELING)")
    s35 = df_seq[df_seq["n"] >= 35].sort_values("RV100")
    show_s = pd.concat([s35.head(5), s35.tail(3)])
    cols_s = ["pair", "n", "RV100", "Whiff_pct", "CSW_pct", "BIP_Hit_pct", "Tunnel_150ms_cm", "Plate_Sep_cm", "Sep_Tunnel_Ratio"]
    print(show_s[cols_s].to_string(index=False))
    print()

    print("[3] SAME 154 km/h 4-SEAM FASTBALL BY PRECEDING PITCH (KWAK BIN vs KBO 56,661 PITCHES)")
    cols_f = ["prev_pitch", "KB_n", "KB_velo", "KB_Whiff_pct", "KB_BIP_Hit_pct", "KB_RV100", "KBO_n", "KBO_velo", "KBO_Whiff_pct"]
    print(df_ff[cols_f].to_string(index=False))
    st = s["sequence_tests"]
    print(
        f"  -> Fisher Whiff Curve->FF vs Cutter->FF p = {st['kb_whiff_cb_vs_fc_p']:.4f} | "
        f"BIP Hit Cutter->FF vs Rest p = {st['kb_biphit_fc_vs_rest_p']:.4f} | "
        f"10k-Perm RV/100 p = {st['kb_rv100_fc_vs_rest_perm_p']:.4f} | "
        f"KBO League p = {st['kbo_league_cb_vs_fc_whiff_p']:.4f}"
    )
    print()

    print("[4] POST-CUTTER FOLLOW-UP & 2027 COUNTERFACTUAL REALLOCATION (80% = 98 PITCHES)")
    print(df_fc[["follow_up_after_cutter", "n_2026", "share_2026_pct", "obs_RV100", "EB_shrunk_RV100", "Whiff_pct"]].to_string(index=False))
    sim = s["sim_2027"]
    print(
        f"  -> Conservative Empirical-Bayes (N0=100): -{sim['eb_runs_saved']:.2f} runs/season (ERA -{sim['eb_era_drop']:.2f} -> {2.24 - sim['eb_era_drop']:.2f})"
    )
    print(
        f"  -> Observed 2026 Run Value Projection   : -{sim['obs_runs_saved']:.2f} runs/season (ERA -{sim['obs_era_drop']:.2f} -> {2.24 - sim['obs_era_drop']:.2f})"
    )
    print("=" * 84)


if __name__ == "__main__":
    main()
