"""Momentum audit. Adapted from QuantSkills under GPL-3.0-only, 2026-12-18."""
import math
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis

GAMMA = 0.5772156649015329
LOOKBACKS = list(range(5, 130, 5))


def _synthetic_prices(n=1500, phi=0.05, vol=0.012, seed=7):
    rng = np.random.default_rng(seed)
    eps = rng.normal(0, vol, n)
    r = np.zeros(n)
    for t in range(1, n):
        r[t] = phi * r[t - 1] + eps[t]
    idx = pd.bdate_range("2018-01-01", periods=n)
    return pd.Series(100 * np.exp(np.cumsum(r)), index=idx, name="SYN")


def momentum_position(prices, lookback):
    return np.sign(prices.pct_change(lookback)).fillna(0.0)


def trade_cost(turn, linear, impact):
    return turn * linear + impact * np.power(turn, 1.5)


def run_clean(prices, pos, linear, impact):
    ret = prices.pct_change().fillna(0.0)
    gross = pos.shift(1).fillna(0.0) * ret
    turn = pos.diff().abs().fillna(0.0)
    net = gross - trade_cost(turn, linear, impact)
    return gross, net, turn


def run_leaky(prices, pos):
    return pos * prices.pct_change().fillna(0.0)


def _nw_lrv(r, L):
    r = r - r.mean(); T = len(r)
    g0 = float(r @ r) / T; s = g0
    for k in range(1, L + 1):
        s += 2 * (1 - k / (L + 1)) * float(r[k:] @ r[:-k]) / T
    return max(s, 1e-18), max(g0, 1e-18)


def sharpe_stats(r, bw, freq=252):
    r = np.asarray(r, float); r = r[~np.isnan(r)]; T = len(r)
    out = dict(sr=0.0, t=0.0, ci=(0.0, 0.0), T=T, neff=float(T), vif=1.0)
    if T < 5 or r.std() == 0:
        return out
    mu = r.mean(); L = max(1, min(int(bw), T // 3))
    lrv, g0 = _nw_lrv(r, L); sd = math.sqrt(g0)
    vif = lrv / g0                                  # variance inflation
    se_mu = math.sqrt(lrv / T); t = mu / se_mu
    sr_ann = (mu / sd) * math.sqrt(freq)
    se_sr_ann = (se_mu / sd) * math.sqrt(freq)
    out.update(sr=sr_ann, t=t, ci=(sr_ann - 1.96 * se_sr_ann, sr_ann + 1.96 * se_sr_ann),
               T=T, neff=T / vif, vif=vif)
    return out


def metrics(r, freq=252):
    r = np.asarray(r, float); r = r[~np.isnan(r)]
    out = dict(ann=0.0, sharpe=0.0, sortino=0.0, mdd=0.0, calmar=0.0, hit=0.0)
    if len(r) == 0 or r.std() == 0:
        return out
    out["ann"] = r.mean() * freq
    out["sharpe"] = r.mean() / r.std() * math.sqrt(freq)
    dn = r[r < 0]
    out["sortino"] = (r.mean() / dn.std() * math.sqrt(freq)) if len(dn) and dn.std() > 0 else float("inf")
    eq = np.cumprod(1 + r); pk = np.maximum.accumulate(eq)
    out["mdd"] = float(((eq - pk) / pk).min())
    out["calmar"] = (out["ann"] / abs(out["mdd"])) if out["mdd"] < 0 else float("inf")
    out["hit"] = float((r > 0).mean())
    return out


def _sr_pp_vec(X):
    mu = X.mean(axis=0); sd = X.std(axis=0); sd[sd == 0] = np.nan
    return np.nan_to_num(mu / sd)


def cscv_pbo(R, S=10):
    T, N = R.shape; m = (T // S) * S; R = R[:m]
    blocks = np.array_split(np.arange(m), S); lams = []
    for combo in combinations(range(S), S // 2):
        ir = np.concatenate([blocks[i] for i in combo])
        orr = np.concatenate([blocks[i] for i in range(S) if i not in combo])
        is_sr, oos_sr = _sr_pp_vec(R[ir]), _sr_pp_vec(R[orr])
        ns = int(np.argmax(is_sr)); rank = int((oos_sr <= oos_sr[ns]).sum())
        w = min(max(rank / (N + 1), 1e-6), 1 - 1e-6)
        lams.append(math.log(w / (1 - w)))
    return float((np.array(lams) <= 0).mean()), np.array(lams)


def deflated_sharpe(sel_returns, all_sr_pp, N, T):
    r = np.asarray(sel_returns, float); r = r[~np.isnan(r)]; sd = r.std(ddof=1)
    if sd == 0 or T < 3:
        return 0.0, 0.0
    sr = r.mean() / sd; sk = float(skew(r)); ku = float(kurtosis(r, fisher=False))
    v = np.var(all_sr_pp, ddof=1)
    sr0 = math.sqrt(v) * ((1 - GAMMA) * norm.ppf(1 - 1.0 / N) + GAMMA * norm.ppf(1 - 1.0 / (N * math.e)))
    den = math.sqrt(max(1 - sk * sr + (ku - 1) / 4 * sr ** 2, 1e-9))
    return float(norm.cdf((sr - sr0) * math.sqrt(T - 1) / den)), sr0


def compute_path(prices, cost, impact, n_trials, S=10):
    n = len(prices); split = int(n * 0.7)
    cols, full_sr, scan = [], [], []
    for Lk in LOOKBACKS:
        pos = momentum_position(prices, Lk)
        _, net, _ = run_clean(prices, pos, cost, impact)
        cols.append(net.to_numpy())
        full_sr.append(net.mean() / net.std() if net.std() > 0 else 0.0)
        scan.append((Lk, metrics(net.iloc[:split])["sharpe"], metrics(net.iloc[split:])["sharpe"]))
    R = np.column_stack(cols)
    best = max(scan, key=lambda x: x[1]); L = best[0]
    pos = momentum_position(prices, L)
    gross, net, _ = run_clean(prices, pos, cost, impact)
    oos = sharpe_stats(net.iloc[split:], L)
    pbo, lam = cscv_pbo(R, S=S)
    dsr, sr0 = deflated_sharpe(net.to_numpy(), np.array(full_sr), N=n_trials, T=len(net))
    return dict(n=n, split=split, scan=scan, best=best, L=L, R=R, full_sr=full_sr,
                pos=pos, gross=gross, net=net, oos=oos, pbo=pbo, lam=lam, dsr=dsr, sr0=sr0)


def monte_carlo(M, cost, impact, n_trials, phi):
    pbos, dsrs, oos_sr, sig_pos = [], [], [], []
    for s in range(M):
        pr = _synthetic_prices(phi=phi, seed=1000 + s)
        r = compute_path(pr, cost, impact, n_trials)
        pbos.append(r["pbo"]); dsrs.append(r["dsr"]); oos_sr.append(r["oos"]["sr"])
        sig_pos.append(1.0 if r["oos"]["ci"][0] > 0 else 0.0)   # positive holdout interval
    q = lambda a, p: float(np.percentile(a, p))
    return dict(M=M,
                pbo=(np.median(pbos), q(pbos, 5), q(pbos, 95)),
                dsr=(np.median(dsrs), q(dsrs, 5), q(dsrs, 95)),
                oos=(np.median(oos_sr), q(oos_sr, 5), q(oos_sr, 95)),
                fdr=float(np.mean(sig_pos)))
