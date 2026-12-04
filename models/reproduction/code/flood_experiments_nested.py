#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Full experimental pipeline for the flood damage prediction paper (v2).

Hierarchical two-branch architecture:
  * Event-level component  (hazard branch H: rainfall anomaly, satellite-derived
    flood extent; administrative branch A: number of calamity-hit districts)
  * District-level relative component (scale-free damage memory, flood-type
    indicators, geography), trained on within-event deviations
  * Attention-gated decision fusion of the two branches (cross-fitted gate)
  * Leave-one-event-out (LOEO) validation
  * LOEO-conformal prediction intervals (90%), per-event coverage
  * Flat-feature baselines: ridge, RF, XGBoost, LightGBM, MLP, naive means
  * Variance decomposition, permutation tests, national-scale correlations

Outputs: results.json, oof_predictions.csv, run_log.txt
"""
import json
import os
import sys
import numpy as np
import pandas as pd
from scipy import stats as st
from scipy.optimize import minimize

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.neural_network import MLPRegressor
import xgboost as xgb
import lightgbm as lgb
import sklearn

SEED = 42
# Package-relative paths: <package_root>/data -> <package_root>/results
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "data")
OUT = os.path.join(PKG, "nested_results")
os.makedirs(OUT, exist_ok=True)

LOG_LINES = []
def log(msg=""):
    print(msg)
    LOG_LINES.append(str(msg))

# ----------------------------------------------------------------------------
# 1. Load and assemble data
# ----------------------------------------------------------------------------
d = pd.read_csv(f"{DATA}/pakistan_flood_damage_district_level.csv")
nat = pd.read_csv(f"{DATA}/pakistan_flood_damage_national_2010_2025.csv")
tl = pd.read_csv(f"{DATA}/pakistan_flood_events_timeline.csv")

tl["dur_days"] = (pd.to_datetime(tl["end_date"]) - pd.to_datetime(tl["start_date"])).dt.days
ev = tl.set_index("year")[["rainfall_above_avg_pct", "dur_days"]]
nat_i = nat.set_index("year")

d["rain_anom"] = d["year"].map(ev["rainfall_above_avg_pct"])
d["flood_area_log"] = np.log10(d["year"].map(nat_i["flooded_area_km2"]))
d["districts_hit_log"] = np.log10(d["year"].map(nat_i["districts_calamity_hit"]))
ft = d["flood_type"].str.lower()
d["is_flash"] = ft.str.contains("flash").astype(int)
d["is_glof"] = ft.str.contains("glof").astype(int)
d["is_riverine"] = (ft.str.contains("riverine") | ft.str.contains("inundation")).astype(int)

BRANCH_A_EV = ["districts_hit_log"]                       # administrative event level
BRANCH_H_EV = ["rain_anom", "flood_area_log"]             # hazard / remote-sensing event level
BRANCH_A_DI = ["te_rel_district", "te_rel_province", "latitude", "longitude"]
BRANCH_H_DI = ["is_flash", "is_glof", "is_riverine"]
FEATS_FLAT = BRANCH_A_DI + BRANCH_H_DI + ["rain_anom", "flood_area_log",
                                          "districts_hit_log", "year"]
EVENTS = sorted(int(e) for e in d["year"].unique())
d["year"] = d["year"].astype(int)

log(f"Loaded district records: {len(d)}  events: {EVENTS}")
log(f"sklearn {sklearn.__version__} | xgboost {xgb.__version__} | lightgbm {lgb.__version__}")

# ----------------------------------------------------------------------------
# 2. Fitting helpers
# ----------------------------------------------------------------------------
def fit_ridge(Xtr, ytr, alpha=1.0):
    return Pipeline([("sc", StandardScaler()),
                     ("m", Ridge(alpha=alpha))]).fit(Xtr, ytr)

def fit_rf(Xtr, ytr):
    return RandomForestRegressor(n_estimators=300, min_samples_leaf=2,
                                 max_features="sqrt", random_state=SEED,
                                 n_jobs=1).fit(Xtr, ytr)

def fit_xgb(Xtr, ytr):
    return xgb.XGBRegressor(n_estimators=150, max_depth=2, learning_rate=0.08,
                            subsample=0.9, colsample_bytree=0.8, reg_lambda=1.0,
                            min_child_weight=1.0, objective="reg:squarederror",
                            tree_method="hist", n_jobs=1, random_state=SEED,
                            verbosity=0).fit(Xtr, ytr)

def fit_lgb(Xtr, ytr):
    return lgb.LGBMRegressor(n_estimators=150, num_leaves=7, learning_rate=0.08,
                             min_child_samples=4, reg_lambda=1.0, subsample=0.9,
                             subsample_freq=1, colsample_bytree=0.8,
                             random_state=SEED, n_jobs=1,
                             verbosity=-1).fit(Xtr, ytr)

def fit_mlp(Xtr, ytr):
    return Pipeline([("sc", StandardScaler()),
                     ("m", MLPRegressor(hidden_layer_sizes=(16,), alpha=5.0,
                                        learning_rate_init=0.01, max_iter=4000,
                                        random_state=SEED))]).fit(Xtr, ytr)

TREE_MODELS = {"rf": fit_rf, "xgboost": fit_xgb, "lightgbm": fit_lgb}

def make_te_rel(train, ylog, m_d=2.0, m_p=2.0):
    """Scale-free damage memory: mean within-event deviation per district /
    province, smoothed toward zero, computed on the training folds only."""
    rel = ylog - train["ev_median"].values
    dist = train["district"].values
    prov = train["province"].values
    te_d, te_p = {}, {}
    for k in np.unique(dist):
        v = rel[dist == k]
        te_d[k] = float((v.sum() + 0.0) / (len(v) + m_d))
    for k in np.unique(prov):
        v = rel[prov == k]
        te_p[k] = float((v.sum() + 0.0) / (len(v) + m_p))
    return te_d, te_p

def apply_te_rel(df, te_d, te_p):
    x = df.copy()
    x["te_rel_district"] = x["district"].map(te_d).fillna(0.0)
    x["te_rel_province"] = x["province"].map(te_p).fillna(0.0)
    return x

def fit_event_level(train, ev_feats):
    """Ridge on event-level aggregates (median log damage per training event)."""
    evs = sorted(int(e) for e in train["year"].unique())
    Y = np.array([float(np.median(train.loc[train["year"] == e, "ylog"])) for e in evs])
    X = np.array([[train.loc[train["year"] == e, f].iloc[0] for f in ev_feats]
                  for e in evs], dtype=float)
    return fit_ridge(X, Y, alpha=1.0), evs

def predict_event_level(mdl, ev_feats, year):
    row = d[d["year"] == year].iloc[0]
    return float(mdl.predict(np.array([[row[f] for f in ev_feats]], dtype=float))[0])

# ----------------------------------------------------------------------------
# 3. Attention gate (cross-fitted at district level)
# ----------------------------------------------------------------------------
def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))

def fit_gate(yA, yH, R, y, lam=0.1):
    def obj(b):
        g = _sigmoid(b[0] + b[1] * yA + b[2] * yH + b[3] * R)
        pred = g * yA + (1 - g) * yH
        return float(np.mean((pred - y) ** 2) + lam * np.mean(b ** 2))
    res = minimize(obj, np.zeros(4), method="L-BFGS-B")
    return res.x

def gate_apply(b, yA, yH, R):
    g = _sigmoid(b[0] + b[1] * yA + b[2] * yH + b[3] * R)
    return g * yA + (1 - g) * yH, g

# ----------------------------------------------------------------------------
# 4. Metrics
# ----------------------------------------------------------------------------
def metrics(ylog, plog, yorig, porig, folds):
    mae_log = float(np.mean(np.abs(ylog - plog)))
    rmse_log = float(np.sqrt(np.mean((ylog - plog) ** 2)))
    ss_res = float(np.sum((ylog - plog) ** 2))
    ss_tot = float(np.sum((ylog - np.mean(ylog)) ** 2))
    r2_log = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    denom = np.abs(yorig) + np.abs(porig) + 1e-9
    smape = float(100 * np.mean(2 * np.abs(yorig - porig) / denom))
    rho_pooled = float(st.spearmanr(yorig, porig).statistic)
    # within-event Spearman (ranking skill)
    rhos = []
    for e in EVENTS:
        m = folds == e
        if np.std(plog[m]) > 1e-9 and np.std(ylog[m]) > 1e-9:
            rhos.append(float(st.spearmanr(ylog[m], plog[m]).statistic))
        else:
            rhos.append(0.0)
    rho_within = float(np.mean(rhos))
    mae_orig = float(np.mean(np.abs(yorig - porig)))
    rmse_orig = float(np.sqrt(np.mean((yorig - porig) ** 2)))
    return dict(mae_log=mae_log, rmse_log=rmse_log, r2_log=r2_log, smape=smape,
                spearman=rho_pooled, spearman_within=rho_within,
                rho_by_event=dict(zip(EVENTS, [round(r, 3) for r in rhos])),
                mae_orig=mae_orig, rmse_orig=rmse_orig)

def conformal_q_by_fold(ylog, plog, folds, alpha=0.10):
    """LOEO-conformal: for each event, quantile of |residuals| of the others."""
    qs = {}
    for e in EVENTS:
        idx_c = np.where(folds != e)[0]
        res_c = np.abs(ylog[idx_c] - plog[idx_c])
        n = len(res_c)
        k = int(np.ceil((n + 1) * (1 - alpha)))
        qs[e] = float(np.sort(res_c)[min(k, n) - 1])
    return qs

# ----------------------------------------------------------------------------
# 5. LOEO loop for one target
# ----------------------------------------------------------------------------
MODEL_NAMES = ["naive_mean", "naive_prov", "levelA", "levelH", "branchA",
               "branchH", "ens_mean", "gated", "perf", "ridge", "rf",
               "xgboost", "lightgbm", "mlp"]
LAMBDA_GRID = np.array([0.0, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0])

def run_loeo(target_col, log_prefix=""):
    D = d.copy()
    D["ylog"] = np.log1p(D[target_col].values)
    # actual event medians (for the relative decomposition on training data)
    ev_med = D.groupby("year")["ylog"].median()
    D["ev_median"] = D["year"].map(ev_med)
    ylog_all = D["ylog"].values
    yorig_all = D[target_col].values.astype(float)
    folds = D["year"].values

    preds = {m: np.full(len(D), np.nan) for m in MODEL_NAMES}
    gates = np.full(len(D), np.nan)
    betas = {}
    unseen_counts = {}
    level_diag = []   # per-fold event-level diagnostics per branch
    shrink_diag = []  # per-fold lambda + gate weights

    for e in EVENTS:
        te_mask = folds == e
        tr, tst = D[~te_mask], D[te_mask]
        ytr = tr["ylog"].values
        ite = np.where(te_mask)[0]

        te_d, te_p = make_te_rel(tr, ytr)
        trX = apply_te_rel(tr, te_d, te_p)
        tstX = apply_te_rel(tst, te_d, te_p)
        unseen_counts[e] = int(sum(1 for k in tst["district"] if k not in te_d))

        # --- event-level components ---
        mA_ev, evs_tr = fit_event_level(tr, BRANCH_A_EV)
        mH_ev, _ = fit_event_level(tr, BRANCH_H_EV)
        sA = predict_event_level(mA_ev, BRANCH_A_EV, e)
        sH = predict_event_level(mH_ev, BRANCH_H_EV, e)
        actual_med = float(ev_med[e])
        level_diag.append(dict(event=e, sA=sA, sH=sH, actual=actual_med,
                               train_mean=float(np.mean(ytr))))
        log(f"  [{log_prefix}] holdout {e}: event-level pred A={sA:.2f} H={sH:.2f} "
            f"actual median={actual_med:.2f} | unseen districts={unseen_counts[e]}")

        # --- district-level relative components ---
        mA_di = fit_ridge(trX[BRANCH_A_DI].values, ytr - trX["ev_median"].values)
        mH_di = fit_ridge(trX[BRANCH_H_DI].values, ytr - trX["ev_median"].values)
        rA_di = mA_di.predict(tstX[BRANCH_A_DI].values)
        rH_di = mH_di.predict(tstX[BRANCH_H_DI].values)

        # --- inner cross-fitted district components (for shrinkage + gate) ---
        irA, irH, iy, iR, is_, is_h = [], [], [], [], [], []
        for e2 in [e2 for e2 in EVENTS if e2 != e]:
            m2 = tr["year"].values == e2
            tr2, tst2 = tr[~m2], tr[m2]
            ytr2 = tr2["ylog"].values
            ev_med2 = tr2.groupby("year")["ylog"].median()
            tr2 = tr2.assign(ev_median=tr2["year"].map(ev_med2))
            tst2 = tst2.assign(ev_median=tst2["year"].map(ev_med2))
            td2, tp2 = make_te_rel(tr2, ytr2)
            tr2X, tst2X = apply_te_rel(tr2, td2, tp2), apply_te_rel(tst2, td2, tp2)
            inner_event_a, _ = fit_event_level(tr2, BRANCH_A_EV)
            inner_event_h, _ = fit_event_level(tr2, BRANCH_H_EV)
            sA2 = predict_event_level(inner_event_a, BRANCH_A_EV, e2)
            sH2 = predict_event_level(inner_event_h, BRANCH_H_EV, e2)
            mA2 = fit_ridge(tr2X[BRANCH_A_DI].values, ytr2 - tr2X["ev_median"].values)
            mH2 = fit_ridge(tr2X[BRANCH_H_DI].values, ytr2 - tr2X["ev_median"].values)
            irA.append(mA2.predict(tst2X[BRANCH_A_DI].values))
            irH.append(mH2.predict(tst2X[BRANCH_H_DI].values))
            iy.append(tst2["ylog"].values)
            iR.append(tst2["rain_anom"].values)
            is_.append(np.full(len(tst2), sA2))
            is_h.append(np.full(len(tst2), sH2))
        rA_oof = np.concatenate(irA); rH_oof = np.concatenate(irH)
        y_oof = np.concatenate(iy); R_oof = np.concatenate(iR).astype(float)
        s_oof = np.concatenate(is_)
        s_h_oof = np.concatenate(is_h)

        # shrinkage coefficient per branch (grid search on inner OOF)
        mse_A = [float(np.mean((y_oof - s_oof - lam * rA_oof) ** 2)) for lam in LAMBDA_GRID]
        mse_H = [float(np.mean((y_oof - s_h_oof - lam * rH_oof) ** 2)) for lam in LAMBDA_GRID]
        lam_A = float(LAMBDA_GRID[int(np.argmin(mse_A))])
        lam_H = float(LAMBDA_GRID[int(np.argmin(mse_H))])

        yA_oof = s_oof + lam_A * rA_oof
        yH_oof = s_h_oof + lam_H * rH_oof
        R_mu, R_sd = float(np.mean(R_oof)), float(np.std(R_oof) + 1e-9)
        b = fit_gate(yA_oof, yH_oof, (R_oof - R_mu) / R_sd, y_oof)
        betas[e] = [float(v) for v in b]

        # performance-weighted gate (inverse inner MSE, softmax with tau)
        msea, mseh = min(mse_A), min(mse_H)
        tau = (msea + mseh) / 2.0 + 1e-9
        wA = float(np.exp(-msea / tau) / (np.exp(-msea / tau) + np.exp(-mseh / tau)))

        R_t = (tst["rain_anom"].values.astype(float) - R_mu) / R_sd
        pA, pH = sA + lam_A * rA_di, sH + lam_H * rH_di
        pG, g = gate_apply(b, pA, pH, R_t)
        shrink_diag.append(dict(event=int(e), lam_A=lam_A, lam_H=lam_H,
                                wA_perf=wA, g_learned=float(np.mean(g))))
        log(f"      lam_A={lam_A:.2f} lam_H={lam_H:.2f} wA={wA:.3f} "
            f"gate beta={np.round(b, 3).tolist()}, mean g(toward A)={float(np.mean(g)):.3f}")

        # --- flat-feature baselines ---
        p = {}
        p["ridge"] = fit_ridge(trX[FEATS_FLAT].values, ytr).predict(tstX[FEATS_FLAT].values)
        for name, fitter in TREE_MODELS.items():
            p[name] = fitter(trX[FEATS_FLAT].values, ytr).predict(tstX[FEATS_FLAT].values)
        p["mlp"] = fit_mlp(trX[FEATS_FLAT].values, ytr).predict(tstX[FEATS_FLAT].values)

        # --- naive references ---
        p["naive_mean"] = np.full(len(tst), float(np.mean(ytr)))
        prov_mean = tr.groupby("province")["ylog"].mean()
        p["naive_prov"] = tst["province"].map(prov_mean).fillna(float(np.mean(ytr))).values

        p["levelA"], p["levelH"] = np.full(len(tst), sA), np.full(len(tst), sH)
        p["branchA"], p["branchH"] = pA, pH
        p["ens_mean"] = 0.5 * pA + 0.5 * pH
        p["gated"] = pG
        p["perf"] = wA * pA + (1 - wA) * pH

        for name, arr in p.items():
            preds[name][ite] = arr
        gates[ite] = g

    results, detail = {}, {}
    for name in preds:
        plog = preds[name]
        porig = np.expm1(plog)
        m = metrics(ylog_all, plog, yorig_all, porig, folds)
        fold_mae = [float(np.mean(np.abs(ylog_all[folds == e] - plog[folds == e])))
                    for e in EVENTS]
        qs = conformal_q_by_fold(ylog_all, plog, folds)
        q_vec = np.array([qs[int(f)] for f in folds])
        hit = np.abs(ylog_all - plog) <= q_vec
        cov = float(np.mean(hit))
        cov_by_event = {e: float(np.mean(hit[folds == e])) for e in EVENTS}
        width_log = float(np.mean(2 * q_vec))
        m.update(fold_mae_log=fold_mae, conformal=qs, coverage90=cov,
                 coverage_by_event=cov_by_event, width_log_mean=width_log)
        results[name] = m
        detail[name] = plog

    # --- permutation tests (paired squared log-residuals) ---
    def signflip_test(a, b):
        diff = (ylog_all - a) ** 2 - (ylog_all - b) ** 2
        obs = float(np.mean(diff))
        rng = np.random.default_rng(SEED)
        n = len(diff); B = 10000; cnt = 0
        for _ in range(B):
            s = rng.choice([-1.0, 1.0], size=n)
            if abs(np.mean(s * diff)) >= abs(obs):
                cnt += 1
        return obs, (cnt + 1) / (B + 1)

    pt = {k: signflip_test(preds["gated"], preds[k])
          for k in ["branchA", "branchH", "ens_mean", "perf", "ridge", "xgboost",
                    "naive_mean"]}

    # --- variance decomposition (descriptive, full data) ---
    import numpy.linalg as la
    yv = ylog_all - ylog_all.mean()
    ev_dum = pd.get_dummies(D["year"].astype(str), drop_first=True).values.astype(float)
    ev_dum = np.column_stack([np.ones(len(D)), ev_dum])
    beta_ev, *_ = la.lstsq(ev_dum, yv, rcond=None)
    r2_event = 1 - np.sum((yv - ev_dum @ beta_ev) ** 2) / np.sum(yv ** 2)
    dist_dum = pd.get_dummies(D["district"], drop_first=True).values.astype(float)
    dist_dum = np.column_stack([np.ones(len(D)), dist_dum])
    beta_di, *_ = la.lstsq(dist_dum, yv - ev_dum @ beta_ev, rcond=None)
    resid2 = yv - ev_dum @ beta_ev - dist_dum @ beta_di
    r2_district = 1 - np.sum(resid2 ** 2) / np.sum((yv - ev_dum @ beta_ev) ** 2)
    vardec = dict(r2_event=r2_event, r2_district_given_event=r2_district)
    log(f"  Variance decomposition: event identity R2={r2_event:.3f}, "
        f"district-within-event R2={r2_district:.3f}")

    return dict(ylog=ylog_all, yorig=yorig_all, folds=folds, preds=preds,
                gates=gates, results=results, perm_test=pt, betas=betas,
                unseen=unseen_counts, level_diag=level_diag, vardec=vardec,
                shrink_diag=shrink_diag)

# ----------------------------------------------------------------------------
# 6. Run both targets
# ----------------------------------------------------------------------------
log("\n=== TARGET 1: houses_damaged (primary) ===")
res_h = run_loeo("houses_damaged", "houses")
log("\n=== TARGET 2: deaths (secondary) ===")
res_d = run_loeo("deaths", "deaths")

def summarize(res, label):
    log(f"\n--- LOEO pooled metrics ({label}, n={len(res['ylog'])}) ---")
    log(f"{'model':<12}{'MAE_log':>9}{'RMSE_log':>10}{'R2_log':>8}{'SMAPE%':>8}"
        f"{'rho':>7}{'rhoWin':>8}{'cov90':>7}{'width':>8}")
    for name in MODEL_NAMES:
        m = res["results"][name]
        log(f"{name:<12}{m['mae_log']:>9.3f}{m['rmse_log']:>10.3f}{m['r2_log']:>8.3f}"
            f"{m['smape']:>8.1f}{m['spearman']:>7.3f}{m['spearman_within']:>8.3f}"
            f"{m['coverage90']:>7.2f}{m['width_log_mean']:>8.3f}")
    log("\nPermutation test (mean paired diff of squared log-residuals, gated minus X):")
    for k, (obs, pv) in res["perm_test"].items():
        log(f"  gated - {k}: {obs:+.4f}  p={pv:.4f}")
    log("\nGate weights (mean g toward branch A) by holdout event:")
    folds = res["folds"]; g = res["gates"]
    for e in EVENTS:
        log(f"  {e}: {float(np.mean(g[folds == e])):.3f}")

summarize(res_h, "houses_damaged")
summarize(res_d, "deaths")

# ----------------------------------------------------------------------------
# 7. National-scale analysis
# ----------------------------------------------------------------------------
nat_v = nat.dropna(subset=["deaths", "rainfall_anomaly_pct"])
pr_death_rain = float(st.pearsonr(nat_v["deaths"], nat_v["rainfall_anomaly_pct"]).statistic)
sp_death_rain = float(st.spearmanr(nat_v["deaths"], nat_v["rainfall_anomaly_pct"]).statistic)
pr_loss_area = float(st.pearsonr(nat["economic_loss_usd_B"], nat["flooded_area_km2"]).statistic)
sp_loss_area = float(st.spearmanr(nat["economic_loss_usd_B"], nat["flooded_area_km2"]).statistic)
pr_houses_rain = float(st.pearsonr(nat_v["houses_total_affected"],
                                   nat_v["rainfall_anomaly_pct"]).statistic)
log("\n=== National-scale correlations (16 event-years) ===")
log(f"deaths vs rainfall anomaly: Pearson r={pr_death_rain:.3f}, Spearman rho={sp_death_rain:.3f}")
log(f"economic loss vs flooded area: Pearson r={pr_loss_area:.3f}, Spearman rho={sp_loss_area:.3f}")
log(f"houses affected vs rainfall anomaly: Pearson r={pr_houses_rain:.3f}")

tl["aid_ratio"] = tl["international_aid_received_usd_M"] / tl["un_appeal_usd_M"]
aid = {int(r.year): float(r.aid_ratio) for r in tl.itertuples()}
log("Aid received / UN appeal per event: " + ", ".join(f"{k}: {v:.2f}" for k, v in aid.items()))

tot = dict(deaths=int(nat["deaths"].sum()),
           affected_m=float(nat["people_affected_millions"].sum()),
           houses_destroyed=int(nat["houses_destroyed"].sum()),
           houses_damaged=int(nat["houses_damaged"].sum()),
           loss_usd_b=round(float(nat["economic_loss_usd_B"].sum()), 1))
log(f"Cumulative 2010-2025: {tot}")

ds_events = []
for e in EVENTS:
    sub = d[d["year"] == e]
    ds_events.append(dict(year=int(e), event=str(sub["flood_event"].iloc[0]),
                          records=int(len(sub)), districts=int(sub["district"].nunique()),
                          deaths=int(sub["deaths"].sum()),
                          houses_damaged=int(sub["houses_damaged"].sum()),
                          people_affected=int(sub["people_affected"].sum()),
                          rain_anom=float(sub["rain_anom"].iloc[0]),
                          flood_area_km2=float(sub["flood_area_log"].iloc[0] and
                                               10 ** sub["flood_area_log"].iloc[0]),
                          dur_days=int((pd.to_datetime(tl[tl.year == e]["end_date"].iloc[0]) -
                                        pd.to_datetime(tl[tl.year == e]["start_date"].iloc[0])).days)))
    log(f"Event {e}: {ds_events[-1]['records']} records, deaths={ds_events[-1]['deaths']}, "
        f"houses_damaged={ds_events[-1]['houses_damaged']}")

# ----------------------------------------------------------------------------
# 8. Save outputs
# ----------------------------------------------------------------------------
oof = pd.DataFrame(dict(
    year=res_h["folds"], district=d["district"], province=d["province"],
    houses_damaged=res_h["yorig"], deaths=res_d["yorig"],
    houses_damaged_log=res_h["ylog"], deaths_log=res_d["ylog"],
    rain_anom=d["rain_anom"], flood_area_km2=10 ** d["flood_area_log"],
    gate_to_A=res_h["gates"],
    q_fold_houses=[res_h["results"]["gated"]["conformal"][int(f)] for f in res_h["folds"]],
    q_fold_deaths=[res_d["results"]["gated"]["conformal"][int(f)] for f in res_d["folds"]],
))
for name in MODEL_NAMES:
    oof[f"predlog_h_{name}"] = res_h["preds"][name]
    oof[f"predlog_d_{name}"] = res_d["preds"][name]
oof.to_csv(f"{OUT}/oof_predictions.csv", index=False)

def strip_nan(obj):
    if isinstance(obj, dict):
        return {str(k): strip_nan(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [strip_nan(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        v = float(obj)
        return None if (np.isnan(v) or np.isinf(v)) else v
    if isinstance(obj, float) and (np.isnan(obj) or np.isinf(obj)):
        return None
    return obj

results_json = dict(
    seed=SEED,
    versions=dict(python=sys.version.split()[0], sklearn=sklearn.__version__,
                  xgboost=xgb.__version__, lightgbm=lgb.__version__,
                  pandas=pd.__version__, numpy=np.__version__),
    dataset=dict(n_records=int(len(d)), n_districts=int(d["district"].nunique()),
                 events=ds_events, unseen_by_event=res_h["unseen"],
                 vardec_houses=res_h["vardec"], vardec_deaths=res_d["vardec"],
                 cumulative=tot),
    national=dict(pearson_deaths_rain=pr_death_rain, spearman_deaths_rain=sp_death_rain,
                  pearson_loss_area=pr_loss_area, spearman_loss_area=sp_loss_area,
                  pearson_houses_rain=pr_houses_rain, aid_ratio=aid),
    level_diag_houses=res_h["level_diag"],
    level_diag_deaths=res_d["level_diag"],
    shrink_diag_houses=res_h["shrink_diag"],
    shrink_diag_deaths=res_d["shrink_diag"],
    houses=res_h["results"],
    deaths=res_d["results"],
    houses_perm_test={k: [v[0], v[1]] for k, v in res_h["perm_test"].items()},
    deaths_perm_test={k: [v[0], v[1]] for k, v in res_d["perm_test"].items()},
    houses_betas={str(k): v for k, v in res_h["betas"].items()},
    deaths_betas={str(k): v for k, v in res_d["betas"].items()},
    gates_by_event={e: float(np.mean(res_h["gates"][res_h["folds"] == e])) for e in EVENTS},
    gates_by_event_deaths={e: float(np.mean(res_d["gates"][res_d["folds"] == e])) for e in EVENTS},
    oof_houses_log=res_h["ylog"].tolist(),
    oof_deaths_log=res_d["ylog"].tolist(),
    preds_houses={k: v.tolist() for k, v in res_h["preds"].items()},
    preds_deaths={k: v.tolist() for k, v in res_d["preds"].items()},
)
with open(f"{OUT}/results.json", "w") as fh:
    json.dump(strip_nan(results_json), fh, indent=1)

with open(f"{OUT}/run_log.txt", "w") as fh:
    fh.write("\n".join(LOG_LINES))

log(f"\nSaved outputs to {OUT}")
