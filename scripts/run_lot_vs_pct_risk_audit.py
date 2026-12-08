import sys, time
import numpy as np
import pandas as pd
from pathlib import Path
from numba import njit
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

REPO_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_DIR / 'data'
ART_DIR = REPO_DIR / 'artifacts'
sys.path.insert(0, str(REPO_DIR / 'scripts'))
sys.path.insert(0, r'C:\Users\kingcuber\.gemini\antigravity\brain\60e3a597-47c2-40ce-b2b7-8a790e4fadde\scratch')

from run_the5ers_rule_b_audit import build_or_load_rule_b_trades, run_1h_the5ers_full_ledger


# Exact ICMarkets contract $/point per 1.00 standard lot (verified from MT5 tester report)
USD_PT_LOT = {
    'XAUUSD': 100.0,
    'EURUSD': 100000.0,
    'NQ':     1.0,
    'SPX500': 1.0,
    'DE40':   1.1558,
    'JPXJPY': 0.0064,
}

# Annual swap % of trade notional verified from MT5 2025-2026 report (conservative $0 short credit on Gold/EURUSD)
SWAP_ANN_PCT = {
    ('DE40', 'LONG'):   -0.0872, ('DE40', 'SHORT'):   -0.0276,
    ('NQ', 'LONG'):     -0.1091, ('NQ', 'SHORT'):     -0.0428,  # conservative short borrow
    ('JPXJPY', 'LONG'): -0.0878, ('JPXJPY', 'SHORT'): -0.0400,
    ('SPX500', 'LONG'): -0.1054, ('SPX500', 'SHORT'): -0.0400,
    ('XAUUSD', 'LONG'): -0.0463, ('XAUUSD', 'SHORT'):  0.0000,
    ('EURUSD', 'LONG'): -0.0221, ('EURUSD', 'SHORT'):  0.0000,
}

LOT_STEP = {
    'XAUUSD': 0.01, 'EURUSD': 0.01,
    'NQ': 0.1, 'SPX500': 0.1, 'DE40': 0.1, 'JPXJPY': 1.0,
}


def compute_fixed_lot_table(df_raw, ref_period='FULL'):
    """
    Calibrates 1.0x fixed lots per engine in strict proportion to strategy target weight
    ($350 Gold Manip, $150 the other 8 engines) based on median SL distance.
    """
    sub = df_raw if ref_period == 'FULL' else df_raw[df_raw['entry_dt'] >= '2024-01-01']
    lot_map = {}
    rows = []
    for eng, g in df_raw.groupby('engine'):
        asset = g['asset'].iloc[0]
        rw = float(g['risk_weight'].iloc[0])
        target_usd_1x = 100000.0 * rw  # $350 for GM, $150 for others
        g_sub = sub[sub['engine'] == eng]
        med_rk = float(g_sub['risk_points'].median())
        u_pt = USD_PT_LOT[asset]
        exact_lots = target_usd_1x / (med_rk * u_pt)
        step = LOT_STEP[asset]
        lots_rounded = max(step, round(exact_lots / step) * step)
        lot_map[eng] = lots_rounded
        rows.append((eng, asset, target_usd_1x, med_rk, exact_lots, lots_rounded))
    return lot_map, pd.DataFrame(rows, columns=['engine', 'asset', 'target_usd_1x', 'med_sl_pts', 'exact_lots', 'lots_1x'])


def build_fixed_lot_df(df_in, lot_map, use_notional_swap=True):
    """
    Re-computes every trade's effective risk_weight & frictions under constant lot sizing `lot_map[engine]`
    per $100,000 base equity, preserving exact spreads, ECN commissions, directional notional swaps,
    and heavy slippage stress.
    """
    df = df_in.copy()
    eff_rw = np.empty(len(df), dtype=float)
    r_real = np.empty(len(df), dtype=float)
    r_stress = np.empty(len(df), dtype=float)
    comm_1x = np.empty(len(df), dtype=float)
    swap_1x = np.empty(len(df), dtype=float)
    stress_1x = np.empty(len(df), dtype=float)

    extra_pts = {'DE40': 1.50, 'NQ': 0.50, 'SPX500': 0.40, 'JPXJPY': 10.0, 'XAUUSD': 0.30, 'EURUSD': 0.00006}

    # Recover EURUSD pre-swap R? In df_in, r_mult_preswap already has spread/comm/swap embedded; we adjust delta cleanly
    for i, r in df.iterrows():
        eng = r['engine']; a = r['asset']; d = r['direction']
        lots = lot_map[eng]
        u_pt = USD_PT_LOT[a]
        rk = max(float(r['risk_points']), 1e-6)
        ep = float(r['entry'])
        hd = float(r['hold_days'])

        # Actual $ risked on THIS trade at fixed lots (`lots`) on $100k account:
        actual_risk_usd = lots * rk * u_pt
        eff_rw[i] = actual_risk_usd / 100000.0

        # Pre-swap return in R (and EURUSD embedded costs are in R already)
        r_pre = float(r['r_mult_preswap'])

        # Commission
        if a == 'XAUUSD':
            c_usd = -7.05 * lots
            c_r = c_usd / actual_risk_usd
        elif a == 'EURUSD':
            # Already embedded in r_pre at -$7.00/lot; record scaled $ for reporting
            c_usd = -7.00 * lots
            c_r = 0.0
        else:
            c_usd = 0.0
            c_r = 0.0

        # Swaps: notional-linked MT5 annual rate across actual holding time (or embedded for EURUSD)
        if a == 'EURUSD':
            # Keep EURUSD embedded swap in r_pre; scale dollar estimate by lot ratio
            scale_ratio = eff_rw[i] / float(r['risk_weight'])
            sw_usd = float(r['swap_usd_1x']) * scale_ratio
            sw_r = 0.0
        else:
            notional = lots * ep * u_pt
            sw_usd = notional * SWAP_ANN_PCT[(a, d)] * (hd / 365.25)
            sw_r = sw_usd / actual_risk_usd

        rb = r_pre + c_r + sw_r

        if eng == 'Gold Manipulation':
            slip_r = 0.020 + (0.30 / rk)
        else:
            slip_r = extra_pts[a] / rk
        sw_buf_r = 0.10 * abs(sw_usd) / actual_risk_usd
        rst = rb - slip_r - sw_buf_r

        r_real[i] = rb
        r_stress[i] = rst
        comm_1x[i] = c_usd
        swap_1x[i] = sw_usd
        stress_1x[i] = -(slip_r + sw_buf_r) * actual_risk_usd

    df['orig_risk_weight'] = df['risk_weight']
    df['risk_weight'] = eff_rw
    df['fixed_lots_1x'] = [lot_map[e] for e in df['engine']]
    df['r_mult'] = r_real
    df['r_mult_stress'] = r_stress
    df['comm_usd_1x'] = comm_1x
    df['swap_usd_1x'] = swap_1x
    df['stress_usd_1x'] = stress_1x
    return df


@njit
def _sim_1h_nb(
    n_h, en_start, en_end, en_tids, ex_start, ex_end, ex_tids,
    t_asset, t_dir, t_rw, t_rmult, t_ep, t_rk, t_tpcap,
    px_hi, px_lo, mult, compounding, start_cap
):
    bal = start_cap
    n_tr = len(t_rw)
    tr_risk_usd = np.zeros(n_tr, dtype=np.float64)
    active = np.zeros(n_tr, dtype=np.int32)
    n_act = 0

    closed_eq = np.empty(n_h, dtype=np.float64)
    worst_eq = np.empty(n_h, dtype=np.float64)

    pk_c = start_cap
    mdd_c = 0.0
    pk_f = start_cap
    mdd_f = 0.0
    max_open = 0
    max_lev = 0.0
    pk_c_h = 0
    max_uw_h = 0

    for h in range(n_h):
        base_sz = bal if compounding else start_cap
        for idx in range(en_start[h], en_end[h]):
            tid = en_tids[idx]
            tr_risk_usd[tid] = base_sz * t_rw[tid] * mult
            active[n_act] = tid
            n_act += 1

        if n_act > max_open:
            max_open = n_act

        if n_act > 0 and bal > 0.0:
            tot_not = 0.0
            for k in range(n_act):
                tid = active[k]
                tot_not += (tr_risk_usd[tid] / t_rk[tid]) * t_ep[tid]
            lv = tot_not / bal
            if lv > max_lev:
                max_lev = lv

        for idx in range(ex_start[h], ex_end[h]):
            tid = ex_tids[idx]
            pnl = tr_risk_usd[tid] * t_rmult[tid]
            bal += pnl
            if bal < 1.0:
                bal = 1.0
            # Remove tid from active
            for k in range(n_act):
                if active[k] == tid:
                    active[k] = active[n_act - 1]
                    n_act -= 1
                    break

        # 1H floating MTM MAE
        w_open = 0.0
        for k in range(n_act):
            tid = active[k]
            a_i = t_asset[tid]
            d_i = t_dir[tid]
            wp = px_lo[a_i, h] if d_i == 1 else px_hi[a_i, h]
            raw_r = ((wp - t_ep[tid]) if d_i == 1 else (t_ep[tid] - wp)) / t_rk[tid]
            if raw_r < -1.05:
                raw_r = -1.05
            elif raw_r > t_tpcap[tid]:
                raw_r = t_tpcap[tid]
            w_open += raw_r * tr_risk_usd[tid]

        cur_w = bal + w_open
        if cur_w < 1.0:
            cur_w = 1.0
        closed_eq[h] = bal
        worst_eq[h] = cur_w

        if bal >= pk_c:
            pk_c = bal
            pk_c_h = h
        else:
            dd = (pk_c - bal) / pk_c * 100.0 if compounding else (pk_c - bal) / start_cap * 100.0
            if dd > mdd_c:
                mdd_c = dd
            uw = h - pk_c_h
            if uw > max_uw_h:
                max_uw_h = uw

        if cur_w > pk_f:
            pk_f = cur_w
        dd_f = (pk_f - cur_w) / pk_f * 100.0 if compounding else (pk_f - cur_w) / start_cap * 100.0
        if dd_f > mdd_f:
            mdd_f = dd_f

    return closed_eq, bal, mdd_c, mdd_f, max_open, max_lev, max_uw_h


def prep_numba_context(df_tr, h1_idx, px_map):
    df_s = df_tr.sort_values('exit_dt').reset_index(drop=True)
    h1_ns = h1_idx.to_numpy(dtype='datetime64[h]')
    en_h = np.clip(np.searchsorted(h1_ns, df_s['entry_dt'].to_numpy(dtype='datetime64[h]'), side='left'), 0, len(h1_idx) - 1)
    ex_h = np.clip(np.searchsorted(h1_ns, df_s['exit_dt'].to_numpy(dtype='datetime64[h]'), side='left'), 0, len(h1_idx) - 1)
    n_h = len(h1_idx)

    # CSR arrays for fast Numba dispatch
    en_order = np.argsort(en_h, kind='stable')
    en_sorted = en_h[en_order]
    en_start = np.zeros(n_h, dtype=np.int32)
    en_end = np.zeros(n_h, dtype=np.int32)
    cur = 0
    for h in range(n_h):
        en_start[h] = cur
        while cur < len(en_sorted) and en_sorted[cur] == h:
            cur += 1
        en_end[h] = cur

    ex_order = np.argsort(ex_h, kind='stable')
    ex_sorted = ex_h[ex_order]
    ex_start = np.zeros(n_h, dtype=np.int32)
    ex_end = np.zeros(n_h, dtype=np.int32)
    cur = 0
    for h in range(n_h):
        ex_start[h] = cur
        while cur < len(ex_sorted) and ex_sorted[cur] == h:
            cur += 1
        ex_end[h] = cur

    assets = sorted(px_map.keys())
    a_map = {a: i for i, a in enumerate(assets)}
    px_hi = np.vstack([px_map[a][1] for a in assets])
    px_lo = np.vstack([px_map[a][2] for a in assets])

    t_asset = np.array([a_map[a] for a in df_s['asset']], dtype=np.int32)
    t_dir = np.where(df_s['direction'] == 'LONG', 1, -1).astype(np.int32)
    t_rw = df_s['risk_weight'].to_numpy(np.float64)
    t_r = df_s['r_mult'].to_numpy(np.float64)
    t_rst = df_s['r_mult_stress'].to_numpy(np.float64)
    t_ep = df_s['entry'].to_numpy(np.float64)
    t_rk = np.maximum(df_s['risk_points'].to_numpy(np.float64), 1e-6)
    t_tp = df_s['tp_cap'].to_numpy(np.float64)
    yrs = (df_s['exit_dt'].max() - df_s['exit_dt'].min()).days / 365.25

    return dict(
        n_h=n_h, en_start=en_start, en_end=en_end, en_tids=en_order.astype(np.int32),
        ex_start=ex_start, ex_end=ex_end, ex_tids=ex_order.astype(np.int32),
        t_asset=t_asset, t_dir=t_dir, t_rw=t_rw, t_r=t_r, t_rst=t_rst,
        t_ep=t_ep, t_rk=t_rk, t_tp=t_tp, px_hi=px_hi, px_lo=px_lo, yrs=yrs
    )


def run_fast_sim(ctx, h1_idx, mult, use_stress=False, compounding=True, start_cap=100000.0):
    r_arr = ctx['t_rst'] if use_stress else ctx['t_r']
    ce, bal, mdd_c, mdd_f, max_op, max_lv, max_uwh = _sim_1h_nb(
        ctx['n_h'], ctx['en_start'], ctx['en_end'], ctx['en_tids'],
        ctx['ex_start'], ctx['ex_end'], ctx['ex_tids'],
        ctx['t_asset'], ctx['t_dir'], ctx['t_rw'], r_arr, ctx['t_ep'], ctx['t_rk'], ctx['t_tp'],
        ctx['px_hi'], ctx['px_lo'], mult, compounding, start_cap
    )
    yrs = ctx['yrs']
    ann = ((bal / start_cap) ** (1.0 / yrs) - 1.0) * 100.0 if compounding else ((bal - start_cap) / start_cap) / yrs * 100.0

    eq_s = pd.Series(ce, index=h1_idx)
    bd = pd.bdate_range('2015-01-01', '2026-11-13')
    d_eq = eq_s.resample('1D').last().reindex(bd).ffill().fillna(start_cap)
    d_ret = d_eq.pct_change().dropna() if compounding else (d_eq.diff().dropna() / start_cap)
    sh = (d_ret.mean() / d_ret.std() * np.sqrt(252)) if d_ret.std() > 0 else 0.0
    cal = ann / mdd_f if mdd_f > 0 else 0.0

    all_m = pd.period_range('2015-01', '2026-11', freq='M')
    m_end = eq_s.groupby(eq_s.index.to_period('M')).last().reindex(all_m).ffill().fillna(start_cap)
    prev_m = m_end.shift(1).fillna(start_cap)
    m_ret = ((m_end / prev_m - 1.0) * 100.0) if compounding else ((m_end - prev_m) / start_cap * 100.0)
    m_usd = m_end - prev_m
    return dict(end_eq=bal, net=bal-start_cap, ann=ann, mdd_c=mdd_c, mdd_1h=mdd_f, sh=sh, cal=cal,
                max_open=max_op, max_lev=max_lv, max_uw_days=int(max_uwh/24), m_end=m_end, m_ret=m_ret, m_usd=m_usd, eq_s=eq_s)


def print_monthly(title, res, compounding=True):
    m_end = res['m_end']; m_ret = res['m_ret']
    pos_cnt = int((m_ret > 0).sum())
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    print(f"\n=== {title} ===")
    print(f"  End=${res['end_eq']:,.0f} (Net ${res['net']:+,.0f}) | {'CAGR' if compounding else 'Ann'}={res['ann']:.2f}% | ClsDD=-{res['mdd_c']:.2f}% | 1H_DD=-{res['mdd_1h']:.2f}% | Sh={res['sh']:.2f} | Cal={res['cal']:.2f} | PosMo={pos_cnt}/{len(m_ret)} ({pos_cnt/len(m_ret)*100:.1f}%) | MeanMo={m_ret.mean():+.2f}% | Best={m_ret.max():+.2f}% | Worst={m_ret.min():+.2f}% | MaxLev={res['max_lev']:.1f}x")
    print(f"{'Year':>4} | " + " | ".join(f"{m:>6}" for m in months) + f" | {'YrRet':>7} | {'YrCash':>9} | {'EndEq':>11}")
    print("-" * 134)
    prev_y = 100000.0
    for y in range(2015, 2027):
        vals = [f"{m_ret[pd.Period(f'{y}-{mo:02d}', freq='M')]:+5.1f}%" if pd.Period(f'{y}-{mo:02d}', freq='M') in m_ret.index else f"{'---':>6}" for mo in range(1, 13)]
        y_end = m_end[pd.Period(f"{y}-11" if y == 2026 else f"{y}-12", freq='M')]
        y_cash = y_end - prev_y
        y_ret = ((y_end / prev_y - 1.0) * 100.0) if compounding else (y_cash / 1000.0)
        print(f"{y:4d} | " + " | ".join(vals) + f" | {y_ret:+6.1f}% | ${y_cash:+8,.0f} | ${y_end:10,.0f}")
        prev_y = y_end


def main():
    t0 = time.time()
    _, h1_idx, px_map = build_or_load_rule_b_trades()
    df_unres = pd.read_parquet(DATA_DIR / 'unrestricted_9e_trades_2015_2026.parquet')
    df_ruleb = pd.read_parquet(DATA_DIR / 'rule_b_9e_full_friction_2015_2026.parquet')
    for d in (df_unres, df_ruleb):
        d['entry_dt'] = pd.to_datetime(d['entry_dt']).dt.tz_localize(None)
        d['exit_dt'] = pd.to_datetime(d['exit_dt']).dt.tz_localize(None)

    # 1. Calibrate proportional Fixed Lots (A: 2015-26 Median SL, B: 2024-26 Live ATR Median SL)
    lot_full, tbl_full = compute_fixed_lot_table(df_unres, 'FULL')
    lot_live, tbl_live = compute_fixed_lot_table(df_unres, 'LIVE_24_26')

    print("=" * 130)
    print("1. PROPORTIONAL FIXED-LOT TABLE (@ 1.0x BASE: $350 Gold Manip / $150 the Other 8 Engines)")
    print("=" * 130)
    merged = tbl_full.merge(tbl_live[['engine', 'med_sl_pts', 'lots_1x']], on='engine', suffixes=('_full', '_24_26'))
    for _, r in merged.iterrows():
        print(f"  {r['engine']:30s} ({r['asset']:6s}) | Target=${r['target_usd_1x']:3.0f} | Full-Hist MedSL={r['med_sl_pts_full']:7.3f} -> Lots={r['lots_1x_full']:6.2f} | 2024-26 MedSL={r['med_sl_pts_24_26']:7.3f} -> Lots={r['lots_1x_24_26']:6.2f}")

    # Build Fixed-Lot versions (both Unrestricted & Rule B)
    df_un_lot_full = build_fixed_lot_df(df_unres, lot_full)
    df_rb_lot_full = build_fixed_lot_df(df_ruleb, lot_full)
    df_un_lot_live = build_fixed_lot_df(df_unres, lot_live)
    df_rb_lot_live = build_fixed_lot_df(df_ruleb, lot_live)

    print("\n" + "=" * 130)
    print("2. SIZING FRICTION SUMMARY (@ 1.0x FIXED $100K | % RISK vs FIXED LOTS)")
    print("=" * 130)
    for lbl, dfv in [
        ("UNRESTRICTED — Dynamic % Risk", df_unres),
        ("UNRESTRICTED — Fixed Lots (Hist Med)", df_un_lot_full),
        ("UNRESTRICTED — Fixed Lots (2024-26 Live)", df_un_lot_live),
        ("RULE B       — Dynamic % Risk", df_ruleb),
        ("RULE B       — Fixed Lots (Hist Med)", df_rb_lot_full),
        ("RULE B       — Fixed Lots (2024-26 Live)", df_rb_lot_live),
    ]:
        pre = (dfv['r_mult_preswap'] * dfv['risk_weight'] * 100000.0).sum()
        cm = dfv['comm_usd_1x'].sum(); sw = dfv['swap_usd_1x'].sum()
        net = (dfv['r_mult'] * dfv['risk_weight'] * 100000.0).sum()
        st = (dfv['r_mult_stress'] * dfv['risk_weight'] * 100000.0).sum()
        w = (dfv['r_mult'] * dfv['risk_weight']).loc[dfv['r_mult'] > 0].sum()
        l = abs((dfv['r_mult'] * dfv['risk_weight']).loc[dfv['r_mult'] <= 0].sum())
        max_tr_risk_usd = (dfv['risk_weight'] * 100000.0).max()
        print(f"  {lbl:40s} | Pre=${pre:+8,.0f} | Comm=${cm:+6,.0f} | Swap=${sw:+8,.0f} | BaseNet=${net:+8,.0f} (PF {w/l:.2f}) | Stress=${st:+8,.0f} | Max1TradeRisk=${max_tr_risk_usd:,.0f}")

    # Prep Numba contexts
    ctxs = {
        'UN_PCT':  prep_numba_context(df_unres, h1_idx, px_map),
        'UN_LF':   prep_numba_context(df_un_lot_full, h1_idx, px_map),
        'UN_LL':   prep_numba_context(df_un_lot_live, h1_idx, px_map),
        'RB_PCT':  prep_numba_context(df_ruleb, h1_idx, px_map),
        'RB_LF':   prep_numba_context(df_rb_lot_full, h1_idx, px_map),
        'RB_LL':   prep_numba_context(df_rb_lot_live, h1_idx, px_map),
    }

    print("\n" + "=" * 130)
    print("3. FULL RISK PROFILE MATRIX: % RISK vs FIXED LOTS (FLAT & COMPOUNDED) — BOTH UNRESTRICTED & RULE B")
    print("=" * 130)
    tiers = [("1.0x Safe Base", 1.0), ("1.25x Sweet", 1.25), ("1.5x Mildly Risky", 1.5), ("2.0x Moderate Risky", 2.0), ("3.0x High Risky", 3.0)]
    for tlbl, mult in tiers:
        print(f"\n  [{tlbl}]")
        for m_lbl, key in [
            ("Unrestricted | % Risk",          'UN_PCT'),
            ("Unrestricted | Lots (HistMed)",  'UN_LF'),
            ("Unrestricted | Lots (24-26Live)",'UN_LL'),
            ("Rule B       | % Risk",          'RB_PCT'),
            ("Rule B       | Lots (HistMed)",  'RB_LF'),
            ("Rule B       | Lots (24-26Live)",'RB_LL'),
        ]:
            rc = run_fast_sim(ctxs[key], h1_idx, mult, False, True)
            rf = run_fast_sim(ctxs[key], h1_idx, mult, False, False)
            rs = run_fast_sim(ctxs[key], h1_idx, mult, True, True)
            print(
                f"    {m_lbl:32s} | COMP: End=${rc['end_eq']:10,.0f} ({rc['ann']:5.2f}%, 1H_DD=-{rc['mdd_1h']:5.2f}%, Sh={rc['sh']:.2f}, Lev={rc['max_lev']:4.1f}x, Stress=${rs['end_eq']:9,.0f}) | "
                f"FLAT: End=${rf['end_eq']:8,.0f} (${rf['m_usd'].mean():+5,.0f}/mo, 1H_DD=-{rf['mdd_1h']:5.2f}%, Sh={rf['sh']:.2f})"
            )

    print("\n" + "=" * 130)
    print("4. SUB-PERIOD DIAGNOSTIC (2015-2019 LOW-ATR vs 2020-2023 vs 2024-2026 HIGH-ATR @ 1.0x COMP)")
    print("=" * 130)
    for m_lbl, dfv in [
        ("Unrestricted | % Risk", df_unres),
        ("Unrestricted | Lots (HistMed)", df_un_lot_full),
        ("Unrestricted | Lots (24-26Live)", df_un_lot_live),
        ("Rule B       | % Risk", df_ruleb),
        ("Rule B       | Lots (HistMed)", df_rb_lot_full),
    ]:
        parts = []
        for pl, y0, y1 in [("2015-19", 2015, 2019), ("2020-23", 2020, 2023), ("2024-26", 2024, 2026)]:
            sub = dfv[(dfv['exit_dt'].dt.year >= y0) & (dfv['exit_dt'].dt.year <= y1)].copy()
            c_sub = prep_numba_context(sub, h1_idx, px_map)
            r_sub = run_fast_sim(c_sub, h1_idx, 1.0, False, True)
            parts.append(f"{pl}: {r_sub['ann']:5.2f}%/yr (1H_DD -{r_sub['mdd_1h']:4.1f}%, Sh {r_sub['sh']:.2f})")
        print(f"  {m_lbl:32s} | " + " | ".join(parts))

    # Prop-Firm 1H Test on The5ers High Stakes (Rule B Fixed Lots vs Rule B % Risk)
    print("\n" + "=" * 130)
    print("5. THE5ERS HIGH STAKES ($100K, STRICT $4K CAP, MONTH-END + SCALING) — RULE B: % RISK vs FIXED LOTS")
    print("=" * 130)
    for slbl, dfv in [
        ("Rule B | % Risk (Baseline)", df_ruleb),
        ("Rule B | Fixed Lots (HistMed)", df_rb_lot_full),
        ("Rule B | Fixed Lots (2024-26 Live)", df_rb_lot_live),
    ]:
        for plbl, m1, m2, mf in [("Safe (1.5/1.25->1.0x)", 1.50, 1.25, 1.00), ("Sweet (2.0/1.5->1.25x)", 2.00, 1.50, 1.25)]:
            res = run_1h_the5ers_full_ledger(dfv, h1_idx, px_map, m1, m2, mf, payout_mode='MONTH_END', use_scaling=True)
            print(f"  {slbl:36s} | {plbl:23s} | Net=${res['net']:+8,.0f} | Wired=${res['wired']:8,.0f} ({res['chks']:2d} chks) | Blow={res['be']}/{res['bf']} | Fund={res['fund_pct']:4.1f}% | MaxTier=${res['max_tier']/1000:.0f}k")

    # Monthly Ledgers for Unrestricted Lots (HistMed & Live24-26 @ 1.0x and 1.5x)
    print_monthly("UNRESTRICTED FIXED LOTS (HIST-MEDIAN CALIBRATED) COMP — 1.0x (ALL REAL FRICTION)", run_fast_sim(ctxs['UN_LF'], h1_idx, 1.0, False, True), True)
    print_monthly("UNRESTRICTED FIXED LOTS (HIST-MEDIAN CALIBRATED) FLAT $100K — 1.0x", run_fast_sim(ctxs['UN_LF'], h1_idx, 1.0, False, False), False)
    print_monthly("UNRESTRICTED FIXED LOTS (2024-26 LIVE CALIBRATED) COMP — 1.0x", run_fast_sim(ctxs['UN_LL'], h1_idx, 1.0, False, True), True)
    print_monthly("UNRESTRICTED FIXED LOTS (2024-26 LIVE CALIBRATED) COMP — 1.5x", run_fast_sim(ctxs['UN_LL'], h1_idx, 1.5, False, True), True)

    # Chart: % Risk vs Fixed Lots (Equity & Drawdown)
    rc_pct = run_fast_sim(ctxs['UN_PCT'], h1_idx, 1.0, False, True)
    rc_lf  = run_fast_sim(ctxs['UN_LF'],  h1_idx, 1.0, False, True)
    rc_ll  = run_fast_sim(ctxs['UN_LL'],  h1_idx, 1.0, False, True)
    rc_rb_pct = run_fast_sim(ctxs['RB_PCT'], h1_idx, 1.0, False, True)
    rc_rb_lf  = run_fast_sim(ctxs['RB_LF'],  h1_idx, 1.0, False, True)

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 4.8), dpi=140)
    fig.patch.set_facecolor('#0d1117')
    for ax in axes:
        ax.set_facecolor('#161b22'); ax.tick_params(colors='#c9d1d9')
        ax.spines['bottom'].set_color('#30363d'); ax.spines['left'].set_color('#30363d')
        ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)

    for lbl, r, col, ls in [
        (f"Unrestricted % Risk (${r_v['end_eq']/1000:.0f}k, Sh {r_v['sh']:.2f})" if False else "Unres % Risk", rc_pct, '#58a6ff', '-'),
    ]:
        pass
    curves = [
        (f"Unres % Risk (${rc_pct['end_eq']/1000:.0f}k | DD -{rc_pct['mdd_1h']:.1f}% | Sh {rc_pct['sh']:.2f})", rc_pct['eq_s'].resample('W').last(), '#58a6ff', '-'),
        (f"Unres Fixed Lots Hist (${rc_lf['end_eq']/1000:.0f}k | DD -{rc_lf['mdd_1h']:.1f}% | Sh {rc_lf['sh']:.2f})", rc_lf['eq_s'].resample('W').last(), '#f0883e', '-'),
        (f"Unres Fixed Lots 24-26 (${rc_ll['end_eq']/1000:.0f}k | DD -{rc_ll['mdd_1h']:.1f}% | Sh {rc_ll['sh']:.2f})", rc_ll['eq_s'].resample('W').last(), '#d29922', '--'),
        (f"Rule B % Risk (${rc_rb_pct['end_eq']/1000:.0f}k | DD -{rc_rb_pct['mdd_1h']:.1f}% | Sh {rc_rb_pct['sh']:.2f})", rc_rb_pct['eq_s'].resample('W').last(), '#3fb950', '-'),
        (f"Rule B Fixed Lots Hist (${rc_rb_lf['end_eq']/1000:.0f}k | DD -{rc_rb_lf['mdd_1h']:.1f}% | Sh {rc_rb_lf['sh']:.2f})", rc_rb_lf['eq_s'].resample('W').last(), '#f85149', '--'),
    ]
    for lbl, s, col, ls in curves:
        axes[0].plot(s.index, s.values / 1000.0, color=col, ls=ls, lw=1.7, label=lbl)
        dd = (s / s.cummax() - 1.0) * 100.0
        axes[1].plot(s.index, dd.values, color=col, ls=ls, lw=1.4, label=lbl.split('(')[0].strip())
    axes[0].set_yscale('log')
    axes[0].set_title("$100k Personal 1.0x Comp: Dynamic % Risk vs Proportional Fixed Lots", color='#f0f6fc', fontsize=10)
    axes[0].set_ylabel("Equity ($k, log)", color='#c9d1d9'); axes[0].legend(facecolor='#161b22', labelcolor='#f0f6fc', fontsize=7.5)
    axes[1].set_title("Drawdown Profile: ATR % Risk vs Fixed Lots", color='#f0f6fc', fontsize=10)
    axes[1].set_ylabel("Drawdown (%)", color='#c9d1d9'); axes[1].legend(facecolor='#161b22', labelcolor='#f0f6fc', fontsize=8)
    plt.tight_layout()
    plt.savefig(ART_DIR / 'lot_sizing_vs_pct_risk.png', facecolor=fig.get_facecolor())
    plt.close(fig)

    print(f"\nCompleted Fixed-Lot vs %-Risk Audit in {time.time() - t0:.1f}s.")


if __name__ == '__main__':
    main()
