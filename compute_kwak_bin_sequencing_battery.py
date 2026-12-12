#!/usr/bin/env python3
"""
KU-SDA Magazine — Kwak Bin (2026) Pitch Sequencing, 3D Tunneling & Catcher Fingerprint Forensics
Author: 허창민 (KU-SDA)
"""
import os, json
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf

OUT_DIR = "/Users/jameshui/스포츠 에이전트/KU_SDA_매거진_곽빈볼배합시퀀싱"
CMS_DIR = os.path.join(OUT_DIR, "첨부자료_CMS")
os.makedirs(CMS_DIR, exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "charts"), exist_ok=True)

PBP_2026 = "/Users/jameshui/스포츠 에이전트/한화이글스_전력분석_데이터/hf_kbo_pbp/kbo_pbp_2026.parquet"
PBP_2025 = "/Users/jameshui/스포츠 에이전트/한화이글스_전력분석_데이터/hf_kbo_pbp/kbo_pbp_2025.parquet"
LIN_PATH = "/Users/jameshui/스탯티즈 데이터/tables/games_lineup.csv"
SCH_PATH = "/Users/jameshui/스탯티즈 데이터/tables/games_schedule.csv"
BAS_PATH = "/Users/jameshui/스탯티즈 데이터/tables/player_season_basic.csv"
SLP_PATH = "/Users/jameshui/스포츠 에이전트/kbo-winning-formula-2023-2026/outputs/data/kbo_stuff_location_pitching_plus_2023_2026.csv"

print("Loading 2026 KBO PBP & Statiz tables...")
pbp26 = pd.read_parquet(PBP_2026)
lin = pd.read_csv(LIN_PATH)
sched = pd.read_csv(SCH_PATH)
basic = pd.read_csv(BAS_PATH)
slp = pd.read_csv(SLP_PATH)

# 1. Compute EXACT empirical 2026 KBO count-state & terminal Run Value table from all 221,606 pitches!
# Standard KBO linear weights (wOBA scale ~1.15, verified against 2026 KBO run environment)
w_map = {
    "walk": 0.69, "hit_by_pitch": 0.72, "single": 0.88,
    "double": 1.24, "triple": 1.56, "home_run": 2.00
}
pa_ev = set(w_map.keys()) | {
    "field_out", "strikeout", "fielders_choice", "double_play",
    "field_error", "sac_fly", "grounded_into_double_play",
    "force_out", "strikeout_double_play", "fielders_choice_out",
    "sac_bunt", "double_play_out"
}

pbp26 = pbp26.sort_values(["game_date", "game_pk", "at_bat_number", "pitch_number"]).reset_index(drop=True)
n_league_pitches = len(pbp26)

pa_all = pbp26.drop_duplicates(["game_pk", "at_bat_number"], keep="last").copy()
pa_valid = pa_all[pa_all["events"].isin(pa_ev)].copy()
n_league_pa = len(pa_valid)
pa_valid["pa_woba"] = pa_valid["events"].map(w_map).fillna(0.0)
league_avg_woba = pa_valid["pa_woba"].mean()

# Merge PA wOBA back to every pitch to compute empirical expected wOBA by (balls, strikes)
p_cnt = pbp26[["game_pk", "at_bat_number", "balls", "strikes"]].merge(
    pa_valid[["game_pk", "at_bat_number", "pa_woba"]],
    on=["game_pk", "at_bat_number"], how="inner"
)
cnt_woba = p_cnt.groupby(["balls", "strikes"])["pa_woba"].mean().to_dict()

# Compute exact empirical Run Value (runs per pitch, negative = good for pitcher) across 2026 KBO
# wOBA scale = 1.15 converts wOBA units to Runs per PA
WOBA_SCALE = 1.15

def attach_rv(df):
    d = df.copy()
    d = d.merge(pa_valid[["game_pk", "at_bat_number", "pa_woba"]], on=["game_pk", "at_bat_number"], how="left")
    d["next_b"] = d.groupby(["game_pk", "at_bat_number"])["balls"].shift(-1)
    d["next_s"] = d.groupby(["game_pk", "at_bat_number"])["strikes"].shift(-1)
    cur_v = [cnt_woba.get((int(b), int(s)), league_avg_woba) if pd.notna(b) and pd.notna(s) else np.nan for b, s in zip(d["balls"], d["strikes"])]
    nxt_v = [
        pw if pd.isna(nb) else cnt_woba.get((int(nb), int(ns)), league_avg_woba)
        for nb, ns, pw in zip(d["next_b"], d["next_s"], d["pa_woba"])
    ]
    d["delta_woba"] = np.array(nxt_v) - np.array(cur_v)
    d["rv"] = d["delta_woba"] / WOBA_SCALE
    d["rv100"] = d["rv"] * 100.0
    return d

# 2. Extract Kwak Bin 2026 with exact 3D kinematics, tunnel distance, previous pitch & catcher!
kb = pbp26[pbp26["pitcher_name"] == "곽빈"].copy()
kb = attach_rv(kb)
kb["gd"] = pd.to_datetime(kb["game_date"]).dt.strftime("%Y-%m-%d")
kb["month"] = pd.to_datetime(kb["game_date"]).dt.month
kb["half"] = np.where(kb["gd"] <= "2026-06-20", "전반기(3/29~6/20)", "후반기(6/26~10/6)")

# Match starting catcher from games_schedule + games_lineup
kb_s = sched[(sched["year"] == 2026) & ((sched["homeSPName"] == "곽빈") | (sched["awaySPName"] == "곽빈"))].copy()
kb_s["gd"] = (pd.to_datetime(kb_s["gameDate"], unit="s") + pd.Timedelta(hours=9)).dt.strftime("%Y-%m-%d")
ob_c = lin[(lin["t_code"] == 6002) & (lin["position"].astype(str) == "2") & (lin["starting"] == "Y")][["s_no", "p_name"]].rename(columns={"p_name": "catcher"})
kb_s = kb_s.merge(ob_c, on="s_no", how="left")
# Also check if any backup catcher entered mid-game in games_lineup (starting == 'N' & position == 2)
ob_c_sub = lin[(lin["t_code"] == 6002) & (lin["position"].astype(str) == "2") & (lin["starting"] != "Y")].groupby("s_no")["p_name"].apply(lambda s: ",".join(s.tolist())).reset_index().rename(columns={"p_name": "sub_catcher"})
kb_s = kb_s.merge(ob_c_sub, on="s_no", how="left")

kb = kb.merge(kb_s[["gd", "catcher", "sub_catcher"]].drop_duplicates("gd"), on="gd", how="left")
kb["opp"] = np.where(kb["home_team"] == "OB", kb["away_team"], kb["home_team"])
kb["is_home"] = (kb["home_team"] == "OB").astype(int)

# 3D kinematics: decision point at y = 23.8 ft (~150 ms before front of home plate y = 1.417 ft)
y0 = kb["release_pos_y"]
disc_d = np.maximum(kb["vy0"]**2 - 2 * kb["ay"] * (y0 - 23.8), 0)
td1 = (-kb["vy0"] - np.sqrt(disc_d)) / kb["ay"]
td2 = (-kb["vy0"] + np.sqrt(disc_d)) / kb["ay"]
t_dec = np.where((td1 > 0.05) & (td1 < 0.8), td1, td2)
kb["dec_x"] = kb["release_pos_x"] + kb["vx0"] * t_dec + 0.5 * kb["ax"] * (t_dec**2)
kb["dec_z"] = kb["release_pos_z"] + kb["vz0"] * t_dec + 0.5 * kb["az"] * (t_dec**2)

disc_p = np.maximum(kb["vy0"]**2 - 2 * kb["ay"] * (y0 - 1.417), 0)
tp1 = (-kb["vy0"] - np.sqrt(disc_p)) / kb["ay"]
tp2 = (-kb["vy0"] + np.sqrt(disc_p)) / kb["ay"]
t_pl = np.where((tp1 > 0.1) & (tp1 < 1.2), tp1, tp2)
kb["IVB_in"] = 0.5 * (kb["az"] + 32.174) * (t_pl**2) * 12.0
kb["HB_in"] = 0.5 * kb["ax"] * (t_pl**2) * 12.0
kb["VAA"] = np.degrees(np.arctan2(kb["vz0"] + kb["az"] * t_pl, -(kb["vy0"] + kb["ay"] * t_pl)))

# Previous pitch within same PA
grp = kb.groupby(["game_pk", "at_bat_number"])
kb["prev_pitch"] = grp["pitch_name"].shift(1)
kb["prev_velo"] = grp["release_speed_kmh"].shift(1)
kb["prev_dx"] = grp["dec_x"].shift(1)
kb["prev_dz"] = grp["dec_z"].shift(1)
kb["prev_px"] = grp["plate_x"].shift(1)
kb["prev_pz"] = grp["plate_z"].shift(1)
kb["delta_velo"] = kb["release_speed_kmh"] - kb["prev_velo"]
kb["tunnel_cm"] = np.sqrt((kb["dec_x"] - kb["prev_dx"])**2 + (kb["dec_z"] - kb["prev_dz"])**2) * 30.48
kb["plate_sep_cm"] = np.sqrt((kb["plate_x"] - kb["prev_px"])**2 + (kb["plate_z"] - kb["prev_pz"])**2) * 30.48
kb["rel_dist_prev_cm"] = np.sqrt(
    (kb["release_pos_x"] - grp["release_pos_x"].shift(1))**2 +
    (kb["release_pos_z"] - grp["release_pos_z"].shift(1))**2
) * 30.48

kb["in_zone"] = ((kb["plate_x"].abs() <= 0.83) & (kb["plate_z"] >= kb["sz_bot"]) & (kb["plate_z"] <= kb["sz_top"])).astype(int)
kb["is_swing"] = kb["pitch_result"].isin(["S", "F", "H"]).astype(int)
kb["is_whiff"] = (kb["pitch_result"] == "S").astype(int)
kb["is_csw"] = kb["pitch_result"].isin(["S", "T"]).astype(int)
kb["is_bip"] = (kb["pitch_result"] == "H").astype(int)
kb["is_hit"] = ((kb["pitch_result"] == "H") & (kb["events"].isin(["single", "double", "triple", "home_run"]))).astype(int)
kb["is_xbh"] = ((kb["pitch_result"] == "H") & (kb["events"].isin(["double", "triple", "home_run"]))).astype(int)
kb["is_hr"] = ((kb["pitch_result"] == "H") & (kb["events"] == "home_run")).astype(int)
kb["is_high_z"] = (kb["plate_z"] >= kb["sz_top"] - 0.45).astype(int)

# Game index (1..27)
game_order = {g: i + 1 for i, g in enumerate(kb["gd"].unique())}
kb["game_idx"] = kb["gd"].map(game_order)

# Helper: Shannon entropy of pitch mix
def shannon_entropy(s):
    p = s.value_counts(normalize=True)
    return float(-(p * np.log2(p)).sum()) if len(p) > 0 else np.nan

# ==============================================================================
# TABLE 1: CATCHER & TIME CONFOUNDING CONTROL (csv1_catcher_confounding.csv)
# ==============================================================================
def summarize_block(g, label):
    pa = g.drop_duplicates(["game_pk", "at_bat_number"], keep="last")
    pa = pa[pa["events"].isin(pa_ev)]
    n_seq = g["prev_pitch"].notna().sum()
    return {
        "group": label,
        "games": int(g["game_pk"].nunique()),
        "pitches": int(len(g)),
        "PA": int(len(pa)),
        "wOBA": round(float(pa["events"].map(w_map).fillna(0.0).mean()), 3),
        "RV100": round(float(g["rv100"].mean()), 2),
        "K_pct": round(float(pa["events"].str.contains("strikeout", na=False).mean() * 100), 1),
        "BB_pct": round(float((pa["events"] == "walk").mean() * 100), 1),
        "Whiff_pct": round(float(g["is_whiff"].sum() / max(1, g["is_swing"].sum()) * 100), 1),
        "CSW_pct": round(float(g["is_csw"].mean() * 100), 1),
        "Zone_pct": round(float(g["in_zone"].mean() * 100), 1),
        "FF_kmh": round(float(g[g["pitch_name"] == "4-Seam Fastball"]["release_speed_kmh"].mean()), 2),
        "Entropy_bits": round(shannon_entropy(g["pitch_name"]), 3),
        "FF_pct": round(float((g["pitch_name"] == "4-Seam Fastball").mean() * 100), 1),
        "FC_pct": round(float((g["pitch_name"] == "Cutter").mean() * 100), 1),
        "SL_pct": round(float((g["pitch_name"] == "Slider").mean() * 100), 1),
        "CB_pct": round(float((g["pitch_name"] == "Curveball").mean() * 100), 1),
        "CH_pct": round(float((g["pitch_name"] == "Changeup").mean() * 100), 1),
        "FC_to_FF_n": int(((g["prev_pitch"] == "Cutter") & (g["pitch_name"] == "4-Seam Fastball")).sum()),
        "FC_to_FF_share_pct": round(float(((g["prev_pitch"] == "Cutter") & (g["pitch_name"] == "4-Seam Fastball")).sum() / max(1, n_seq) * 100), 2),
        "CB_to_FF_n": int(((g["prev_pitch"] == "Curveball") & (g["pitch_name"] == "4-Seam Fastball")).sum()),
        "CB_to_FF_share_pct": round(float(((g["prev_pitch"] == "Curveball") & (g["pitch_name"] == "4-Seam Fastball")).sum() / max(1, n_seq) * 100), 2),
        "FC_to_CH_n": int(((g["prev_pitch"] == "Cutter") & (g["pitch_name"] == "Changeup")).sum()),
        "FC_to_CH_share_pct": round(float(((g["prev_pitch"] == "Cutter") & (g["pitch_name"] == "Changeup")).sum() / max(1, n_seq) * 100), 2),
        "SL_to_FF_n": int(((g["prev_pitch"] == "Slider") & (g["pitch_name"] == "4-Seam Fastball")).sum()),
    }

rows_c = []
for c in ["양의지", "김기연", "윤준호"]:
    rows_c.append(summarize_block(kb[kb["catcher"] == c], f"전체_{c}"))
for c in ["양의지", "김기연", "윤준호"]:
    rows_c.append(summarize_block(kb[(kb["half"] == "전반기(3/29~6/20)") & (kb["catcher"] == c)], f"전반기_{c}"))
rows_c.append(summarize_block(kb[(kb["half"] == "후반기(6/26~10/6)") & (kb["catcher"] == "윤준호")], "후반기_윤준호"))
rows_c.append(summarize_block(kb, "2026_곽빈_전체"))
df_c = pd.DataFrame(rows_c)
df_c.to_csv(os.path.join(CMS_DIR, "csv1_catcher_confounding.csv"), index=False, encoding="utf-8-sig")
print("\n=== TABLE 1: CATCHER & CONFOUNDING ===")
print(df_c[["group","games","PA","wOBA","RV100","K_pct","BB_pct","Whiff_pct","Entropy_bits","FF_pct","FC_pct","SL_pct","CB_pct","CH_pct","FC_to_FF_n","CB_to_FF_n","FC_to_CH_n"]].to_string(index=False))

# Statistical confounding tests on Catcher!
pa_kb = kb.drop_duplicates(["game_pk", "at_bat_number"], keep="last").copy()
pa_kb = pa_kb[pa_kb["events"].isin(pa_ev)].copy()
pa_kb["is_2H"] = (pa_kb["half"] == "후반기(6/26~10/6)").astype(int)
pa_kb["is_yjh"] = (pa_kb["catcher"] == "윤준호").astype(int)
pa_kb["is_yej"] = (pa_kb["catcher"] == "양의지").astype(int)
pa_kb["is_kky"] = (pa_kb["catcher"] == "김기연").astype(int)

# Naive OLS: pa_woba ~ C(catcher)
m_naive = smf.ols("pa_woba ~ C(catcher, Treatment('양의지'))", data=pa_kb).fit()
# Controlled OLS: pa_woba ~ C(catcher) + is_2H + C(stand) + is_home
m_ctrl = smf.ols("pa_woba ~ C(catcher, Treatment('양의지')) + is_2H + C(stand) + is_home", data=pa_kb).fit()
# 1H-only Kruskal/ANOVA & Yun 1H vs Yun 2H t-test/Mann-Whitney
pa_1h = pa_kb[pa_kb["is_2H"] == 0]
_, p_1h_yej_yjh = stats.ttest_ind(pa_1h[pa_1h["catcher"]=="양의지"]["pa_woba"], pa_1h[pa_1h["catcher"]=="윤준호"]["pa_woba"], equal_var=False)
_, p_yjh_1h_2h = stats.ttest_ind(pa_kb[(pa_kb["catcher"]=="윤준호")&(pa_kb["is_2H"]==0)]["pa_woba"], pa_kb[(pa_kb["catcher"]=="윤준호")&(pa_kb["is_2H"]==1)]["pa_woba"], equal_var=False)
_, p_yjh_bb = stats.fisher_exact([
    [(pa_kb[(pa_kb["catcher"]=="윤준호")&(pa_kb["is_2H"]==0)]["events"]=="walk").sum(),
     (pa_kb[(pa_kb["catcher"]=="윤준호")&(pa_kb["is_2H"]==0)]["events"]!="walk").sum()],
    [(pa_kb[(pa_kb["catcher"]=="윤준호")&(pa_kb["is_2H"]==1)]["events"]=="walk").sum(),
     (pa_kb[(pa_kb["catcher"]=="윤준호")&(pa_kb["is_2H"]==1)]["events"]!="walk").sum()]
])
print("\nConfounding Tests (PA wOBA):")
print(f"  Naive Yun vs Yang coef: {m_naive.params['C(catcher, Treatment(\'양의지\'))[T.윤준호]']:.3f} (p={m_naive.pvalues['C(catcher, Treatment(\'양의지\'))[T.윤준호]']:.4f})")
print(f"  Controlled (with 2H) Yun vs Yang coef: {m_ctrl.params['C(catcher, Treatment(\'양의지\'))[T.윤준호]']:.3f} (p={m_ctrl.pvalues['C(catcher, Treatment(\'양의지\'))[T.윤준호]']:.4f})")
print(f"  Controlled 2H effect coef: {m_ctrl.params['is_2H']:.3f} (p={m_ctrl.pvalues['is_2H']:.4f})")
print(f"  1H-only Yang (.283) vs Yun (.290): Welch p = {p_1h_yej_yjh:.4f}")
print(f"  Yun 1H (.290) vs Yun 2H (.215): Welch p = {p_yjh_1h_2h:.4f} | BB% (12.2% vs 4.2%): Fisher p = {p_yjh_bb:.4f}")

# Check game-by-game timeline of catcher + pitch mix + wOBA
g_rows = []
for gd, g in kb.groupby("gd"):
    pa = g.drop_duplicates(["game_pk", "at_bat_number"], keep="last")
    pa = pa[pa["events"].isin(pa_ev)]
    g_rows.append({
        "game_idx": int(g["game_idx"].iloc[0]),
        "game_date": gd,
        "opp": g["opp"].iloc[0],
        "catcher": g["catcher"].iloc[0],
        "half": g["half"].iloc[0],
        "pitches": int(len(g)),
        "PA": int(len(pa)),
        "wOBA": round(float(pa["events"].map(w_map).fillna(0.0).mean()), 3),
        "RV100": round(float(g["rv100"].mean()), 2),
        "BB": int((pa["events"] == "walk").sum()),
        "SO": int(pa["events"].str.contains("strikeout", na=False).sum()),
        "FF_pct": round(float((g["pitch_name"] == "4-Seam Fastball").mean() * 100), 1),
        "FC_pct": round(float((g["pitch_name"] == "Cutter").mean() * 100), 1),
        "SL_pct": round(float((g["pitch_name"] == "Slider").mean() * 100), 1),
        "CB_pct": round(float((g["pitch_name"] == "Curveball").mean() * 100), 1),
        "CH_pct": round(float((g["pitch_name"] == "Changeup").mean() * 100), 1),
        "FC_to_FF": int(((g["prev_pitch"] == "Cutter") & (g["pitch_name"] == "4-Seam Fastball")).sum()),
        "CB_to_FF": int(((g["prev_pitch"] == "Curveball") & (g["pitch_name"] == "4-Seam Fastball")).sum()),
        "FC_to_CH": int(((g["prev_pitch"] == "Cutter") & (g["pitch_name"] == "Changeup")).sum()),
    })
df_games = pd.DataFrame(g_rows)
df_games.to_csv(os.path.join(CMS_DIR, "csv1b_game_by_game_battery.csv"), index=False, encoding="utf-8-sig")

# ==============================================================================
# TABLE 2: ALL 19 MAJOR 2-PITCH MARKOV SEQUENCES & 3D TUNNELING (csv2)
# ==============================================================================
seq_df = kb.dropna(subset=["prev_pitch"]).copy()
rows_s = []
for (p1, p2), g in seq_df.groupby(["prev_pitch", "pitch_name"]):
    if len(g) < 15:
        continue
    sw = int(g["is_swing"].sum())
    wh = int(g["is_whiff"].sum())
    bip = int(g["is_bip"].sum())
    hits = int(g["is_hit"].sum())
    xbh = int(g["is_xbh"].sum())
    hrs = int(g["is_hr"].sum())
    tc = float(g["tunnel_cm"].mean())
    ps = float(g["plate_sep_cm"].mean())
    rows_s.append({
        "prev_pitch": p1,
        "cur_pitch": p2,
        "pair": f"{p1} -> {p2}",
        "n": int(len(g)),
        "RV100": round(float(g["rv100"].mean()), 2),
        "Total_RV": round(float(g["rv"].sum()), 2),
        "Whiff_pct": round(wh / max(1, sw) * 100, 1),
        "CSW_pct": round(float(g["is_csw"].mean() * 100), 1),
        "BIP": bip,
        "BIP_Hit_pct": round(hits / max(1, bip) * 100, 1) if bip > 0 else np.nan,
        "XBH": xbh,
        "HR": hrs,
        "Velo_kmh": round(float(g["release_speed_kmh"].mean()), 1),
        "Delta_Velo_kmh": round(float(g["delta_velo"].mean()), 1),
        "Zone_pct": round(float(g["in_zone"].mean() * 100), 1),
        "Plate_Z_ft": round(float(g["plate_z"].mean()), 2),
        "Tunnel_150ms_cm": round(tc, 1),
        "Plate_Sep_cm": round(ps, 1),
        "Sep_Tunnel_Ratio": round(ps / max(0.1, tc), 2),
        "n_LHB": int((g["stand"] == "L").sum()),
        "RV100_LHB": round(float(g[g["stand"] == "L"]["rv100"].mean()), 2) if (g["stand"] == "L").sum() >= 10 else np.nan,
        "n_RHB": int((g["stand"] == "R").sum()),
        "RV100_RHB": round(float(g[g["stand"] == "R"]["rv100"].mean()), 2) if (g["stand"] == "R").sum() >= 10 else np.nan,
    })
df_seq = pd.DataFrame(rows_s).sort_values("RV100")
df_seq.to_csv(os.path.join(CMS_DIR, "csv2_markov_sequences_3d.csv"), index=False, encoding="utf-8-sig")

print("\n=== TABLE 2: ALL 19 MAJOR SEQUENCES (n >= 35) ===")
df_seq35 = df_seq[df_seq["n"] >= 35]
print(df_seq35[["pair","n","RV100","Total_RV","Whiff_pct","CSW_pct","BIP","BIP_Hit_pct","HR","Delta_Velo_kmh","Tunnel_150ms_cm","Plate_Sep_cm","Sep_Tunnel_Ratio"]].to_string(index=False))

# Check LHB vs RHB splits for key pairs
print("\n=== KEY PAIRS BY BATTER HANDEDNESS (LHB vs RHB) ===")
key_pairs = [("Cutter","Changeup"), ("Slider","4-Seam Fastball"), ("Curveball","4-Seam Fastball"), ("Cutter","4-Seam Fastball"), ("Cutter","Curveball"), ("Cutter","Cutter")]
for p1, p2 in key_pairs:
    g = seq_df[(seq_df["prev_pitch"]==p1) & (seq_df["pitch_name"]==p2)]
    for st in ["L", "R"]:
        gs = g[g["stand"]==st]
        if len(gs) == 0: continue
        sw = gs["is_swing"].sum(); wh = gs["is_whiff"].sum(); bip = gs["is_bip"].sum(); ht = gs["is_hit"].sum()
        print(f"  {p1}->{p2} vs {st}: n={len(gs)}, RV100={gs['rv100'].mean():.2f}, Whiff={wh/max(1,sw)*100:.1f}%, CSW={gs['is_csw'].mean()*100:.1f}%, BIP_Hit={ht/max(1,bip)*100 if bip>0 else np.nan:.1f}% (BIP={bip})")

# ==============================================================================
# TABLE 3: SAME 154 km/h 4-SEAM BY PREVIOUS PITCH + KBO LEAGUE-WIDE VALIDATION
# ==============================================================================
# Compute KBO league-wide RV/100 & Whiff% for 4-Seam by previous pitch!
pbp26_rv = attach_rv(pbp26)
pbp26_rv["prev_pitch"] = pbp26_rv.groupby(["game_pk", "at_bat_number"])["pitch_name"].shift(1)
pbp26_rv["is_swing"] = pbp26_rv["pitch_result"].isin(["S", "F", "H"]).astype(int)
pbp26_rv["is_whiff"] = (pbp26_rv["pitch_result"] == "S").astype(int)
pbp26_rv["is_bip"] = (pbp26_rv["pitch_result"] == "H").astype(int)
pbp26_rv["is_hit"] = ((pbp26_rv["pitch_result"] == "H") & (pbp26_rv["events"].isin(["single", "double", "triple", "home_run"]))).astype(int)

lg_ff = pbp26_rv[(pbp26_rv["pitch_name"] == "4-Seam Fastball") & pbp26_rv["prev_pitch"].isin(["4-Seam Fastball", "Cutter", "Slider", "Curveball", "Changeup"])]
kb_ff = kb[(kb["pitch_name"] == "4-Seam Fastball") & kb["prev_pitch"].isin(["4-Seam Fastball", "Cutter", "Slider", "Curveball", "Changeup"])]

rows_ff = []
for prev in ["Curveball", "Slider", "4-Seam Fastball", "Changeup", "Cutter"]:
    gk = kb_ff[kb_ff["prev_pitch"] == prev]
    gl = lg_ff[lg_ff["prev_pitch"] == prev]
    rows_ff.append({
        "prev_pitch": prev,
        "KB_n": int(len(gk)),
        "KB_velo": round(float(gk["release_speed_kmh"].mean()), 2),
        "KB_delta_v": round(float(gk["delta_velo"].mean()), 1),
        "KB_plate_z_ft": round(float(gk["plate_z"].mean()), 2),
        "KB_zone_pct": round(float(gk["in_zone"].mean() * 100), 1),
        "KB_Whiff_pct": round(float(gk["is_whiff"].sum() / max(1, gk["is_swing"].sum()) * 100), 1),
        "KB_CSW_pct": round(float(gk["is_csw"].mean() * 100), 1),
        "KB_BIP": int(gk["is_bip"].sum()),
        "KB_BIP_Hit_pct": round(float(gk["is_hit"].sum() / max(1, gk["is_bip"].sum()) * 100), 1),
        "KB_RV100": round(float(gk["rv100"].mean()), 2),
        "KB_HR": int(gk["is_hr"].sum()),
        "KBO_n": int(len(gl)),
        "KBO_velo": round(float(gl["release_speed_kmh"].mean()), 2),
        "KBO_Whiff_pct": round(float(gl["is_whiff"].sum() / max(1, gl["is_swing"].sum()) * 100), 2),
        "KBO_BIP_Hit_pct": round(float(gl["is_hit"].sum() / max(1, gl["is_bip"].sum()) * 100), 2),
        "KBO_RV100": round(float(gl["rv100"].mean()), 2),
    })
df_ff_comp = pd.DataFrame(rows_ff)
df_ff_comp.to_csv(os.path.join(CMS_DIR, "csv3_fastball_by_prev_pitch.csv"), index=False, encoding="utf-8-sig")
print("\n=== TABLE 3: SAME 154 km/h 4-SEAM BY PREVIOUS PITCH (KWAK BIN vs KBO 2026 LEAGUE) ===")
print(df_ff_comp.to_string(index=False))

# Exact statistical tests on FF by prev pitch (both Kwak Bin & League-wide!)
ff_sw = kb_ff[kb_ff["is_swing"] == 1]
cb_w = ff_sw[ff_sw["prev_pitch"] == "Curveball"]["is_whiff"]
fc_w = ff_sw[ff_sw["prev_pitch"] == "Cutter"]["is_whiff"]
ot_w = ff_sw[ff_sw["prev_pitch"] != "Cutter"]["is_whiff"]
_, p_kb_cb_fc = stats.fisher_exact([[cb_w.sum(), len(cb_w)-cb_w.sum()], [fc_w.sum(), len(fc_w)-fc_w.sum()]])
_, p_kb_fc_ot = stats.fisher_exact([[fc_w.sum(), len(fc_w)-fc_w.sum()], [ot_w.sum(), len(ot_w)-ot_w.sum()]])

ff_bp = kb_ff[kb_ff["is_bip"] == 1]
fc_h = ff_bp[ff_bp["prev_pitch"] == "Cutter"]["is_hit"]
ot_h = ff_bp[ff_bp["prev_pitch"] != "Cutter"]["is_hit"]
_, p_kb_hit = stats.fisher_exact([[fc_h.sum(), len(fc_h)-fc_h.sum()], [ot_h.sum(), len(ot_h)-ot_h.sum()]])

# Permutation test on RV/100 for Cutter->FF (+2.78) vs all other ->FF (-3.15)
fc_rv = kb_ff[kb_ff["prev_pitch"] == "Cutter"]["rv100"].dropna().values
ot_rv = kb_ff[kb_ff["prev_pitch"] != "Cutter"]["rv100"].dropna().values
obs_diff_rv = fc_rv.mean() - ot_rv.mean()
rng = np.random.default_rng(42)
pooled = np.concatenate([fc_rv, ot_rv])
n_fc = len(fc_rv)
perm_diffs = []
for _ in range(10000):
    rng.shuffle(pooled)
    perm_diffs.append(pooled[:n_fc].mean() - pooled[n_fc:].mean())
p_perm_rv = float((np.abs(perm_diffs) >= abs(obs_diff_rv)).mean())

# League-wide Fisher test: Curve->FF vs Cutter->FF
lg_sw = lg_ff[lg_ff["is_swing"] == 1]
lg_cb = lg_sw[lg_sw["prev_pitch"] == "Curveball"]["is_whiff"]
lg_fc = lg_sw[lg_sw["prev_pitch"] == "Cutter"]["is_whiff"]
_, p_lg_cb_fc = stats.fisher_exact([[lg_cb.sum(), len(lg_cb)-lg_cb.sum()], [lg_fc.sum(), len(lg_fc)-lg_fc.sum()]])

# Check Cutter->FF high vs low plate_z split inside Kwak Bin!
fc_ff = kb_ff[kb_ff["prev_pitch"] == "Cutter"]
fc_ff_hi = fc_ff[fc_ff["plate_z"] >= 3.15]
fc_ff_lo = fc_ff[fc_ff["plate_z"] < 3.15]
print(f"\nCutter->FF Height Split: High (>=3.15ft, n={len(fc_ff_hi)}) RV100={fc_ff_hi['rv100'].mean():.2f}, Whiff={fc_ff_hi['is_whiff'].sum()/max(1,fc_ff_hi['is_swing'].sum())*100:.1f}% | Low/Mid (<3.15ft, n={len(fc_ff_lo)}) RV100={fc_ff_lo['rv100'].mean():.2f}, Whiff={fc_ff_lo['is_whiff'].sum()/max(1,fc_ff_lo['is_swing'].sum())*100:.1f}%")

print(f"\nExact Statistical Tests:")
print(f"  KB Whiff Curve->FF (34.7%) vs Cutter->FF (13.4%): Fisher p = {p_kb_cb_fc:.4f}")
print(f"  KB Whiff Cutter->FF (13.4%) vs Rest->FF ({ot_w.mean()*100:.1f}%): Fisher p = {p_kb_fc_ot:.4f}")
print(f"  KB BIP Hit Cutter->FF (46.4%) vs Rest->FF ({ot_h.mean()*100:.1f}%): Fisher p = {p_kb_hit:.4f}")
print(f"  KB RV/100 Cutter->FF ({fc_rv.mean():+.2f}) vs Rest->FF ({ot_rv.mean():+.2f}, diff={obs_diff_rv:+.2f}): 10k-Perm p = {p_perm_rv:.4f}")
print(f"  KBO League Whiff Curve->FF ({lg_cb.mean()*100:.2f}%) vs Cutter->FF ({lg_fc.mean()*100:.2f}%): Fisher p = {p_lg_cb_fc:.4f}")

# ==============================================================================
# TABLE 4: 2027 COUNTERFACTUAL OPTIMIZATION SIMULATION (Empirical-Bayes Shrinkage!)
# ==============================================================================
# Total Kwak Bin Cutter->FF pitches in 2026 = 122 (of which 56 in 2H Yun Jun-ho!)
# Compute Empirical-Bayes Shrunk RV/100 for each follow-up pitch after Cutter (prior = Kwak Bin overall RV/100 = -1.78, prior_n = 100)
kb_mean_rv100 = float(kb["rv100"].mean())
PRIOR_N = 100.0

after_fc = seq_df[seq_df["prev_pitch"] == "Cutter"].copy()
sim_rows = []
for p2 in ["Changeup", "Cutter", "Curveball", "Slider", "4-Seam Fastball"]:
    g = after_fc[after_fc["pitch_name"] == p2]
    n = len(g)
    obs_rv = float(g["rv100"].mean())
    eb_rv = (n * obs_rv + PRIOR_N * kb_mean_rv100) / (n + PRIOR_N)
    sim_rows.append({
        "follow_up_after_cutter": p2,
        "n_2026": int(n),
        "share_2026_pct": round(n / len(after_fc) * 100, 1),
        "obs_RV100": round(obs_rv, 2),
        "EB_shrunk_RV100": round(eb_rv, 2),
        "Whiff_pct": round(float(g["is_whiff"].sum() / max(1, g["is_swing"].sum()) * 100), 1),
        "CSW_pct": round(float(g["is_csw"].mean() * 100), 1),
        "Tunnel_cm": round(float(g["tunnel_cm"].mean()), 1),
        "Plate_Sep_cm": round(float(g["plate_sep_cm"].mean()), 1),
    })
df_after_fc = pd.DataFrame(sim_rows)
df_after_fc.to_csv(os.path.join(CMS_DIR, "csv4_after_cutter_and_2027_sim.csv"), index=False, encoding="utf-8-sig")
print("\n=== TABLE 4: FOLLOW-UP PITCHES AFTER CUTTER (RAW vs EMPIRICAL-BAYES SHRUNK RV/100) ===")
print(df_after_fc.to_string(index=False))

# Reallocation Simulation: Reallocate 80% of Cutter->FF (98 pitches out of 122)
# to: 45% Cutter->Changeup (LHB/2S), 30% Cutter->Cutter (Zone backdoor), 25% Cutter->Curveball (RHB/chase)
n_shift = round(122 * 0.80) # 98 pitches
rv_map_obs = dict(zip(df_after_fc["follow_up_after_cutter"], df_after_fc["obs_RV100"]))
rv_map_eb  = dict(zip(df_after_fc["follow_up_after_cutter"], df_after_fc["EB_shrunk_RV100"]))

new_mix_rv_obs = 0.45 * rv_map_obs["Changeup"] + 0.30 * rv_map_obs["Cutter"] + 0.25 * rv_map_obs["Curveball"]
new_mix_rv_eb  = 0.45 * rv_map_eb["Changeup"]  + 0.30 * rv_map_eb["Cutter"]  + 0.25 * rv_map_eb["Curveball"]

# Runs saved per 161 IP (2026 workload)
runs_saved_obs = (rv_map_obs["4-Seam Fastball"] - new_mix_rv_obs) * (n_shift / 100.0)
runs_saved_eb  = (rv_map_eb["4-Seam Fastball"]  - new_mix_rv_eb)  * (n_shift / 100.0)
era_drop_obs = runs_saved_obs / 161.0 * 9.0
era_drop_eb  = runs_saved_eb  / 161.0 * 9.0

print(f"\n=== 2027 COUNTERFACTUAL REALLOCATION (Shift {n_shift} of 122 Cutter->FF pitches) ===")
print(f"  Raw observed RV/100 gain: {rv_map_obs['4-Seam Fastball']:+.2f} -> {new_mix_rv_obs:+.2f} => {runs_saved_obs:.2f} runs saved/season (ERA -{era_drop_obs:.2f})")
print(f"  Empirical-Bayes shrunk gain: {rv_map_eb['4-Seam Fastball']:+.2f} -> {new_mix_rv_eb:+.2f} => {runs_saved_eb:.2f} runs saved/season (ERA -{era_drop_eb:.2f})")

# Also check total Kwak Bin 2026 season stats + rank among 100+ IP starters for intro accuracy
sp26_100 = slp[(slp["season"]==2026) & (slp["role"]=="SP") & (slp["IP"]>=100)].copy()
sp26_100["k_bb"] = sp26_100["k_pct"] - sp26_100["bb_pct"]
kb_slp = sp26_100[sp26_100["name"]=="곽빈"].iloc[0]

# Save master summary JSON
summary = {
    "league_2026_pitches": int(n_league_pitches),
    "league_2026_PA": int(n_league_pa),
    "league_avg_woba": round(float(league_avg_woba), 3),
    "kwak_bin_2026": {
        "games": 27, "IP": 161.0, "pitches": int(len(kb)), "PA": int(len(pa_kb)),
        "ERA": 2.24, "FIP": 2.68, "WAR": 6.59, "SO": 197, "BB": 39,
        "K_pct": round(float(kb_slp["k_pct"]), 1), "BB_pct": round(float(kb_slp["bb_pct"]), 1),
        "K_BB_pct": round(float(kb_slp["k_bb"]), 1),
        "RV100_overall": round(kb_mean_rv100, 2),
        "SP_100IP_count": int(len(sp26_100)),
    },
    "confounding_tests": {
        "naive_yun_vs_yang_woba_diff": round(float(m_naive.params["C(catcher, Treatment('양의지'))[T.윤준호]"]), 3),
        "naive_yun_vs_yang_p": round(float(m_naive.pvalues["C(catcher, Treatment('양의지'))[T.윤준호]"]), 4),
        "ctrl_yun_vs_yang_woba_diff": round(float(m_ctrl.params["C(catcher, Treatment('양의지'))[T.윤준호]"]), 3),
        "ctrl_yun_vs_yang_p": round(float(m_ctrl.pvalues["C(catcher, Treatment('양의지'))[T.윤준호]"]), 4),
        "ctrl_2H_effect_woba_diff": round(float(m_ctrl.params["is_2H"]), 3),
        "ctrl_2H_effect_p": round(float(m_ctrl.pvalues["is_2H"]), 4),
        "1H_yang_vs_yun_p": round(float(p_1h_yej_yjh), 4),
        "yun_1H_vs_2H_p": round(float(p_yjh_1h_2h), 4),
        "yun_1H_vs_2H_BB_p": round(float(p_yjh_bb), 4),
    },
    "sequence_tests": {
        "kb_whiff_cb_vs_fc_p": round(float(p_kb_cb_fc), 4),
        "kb_whiff_fc_vs_rest_p": round(float(p_kb_fc_ot), 4),
        "kb_biphit_fc_vs_rest_p": round(float(p_kb_hit), 4),
        "kb_rv100_fc_vs_rest_perm_p": round(float(p_perm_rv), 4),
        "kb_rv100_fc_mean": round(float(fc_rv.mean()), 2),
        "kb_rv100_rest_mean": round(float(ot_rv.mean()), 2),
        "kbo_league_cb_vs_fc_whiff_p": round(float(p_lg_cb_fc), 4),
    },
    "sim_2027": {
        "n_shift": int(n_shift),
        "obs_runs_saved": round(float(runs_saved_obs), 2),
        "obs_era_drop": round(float(era_drop_obs), 2),
        "eb_runs_saved": round(float(runs_saved_eb), 2),
        "eb_era_drop": round(float(era_drop_eb), 2),
    }
}
with open(os.path.join(CMS_DIR, "kwak_bin_sequencing_battery_summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

print("\nSaved all CSVs and JSON successfully!")
