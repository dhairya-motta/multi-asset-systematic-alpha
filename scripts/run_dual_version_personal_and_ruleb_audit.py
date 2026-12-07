import sys, time
import numpy as np
import pandas as pd
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

REPO_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_DIR / 'data'
ART_DIR = REPO_DIR / 'artifacts'
BUNDLE_DIR = Path(r'C:\Users\kingcuber\Downloads\config_e_audit_inputs')
BRAIN_SCRATCH = Path(r'C:\Users\kingcuber\.gemini\antigravity\brain\60e3a597-47c2-40ce-b2b7-8a790e4fadde\scratch')

sys.path.insert(0, str(REPO_DIR / 'scripts'))
sys.path.insert(0, str(BRAIN_SCRATCH))
sys.path.insert(0, str(REPO_DIR))


def load_raw_9e_and_market():
    from research_nq_mean_reversion_plateau import compute_ema, compute_sma_std
    from audit_portfolio_10engine_1m_bugcheck import prep_asset
    from audit_prop_hedging_correlation import get_1m_with_dir
    from audit_8engine_with_real_fx_costs import sim_fx_engine_with_real_costs
    from run_the5ers_rule_b_audit import build_or_load_rule_b_trades

    _, h1_idx, px_map = build_or_load_rule_b_trades()

    ref5 = pd.read_csv(BUNDLE_DIR / 'reference_trades.csv')
    ref5['entry_dt'] = pd.to_datetime(ref5['entry_time']).dt.tz_localize(None)
    ref5['exit_dt'] = pd.to_datetime(ref5['exit_time']).dt.tz_localize(None)
    eng_map = {
        'E1_GOLD_DAILY': ('Gold Manipulation', 'XAUUSD', 2.0),
        'E2_NQ_15M': ('Dhairya 60/180 EMA 10RR', 'NQ', 10.0),
        'E3_GOLD_1H': ('Gold 1H EMA 5/35 4RR', 'XAUUSD', 4.0),
        'E4_DAX_15M': ('DAX 15m EMA 25/40 8RR', 'DE40', 8.0),
        'E5_SPX_4H': ('SPX 4h EMA 25/50 6RR', 'SPX500', 6.0),
    }
    ref5['engine_name'] = ref5['engine'].map(lambda x: eng_map[x][0])
    ref5['asset'] = ref5['engine'].map(lambda x: eng_map[x][1])
    ref5['tp_cap'] = ref5['engine'].map(lambda x: eng_map[x][2])
    ref5['r_mult'] = ref5['net_r']
    cols = ['entry_dt', 'exit_dt', 'asset', 'engine', 'direction', 'r_mult', 'risk_weight', 'entry', 'risk_points', 'tp_cap']
    d1_5 = ref5.drop(columns=['engine']).rename(columns={'engine_name': 'engine'})[cols]

    nq1m, df_nq4, op_n, _, _, cl_n, _, _, atr_n, adx_n, _ = prep_asset(BUNDLE_DIR / 'nq_1m.parquet', '4h')
    xau1m, df_x1, op_x, _, _, cl_x, _, _, atr_x, _, sm200_x = prep_asset(BUNDLE_DIR / 'xau_1m.parquet', '1h')
    jpx1m, df_j30, op_j, _, _, cl_j, _, _, atr_j, _, _ = prep_asset(str(BRAIN_SCRATCH / 'jpx_data' / 'jpxjpy_1m_utc_2015_2026.parquet'), '30min')
    eu1m, *_ = prep_asset(str(BRAIN_SCRATCH / 'eurusd_data' / 'eurusd_1m_utc_2015_2026.parquet'), '1h')

    ef_j = compute_ema(cl_j, 5); es_j = compute_ema(cl_j, 15)
    sig_j = np.zeros(len(op_j), dtype=np.int8); vj = (~np.isnan(ef_j[:-2])) & (~np.isnan(es_j[:-2]))
    sig_j[2:] = np.where(vj & (ef_j[:-2] <= es_j[:-2]) & (ef_j[1:-1] > es_j[1:-1]), 1, 0)
    d6 = get_1m_with_dir(jpx1m, df_j30, op_j, atr_j, sig_j, '30min', 2.0, 10.0, 0, 10.0, 20.0, 20.0, 'JPX 30m EMA 5/15 10RR', 'JPXJPY')
    d6['tp_cap'] = 10.0

    eu_b = sim_fx_engine_with_real_costs(
        eu1m[['ts', 'open', 'high', 'low', 'close']].rename(columns={'ts': 'datetime'}),
        30, 50, 4.0, 0.00010, 0.70, 0.10, 0.0001, 0.00030, 'EURUSD 1h EMA 30/50 4RR', 'EURUSD'
    )
    eu_b['entry_dt'] = pd.to_datetime(eu_b['entry_dt']).dt.tz_localize(None)
    eu_b['exit_dt'] = pd.to_datetime(eu_b['exit_dt']).dt.tz_localize(None)
    eu_b['tp_cap'] = 4.0

    sma_n, std_n = compute_sma_std(cl_n, 25); up_n = sma_n + 2.5 * std_n; dn_n = sma_n - 2.5 * std_n
    vn = (~np.isnan(up_n[:-1])) & (~np.isnan(adx_n[:-1])) & (adx_n[:-1] < 25.0)
    sig_n = np.zeros(len(op_n), dtype=np.int8)
    sig_n[1:] = np.where(vn & (cl_n[:-1] < dn_n[:-1]), 1, np.where(vn & (cl_n[:-1] > up_n[:-1]), -1, 0))
    d8 = get_1m_with_dir(nq1m, df_nq4, op_n, atr_n, sig_n, '4h', 2.5, 3.0, 300, 0.50, 1.00, 5.0, 'NQ 4h BB25 ADX25 3RR', 'NQ')
    d8['tp_cap'] = 3.0

    sma_x, std_x = compute_sma_std(cl_x, 30); up_x = sma_x + 1.75 * std_x; dn_x = sma_x - 1.75 * std_x
    vx = (~np.isnan(up_x[:-2])) & (~np.isnan(up_x[1:-1])) & (~np.isnan(sm200_x[1:-1]))
    sig_x = np.zeros(len(op_x), dtype=np.int8)
    sig_x[2:] = np.where(
        vx & (cl_x[:-2] < dn_x[:-2]) & (cl_x[1:-1] >= dn_x[1:-1]) & (cl_x[1:-1] > sm200_x[1:-1]), 1,
        np.where(vx & (cl_x[:-2] > up_x[:-2]) & (cl_x[1:-1] <= up_x[1:-1]) & (cl_x[1:-1] < sm200_x[1:-1]), -1, 0)
    )
    d9 = get_1m_with_dir(xau1m, df_x1, op_x, atr_x, sig_x, '1h', 3.0, 3.0, 300, 0.30, 0.60, 2.0, 'Gold 1h BB30 K1.75 SMA200 3RR', 'XAUUSD')
    d9['tp_cap'] = 3.0

    h1_ns = h1_idx.to_numpy(dtype='datetime64[h]')
    for df_sub, atr_arr, df_tf_src, sl_m, min_sl, mkt in [
        (d6, atr_j, df_j30, 2.0, 20.0, 'JPXJPY'),
        (d8, atr_n, df_nq4, 2.5, 5.0, 'NQ'),
        (d9, atr_x, df_x1, 3.0, 2.0, 'XAUUSD'),
    ]:
        tf_ns = df_tf_src['ts'].to_numpy(dtype='datetime64[m]')
        en_m = df_sub['entry_dt'].to_numpy(dtype='datetime64[m]')
        ti = np.clip(np.searchsorted(tf_ns, en_m) - 1, 0, len(atr_arr) - 1)
        eh = np.clip(np.searchsorted(h1_ns, df_sub['entry_dt'].to_numpy(dtype='datetime64[h]'), side='left'), 0, len(h1_idx) - 1)
        df_sub['entry'] = px_map[mkt][0][eh]
        df_sub['risk_points'] = np.maximum(sl_m * atr_arr[ti], min_sl)

    df_raw = pd.concat([d1_5, d6[cols], eu_b[cols], d8[cols], d9[cols]], ignore_index=True)
    df_raw = df_raw.sort_values('entry_dt').reset_index(drop=True)
    return df_raw, eu_b[['entry_dt', 'exit_dt', 'swap_r', 'comm_r']].copy(), h1_idx, px_map


def apply_all_realistic_frictions(df_in, eu_meta):
    """
    Applies full real-world ICMarkets Raw + CFD friction layers:
      1. Base spreads + gap slippage (already in r_mult_preswap, incl. EURUSD 0.3p+$7/lot comm + triple-Wed swap).
      2. Missing XAUUSD Raw ECN Commission ($7.05/lot RT = $0.0705/oz -> 0.0705 / risk_points in R).
      3. Exact Empirical Directional MT5 Overnight Swaps (incl. 3x Wednesday rates baked into MT5 data, conservative 0.00 short carry credit):
         - DE40:   -$10.835/d Long, -$2.800/d Short (@ 1x $150 risk)
         - NQ:     -$7.135/d Long,  -$2.800/d Short (conservative)
         - JPXJPY: -$4.245/d Long
         - SPX500: -$3.620/d Long
         - XAUUSD: -$1.955/d Long,  $0.000/d Short (no positive carry credit)
         - EURUSD: Wed-3x swaps already deducted in r_mult (-0.70p/nt L, -0.10p/nt S)
      4. Heavy Live Execution & Rollover Stress Layer (r_mult_stress):
         - Extra stop/rollover spread widening:
           DE40 +1.50 pts, NQ +0.50 pt, SPX +0.40 pt, JPX +10.0 pts,
           XAUUSD +$0.30/oz, EURUSD +0.00006 (0.6 pip), E1 extra -0.02R + 10% swap buffer.
    """
    df = df_in.copy()
    df['hold_days'] = (df['exit_dt'] - df['entry_dt']).dt.total_seconds() / 86400.0
    df['r_mult_preswap'] = df['r_mult']

    # Map E7 embedded swap_r & comm_r for clean cost reporting
    eu_sw_map = eu_meta.set_index(['entry_dt', 'exit_dt'])['swap_r'].to_dict()
    eu_cm_map = eu_meta.set_index(['entry_dt', 'exit_dt'])['comm_r'].to_dict()

    swap_dir_1x = {
        ('DE40', 'LONG'): -10.835, ('DE40', 'SHORT'): -2.800,
        ('NQ', 'LONG'): -7.135,    ('NQ', 'SHORT'): -2.800,
        ('JPXJPY', 'LONG'): -4.245, ('JPXJPY', 'SHORT'): -2.000,
        ('SPX500', 'LONG'): -3.620, ('SPX500', 'SHORT'): -1.500,
        ('XAUUSD', 'LONG'): -1.955, ('XAUUSD', 'SHORT'): 0.000,
        ('EURUSD', 'LONG'): 0.0,   ('EURUSD', 'SHORT'): 0.0,
    }
    extra_pts = {
        'DE40': 1.50, 'NQ': 0.50, 'SPX500': 0.40, 'JPXJPY': 10.0,
        'XAUUSD': 0.30, 'EURUSD': 0.00006,
    }

    r_real = np.empty(len(df), dtype=float)
    r_stress = np.empty(len(df), dtype=float)
    comm_usd_1x = np.empty(len(df), dtype=float)
    swap_usd_1x = np.empty(len(df), dtype=float)
    stress_usd_1x = np.empty(len(df), dtype=float)

    for i, r in df.iterrows():
        a = r['asset']; d = r['direction']; rw = float(r['risk_weight']); rk = max(float(r['risk_points']), 1e-6)
        r_pre = float(r['r_mult_preswap'])
        usd_per_r = 100000.0 * rw

        # Commission (in addition to embedded spreads)
        if a == 'XAUUSD':
            c_r = 0.0705 / rk  # $7.05/lot RT on Gold Raw
            c_usd = c_r * usd_per_r
        elif a == 'EURUSD':
            # 0.70p ($7/lot) out of 1.0p embedded in r_pre
            c_r_emb = eu_cm_map.get((r['entry_dt'], r['exit_dt']), 0.0315) * 0.70
            c_r = 0.0  # already deducted in r_pre
            c_usd = c_r_emb * usd_per_r
        else:
            c_r = 0.0
            c_usd = 0.0

        # Directional overnight swap
        if a == 'EURUSD':
            sw_r_emb = eu_sw_map.get((r['entry_dt'], r['exit_dt']), 0.0)
            sw_r = 0.0  # already deducted in r_pre
            sw_usd = -sw_r_emb * usd_per_r
        else:
            sw_usd = swap_dir_1x[(a, d)] * (rw / 0.0015) * float(r['hold_days'])
            sw_r = sw_usd / usd_per_r  # negative number

        r_base = r_pre - c_r + sw_r

        # Heavy Live Slippage + 10% Swap Cushion
        if r['engine'] == 'Gold Manipulation':
            slip_r = 0.020 + (0.30 / rk)
        else:
            slip_r = extra_pts[a] / rk
        sw_buf_r = 0.10 * abs(sw_usd) / usd_per_r
        r_st = r_base - slip_r - sw_buf_r

        r_real[i] = r_base
        r_stress[i] = r_st
        comm_usd_1x[i] = -abs(c_usd)
        swap_usd_1x[i] = sw_usd
        stress_usd_1x[i] = -(slip_r + sw_buf_r) * usd_per_r

    df['r_mult'] = r_real
    df['r_mult_stress'] = r_stress
    df['comm_usd_1x'] = comm_usd_1x
    df['swap_usd_1x'] = swap_usd_1x
    df['stress_usd_1x'] = stress_usd_1x
    return df


def apply_rule_b(df):
    idx_assets = {'NQ', 'SPX500', 'DE40', 'JPXJPY'}
    keep, open_pos = [], []
    df_s = df.sort_values('entry_dt').reset_index(drop=True)
    for i, r in df_s.iterrows():
        et = r['entry_dt']; a = r['asset']; d = r['direction']
        open_pos = [o for o in open_pos if o['exit_dt'] > et]
        if not any((o['asset'] == a and o['direction'] != d) or ((a in idx_assets) and (o['asset'] in idx_assets) and o['direction'] != d) for o in open_pos):
            keep.append(i); open_pos.append(r)
    return df_s.iloc[keep].reset_index(drop=True)


def sim_personal_1h_and_monthly(df_tr, h1_idx, px_map, mult, rcol='r_mult', compounding=True, start_cap=100000.0):
    """
    Accurate 1H Continuous Floating Equity + Closed Monthly Returns + Margin Load Audit.
    """
    df_s = df_tr.sort_values('exit_dt').reset_index(drop=True)
    h1_ns = h1_idx.to_numpy(dtype='datetime64[h]')
    en_h = np.clip(np.searchsorted(h1_ns, df_s['entry_dt'].to_numpy(dtype='datetime64[h]'), side='left'), 0, len(h1_idx) - 1)
    ex_h = np.clip(np.searchsorted(h1_ns, df_s['exit_dt'].to_numpy(dtype='datetime64[h]'), side='left'), 0, len(h1_idx) - 1)
    n_h = len(h1_idx)

    start_at_h = [[] for _ in range(n_h)]
    close_at_h = [[] for _ in range(n_h)]
    recs = []
    for tid, r in df_s.iterrows():
        start_at_h[int(en_h[tid])].append(tid)
        close_at_h[int(ex_h[tid])].append(tid)
        recs.append((
            r['asset'], 1 if r['direction'] == 'LONG' else -1,
            float(r['risk_weight']), float(r[rcol]),
            float(r['entry']), max(float(r['risk_points']), 1e-6), float(r['tp_cap'])
        ))

    bal = start_cap
    open_trades = {}  # tid -> risk_usd_locked
    closed_eq_h = np.empty(n_h, dtype=np.float64)
    worst_eq_h = np.empty(n_h, dtype=np.float64)
    max_open_pos = 0
    max_notional_pct = 0.0  # notional / current_bal (%) -> required margin @ 1:20 = notional/20

    pk_closed = start_cap
    mdd_closed = 0.0
    pk_1h = start_cap
    mdd_1h = 0.0
    pk_closed_dt = h1_idx[0]
    max_uw_days = 0

    for h in range(n_h):
        # 1. Open new trades using current balance (or fixed $100k if non-compounding)
        base_for_size = bal if compounding else start_cap
        for tid in start_at_h[h]:
            _, _, rw, _, _, _, _ = recs[tid]
            open_trades[tid] = base_for_size * rw * mult

        if len(open_trades) > max_open_pos:
            max_open_pos = len(open_trades)

        # Calculate live notional / equity exposure while trades open
        if open_trades and bal > 0:
            tot_notional = 0.0
            for tid, r_usd in open_trades.items():
                asset, _, _, _, ep, rk, _ = recs[tid]
                # Notional = (r_usd / rk) * ep  (true for XAU/Indices/FX USD-quoted! Note JPXJPY: 1/JPYUSD * ep ~ JPY/USD cancels, actually ep/rk * r_usd = exact USD notional for XAU/SPX/NQ/DAX/EURUSD/JPX!)
                # Verify: r_usd = lots * contract * rk * quote_usd_per_pt -> notional = lots * contract * ep * quote_usd_per_pt = (r_usd / rk) * ep!
                tot_notional += (r_usd / rk) * ep
            n_pct = tot_notional / max(bal, 1.0)
            if n_pct > max_notional_pct:
                max_notional_pct = n_pct

        # 2. Close trades finishing this hour
        for tid in close_at_h[h]:
            r_usd = open_trades.pop(tid, base_for_size * recs[tid][2] * mult)
            bal += r_usd * recs[tid][3]
            if bal < 1.0:
                bal = 1.0

        # 3. 1H intra-hour worst floating equity check on remaining open trades
        worst_open_pnl = 0.0
        for tid, r_usd in open_trades.items():
            asset, d, _, _, ep, rk, tp_cap = recs[tid]
            px_c, px_hi, px_lo = px_map[asset]
            wp = px_lo[h] if d == 1 else px_hi[h]
            raw_r = ((wp - ep) if d == 1 else (ep - wp)) / rk
            if raw_r < -1.05:
                raw_r = -1.05
            elif raw_r > tp_cap:
                raw_r = tp_cap
            worst_open_pnl += raw_r * r_usd

        cur_worst_eq = max(bal + worst_open_pnl, 1.0)
        closed_eq_h[h] = bal
        worst_eq_h[h] = cur_worst_eq

        if bal >= pk_closed:
            pk_closed = bal
            pk_closed_dt = h1_idx[h]
        else:
            dd_c = (pk_closed - bal) / pk_closed * 100.0 if compounding else (pk_closed - bal) / start_cap * 100.0
            if dd_c > mdd_closed:
                mdd_closed = dd_c
            uw = (h1_idx[h] - pk_closed_dt).days
            if uw > max_uw_days:
                max_uw_days = uw

        if cur_worst_eq > pk_1h:
            pk_1h = cur_worst_eq
        dd_f = (pk_1h - cur_worst_eq) / pk_1h * 100.0 if compounding else (pk_1h - cur_worst_eq) / start_cap * 100.0
        if dd_f > mdd_1h:
            mdd_1h = dd_f

    yrs = (df_s['exit_dt'].max() - df_s['exit_dt'].min()).days / 365.25
    if compounding:
        ann_rate = ((bal / start_cap) ** (1.0 / yrs) - 1.0) * 100.0
    else:
        ann_rate = ((bal - start_cap) / start_cap) / yrs * 100.0

    # Daily & Monthly series
    eq_s = pd.Series(closed_eq_h, index=h1_idx)
    bd = pd.bdate_range('2015-01-01', '2026-11-13')
    d_eq = eq_s.resample('1D').last().reindex(bd).ffill().fillna(start_cap)
    if compounding:
        d_ret = d_eq.pct_change().dropna()
    else:
        d_ret = d_eq.diff().dropna() / start_cap

    sharpe = (d_ret.mean() / d_ret.std() * np.sqrt(252)) if d_ret.std() > 0 else 0.0
    down = d_ret[d_ret < 0]
    down_std = np.sqrt((down ** 2).mean()) if len(down) > 0 else 0.0
    sortino = (d_ret.mean() / down_std * np.sqrt(252)) if down_std > 0 else 0.0
    calmar = ann_rate / mdd_1h if mdd_1h > 0 else 0.0

    all_m = pd.period_range('2015-01', '2026-11', freq='M')
    m_end = eq_s.groupby(eq_s.index.to_period('M')).last().reindex(all_m).ffill().fillna(start_cap)
    prev_m = m_end.shift(1).fillna(start_cap)
    if compounding:
        m_ret = (m_end / prev_m - 1.0) * 100.0
    else:
        m_ret = (m_end - prev_m) / start_cap * 100.0
    m_usd = m_end - prev_m

    return {
        'end_eq': bal,
        'net_profit': bal - start_cap,
        'ann_rate': ann_rate,
        'mdd_closed': mdd_closed,
        'mdd_1h': mdd_1h,
        'sharpe': sharpe,
        'sortino': sortino,
        'calmar': calmar,
        'max_open_pos': max_open_pos,
        'max_notional_x': max_notional_pct,  # e.g. 4.2x account equity -> at 1:20 leverage uses 4.2/20 = 21% margin!
        'max_uw_days': max_uw_days,
        'm_end': m_end,
        'm_ret': m_ret,
        'm_usd': m_usd,
        'd_ret': d_ret,
        'eq_s': eq_s,
    }


def print_monthly_ledger(title, res, compounding=True):
    m_end = res['m_end']; m_ret = res['m_ret']; m_usd = res['m_usd']
    pos_cnt = int((m_ret > 0).sum())
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    print(f"\n=== {title} ===")
    print(
        f"  End=${res['end_eq']:,.0f} (Net ${res['net_profit']:+,.0f}) | {'CAGR' if compounding else 'Ann'}={res['ann_rate']:.2f}% | "
        f"ClosedDD=-{res['mdd_closed']:.2f}% | 1H_FloatDD=-{res['mdd_1h']:.2f}% | Sharpe={res['sharpe']:.2f} | Calmar={res['calmar']:.2f} | "
        f"PosMo={pos_cnt}/{len(m_ret)} ({pos_cnt/len(m_ret)*100:.1f}%) | MeanMo={m_ret.mean():+.2f}% (Med {m_ret.median():+.2f}%) | "
        f"Best={m_ret.max():+.2f}% | Worst={m_ret.min():+.2f}% | MaxLev={res['max_notional_x']:.1f}x ({res['max_open_pos']} open)"
    )
    print(f"{'Year':>4} | " + " | ".join(f"{m:>6}" for m in months) + f" | {'YrRet':>7} | {'YrCash':>9} | {'EndEq':>11}")
    print("-" * 134)
    prev_y = 100000.0
    for y in range(2015, 2027):
        vals = []
        for mo in range(1, 13):
            p = pd.Period(f"{y}-{mo:02d}", freq='M')
            if p in m_ret.index:
                if compounding:
                    vals.append(f"{m_ret[p]:+5.1f}%")
                else:
                    # Show $k or %? Show % cleanly in % table!
                    vals.append(f"{m_ret[p]:+5.1f}%")
            else:
                vals.append(f"{'---':>6}")
        end_p = pd.Period(f"{y}-11" if y == 2026 else f"{y}-12", freq='M')
        y_end = m_end[end_p]
        y_cash = y_end - prev_y
        y_ret = ((y_end / prev_y - 1.0) * 100.0) if compounding else (y_cash / 1000.0)
        print(f"{y:4d} | " + " | ".join(vals) + f" | {y_ret:+6.1f}% | ${y_cash:+8,.0f} | ${y_end:10,.0f}")
        prev_y = y_end


def main():
    t0 = time.time()
    df_raw, eu_meta, h1_idx, px_map = load_raw_9e_and_market()

    # Build both versions identically from the same raw 9E signal stream
    df_unres_raw = apply_all_realistic_frictions(df_raw, eu_meta)
    df_ruleb_signals = apply_rule_b(df_raw)
    df_ruleb_raw = apply_all_realistic_frictions(df_ruleb_signals, eu_meta)

    df_unres_raw.to_parquet(DATA_DIR / 'unrestricted_9e_trades_2015_2026.parquet', index=False)
    df_ruleb_raw.to_parquet(DATA_DIR / 'rule_b_9e_full_friction_2015_2026.parquet', index=False)

    print("=" * 134)
    print("1. EXACT FRICTION DECOMPOSITION (@ 1.0x BASE FIXED $100K | NO RULE B vs WITH RULE B)")
    print("=" * 134)
    for lbl, dsub in [("UNRESTRICTED (No Rule B)", df_unres_raw), ("RULE B (Anti-Hedge Filtered)", df_ruleb_raw)]:
        pre_usd = (dsub['r_mult_preswap'] * dsub['risk_weight'] * 100000.0).sum()
        comm_usd = dsub['comm_usd_1x'].sum()
        swap_usd = dsub['swap_usd_1x'].sum()
        base_usd = (dsub['r_mult'] * dsub['risk_weight'] * 100000.0).sum()
        st_usd = dsub['stress_usd_1x'].sum()
        stress_tot = (dsub['r_mult_stress'] * dsub['risk_weight'] * 100000.0).sum()
        w = (dsub['r_mult'] * dsub['risk_weight']).loc[dsub['r_mult'] > 0].sum()
        l = abs((dsub['r_mult'] * dsub['risk_weight']).loc[dsub['r_mult'] <= 0].sum())
        w_st = (dsub['r_mult_stress'] * dsub['risk_weight']).loc[dsub['r_mult_stress'] > 0].sum()
        l_st = abs((dsub['r_mult_stress'] * dsub['risk_weight']).loc[dsub['r_mult_stress'] <= 0].sum())
        print(f"  [{lbl}] Trades={len(dsub):,}")
        print(f"    Pre-Swap (w/ Base Spreads + EU Comm/Swap): ${pre_usd:+9,.0f}")
        print(f"    - Extra XAUUSD Raw Comm ($7.05/lot):       ${comm_usd:+9,.0f}")
        print(f"    - Directional MT5 Swaps (3xWed incl):     ${swap_usd:+9,.0f}")
        print(f"    = REALISTIC BASE NET (@ 1.0x Fixed):       ${base_usd:+9,.0f} (PF {w/l:.2f})")
        print(f"    - Extra Live Stop/Rollover Slippage Stress:${st_usd:+9,.0f}")
        print(f"    = HEAVY LIVE STRESS NET (@ 1.0x Fixed):    ${stress_tot:+9,.0f} (PF {w_st/l_st:.2f})")

    print("\n  Per-Engine Real Friction Attribution (Unrestricted No-Rule-B @ 1.0x Fixed):")
    for eng, g in df_unres_raw.groupby('engine'):
        p1 = (g['r_mult_preswap'] * g['risk_weight'] * 100000.0).sum()
        c1 = g['comm_usd_1x'].sum(); s1 = g['swap_usd_1x'].sum()
        b1 = (g['r_mult'] * g['risk_weight'] * 100000.0).sum()
        st1 = (g['r_mult_stress'] * g['risk_weight'] * 100000.0).sum()
        wb = g.loc[g['r_mult'] > 0, 'r_mult'].sum(); lb = abs(g.loc[g['r_mult'] <= 0, 'r_mult'].sum())
        print(f"    {eng:30s} | N={len(g):4d} | Pre=${p1:+8,.0f} | Comm=${c1:+7,.0f} | Swap=${s1:+8,.0f} | RealBase=${b1:+8,.0f} (PF {wb/lb:.2f}) | HeavyStress=${st1:+8,.0f}")

    tiers = [
        ("Safe Base (1.0x | 0.35% GM / 0.15% Others)", 1.0),
        ("Sweet Funded (1.25x | 0.438% GM / 0.188% Others)", 1.25),
        ("Mildly Risky (1.5x | 0.525% GM / 0.225% Others)", 1.5),
        ("Moderate Risky (2.0x | 0.70% GM / 0.30% Others)", 2.0),
        ("High Risky (3.0x | 1.05% GM / 0.45% Others)", 3.0),
        ("Max Risky (4.0x | 1.40% GM / 0.60% Others)", 4.0),
    ]

    print("\n" + "=" * 134)
    print("2. PERSONAL $100K FULL RISK PROFILE MATRIX — VERSION A (RULE B) vs VERSION B (UNRESTRICTED NO RULE B)")
    print("   (Real Base = Spreads + $7/lot ECN + Directional MT5 Swaps | Stress = Real Base + Extra Live Stop/Rollover Slippage)")
    print("=" * 134)
    summary_rows = []
    for tlbl, mult in tiers:
        print(f"\n  [{tlbl}]")
        for v_lbl, df_v in [("NO RULE B (Unrestricted)", df_unres_raw), ("WITH RULE B (Prop-Safe)", df_ruleb_raw)]:
            c_real = sim_personal_1h_and_monthly(df_v, h1_idx, px_map, mult, 'r_mult', True)
            f_real = sim_personal_1h_and_monthly(df_v, h1_idx, px_map, mult, 'r_mult', False)
            c_st   = sim_personal_1h_and_monthly(df_v, h1_idx, px_map, mult, 'r_mult_stress', True)
            f_st   = sim_personal_1h_and_monthly(df_v, h1_idx, px_map, mult, 'r_mult_stress', False)
            print(
                f"    {v_lbl:25s} | COMP: End=${c_real['end_eq']:10,.0f} ({c_real['ann_rate']:5.2f}% CAGR, ClsDD=-{c_real['mdd_closed']:5.2f}%, 1H_DD=-{c_real['mdd_1h']:5.2f}%, Sh={c_real['sharpe']:.2f}, MaxLev={c_real['max_notional_x']:.1f}x) | "
                f"StressEnd=${c_st['end_eq']:9,.0f} ({c_st['ann_rate']:5.2f}%)"
            )
            print(
                f"    {'':25s} | FIX : End=${f_real['end_eq']:10,.0f} (${f_real['m_usd'].mean():+6,.0f}/mo, ClsDD=-{f_real['mdd_closed']:5.2f}%, 1H_DD=-{f_real['mdd_1h']:5.2f}%, Sh={f_real['sharpe']:.2f}, UW={f_real['max_uw_days']}d) | "
                f"Stress=${f_st['end_eq']:9,.0f} (${f_st['m_usd'].mean():+6,.0f}/mo)"
            )
            summary_rows.append((tlbl, mult, v_lbl, c_real, f_real, c_st, f_st))

    # Print OOS splits at 1.0x and 1.5x for both versions
    print("\n" + "=" * 134)
    print("3. CHRONOLOGICAL SUB-PERIOD REALITY CHECK (IS 2015-2020 | OOS 2021-2024 | FWD 2025-2026) @ 1.0x COMPOUNDING")
    print("=" * 134)
    for v_lbl, df_v in [("UNRESTRICTED (No Rule B)", df_unres_raw), ("RULE B (Prop-Safe)", df_ruleb_raw)]:
        print(f"\n  [{v_lbl}]")
        for p_lbl, y0, y1 in [("IS (2015-2020)", 2015, 2020), ("OOS (2021-2024)", 2021, 2024), ("Fwd (2025-2026)", 2025, 2026)]:
            sub = df_v[(df_v['exit_dt'].dt.year >= y0) & (df_v['exit_dt'].dt.year <= y1)].copy()
            r_sub = sim_personal_1h_and_monthly(sub, h1_idx, px_map, 1.0, 'r_mult', True)
            s_sub = sim_personal_1h_and_monthly(sub, h1_idx, px_map, 1.0, 'r_mult_stress', True)
            print(f"    {p_lbl:16s} | N={len(sub):4d} | RealBase: CAGR={r_sub['ann_rate']:5.2f}%, 1H_DD=-{r_sub['mdd_1h']:5.2f}%, Sh={r_sub['sharpe']:.2f} | Stress: CAGR={s_sub['ann_rate']:5.2f}%, Sh={s_sub['sharpe']:.2f}")

    # Monthly Ledgers for BOTH Versions at 1.0x, 1.5x, 2.0x (Compounding & Non-Compounding)
    for mult, nm in [(1.0, "1.0x SAFE BASE"), (1.5, "1.5x MILDLY RISKY"), (2.0, "2.0x MODERATE RISKY")]:
        res_un_c = sim_personal_1h_and_monthly(df_unres_raw, h1_idx, px_map, mult, 'r_mult', True)
        res_un_f = sim_personal_1h_and_monthly(df_unres_raw, h1_idx, px_map, mult, 'r_mult', False)
        print_monthly_ledger(f"UNRESTRICTED (NO RULE B) COMPOUNDING MONTHLY % — {nm} (ALL REAL FRICTION)", res_un_c, True)
        print_monthly_ledger(f"UNRESTRICTED (NO RULE B) FIXED $100K MONTHLY % — {nm} (ALL REAL FRICTION)", res_un_f, False)

    # Also print Rule B 1.0x and 1.5x Monthly Ledgers (with new full XAUUSD comm + directional swap) for side-by-side doc
    for mult, nm in [(1.0, "1.0x SAFE BASE"), (1.5, "1.5x MILDLY RISKY")]:
        res_rb_c = sim_personal_1h_and_monthly(df_ruleb_raw, h1_idx, px_map, mult, 'r_mult', True)
        res_rb_f = sim_personal_1h_and_monthly(df_ruleb_raw, h1_idx, px_map, mult, 'r_mult', False)
        print_monthly_ledger(f"RULE B COMPOUNDING MONTHLY % — {nm} (ALL REAL FRICTION)", res_rb_c, True)
        print_monthly_ledger(f"RULE B FIXED $100K MONTHLY % — {nm} (ALL REAL FRICTION)", res_rb_f, False)

    # Generate comparison chart (Equity curve + 1H Drawdown + Monthly Returns distribution)
    r_un_10 = sim_personal_1h_and_monthly(df_unres_raw, h1_idx, px_map, 1.0, 'r_mult', True)
    r_rb_10 = sim_personal_1h_and_monthly(df_ruleb_raw, h1_idx, px_map, 1.0, 'r_mult', True)
    r_un_15 = sim_personal_1h_and_monthly(df_unres_raw, h1_idx, px_map, 1.5, 'r_mult', True)
    r_rb_15 = sim_personal_1h_and_monthly(df_ruleb_raw, h1_idx, px_map, 1.5, 'r_mult', True)
    r_un_10_st = sim_personal_1h_and_monthly(df_unres_raw, h1_idx, px_map, 1.0, 'r_mult_stress', True)

    fig, axes = plt.subplots(1, 3, figsize=(16.5, 4.8), dpi=140)
    fig.patch.set_facecolor('#0d1117')
    for ax in axes:
        ax.set_facecolor('#161b22'); ax.tick_params(colors='#c9d1d9')
        ax.spines['bottom'].set_color('#30363d'); ax.spines['left'].set_color('#30363d')
        ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)

    # Plot weekly sampled equity curves
    w_un10 = r_un_10['eq_s'].resample('W').last() / 1000.0
    w_rb10 = r_rb_10['eq_s'].resample('W').last() / 1000.0
    w_un15 = r_un_15['eq_s'].resample('W').last() / 1000.0
    w_un10_st = r_un_10_st['eq_s'].resample('W').last() / 1000.0

    axes[0].plot(w_un15.index, w_un15.values, color='#d29922', lw=1.8, label=f"No Rule B 1.5x (${r_un_15['end_eq']/1000:.0f}k)")
    axes[0].plot(w_un10.index, w_un10.values, color='#58a6ff', lw=1.8, label=f"No Rule B 1.0x (${r_un_10['end_eq']/1000:.0f}k)")
    axes[0].plot(w_rb10.index, w_rb10.values, color='#3fb950', lw=1.8, label=f"Rule B 1.0x (${r_rb_10['end_eq']/1000:.0f}k)")
    axes[0].plot(w_un10_st.index, w_un10_st.values, color='#f85149', lw=1.3, ls='--', label=f"No Rule B 1.0x Stress (${r_un_10_st['end_eq']/1000:.0f}k)")
    axes[0].set_yscale('log')
    axes[0].set_title("$100k Personal Equity (Log, All Real Friction)", color='#f0f6fc', fontsize=10)
    axes[0].set_ylabel("Account Equity ($k)", color='#c9d1d9')
    axes[0].legend(facecolor='#161b22', labelcolor='#f0f6fc', fontsize=8)

    # Underwater DD curves
    def uw_dd(s):
        return (s / s.cummax() - 1.0) * 100.0
    axes[1].plot(w_un10.index, uw_dd(w_un10).values, color='#58a6ff', lw=1.4, label=f"No Rule B 1.0x (1H -{r_un_10['mdd_1h']:.1f}%)")
    axes[1].plot(w_rb10.index, uw_dd(w_rb10).values, color='#3fb950', lw=1.4, label=f"Rule B 1.0x (1H -{r_rb_10['mdd_1h']:.1f}%)")
    axes[1].plot(w_un15.index, uw_dd(w_un15).values, color='#d29922', lw=1.2, alpha=0.8, label=f"No Rule B 1.5x (1H -{r_un_15['mdd_1h']:.1f}%)")
    axes[1].set_title("Drawdown Profile (% Off Peak)", color='#f0f6fc', fontsize=10)
    axes[1].set_ylabel("Drawdown (%)", color='#c9d1d9')
    axes[1].legend(facecolor='#161b22', labelcolor='#f0f6fc', fontsize=8)

    # Monthly % comparison at 1.5x Mildly Risky
    axes[2].hist(r_un_15['m_ret'].values, bins=28, color='#58a6ff', alpha=0.6, label=f"No Rule B 1.5x (Mean {r_un_15['m_ret'].mean():+.2f}%/mo)")
    axes[2].hist(r_rb_15['m_ret'].values, bins=28, color='#3fb950', alpha=0.5, label=f"Rule B 1.5x (Mean {r_rb_15['m_ret'].mean():+.2f}%/mo)")
    axes[2].axvline(0, color='#f85149', lw=1.2, ls='--')
    axes[2].set_title("Monthly Return Distribution (1.5x Comp)", color='#f0f6fc', fontsize=10)
    axes[2].set_xlabel("Monthly Return (%)", color='#c9d1d9')
    axes[2].legend(facecolor='#161b22', labelcolor='#f0f6fc', fontsize=8)

    plt.tight_layout()
    plt.savefig(ART_DIR / 'personal_100k_rule_b_vs_unrestricted.png', facecolor=fig.get_facecolor())
    plt.close(fig)

    print(f"\nCompleted full dual-version audit in {time.time() - t0:.1f}s.")


if __name__ == '__main__':
    main()
