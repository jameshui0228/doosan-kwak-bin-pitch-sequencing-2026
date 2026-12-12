#!/usr/bin/env python3
"""
Generate 4 publication-grade PNG (300 DPI) + SVG charts for KU-SDA Magazine:
Kwak Bin (2026) — Catcher Confounding, Markov Pitch Sequencing, 3D Tunneling & 2027 Simulation
Zero-overlap polished edition.
"""
import os, json
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt

OUT_DIR = "/Users/jameshui/스포츠 에이전트/KU_SDA_매거진_곽빈볼배합시퀀싱"
CMS_DIR = os.path.join(OUT_DIR, "첨부자료_CMS")
CHART_DIR = os.path.join(OUT_DIR, "charts")
os.makedirs(CHART_DIR, exist_ok=True)

plt.rcParams["font.family"] = ["Apple SD Gothic Neo", "AppleGothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.facecolor"] = "#FFFFFF"
plt.rcParams["axes.facecolor"] = "#FFFFFF"
plt.rcParams["savefig.facecolor"] = "#FFFFFF"

NAVY = "#131836"
CRIMSON = "#C81D25"
TEAL = "#0E7C7B"
AMBER = "#D97706"
SLATE = "#5B6478"
GRID_COL = "#E4E7EE"
BLUE = "#2563EB"

df_c = pd.read_csv(os.path.join(CMS_DIR, "csv1_catcher_confounding.csv"))
df_seq = pd.read_csv(os.path.join(CMS_DIR, "csv2_markov_sequences_3d.csv"))
df_ff = pd.read_csv(os.path.join(CMS_DIR, "csv3_fastball_by_prev_pitch.csv"))
df_fc = pd.read_csv(os.path.join(CMS_DIR, "csv4_after_cutter_and_2027_sim.csv"))
with open(os.path.join(CMS_DIR, "kwak_bin_sequencing_battery_summary.json"), encoding="utf-8") as f:
    summ = json.load(f)

KO_PITCH = {
    "4-Seam Fastball": "포심",
    "Cutter": "커터",
    "Slider": "슬라이더",
    "Curveball": "커브",
    "Changeup": "체인지업",
}

def style_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD2DF")
    ax.spines["bottom"].set_color("#CBD2DF")
    ax.tick_params(colors="#2C3446", labelsize=9.8)

def save_both(fig, name):
    fig.savefig(os.path.join(CHART_DIR, f"{name}.png"), dpi=300, bbox_inches="tight", pad_inches=0.22)
    fig.savefig(os.path.join(CHART_DIR, f"{name}.svg"), bbox_inches="tight", pad_inches=0.22)
    plt.close(fig)
    print(f"Saved {name}.png & .svg")

# ==============================================================================
# FIG 1: CATCHER ILLUSION vs TIME-CONTROLLED CONFOUNDING + BATTERY FINGERPRINT
# ==============================================================================
fig = plt.figure(figsize=(14.8, 6.6))
gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 1.0], wspace=0.26)
ax1 = fig.add_subplot(gs[0])
ax2 = fig.add_subplot(gs[1])

groups = [
    ("전체\n양의지\n(5G)", 0.283, SLATE, "K 32.2%\nBB 5.1%"),
    ("전체\n김기연\n(4G)", 0.318, "#94A3B8", "K 27.8%\nBB 5.2%"),
    ("전체\n윤준호\n(18G)", 0.235, "#3B82F6", "K 30.6%\nBB 6.5%"),
    ("전반기\n양의지\n(5G)", 0.283, SLATE, "K 32.2%\nBB 5.1%"),
    ("전반기\n윤준호\n(5G)", 0.286, AMBER, "K 24.4%\nBB 12.2%"),
    ("후반기\n윤준호\n(13G)", 0.215, TEAL, "K 33.0%\nBB 4.2%"),
]
x_pos = [0, 1.05, 2.1, 3.65, 4.7, 5.75]
vals = [g[1] for g in groups]
cols = [g[2] for g in groups]
ax1.bar(x_pos, vals, width=0.72, color=cols, edgecolor="none", zorder=3)

ax1.axvspan(-0.55, 2.65, color="#F3F5F9", alpha=0.85, zorder=0)
ax1.axvspan(3.10, 6.35, color="#F0F9F8", alpha=0.65, zorder=0)
ax1.axvline(2.88, color="#CBD2DF", linestyle="--", linewidth=1.2, zorder=2)

ax1.axhline(0.256, color=NAVY, linestyle=":", linewidth=1.25, zorder=2)
ax1.text(2.58, 0.261, "곽빈 평균 .256", ha="right", va="bottom", fontsize=8.4, color=NAVY, fontweight="bold",
         bbox=dict(boxstyle="round,pad=0.14", fc="#F3F5F9", ec="none", alpha=0.9))

for x, v, g in zip(x_pos, vals, groups):
    ax1.text(x, v + 0.007, f".{int(round(v*1000)):03d}", ha="center", va="bottom", fontsize=10.8, fontweight="bold", color=NAVY)
    ax1.text(x, 0.022, g[3], ha="center", va="bottom", fontsize=7.6, color="#FFFFFF", fontweight="bold", linespacing=1.25)

ax1.text(1.05, 0.415, "① 단순 합산 (포수 착시 구간)", ha="center", va="center", fontsize=10.2, fontweight="bold", color=SLATE,
         bbox=dict(boxstyle="round,pad=0.32", fc="#FFFFFF", ec="#CBD2DF", lw=0.9))
ax1.text(4.70, 0.415, "② 시기 교란 통제 (전반기 vs 후반기)", ha="center", va="center", fontsize=10.2, fontweight="bold", color=TEAL,
         bbox=dict(boxstyle="round,pad=0.32", fc="#FFFFFF", ec=TEAL, lw=0.9))

# Non-overlapping brackets
ax1.plot([3.65, 3.65, 4.70, 4.70], [0.312, 0.324, 0.324, 0.312], color="#475569", lw=1.2)
ax1.text(4.175, 0.329, "동일 시기 차이 없음\n(Welch p = 0.956)", ha="center", va="bottom", fontsize=8.2, color="#334155", fontweight="bold")

ax1.annotate("후반기 볼넷률 급락\n12.2% → 4.2%\n(Fisher p = 0.004)", xy=(5.75, 0.238), xytext=(5.75, 0.335),
             ha="center", va="bottom", fontsize=8.1, fontweight="bold", color=CRIMSON,
             arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.4),
             bbox=dict(boxstyle="round,pad=0.25", fc="#FFF5F5", ec=CRIMSON, lw=0.85))

ax1.set_xticks(x_pos)
ax1.set_xticklabels([g[0] for g in groups], fontsize=9.0)
ax1.set_xlim(-0.6, 6.45)
ax1.set_ylim(0, 0.448)
ax1.set_ylabel("타석 피wOBA (낮을수록 우수)", fontsize=10.5, fontweight="bold", color=NAVY)
ax1.set_title("A. '윤준호 효과'의 착시와 시기 교란 통제", fontsize=12.2, fontweight="bold", color=NAVY, loc="left", pad=12)
ax1.yaxis.grid(True, color=GRID_COL, linestyle="-", linewidth=0.8, zorder=1)
style_ax(ax1)

# Panel B
phases = ["전반기_양의지", "전반기_김기연", "전반기_윤준호", "후반기_윤준호"]
p_labels = ["양의지\n(전반기 5G)", "김기연\n(전반기 4G)", "윤준호 전반\n(3/29~6/20, 5G)", "윤준호 후반\n(6/26~10/6, 13G)"]
sub_p = df_c.set_index("group").loc[phases]

p_cols = [("FF_pct", "포심", NAVY), ("FC_pct", "커터", CRIMSON), ("SL_pct", "슬라이더", "#3B82F6"), ("CB_pct", "커브", AMBER), ("CH_pct", "체인지업", TEAL)]
y_idx = np.arange(len(phases))[::-1]
left = np.zeros(len(phases))

for col, lbl, clr in p_cols:
    vals_p = sub_p[col].values
    ax2.barh(y_idx, vals_p, left=left, height=0.52, color=clr, label=lbl, edgecolor="#FFFFFF", linewidth=1.2, zorder=3)
    for yi, lv, vp in zip(y_idx, left, vals_p):
        if vp >= 6.0:
            ax2.text(lv + vp / 2, yi, f"{vp:.1f}%", ha="center", va="center", color="#FFFFFF",
                     fontsize=8.3 if vp < 8.5 else 9.1, fontweight="bold", zorder=4)
    left += vals_p

for yi, (_, r) in zip(y_idx, sub_p.iterrows()):
    txt = f"엔트로피 {r['Entropy_bits']:.2f}b\nRV/100 {r['RV100']:+.2f}"
    bg = "#E6F4F3" if yi == 0 else "#F8FAFC"
    ec = TEAL if yi == 0 else "#CBD2DF"
    ax2.text(102.2, yi, txt, va="center", ha="left", fontsize=8.8, fontweight="bold",
             color=TEAL if yi == 0 else NAVY,
             bbox=dict(boxstyle="round,pad=0.3", fc=bg, ec=ec, lw=0.9))

ax2.set_yticks(y_idx)
ax2.set_yticklabels(p_labels, fontsize=9.6, fontweight="bold")
ax2.set_xlim(0, 130)
ax2.set_xticks([0, 20, 40, 60, 80, 100])
ax2.set_xticklabels(["0%", "20%", "40%", "60%", "80%", "100%"])
ax2.set_xlabel("구종별 구사 비율 (%)", fontsize=10.5, fontweight="bold", color=NAVY)
ax2.set_title("B. 배터리 구간별 구종 배합 지문과 섀넌 엔트로피", fontsize=12.2, fontweight="bold", color=NAVY, loc="left", pad=12)
ax2.legend(loc="upper center", bbox_to_anchor=(0.40, -0.14), ncol=5, frameon=False, fontsize=9.3)
ax2.xaxis.grid(True, color=GRID_COL, linestyle="-", linewidth=0.8, zorder=1)
style_ax(ax2)

fig.suptitle("FIG 01. '신예 윤준호 효과'는 진짜인가? — 시기 교란 통제와 배터리별 볼배합 지문 해부",
             fontsize=14.5, fontweight="bold", color=NAVY, y=1.01)
fig.text(0.5, -0.055, "자료: 2026 KBO 3D 투구 트래킹(곽빈 27경기 · 2,664구 · 647타석) 및 Statiz 선발 포수 기록 | 회귀 통제 후 포수 이름표 계수 +0.019(p=0.758)로 소멸",
         ha="center", fontsize=8.8, color=SLATE)
save_both(fig, "fig1_catcher_confounding_timeline")

# ==============================================================================
# FIG 2: ALL 19 MARKOV SEQUENCES RV/100 + 3D TUNNELING MAP (150ms vs Plate)
# ==============================================================================
seq35 = df_seq[df_seq["n"] >= 35].copy().sort_values("RV100", ascending=False).reset_index(drop=True)
seq35["ko_pair"] = seq35["prev_pitch"].map(KO_PITCH) + " → " + seq35["cur_pitch"].map(KO_PITCH)

fig = plt.figure(figsize=(15.4, 7.8))
gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 1.0], wspace=0.25)
ax1 = fig.add_subplot(gs[0])
ax2 = fig.add_subplot(gs[1])

y_p = np.arange(len(seq35))
bar_cols = []
for _, r in seq35.iterrows():
    if r["pair"] == "Cutter -> 4-Seam Fastball":
        bar_cols.append(CRIMSON)
    elif r["RV100"] > 0:
        bar_cols.append("#E07A5F")
    elif r["RV100"] <= -3.7:
        bar_cols.append(TEAL)
    elif r["pair"] == "Curveball -> 4-Seam Fastball":
        bar_cols.append(BLUE)
    else:
        bar_cols.append("#64748B")

ax1.barh(y_p, seq35["RV100"], height=0.68, color=bar_cols, zorder=3)
ax1.axvline(0, color=NAVY, linewidth=1.2, zorder=4)
ax1.axvline(-1.46, color=SLATE, linestyle=":", linewidth=1.1, zorder=2)
ax1.text(-1.55, len(seq35) - 0.35, "곽빈 평균 -1.46", ha="right", va="bottom", fontsize=8.3, color=SLATE, fontweight="bold")

for i, r in seq35.iterrows():
    rv = r["RV100"]
    lbl_txt = f"{rv:+.2f}  (n={int(r['n'])}, 헛스윙 {r['Whiff_pct']:.0f}%)"
    if rv < 0:
        ax1.text(rv - 0.14, i, lbl_txt, ha="right", va="center", fontsize=8.2,
                 fontweight="bold" if (rv <= -3.7 or r["pair"]=="Curveball -> 4-Seam Fastball") else "normal",
                 color=TEAL if rv <= -3.7 else (BLUE if r["pair"]=="Curveball -> 4-Seam Fastball" else "#2C3446"))
    else:
        ax1.text(rv + 0.14, i, lbl_txt, ha="left", va="center", fontsize=8.3,
                 fontweight="bold" if r["pair"]=="Cutter -> 4-Seam Fastball" else "normal",
                 color=CRIMSON if r["pair"]=="Cutter -> 4-Seam Fastball" else "#9A3412")

ax1.set_yticks(y_p)
ax1.set_yticklabels(seq35["ko_pair"], fontsize=9.2, fontweight="bold")
for tick, pair_en in zip(ax1.get_yticklabels(), seq35["pair"]):
    if pair_en == "Cutter -> 4-Seam Fastball":
        tick.set_color(CRIMSON)
    elif pair_en in ["Cutter -> Changeup", "Slider -> 4-Seam Fastball"]:
        tick.set_color(TEAL)
    elif pair_en == "Curveball -> 4-Seam Fastball":
        tick.set_color(BLUE)

ax1.set_xlim(-10.1, 7.1)
ax1.set_xlabel("기대 실점 억제 가치 RV/100 (음수일수록 투수 유리 · 2026 KBO 22만 구 실측)", fontsize=10, fontweight="bold", color=NAVY)
ax1.set_title("A. 곽빈 19대 2구 시퀀스 전수 RV/100 순위 (n ≥ 35구)", fontsize=12.2, fontweight="bold", color=NAVY, loc="left", pad=12)
ax1.xaxis.grid(True, color=GRID_COL, linestyle="-", linewidth=0.8, zorder=1)
style_ax(ax1)

# Panel B: 3D Tunneling Scatter — clean zero-collision labels!
x_t = seq35["Tunnel_150ms_cm"].values
y_s = seq35["Plate_Sep_cm"].values
sz = seq35["n"].values * 1.9 + 55
rv_vals = seq35["RV100"].values

xs_line = np.linspace(20.5, 45.5, 100)
ax2.plot(xs_line, xs_line * 2.0, color=TEAL, linestyle="--", linewidth=1.1, alpha=0.65, zorder=1)
ax2.text(28.3, 57.5, "분리 배율 2.0배 선", fontsize=8.2, color=TEAL, fontweight="bold", rotation=32)
ax2.plot(xs_line, xs_line * 1.5, color="#94A3B8", linestyle=":", linewidth=1.0, alpha=0.75, zorder=1)
ax2.text(36.0, 55.2, "1.5배 선", fontsize=8.1, color="#64748B", rotation=24)

ax2.axvspan(20.5, 29.0, ymin=0.40, ymax=0.98, color="#E6F4F3", alpha=0.32, zorder=0)
ax2.text(21.1, 66.2, "최적 터널 존\n(150ms 겹침 + 홈 급분기)", fontsize=8.4, color=TEAL, fontweight="bold", va="top")

cmap = mpl.colors.LinearSegmentedColormap.from_list("rv_map", [TEAL, "#60A5FA", "#E2E8F0", "#F59E0B", CRIMSON])
norm = mpl.colors.TwoSlopeNorm(vmin=-5.0, vcenter=0.0, vmax=3.0)
sc = ax2.scatter(x_t, y_s, s=sz, c=rv_vals, cmap=cmap, norm=norm, edgecolors=NAVY, linewidths=0.9, alpha=0.92, zorder=4)

ann_specs = {
    "Cutter -> Changeup":       ("커터→체인지업 (1위)\nRV -4.98 · 2.13배", (21.0, 53.0), TEAL),
    "Slider -> 4-Seam Fastball":("슬라이더→포심 (2위)\nRV -4.54 · 2.02배", (21.0, 59.5), TEAL),
    "Curveball -> 4-Seam Fastball":("커브→포심\n30.7km/h 충격 · 헛스윙 34.7%", (34.4, 65.2), BLUE),
    "Cutter -> 4-Seam Fastball":("커터→포심 (19위 꼴찌!)\nRV +2.82 · Δv +6.4km/h 함정", (31.5, 43.2), CRIMSON),
    "4-Seam Fastball -> 4-Seam Fastball":("포심→포심\nRV -3.31 (n=379)", (21.2, 37.0), NAVY),
    "4-Seam Fastball -> Curveball":("포심→커브 (+0.52)", (36.8, 52.0), "#9A3412"),
    "Curveball -> Slider":("커브→슬라이더", (39.6, 59.5), SLATE),
}
for _, r in seq35.iterrows():
    if r["pair"] in ann_specs:
        txt, xytext, clr = ann_specs[r["pair"]]
        ax2.annotate(txt, xy=(r["Tunnel_150ms_cm"], r["Plate_Sep_cm"]), xytext=xytext,
                     fontsize=8.1, fontweight="bold", color=clr, ha="left",
                     arrowprops=dict(arrowstyle="->", color=clr, lw=1.1, shrinkA=2, shrinkB=6),
                     bbox=dict(boxstyle="round,pad=0.22", fc="#FFFFFF", ec=clr, lw=0.8, alpha=0.94), zorder=6)

cbar = fig.colorbar(sc, ax=ax2, pad=0.02, shrink=0.78)
cbar.set_label("RV/100 (초록=실점 억제 / 빨강=실점 허용)", fontsize=9, fontweight="bold", color=NAVY)

ax2.set_xlim(20.5, 45.8)
ax2.set_ylim(35.5, 68.0)
ax2.set_xlabel("150ms 의사결정 시점(y=23.8ft) 3D 터널 거리 (cm, 좁을수록 위장 우수)", fontsize=10, fontweight="bold", color=NAVY)
ax2.set_ylabel("홈플레이트 최종 분리 거리 (cm, 넓을수록 급분기)", fontsize=10, fontweight="bold", color=NAVY)
ax2.set_title("B. 150ms 3D 터널링 지도: 겹침 대비 급분기(Separation Ratio)", fontsize=12.2, fontweight="bold", color=NAVY, loc="left", pad=12)
ax2.grid(True, color=GRID_COL, linestyle="-", linewidth=0.75, zorder=1)
style_ax(ax2)

fig.suptitle("FIG 02. 2026 곽빈 19대 볼배합 시퀀스의 3D 터널링과 실측 Run Value 전수 해부",
             fontsize=14.5, fontweight="bold", color=NAVY, y=0.99)
fig.text(0.5, -0.02, "주: 타자 의사결정 시점 y=23.8ft(홈플레이트 도달 약 150ms 전)의 3D 좌표 거리와 홈플레이트(y=1.417ft) 최종 거리 비교 | 원 크기=투구 수",
         ha="center", fontsize=8.8, color=SLATE)
save_both(fig, "fig2_markov_sequence_matrix_3d")

# ==============================================================================
# FIG 3: THE SAME 154 km/h 4-SEAM PARADOX (KWAK BIN + KBO 56,661 PITCHES)
# ==============================================================================
fig = plt.figure(figsize=(15.0, 7.1))
gs = fig.add_gridspec(2, 2, width_ratios=[1.28, 1.0], height_ratios=[1.0, 1.0], wspace=0.28, hspace=0.44)
axL = fig.add_subplot(gs[:, 0])
axRT = fig.add_subplot(gs[0, 1])
axRB = fig.add_subplot(gs[1, 1])

order_ff = ["Curveball", "Slider", "4-Seam Fastball", "Changeup", "Cutter"]
ff_o = df_ff.set_index("prev_pitch").loc[order_ff].reset_index()
ff_o["ko"] = [f"{KO_PITCH[p]} → 포심\n({v:.1f}km/h, n={int(n)})" for p, v, n in zip(ff_o["prev_pitch"], ff_o["KB_velo"], ff_o["KB_n"])]

y_f = np.arange(len(ff_o))[::-1]
h = 0.34
axL.barh(y_f + h/2, ff_o["KB_Whiff_pct"], height=h, color=[BLUE, TEAL, NAVY, "#64748B", CRIMSON], label="포심 헛스윙률 (Whiff%)", zorder=3)
axL.barh(y_f - h/2, ff_o["KB_BIP_Hit_pct"], height=h, color="#E2E8F0", edgecolor=[BLUE, TEAL, NAVY, "#64748B", CRIMSON], linewidth=1.4, hatch="//", label="인플레이 피안타율 (BIP Hit%)", zorder=3)

for yi, r in zip(y_f, ff_o.itertuples()):
    c_main = CRIMSON if r.prev_pitch == "Cutter" else (BLUE if r.prev_pitch == "Curveball" else (TEAL if r.prev_pitch == "Slider" else NAVY))
    axL.text(r.KB_Whiff_pct + 0.9, yi + h/2, f"헛스윙 {r.KB_Whiff_pct:.1f}%", va="center", ha="left", fontsize=9.1, fontweight="bold", color=c_main)
    axL.text(r.KB_BIP_Hit_pct + 0.9, yi - h/2, f"피안타 {r.KB_BIP_Hit_pct:.1f}%  (RV {r.KB_RV100:+.2f})", va="center", ha="left", fontsize=8.8,
             fontweight="bold" if r.prev_pitch == "Cutter" else "normal", color=CRIMSON if r.prev_pitch == "Cutter" else "#334155")

# Statistical Callout Box placed cleanly in open mid-right whitespace (x=47..73, y=2.1..3.25)
axL.text(72.5, 2.55, "핵심 통계 검정 요약\n· 헛스윙 커브 vs 커터: 34.7% vs 13.4% (p=0.0036)\n· 피안타 타구종 vs 커터: 25.2% vs 46.4% (p=0.037)\n· RV/100 타구종 vs 커터: -3.02 vs +2.82 (p=0.0057)",
         ha="right", va="center", fontsize=8.1, fontweight="bold", color=NAVY,
         bbox=dict(boxstyle="round,pad=0.45", fc="#FFFDF5", ec=AMBER, lw=1.05), zorder=6)

axL.set_yticks(y_f)
axL.set_yticklabels(ff_o["ko"], fontsize=9.4, fontweight="bold")
axL.set_xlim(0, 74.5)
axL.set_xlabel("비율 (%)", fontsize=10.5, fontweight="bold", color=NAVY)
axL.set_title("A. 똑같은 154 km/h 포심의 두 얼굴: 직전 구종별 성적", fontsize=12.2, fontweight="bold", color=NAVY, loc="left", pad=26)
axL.legend(loc="upper left", bbox_to_anchor=(0.0, 1.055), ncol=2, frameon=False, fontsize=9.2)
axL.xaxis.grid(True, color=GRID_COL, linestyle="-", linewidth=0.8, zorder=1)
style_ax(axL)

# Right Top Panel: 2026 KBO League-Wide Validation (56,661 pitches)
lg_order = ["Curveball", "Slider", "4-Seam Fastball", "Changeup", "Cutter"]
lg_o = df_ff.set_index("prev_pitch").loc[lg_order]
x_lg = np.arange(len(lg_order))
c_lg = [BLUE, TEAL, "#64748B", "#94A3B8", CRIMSON]
axRT.bar(x_lg, lg_o["KBO_Whiff_pct"], width=0.58, color=c_lg, zorder=3)
for xi, (p, r) in enumerate(lg_o.iterrows()):
    axRT.text(xi, r["KBO_Whiff_pct"] + 0.22, f"{r['KBO_Whiff_pct']:.2f}%", ha="center", va="bottom",
              fontsize=9.0, fontweight="bold", color=CRIMSON if p == "Cutter" else NAVY)
    axRT.text(xi, 11.35, f"{r['KBO_velo']:.1f}\nkm/h", ha="center", va="bottom", fontsize=7.6, color="#FFFFFF", fontweight="bold")

axRT.annotate("평균 구속은 가장 빠른데\n헛스윙률은 리그 꼴찌! (p=0.0493)", xy=(4.0, 14.85), xytext=(2.45, 17.65),
              ha="center", fontsize=8.2, fontweight="bold", color=CRIMSON,
              arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.3),
              bbox=dict(boxstyle="round,pad=0.28", fc="#FFF5F5", ec=CRIMSON, lw=0.85))

axRT.set_xticks(x_lg)
axRT.set_xticklabels([f"{KO_PITCH[p]}\n→포심" for p in lg_order], fontsize=8.8, fontweight="bold")
axRT.set_ylim(11.0, 19.6)
axRT.set_ylabel("리그 포심 헛스윙률 (%)", fontsize=9.5, fontweight="bold", color=NAVY)
axRT.set_title("B. 2026 KBO 전체(56,661구) 교차검증: 보편적 타이밍 프리밍", fontsize=11.0, fontweight="bold", color=NAVY, loc="left", pad=8)
axRT.yaxis.grid(True, color=GRID_COL, linestyle="-", linewidth=0.8, zorder=1)
style_ax(axRT)

# Right Bottom Panel: Height & Handedness inside Kwak Bin's Cutter->FF
cats_rb = ["커터→포심\n중하단 (<3.15ft)\n(n=77)", "커터→포심\n하이존 (≥3.15ft)\n(n=45)", "좌타자 상대\n커터→포심\n(n=96)", "좌타자 상대\n커터→체인지업\n(n=44)"]
vals_rb = [8.0, 29.4, 9.8, 46.4]
cols_rb = [CRIMSON, AMBER, "#991B1B", TEAL]
x_rb = np.arange(len(cats_rb))
axRB.bar(x_rb, vals_rb, width=0.56, color=cols_rb, zorder=3)
for xi, v, clr in zip(x_rb, vals_rb, cols_rb):
    axRB.text(xi, v + 1.4, f"{v:.1f}%", ha="center", va="bottom", fontsize=9.8, fontweight="bold", color=clr)

axRB.axvline(1.5, color="#CBD2DF", linestyle="--", linewidth=1.1)
axRB.text(0.5, 55.2, "높이 효과 (3.7배 차이)", ha="center", va="center", fontsize=8.5, fontweight="bold", color=SLATE,
          bbox=dict(boxstyle="round,pad=0.2", fc="#F8FAFC", ec="#CBD2DF", lw=0.7))
axRB.text(2.5, 55.2, "좌타자 대안 (4.7배 차이!)", ha="center", va="center", fontsize=8.5, fontweight="bold", color=TEAL,
          bbox=dict(boxstyle="round,pad=0.2", fc="#F0F9F8", ec=TEAL, lw=0.7))

axRB.set_xticks(x_rb)
axRB.set_xticklabels(cats_rb, fontsize=8.4, fontweight="bold")
axRB.set_ylim(0, 61.5)
axRB.set_ylabel("헛스윙률 (Whiff%)", fontsize=9.5, fontweight="bold", color=NAVY)
axRB.set_title("C. '커터→포심' 붕괴의 해부: 낮은 높이(8.0%)와 좌타자(9.8%)", fontsize=11.0, fontweight="bold", color=NAVY, loc="left", pad=8)
axRB.yaxis.grid(True, color=GRID_COL, linestyle="-", linewidth=0.8, zorder=1)
style_ax(axRB)

fig.suptitle("FIG 03. 똑같은 154 km/h 포심이 '커터 뒤'에서만 무너지는 물리적 이유와 KBO 전체 교차검증",
             fontsize=14.2, fontweight="bold", color=NAVY, y=0.99)
fig.text(0.5, -0.025, "주: 2026 KBO 전체 포심 연속 시퀀스 56,661구(커터→포심 2,922구 포함) 및 곽빈 포심 시퀀스 840구 비교 | 검정: Fisher 정확검정 & 10,000회 순열검정",
         ha="center", fontsize=8.8, color=SLATE)
save_both(fig, "fig3_same_fastball_paradox")

# ==============================================================================
# FIG 4: AFTER-CUTTER MISALLOCATION & 2027 COUNTERFACTUAL SIMULATION (ZERO OVERLAP!)
# ==============================================================================
fig = plt.figure(figsize=(15.0, 7.2))
gs = fig.add_gridspec(2, 2, width_ratios=[1.18, 1.0], height_ratios=[4.3, 1.15], wspace=0.28, hspace=0.38)
ax1 = fig.add_subplot(gs[0, 0])
ax2 = fig.add_subplot(gs[0, 1])
axP = fig.add_subplot(gs[1, :])

# Panel A: After-Cutter Usage vs Observed & EB-Shrunk RV/100
fc_o = df_fc[df_fc["follow_up_after_cutter"] != "Slider"].copy().sort_values("EB_shrunk_RV100").reset_index(drop=True)
fc_o["ko"] = [f"커터 → {KO_PITCH[p]}\n(2026: {int(n)}구 · {sh:.1f}%)" for p, n, sh in zip(fc_o["follow_up_after_cutter"], fc_o["n_2026"], fc_o["share_2026_pct"])]

y_fc = np.arange(len(fc_o))[::-1]
h_fc = 0.34
ax1.barh(y_fc + h_fc/2, fc_o["obs_RV100"], height=h_fc, color=[TEAL, NAVY, BLUE, CRIMSON], alpha=0.92, label="2026 관측 RV/100", zorder=3)
ax1.barh(y_fc - h_fc/2, fc_o["EB_shrunk_RV100"], height=h_fc, color="#FFFFFF", edgecolor=[TEAL, NAVY, BLUE, CRIMSON], linewidth=1.8, hatch="///", label="경험적 베이즈 수축 RV/100 (사전표본 N₀=100)", zorder=3)
ax1.axvline(0, color=NAVY, linewidth=1.2, zorder=4)

for yi, r in zip(y_fc, fc_o.itertuples()):
    c_m = CRIMSON if r.follow_up_after_cutter == "4-Seam Fastball" else (TEAL if r.follow_up_after_cutter == "Changeup" else NAVY)
    if r.obs_RV100 < 0:
        ax1.text(r.obs_RV100 - 0.16, yi + h_fc/2, f"관측 {r.obs_RV100:+.2f}", ha="right", va="center", fontsize=8.9, fontweight="bold", color=c_m)
        ax1.text(r.EB_shrunk_RV100 - 0.16, yi - h_fc/2, f"보수(EB) {r.EB_shrunk_RV100:+.2f}", ha="right", va="center", fontsize=8.5, color=SLATE, fontweight="bold")
    else:
        ax1.text(r.obs_RV100 + 0.16, yi + h_fc/2, f"관측 {r.obs_RV100:+.2f} (35.7% 과다!)", ha="left", va="center", fontsize=8.9, fontweight="bold", color=CRIMSON)
        ax1.text(r.EB_shrunk_RV100 + 0.16, yi - h_fc/2, f"보수(EB) {r.EB_shrunk_RV100:+.2f}", ha="left", va="center", fontsize=8.5, color=CRIMSON, fontweight="bold")

ax1.text(-7.05, 0.05, "핵심 역설:\n후반기 무적 윤준호 배터리(13G)도\n커터 후속구 1위로 포심(56구) 선택!\n최강 '커터→체인지업'은 단 13.5%(46구)",
         ha="left", va="bottom", fontsize=8.3, fontweight="bold", color=NAVY,
         bbox=dict(boxstyle="round,pad=0.38", fc="#FFF5F5", ec=CRIMSON, lw=0.95), zorder=6)

ax1.set_yticks(y_fc)
ax1.set_yticklabels(fc_o["ko"], fontsize=9.3, fontweight="bold")
ax1.set_xlim(-7.3, 7.6)
ax1.set_xlabel("커터 직후 후속구 기대 실점 가치 RV/100 (음수일수록 투수 유리)", fontsize=10, fontweight="bold", color=NAVY)
ax1.set_title("A. 커터 후속구 미스매치: 최악(포심 35.7%) vs 최강(체인지업 13.5%)", fontsize=11.8, fontweight="bold", color=NAVY, loc="left", pad=12)
ax1.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD2DF", fontsize=8.3)
ax1.xaxis.grid(True, color=GRID_COL, linestyle="-", linewidth=0.8, zorder=1)
style_ax(ax1)

# Panel B: 2027 Counterfactual ERA Simulation (Zero bar-text overlap!)
sim_cats = ["2026 실제\n곽빈 성적\n(161이닝)", "2027 보수 시나리오\n(경험적 베이즈 수축)\n커터→포심 80% 재배분", "2027 관측 시나리오\n(2026 실측 RV 적용)\n커터→포심 80% 재배분"]
era_vals = [2.24, 2.24 - summ["sim_2027"]["eb_era_drop"], 2.24 - summ["sim_2027"]["obs_era_drop"]]
sim_cols = [NAVY, TEAL, BLUE]
x_s = np.arange(len(sim_cats))

ax2.bar(x_s, era_vals, width=0.50, color=sim_cols, zorder=3)
ax2.plot([-0.38, 2.38], [2.24, 2.24], color=NAVY, linestyle=":", linewidth=1.2, alpha=0.55, zorder=2)

# Put exact ERA inside top of each bar in crisp bold white, and put savings badges cleanly ABOVE the 2.24 line!
for xi, ev, lbl_in in zip(x_s, era_vals, ["ERA 2.24", f"ERA {era_vals[1]:.2f}", f"ERA {era_vals[2]:.2f}"]):
    ax2.text(xi, ev - 0.14, lbl_in, ha="center", va="top", fontsize=11.2, fontweight="bold", color="#FFFFFF", zorder=5)

ax2.text(0, 2.31, "2026 리그 1위 기준", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=NAVY)
ax2.annotate(f"-0.16 ERA\n(-{summ['sim_2027']['eb_runs_saved']:.2f}실점/시즌)", xy=(1, era_vals[1] + 0.03), xytext=(1, 2.36),
             ha="center", va="bottom", fontsize=9.4, fontweight="bold", color=TEAL,
             arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.3),
             bbox=dict(boxstyle="round,pad=0.25", fc="#F0F9F8", ec=TEAL, lw=0.9))
ax2.annotate(f"-0.34 ERA\n(-{summ['sim_2027']['obs_runs_saved']:.2f}실점/시즌)", xy=(2, era_vals[2] + 0.03), xytext=(2, 2.36),
             ha="center", va="bottom", fontsize=9.4, fontweight="bold", color=BLUE,
             arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.3),
             bbox=dict(boxstyle="round,pad=0.25", fc="#EFF6FF", ec=BLUE, lw=0.9))

ax2.set_xticks(x_s)
ax2.set_xticklabels(sim_cats, fontsize=8.8, fontweight="bold")
ax2.set_ylim(0, 2.95)
ax2.set_ylabel("기대 평균자책점 (Projected ERA)", fontsize=10.5, fontweight="bold", color=NAVY)
ax2.set_title("B. 구속 증가 없이 사인만 바꿨을 때: 2027 반사실적 시뮬레이션", fontsize=11.8, fontweight="bold", color=NAVY, loc="left", pad=12)
ax2.yaxis.grid(True, color=GRID_COL, linestyle="-", linewidth=0.8, zorder=1)
style_ax(ax2)

# Bottom Strip: 2027 Playbook Banner (completely separate axis -> 0 overlap!)
axP.axis("off")
playbook_banner = (
    "2027 두산 배터리 실전 볼배합 처방전 (커터→포심 122구 중 80% = 98구 재배분 기준)\n"
    "  ① vs 좌타자 (커터→포심 96구 · 헛스윙 9.8%): 커터→체인지업(45%, RV -5.20 · 헛스윙 46.4%) · 커터→커터(30%, -2.51) · 커터→커브(25%, -2.84)로 전환\n"
    "  ② vs 우타자 (커터→포심 26구 · BIP 피안타 66.7%): 포심 셋업은 슬라이더→포심(RV -5.38 · 피안타 17.9%)과 커브→포심 중심으로 전환\n"
    "  ③ 불가피한 커터→포심 시: 중하단(<3.15ft, 헛스윙 8.0%) 완전 금지 → 스트라이크존 상단 하이존(≥3.15ft, 헛스윙 29.4%)으로만 제한"
)
axP.text(0.5, 0.52, playbook_banner, ha="center", va="center", fontsize=9.2, color=NAVY, linespacing=1.55,
         bbox=dict(boxstyle="round,pad=0.65", fc="#F0F9F8", ec=TEAL, lw=1.2))

fig.suptitle("FIG 04. 2027 두산 배터리를 위한 '공짜 3~6실점 절감' 볼배합 최적화 시뮬레이션",
             fontsize=14.5, fontweight="bold", color=NAVY, y=0.99)
fig.text(0.5, 0.005, "주: 소표본 과대추정 방지를 위해 사전표본 N₀=100(곽빈 평균 RV/100 -1.46) 경험적 베이즈 수축치와 2026 실측치를 병기",
         ha="center", fontsize=8.8, color=SLATE)
save_both(fig, "fig4_2027_battery_prescription_sim")
print("Polished charts regenerated successfully!")
