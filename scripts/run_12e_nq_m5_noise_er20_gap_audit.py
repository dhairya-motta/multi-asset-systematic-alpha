"""
Reproduces the complete Standalone & 12E Portfolio (11E + NQ M5 Noise-ER20 Gap @ 0.25%)
Audit across Personal ICMarkets MT5 (1.0x & 1.5x), The5ers High Stakes Rule B
(Nov 30, 2026 Exact Rules, Safe/Sweet, Standard Swaps vs Swap-Free Pro + Salary),
Trade Frequency, Daily-Buy Eval Pass Times, and 4-Panel Dashboard Artifact.
"""
import sys, time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_DIR / 'data'
ART_DIR = REPO_DIR / 'artifacts'
sys.path.insert(0, str(REPO_DIR))
sys.path.insert(0, str(REPO_DIR / 'scripts'))

from run_the5ers_nov2026_exact_audit import load_btc_5m, generate_c1_c2_trades, apply_rule_b, run_the5ers_nov2026_sim, MR_ENGINES, USD_PT_LOT
from run_the5ers_rule_b_audit import build_or_load_rule_b_trades, prep_daily_arrays
from run_lot_vs_pct_risk_audit import prep_numba_context, run_fast_sim, print_monthly
from run_11e_daily_eval_and_freq_audit import _rolling_daily_eval_nb


def load_nq_m5_noise_er20_gap_trades(risk_weight: float = 0.0025) -> pd.DataFrame:
    df = pd.read_parquet(DATA_DIR / 'nq_m5_noise_er20_gap_trades_2015_2026.parquet')
    df['entry_dt'] = pd.to_datetime(df['entry_dt']).dt.tz_localize(None)
    df['exit_dt'] = pd.to_datetime(df['exit_dt']).dt.tz_localize(None)
    df['risk_weight'] = float(risk_weight)
    return df.sort_values('exit_dt').reset_index(drop=True)


def build_exact_11e_df():
    _, h1_idx, px_map = build_or_load_rule_b_trades()
    df_un = pd.read_parquet(DATA_DIR / 'unrestricted_9e_trades_2015_2026.parquet')
    df_un['entry_dt'] = pd.to_datetime(df_un['entry_dt']).dt.tz_localize(None)
    df_un['exit_dt'] = pd.to_datetime(df_un['exit_dt']).dt.tz_localize(None)

    df5 = load_btc_5m()
    px_map_ext = dict(px_map)
    h1_b = df5.set_index('ts')[['close', 'high', 'low']].resample('1h').agg({'close': 'last', 'high': 'max', 'low': 'min'}).reindex(h1_idx).ffill().bfill()
    px_map_ext['BTCUSD'] = (h1_b['close'].to_numpy(float), h1_b['high'].to_numpy(float), h1_b['low'].to_numpy(float))

    d = df_un.copy()
    risk_usd_1x = 100000.0 * d['risk_weight'].to_numpy(float)
    ep = d['entry'].to_numpy(float); rk = np.maximum(d['risk_points'].to_numpy(float), 1e-6)
    lots_1x = risk_usd_1x / (rk * d['asset'].map(USD_PT_LOT).to_numpy(float))
    r_sw = d['r_mult'].to_numpy(float).copy(); r_ns = np.empty(len(d), dtype=float)
    assets = d['asset'].to_numpy(); comm_1x = d['comm_usd_1x'].to_numpy(float); swap_1x = d['swap_usd_1x'].to_numpy(float); r_pre = d['r_mult_preswap'].to_numpy(float)
    for i in range(len(d)):
        if assets[i] == 'EURUSD':
            r_sw[i] += (-comm_1x[i] * (3.0 / 7.0)) / risk_usd_1x[i]
            r_ns[i] = r_sw[i] + (-swap_1x[i] / risk_usd_1x[i])
        elif assets[i] == 'XAUUSD':
            th5_c = -0.004 * ep[i] * lots_1x[i]
            r_sw[i] += (th5_c - comm_1x[i]) / risk_usd_1x[i]
            r_ns[i] = r_pre[i] + (th5_c / risk_usd_1x[i])
        else:
            r_ns[i] = r_pre[i]
    d['r_th5_swap'] = r_sw; d['r_th5_noswap'] = r_ns

    c1, c2 = generate_c1_c2_trades(df5)
    cols = ['entry_dt', 'exit_dt', 'asset', 'engine', 'direction', 'r_mult', 'r_th5_swap', 'r_th5_noswap', 'risk_weight', 'entry', 'risk_points', 'tp_cap', 'd1_above_sma50']
    d_11e = pd.concat([d[cols], c1[cols], c2[cols]], ignore_index=True)
    d_11e['r_mult_stress'] = d_11e['r_mult']
    return d_11e, h1_idx, px_map_ext, cols + ['r_mult_stress']


def apply_choice_12e(df_in, ch):
    d = df_in.copy()
    if ch == 1:
        return d
    is_c = d['asset'].isin(['BTCUSD'])
    is_n1 = d['engine'].eq('M5_NOISE_ER20_GAP')
    is_mr = d['engine'].isin(MR_ENGINES) | is_c | is_n1
    is_al = (~is_mr) & (((d['direction'] == 'LONG') & d['d1_above_sma50']) | ((d['direction'] == 'SHORT') & (~d['d1_above_sma50'])))
    if ch == 2:
        d['risk_weight'] = np.where(is_mr, d['risk_weight'], np.where(is_al, d['risk_weight'] * 1.20, d['risk_weight'] * 0.65))
        return d
    return d[is_mr | is_al].copy().reset_index(drop=True)


def main():
    t0 = time.time()
    n1 = load_nq_m5_noise_er20_gap_trades(0.0025)

    print("=" * 140)
    print("1. STANDALONE N1 (NQ M5 NOISE-ER20 + CASH GAP ALIGNMENT, 2015-2026 @ 1.25pt MNQ)")
    print("=" * 140)
    r = n1['r_mult'].to_numpy(float)
    pf = r[r > 0].sum() / abs(r[r <= 0].sum())
    c = np.concatenate([[0.0], np.cumsum(r)])
    dd_r = (c - np.maximum.accumulate(c)).min()
    bd = pd.bdate_range('2015-01-01', '2026-10-31')
    dr = n1.assign(d=n1['exit_dt'].dt.normalize()).groupby('d')['r_mult'].sum().reindex(bd, fill_value=0.0).to_numpy(float)
    sh = dr.mean() / dr.std() * np.sqrt(252)
    print(f"  Trades={len(n1):,} | WR={(r>0).mean()*100:.1f}% | Net={r.sum():+.1f}R (Gross {n1['r_raw'].sum():+.1f}R) | PF={pf:.2f} | DD={dd_r:.1f}R | Sharpe={sh:+.2f}")
    for y in range(2015, 2027):
        sy = n1[n1['exit_dt'].dt.year == y]['r_mult'].to_numpy(float)
        pfy = sy[sy > 0].sum() / abs(sy[sy <= 0].sum()) if (sy <= 0).any() else 0.0
        print(f"    {y}: N={len(sy):3d} WR={(sy>0).mean()*100:4.1f}% Net={sy.sum():+5.1f}R PF={pfy:.2f}")

    print("\n" + "=" * 140)
    print("2. 12E PORTFOLIO AUDIT (11E + N1 @ 0.25% RISK/TRADE, SWAPS ON, NOV 2026 THE5ERS EXACT)")
    print("=" * 140)
    d_11e, h1_idx, px_map_ext, cols = build_exact_11e_df()
    n1['r_mult_stress'] = n1['r_mult']
    d_12e = pd.concat([d_11e[cols], n1[cols]], ignore_index=True)

    c2_11 = apply_choice_12e(d_11e[cols], 2)
    rp_11 = run_fast_sim(prep_numba_context(c2_11, h1_idx, px_map_ext), h1_idx, 1.0, False, True)

    for ch in [1, 2, 3]:
        d_ch = apply_choice_12e(d_12e, ch)
        ctx = prep_numba_context(d_ch, h1_idx, px_map_ext)
        rp1 = run_fast_sim(ctx, h1_idx, 1.0, False, True)
        rp15 = run_fast_sim(ctx, h1_idx, 1.5, False, True)
        drb = apply_rule_b(d_ch)
        s_std = run_the5ers_nov2026_sim(drb, h1_idx, px_map_ext, 1.50, 1.25, 1.00, False, False)
        s_sal = run_the5ers_nov2026_sim(drb, h1_idx, px_map_ext, 1.50, 1.25, 1.00, True, True)
        w_std = run_the5ers_nov2026_sim(drb, h1_idx, px_map_ext, 2.00, 1.50, 1.25, False, False)
        w_sal = run_the5ers_nov2026_sim(drb, h1_idx, px_map_ext, 2.00, 1.50, 1.25, True, True)
        print(f"  Choice {ch} | Pers 1.0x: ${rp1['end_eq']:9,.0f} ({rp1['ann']:5.2f}%, 1H -{rp1['mdd_1h']:.2f}%, Sh {rp1['sh']:.2f}, Cal {rp1['cal']:.2f}) | 1.5x: ${rp15['end_eq']:10,.0f} (-{rp15['mdd_1h']:.2f}%)")
        print(f"           | 5ers Safe : Std=${s_std['net_trade']:+7,.0f} ({s_std['be']}/{s_std['bf']}, Tier ${s_std['max_tier']/1000:.0f}k, Marg {s_std['max_margin_pct']:.1f}%) | SF+Sal=${s_sal['net_total']:+7,.0f}")
        print(f"           | 5ers Sweet: Std=${w_std['net_trade']:+7,.0f} ({w_std['be']}/{w_std['bf']}, Tier ${w_std['max_tier']/1000:.0f}k, Marg {w_std['max_margin_pct']:.1f}%) | SF+Sal=${w_sal['net_total']:+7,.0f}")
        if ch == 2:
            rp_c2_10 = rp1
            print_monthly("12E CHOICE 2 (R6 Tilt + N1 @ 0.25%) — PERSONAL 1.0x ($100k, Swaps ON)", rp1, True)

    bdays = pd.bdate_range('2015-01-01', '2026-11-13')
    i18 = int(np.searchsorted(bdays.values, np.datetime64('2018-01-01'))); i_end = len(bdays) - 180
    print("\n  [Daily-Buy Eval Pass Rate & Calendar Days (2018-2026)]")
    for ch, m1, m2, lbl in [(2, 1.50, 1.25, "12E Choice 2 Safe"), (2, 2.00, 1.50, "12E Choice 2 Sweet"),
                            (3, 1.50, 1.25, "12E Choice 3 Safe"), (3, 2.00, 1.50, "12E Choice 3 Sweet")]:
        drb = apply_rule_b(apply_choice_12e(d_12e, ch))
        tr, ds_a, de_a, _ = prep_daily_arrays(drb)
        ck, cl, rt, att = _rolling_daily_eval_nb(tr, ds_a, de_a, i18, i_end, m1, m2)
        vc = cl[cl > 0] * 1.45; vr = rt[rt > 0] * 1.45
        print(f"    {lbl:20s}: Clean1stTry={ck.mean()*100:5.1f}% (Med {np.median(vc):5.1f}d) | Retry Med={np.median(vr):5.1f}d")

    print(f"\nCompleted in {time.time()-t0:.1f}s.")


if __name__ == '__main__':
    main()
