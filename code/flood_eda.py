"""EDA of Pakistan flood damage dataset + 4 publication charts for the proposal."""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt

# Optional CJK font (only needed if Chinese labels are used); ignore if absent
try:
    fm.fontManager.addfont('/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf')
except Exception:
    pass
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Noto Sans SC']
plt.rcParams['axes.unicode_minus'] = False

# Package-relative paths: <package_root>/data and <package_root>/eda_figures
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(PKG, "data")
OUT = os.path.join(PKG, "eda_figures")
os.makedirs(OUT, exist_ok=True)

nat = pd.read_csv(f"{BASE}/pakistan_flood_damage_national_2010_2025.csv")
prov = pd.read_csv(f"{BASE}/pakistan_flood_damage_province_level.csv")
dist = pd.read_csv(f"{BASE}/pakistan_flood_damage_district_level.csv")
ev = pd.read_csv(f"{BASE}/pakistan_flood_events_timeline.csv")

print("=== NATIONAL (2010-2025) ===")
print("years:", nat.year.min(), "-", nat.year.max(), "| rows:", len(nat))
num_cols = ['deaths','injuries','people_affected_millions','displaced_millions','houses_destroyed',
            'economic_loss_usd_B','flooded_area_km2','rainfall_anomaly_pct','cropland_affected_acres']
print(nat[['year']+num_cols].to_string(index=False))
print("\ncorrelation deaths vs rainfall_anomaly:", round(nat.deaths.corr(nat.rainfall_anomaly_pct),3))
print("correlation econ_loss vs flooded_area:", round(nat.economic_loss_usd_B.corr(nat.flooded_area_km2),3))
print("correlation displaced vs people_affected:", round(nat.displaced_millions.corr(nat.people_affected_millions),3))
print("data_quality values:", nat.data_quality.unique())
print("missing per key col:\n", nat[num_cols].isna().sum())

print("\n=== PROVINCE ===")
print("rows:", len(prov), "| provinces:", prov.province.unique(), "| years:", sorted(prov.year.unique()))
ps = prov.groupby('province')[['deaths','people_affected_millions','economic_loss_usd_B']].sum()
print(ps)

print("\n=== DISTRICT ===")
print("rows:", len(dist), "| districts:", dist.district.nunique(), "| events:", dist.flood_event.unique())
print("severity counts:", dist.severity.value_counts().to_dict())
print("flood_type counts:", dist.flood_type.value_counts().to_dict())
top = dist.nlargest(10, 'people_affected')[['year','district','province','deaths','people_affected','severity']]
print(top.to_string(index=False))
print("lat range:", dist.latitude.min(), dist.latitude.max(), "| lon range:", dist.longitude.min(), dist.longitude.max())

print("\n=== EVENTS ===")
print(ev[['event_id','year','event_name','rainfall_above_avg_pct','un_appeal_usd_M','international_aid_received_usd_M']].to_string(index=False))
ev['aid_gap_pct'] = ((ev.un_appeal_usd_M - ev.international_aid_received_usd_M)/ev.un_appeal_usd_M*100).round(1)
print("\nUN appeal vs aid received (aid gap %):")
print(ev[['event_name','un_appeal_usd_M','international_aid_received_usd_M','aid_gap_pct']].to_string(index=False))

# ---------- CHART 1: temporal trend deaths + economic loss ----------
fig, ax1 = plt.subplots(figsize=(8.6, 4.4), constrained_layout=True)
colors = ['#1f77b4']*len(nat)
mega = nat[nat.is_mega_flood == 1].year.tolist()
for i, y in enumerate(nat.year):
    if y in mega: colors[i] = '#d62728'
bars = ax1.bar(nat.year, nat.deaths, color=colors, alpha=0.85, label='Deaths')
ax1.set_ylabel('Deaths (persons)', fontsize=10)
ax1.set_xlabel('Year', fontsize=10)
ax1.tick_params(axis='x', rotation=0, labelsize=9)
ax2 = ax1.twinx()
ax2.plot(nat.year, nat.economic_loss_usd_B, color='#e68800', marker='o', lw=2, label='Economic loss (USD B)')
ax2.set_ylabel('Economic loss (USD billion)', fontsize=10, color='#e68800')
ax1.annotate('2022 mega-flood', xy=(2022, nat.loc[nat.year==2022,'deaths'].max()),
             xytext=(2015.2, 2450), fontsize=9,
             arrowprops=dict(arrowstyle='->', color='gray'), color='#d62728')
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
ax1.legend(handles=[Patch(facecolor='#1f77b4', label='Deaths'),
                    Patch(facecolor='#d62728', label='Deaths (mega-flood year)'),
                    Line2D([0],[0], color='#e68800', marker='o', label='Economic loss (USD B)')],
           loc='upper left', fontsize=8, framealpha=0.9)
ax1.set_title('Flood mortality and economic losses in Pakistan, 2010-2025', fontsize=12)
ax1.spines['top'].set_visible(False); ax2.spines['top'].set_visible(False)
fig.savefig(f"{OUT}/fig1_national_trend.png", dpi=200)
plt.close(fig)

# ---------- CHART 2: province small multiples ----------
piv_d = prov.pivot_table(index='year', columns='province', values='deaths', aggfunc='sum').fillna(0)
piv_e = prov.pivot_table(index='year', columns='province', values='economic_loss_usd_B', aggfunc='sum').fillna(0)
order = ['KPK','Punjab','Sindh','Balochistan','Gilgit-Baltistan']
order = [p for p in order if p in piv_d.columns]
fig, axes = plt.subplots(1, len(order), figsize=(12, 3.2), sharey=True, constrained_layout=True)
for ax, p in zip(axes, order):
    ax.bar(piv_d.index.astype(str), piv_d[p], color='#2c7fb8')
    ax.set_title(p, fontsize=10)
    ax.tick_params(axis='x', rotation=90, labelsize=7)
    ax.tick_params(axis='y', labelsize=8)
    ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
axes[0].set_ylabel('Deaths (persons)', fontsize=10)
fig.suptitle('Flood mortality by province and year (province-level records, 2010-2025)', fontsize=12)
fig.savefig(f"{OUT}/fig2_province_mortality.png", dpi=200)
plt.close(fig)

# ---------- CHART 3: top districts by people affected ----------
d = dist.copy()
d['label'] = d.district + ' (' + d.year.astype(str) + ')'
top = d.nlargest(15, 'people_affected').sort_values('people_affected')
sev_color = {'Catastrophic':'#d73027','Severe':'#fc8d59','High':'#fee090','Moderate':'#91bfdb'}
bar_colors = [sev_color.get(s, '#999999') for s in top.severity]
fig, ax = plt.subplots(figsize=(8.6, 5.2), constrained_layout=True)
ax.barh(top.label, top.people_affected/1e6, color=bar_colors)
ax.set_xlabel('People affected (millions)', fontsize=10)
ax.tick_params(axis='y', labelsize=8)
ax.set_title('Top 15 most-affected district-event records in the dataset', fontsize=12)
handles = [Patch(facecolor=sev_color[k], label=k) for k in ['Catastrophic','Severe','High','Moderate'] if k in dist.severity.values]
ax.legend(handles=handles, title='Severity class', fontsize=8, title_fontsize=8, loc='lower right')
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
fig.savefig(f"{OUT}/fig3_districts.png", dpi=200)
plt.close(fig)

# ---------- CHART 4: UN appeal vs aid received ----------
fig, ax = plt.subplots(figsize=(8.6, 4.2), constrained_layout=True)
x = np.arange(len(ev))
w = 0.38
ax.bar(x-w/2, ev.un_appeal_usd_M, w, color='#08519c', label='UN Flash Appeal (USD M)')
ax.bar(x+w/2, ev.international_aid_received_usd_M, w, color='#6baed6', label='International aid received (USD M)')
for i, r in ev.iterrows():
    cov = round(r.international_aid_received_usd_M/r.un_appeal_usd_M*100)
    ax.text(i+w/2, r.international_aid_received_usd_M+18, f'{cov}%', ha='center', fontsize=9, color='#333333')
ax.set_ylim(0, ev.international_aid_received_usd_M.max()*1.15)
ax.set_xticks(x)
ax.set_xticklabels([f"{n} ({y})" for n, y in zip(ev.event_name.str.replace(' Floods','').str.replace(' Flood',''), ev.year)], fontsize=8)
ax.set_ylabel('USD million', fontsize=10)
ax.set_title('UN Flash Appeals versus international aid actually received (labels = aid as % of appeal)', fontsize=12)
ax.legend(fontsize=9)
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
fig.savefig(f"{OUT}/fig4_aid_gap.png", dpi=200)
plt.close(fig)

print("\nCharts saved to", OUT)
