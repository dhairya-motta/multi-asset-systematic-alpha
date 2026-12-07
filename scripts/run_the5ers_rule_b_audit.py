import os, sys, time
import numpy as np
import pandas as pd
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

try:
    from numba import njit
except ImportError:
    def njit(func):
        return func

REPO_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_DIR / 'data'
ART_DIR = REPO_DIR / 'artifacts'
BUNDLE_DIR = Path(r'C:\Users\kingcuber\Downloads\config_e_audit_inputs')
BRAIN_SCRATCH = Path(r'C:\Users\kingcuber\.gemini\antigravity\brain\60e3a597-47c2-40ce-b2b7-8a790e4fadde\scratch')


def build_or_load_rule_b_trades():
    cache_pq = DATA_DIR / 'rule_b_10engine_trades_2015_2026.parquet'
    # Try building exact 1m Rule B trades + 1H price map if local raw data is available
    has_raw = BUNDLE_DIR.exists() and (BRAIN_SCRATCH / 'jpx_data' / 'jpxjpy_1m_utc_2015_2026.parquet').exists()
    if not has_raw and cache_pq.exists():
        df_b = pd.read_parquet(cache_pq)
        df_b['entry_dt'] = pd.to_datetime(df_b['entry_dt']).dt.tz_localize(None)
        df_b['exit_dt'] = pd.to_datetime(df_b['exit_dt']).dt.tz_localize(None)
        return df_b, None, None

    sys.path.insert(0, str(BRAIN_SCRATCH))
    sys.path.insert(0, str(REPO_DIR))
    from research_nq_mean_reversion_plateau import compute_ema, compute_sma_std
    from audit_portfolio_10engine_1m_bugcheck import prep_asset
    from audit_prop_hedging_correlation import get_1m_with_dir
    from audit_8engine_with_real_fx_costs import sim_fx_engine_with_real_costs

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
    cols_1h = ['entry_dt', 'exit_dt', 'asset', 'engine', 'direction', 'r_mult', 'risk_weight', 'entry', 'risk_points', 'tp_cap']
    d1_5 = ref5.drop(columns=['engine']).rename(columns={'engine_name': 'engine'})[cols_1h]

    nq1m, df_nq4, op_n, _, _, cl_n, _, _, atr_n, adx_n, _ = prep_asset(BUNDLE_DIR / 'nq_1m.parquet', '4h')
    spx1m, df_s4, op_s, _, _, cl_s, _, _, atr_s, _, _ = prep_asset(BUNDLE_DIR / 'spx_1m.parquet', '4h')
    xau1m, df_x1, op_x, _, _, cl_x, _, _, atr_x, _, sm200_x = prep_asset(BUNDLE_DIR / 'xau_1m.parquet', '1h')
    jpx1m, df_j30, op_j, _, _, cl_j, _, _, atr_j, _, _ = prep_asset(str(BRAIN_SCRATCH / 'jpx_data' / 'jpxjpy_1m_utc_2015_2026.parquet'), '30min')
    eu1m, *_ = prep_asset(str(BRAIN_SCRATCH / 'eurusd_data' / 'eurusd_1m_utc_2015_2026.parquet'), '1h')

    ef_j = compute_ema(cl_j, 5); es_j = compute_ema(cl_j, 15)
    sig_j = np.zeros(len(op_j), dtype=np.int8)
    vj = (~np.isnan(ef_j[:-2])) & (~np.isnan(es_j[:-2]))
    sig_j[2:] = np.where(vj & (ef_j[:-2] <= es_j[:-2]) & (ef_j[1:-1] > es_j[1:-1]), 1, 0)
    d6 = get_1m_with_dir(jpx1m, df_j30, op_j, atr_j, sig_j, '30min', 2.0, 10.0, 0, 10.0, 20.0, 20.0, 'JPX 30m EMA 5/15 10RR', 'JPXJPY')
    d6['tp_cap'] = 10.0

    eu_b = sim_fx_engine_with_real_costs(eu1m[['ts', 'open', 'high', 'low', 'close']].rename(columns={'ts': 'datetime'}),
                                         30, 50, 4.0, 0.00010, 0.70, 0.10, 0.0001, 0.00030, 'EURUSD 1h EMA 30/50 4RR', 'EURUSD')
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
    sig_x[2:] = np.where(vx & (cl_x[:-2] < dn_x[:-2]) & (cl_x[1:-1] >= dn_x[1:-1]) & (cl_x[1:-1] > sm200_x[1:-1]), 1,
                         np.where(vx & (cl_x[:-2] > up_x[:-2]) & (cl_x[1:-1] <= up_x[1:-1]) & (cl_x[1:-1] < sm200_x[1:-1]), -1, 0))
    d9 = get_1m_with_dir(xau1m, df_x1, op_x, atr_x, sig_x, '1h', 3.0, 3.0, 300, 0.30, 0.60, 2.0, 'Gold 1h BB30 K1.75 SMA200 3RR', 'XAUUSD')
    d9['tp_cap'] = 3.0

    sma_s, std_s = compute_sma_std(cl_s, 30); up_s = sma_s + 2.50 * std_s; dn_s = sma_s - 2.50 * std_s
    vs = (~np.isnan(up_s[:-2])) & (~np.isnan(up_s[1:-1]))
    sig_s = np.zeros(len(op_s), dtype=np.int8)
    sig_s[2:] = np.where(vs & (cl_s[:-2] < dn_s[:-2]) & (cl_s[1:-1] >= dn_s[1:-1]), 1,
                         np.where(vs & (cl_s[:-2] > up_s[:-2]) & (cl_s[1:-1] <= up_s[1:-1]), -1, 0))
    d10 = get_1m_with_dir(spx1m, df_s4, op_s, atr_s, sig_s, '4h', 2.5, 2.0, 300, 0.60, 1.00, 2.0, 'SPX 4h BB30 K2.50 Both 2RR', 'SPX500')
    d10['tp_cap'] = 2.0

    h1_idx = pd.date_range('2015-01-01', '2026-11-13 23:00:00', freq='1h')
    px_map = {}
    for m, pq, tc in [
        ('XAUUSD', BUNDLE_DIR / 'xau_1m.parquet', 'timestamp'),
        ('NQ', BUNDLE_DIR / 'nq_1m.parquet', 'timestamp'),
        ('DE40', BUNDLE_DIR / 'dax_1m.parquet', 'timestamp'),
        ('SPX500', BUNDLE_DIR / 'spx_1m.parquet', 'timestamp'),
        ('JPXJPY', BRAIN_SCRATCH / 'jpx_data' / 'jpxjpy_1m_utc_2015_2026.parquet', 'datetime'),
        ('EURUSD', BRAIN_SCRATCH / 'eurusd_data' / 'eurusd_1m_utc_2015_2026.parquet', 'datetime'),
    ]:
        d = pd.read_parquet(pq)
        d[tc] = pd.to_datetime(d[tc]).dt.tz_localize(None)
        h1 = d.set_index(tc)[['close', 'high', 'low']].resample('1h').agg({'close': 'last', 'high': 'max', 'low': 'min'}).reindex(h1_idx).ffill()
        px_map[m] = (h1['close'].to_numpy(float), h1['high'].to_numpy(float), h1['low'].to_numpy(float))

    h1_ns = h1_idx.to_numpy(dtype='datetime64[h]')
    for df_sub, atr_arr, df_tf_src, sl_m, min_sl, mkt in [
        (d6, atr_j, df_j30, 2.0, 20.0, 'JPXJPY'),
        (d8, atr_n, df_nq4, 2.5, 5.0, 'NQ'),
        (d9, atr_x, df_x1, 3.0, 2.0, 'XAUUSD'),
        (d10, atr_s, df_s4, 2.5, 2.0, 'SPX500'),
    ]:
        tf_ns = df_tf_src['ts'].to_numpy(dtype='datetime64[m]')
        en_m = df_sub['entry_dt'].to_numpy(dtype='datetime64[m]')
        ti = np.clip(np.searchsorted(tf_ns, en_m) - 1, 0, len(atr_arr) - 1)
        eh = np.clip(np.searchsorted(h1_ns, df_sub['entry_dt'].to_numpy(dtype='datetime64[h]'), side='left'), 0, len(h1_idx) - 1)
        df_sub['entry'] = px_map[mkt][0][eh]
        df_sub['risk_points'] = np.maximum(sl_m * atr_arr[ti], min_sl)

    df_all = pd.concat([d1_5, d6[cols_1h], eu_b[cols_1h], d8[cols_1h], d9[cols_1h], d10[cols_1h]], ignore_index=True)
    df_all = df_all.sort_values('entry_dt').reset_index(drop=True)

    # Apply Rule B: No same-symbol hedge AND no cross-index opposite-direction hedge
    idx_assets = {'NQ', 'SPX500', 'DE40', 'JPXJPY'}
    keep_B, open_B = [], []
    for i, r in df_all.iterrows():
        et = r['entry_dt']; a = r['asset']; d = r['direction']
        open_B = [o for o in open_B if o['exit_dt'] > et]
        if not any((o['asset'] == a and o['direction'] != d) or ((a in idx_assets) and (o['asset'] in idx_assets) and o['direction'] != d) for o in open_B):
            keep_B.append(i)
            open_B.append(r)

    df_B = df_all.iloc[keep_B].reset_index(drop=True)
    df_B.to_parquet(cache_pq, index=False)
    print(f"Saved cached Rule B dataset: {cache_pq} ({len(df_B)} trades)")
    return df_B, h1_idx, px_map


# ==============================================================================
# 1. FAST NUMBA 1-HOUR CONTINUOUS THE5ERS HIGH STAKES SIMULATOR & MONTHLY LEDGER
# ==============================================================================
def run_1h_the5ers_monthly_ledger(df_b, h1_idx, px_map, m1, m2, mf):
    df_s = df_b.sort_values('exit_dt').reset_index(drop=True)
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
        recs.append((r['asset'], 1 if r['direction'] == 'LONG' else -1, float(r['risk_weight']), float(r['r_mult']), float(r['entry']), float(r['risk_points']), float(r['tp_cap'])))

    day_arr = (h1_idx.asi8 // 86_400_000_000_000).astype(np.int64)
    ym_arr = (h1_idx.year * 100 + h1_idx.month).to_numpy(np.int32)

    monthly_cash = {}
    monthly_checks = {}
    monthly_status = {}
    events = []

    phase = 'P1'; cb = 100000.0; fees = 455.0; refunds = 0.0; wired = 0.0; chks = 0; bf = 0; be = 0
    anchor_day = int(day_arr[0]); cur_day = -1; day_anchor = 100000.0
    day_closed_pnl = 0.0; prof_days = 0
    active = {}; max_dd_day = 0.0; worst_p1 = 0.0; worst_fd = 0.0; min_eq = 100000.0
    fd_hours = 0; check_sizes = []; p1_rewards = 0.0

    for h in range(n_h):
        dc = int(day_arr[h])
        ym = int(ym_arr[h])
        if ym not in monthly_cash:
            monthly_cash[ym] = 0.0; monthly_checks[ym] = 0; monthly_status[ym] = '.'

        if phase == 'FUNDED':
            fd_hours += 1
        mu_now = m1 if phase == 'P1' else (m2 if phase == 'P2' else mf)

        if dc != cur_day:
            if cur_day != -1 and day_closed_pnl >= 500.0:
                prof_days += 1
            cur_day = dc
            day_closed_pnl = 0.0
            fl_prev = 0.0
            for tid, mu in active.items():
                mkt, ds, rw, _, ep, rp, tp_cap = recs[tid]; ca, _, _ = px_map[mkt]; rkd = 100000.0 * rw * mu
                fl_prev += min(max(((ca[max(h - 1, 0)] - ep) * ds) / rp, -1.50), tp_cap) * rkd
            day_anchor = max(cb, cb + fl_prev)

        if monthly_status[ym] == '.' and phase in ('P1', 'P2'):
            monthly_status[ym] = 'EVAL_P1' if phase == 'P1' else 'EVAL_P2'

        for tid in start_at_h[h]:
            active[tid] = mu_now
        for tid in close_at_h[h]:
            if tid in active:
                mu = active.pop(tid); tr = recs[tid]
                pnl_d = 100000.0 * tr[2] * tr[3] * mu
                cb += pnl_d
                day_closed_pnl += pnl_d

        fl_mae = 0.0
        for tid, mu in active.items():
            mkt, ds, rw, _, ep, rp, tp_cap = recs[tid]; _, ha, la = px_map[mkt]; rkd = 100000.0 * rw * mu
            px_w = la[h] if ds == 1 else ha[h]
            fl_mae += min(max(((px_w - ep) * ds) / rp, -1.50), tp_cap) * rkd
        eq_mae = cb + fl_mae
        if eq_mae < min_eq:
            min_eq = eq_mae
        dd_t = day_anchor - eq_mae
        if dd_t > max_dd_day: max_dd_day = dd_t
        if phase == 'P1' and dd_t > worst_p1: worst_p1 = dd_t
        if phase == 'FUNDED' and dd_t > worst_fd: worst_fd = dd_t

        if eq_mae <= 92000.0 or dd_t >= 4000.0:
            ts_str = str(h1_idx[h])[:13]
            events.append(f"BLOWN({phase}) {ts_str} Eq=${eq_mae:,.0f} DayDD=-${dd_t:,.0f}")
            monthly_status[ym] = 'FAIL->P1'
            if phase == 'FUNDED': bf += 1
            else: be += 1
            fees += 455.0; phase = 'P1'; cb = 100000.0; day_anchor = 100000.0; day_closed_pnl = 0.0; prof_days = 0; active.clear()
        elif phase == 'P1' and cb >= 108000.0 and (prof_days + (1 if day_closed_pnl >= 500.0 else 0)) >= 3:
            events.append(f"P1_PASS {str(h1_idx[h])[:10]}")
            p1_rewards += 40.0
            phase = 'P2'; cb = 100000.0; day_anchor = 100000.0; day_closed_pnl = 0.0; prof_days = 0; active.clear()
        elif phase == 'P2' and cb >= 105000.0 and (prof_days + (1 if day_closed_pnl >= 500.0 else 0)) >= 3:
            events.append(f"FUNDED {str(h1_idx[h])[:10]}")
            monthly_status[ym] = 'FUNDED!'
            refunds += 455.0
            phase = 'FUNDED'; cb = 100000.0; day_anchor = 100000.0; day_closed_pnl = 0.0; prof_days = 0; anchor_day = dc; active.clear()
        elif phase == 'FUNDED':
            if (dc - anchor_day) >= 14 and cb >= 100625.0:  # >= $500 min payout (80% of $625 = $500)
                avail = (cb - 100000.0) * 0.80
                if avail >= 4000.0:
                    take = 4000.0
                    cb -= (4000.0 / 0.80)
                else:
                    take = avail
                    cb = 100000.0
                wired += take; chks += 1; check_sizes.append(take)
                monthly_cash[ym] += take; monthly_checks[ym] += 1
                day_anchor = cb; anchor_day = dc; active.clear()

    return dict(
        net=wired + refunds - fees, wired=wired, refunds=refunds, fees=fees, p1_rewards=p1_rewards,
        chks=chks, check_sizes=np.array(check_sizes), be=be, bf=bf,
        max_dd_day=max_dd_day, worst_p1=worst_p1, worst_fd=worst_fd, min_eq=min_eq,
        fund_pct=fd_hours / n_h * 100.0,
        monthly_cash=monthly_cash, monthly_checks=monthly_checks, monthly_status=monthly_status,
        events=events,
    )


# ==============================================================================
# 2. ROLLING DAILY COHORT ("1 ACCOUNT BOUGHT EVERY TRADING DAY") — CLOSED & 1H FLOAT
# ==============================================================================
@njit
def _cohort_daily_closed_the5ers_nb(start_days, entry_days, exit_days, base_r, m1, m2):
    m = len(start_days); n = len(exit_days)
    outcomes = np.zeros(m, dtype=np.int32)
    d_p1 = np.full(m, -1, dtype=np.int32)
    d_p2 = np.full(m, -1, dtype=np.int32)
    d_tot = np.full(m, -1, dtype=np.int32)
    ptr = 0
    for j in range(m):
        d0 = start_days[j]
        while ptr < n and entry_days[ptr] < d0:
            ptr += 1
        phase = 1; bal = 100000.0; cur_d = -1; day_start = 100000.0
        day_pnl = 0.0; prof_days = 0; out = 0; p1_done = -1
        for k in range(ptr, n):
            if entry_days[k] < d0:
                continue
            d = exit_days[k]
            if d != cur_d:
                if cur_d != -1 and day_pnl >= 500.0:
                    prof_days += 1
                cur_d = d; day_start = bal; day_pnl = 0.0
            pnl = 100000.0 * (base_r[k] * (m1 if phase == 1 else m2))
            bal += pnl; day_pnl += pnl
            if bal <= 92000.0 or (day_start - bal) >= 4000.0:
                out = -phase; break
            pdays_now = prof_days + (1 if day_pnl >= 500.0 else 0)
            if phase == 1 and bal >= 108000.0 and pdays_now >= 3:
                p1_done = d; d_p1[j] = d - d0
                phase = 2; bal = 100000.0; day_start = 100000.0; day_pnl = 0.0; prof_days = 0
            elif phase == 2 and bal >= 105000.0 and pdays_now >= 3:
                out = 1; d_p2[j] = d - p1_done; d_tot[j] = d - d0; break
        outcomes[j] = out
    return outcomes, d_p1, d_p2, d_tot


def run_cohort_daily_1h_float(df_b, h1_idx, px_map, m1, m2):
    # Precompute hourly event arrays cleanly in NumPy for ultra-fast 1H rolling daily eval check
    df_s = df_b.sort_values('exit_dt').reset_index(drop=True)
    h1_ns = h1_idx.to_numpy(dtype='datetime64[h]')
    en_h = np.clip(np.searchsorted(h1_ns, df_s['entry_dt'].to_numpy(dtype='datetime64[h]'), side='left'), 0, len(h1_idx) - 1)
    ex_h = np.clip(np.searchsorted(h1_ns, df_s['exit_dt'].to_numpy(dtype='datetime64[h]'), side='left'), 0, len(h1_idx) - 1)
    n_h = len(h1_idx)

    mkts = {'XAUUSD': 0, 'NQ': 1, 'DE40': 2, 'SPX500': 3, 'JPXJPY': 4, 'EURUSD': 5}
    close_m = np.zeros((6, n_h)); high_m = np.zeros((6, n_h)); low_m = np.zeros((6, n_h))
    for k, mid in mkts.items():
        close_m[mid], high_m[mid], low_m[mid] = px_map[k]

    n_tr = len(df_s)
    t_en = en_h.astype(np.int32)
    t_ex = ex_h.astype(np.int32)
    t_mk = df_s['asset'].map(mkts).to_numpy(np.int32)
    t_ds = np.where(df_s['direction'].to_numpy() == 'LONG', 1.0, -1.0)
    t_rw = df_s['risk_weight'].to_numpy(np.float64)
    t_nr = df_s['r_mult'].to_numpy(np.float64)
    t_ep = df_s['entry'].to_numpy(np.float64)
    t_rp = df_s['risk_points'].to_numpy(np.float64)
    t_tc = df_s['tp_cap'].to_numpy(np.float64)

    # Sort trades by entry hour for cohort start binary search, keep linked exit indices
    start_at_h = [[] for _ in range(n_h)]
    close_at_h = [[] for _ in range(n_h)]
    for tid in range(n_tr):
        start_at_h[t_en[tid]].append(tid)
        close_at_h[t_ex[tid]].append(tid)

    # CSR flat arrays for Numba
    st_ptr = np.zeros(n_h + 1, dtype=np.int32)
    cl_ptr = np.zeros(n_h + 1, dtype=np.int32)
    st_list = []; cl_list = []
    for h in range(n_h):
        st_ptr[h] = len(st_list); st_list.extend(start_at_h[h])
        cl_ptr[h] = len(cl_list); cl_list.extend(close_at_h[h])
    st_ptr[n_h] = len(st_list); cl_ptr[n_h] = len(cl_list)
    st_arr = np.array(st_list, dtype=np.int32)
    cl_arr = np.array(cl_list, dtype=np.int32)

    day_arr = (h1_idx.asi8 // 86_400_000_000_000).astype(np.int64)
    bd_days = pd.bdate_range('2015-01-01', '2026-09-30').normalize()
    start_hours = np.searchsorted(h1_ns, bd_days.to_numpy(dtype='datetime64[h]'), side='left').astype(np.int32)

    out, dp1, dp2, dtot = _cohort_1h_numba(
        start_hours, n_h, day_arr, close_m, high_m, low_m,
        st_ptr, st_arr, cl_ptr, cl_arr,
        t_mk, t_ds, t_rw, t_nr, t_ep, t_rp, t_tc, m1, m2
    )
    return out, dp1, dp2, dtot


@njit
def _cohort_1h_numba(start_hours, n_h, day_arr, close_m, high_m, low_m,
                     st_ptr, st_arr, cl_ptr, cl_arr,
                     t_mk, t_ds, t_rw, t_nr, t_ep, t_rp, t_tc, m1, m2):
    m = len(start_hours)
    outcomes = np.zeros(m, dtype=np.int32)
    d_p1 = np.full(m, -1, dtype=np.int32)
    d_p2 = np.full(m, -1, dtype=np.int32)
    d_tot = np.full(m, -1, dtype=np.int32)

    act_tid = np.empty(64, dtype=np.int32)
    act_mu = np.empty(64, dtype=np.float64)

    for j in range(m):
        h0 = start_hours[j]
        d0 = day_arr[h0]
        phase = 1; cb = 100000.0; cur_day = -1; day_anchor = 100000.0
        day_pnl = 0.0; prof_days = 0; p1_done = -1; n_act = 0; out = 0

        for h in range(h0, n_h):
            dc = day_arr[h]
            mu_now = m1 if phase == 1 else m2
            if dc != cur_day:
                if cur_day != -1 and day_pnl >= 500.0:
                    prof_days += 1
                cur_day = dc; day_pnl = 0.0
                fl_prev = 0.0
                hp = h - 1 if h > 0 else 0
                for a in range(n_act):
                    tid = act_tid[a]; mk = t_mk[tid]
                    r_fl = ((close_m[mk, hp] - t_ep[tid]) * t_ds[tid]) / t_rp[tid]
                    if r_fl < -1.50: r_fl = -1.50
                    elif r_fl > t_tc[tid]: r_fl = t_tc[tid]
                    fl_prev += r_fl * 100000.0 * t_rw[tid] * act_mu[a]
                day_anchor = cb if cb >= cb + fl_prev else (cb + fl_prev)

            for idx in range(st_ptr[h], st_ptr[h + 1]):
                if n_act < 64:
                    act_tid[n_act] = st_arr[idx]; act_mu[n_act] = mu_now; n_act += 1

            for idx in range(cl_ptr[h], cl_ptr[h + 1]):
                cid = cl_arr[idx]
                for a in range(n_act):
                    if act_tid[a] == cid:
                        pnl = 100000.0 * t_rw[cid] * t_nr[cid] * act_mu[a]
                        cb += pnl; day_pnl += pnl
                        n_act -= 1
                        act_tid[a] = act_tid[n_act]; act_mu[a] = act_mu[n_act]
                        break

            fl_mae = 0.0
            for a in range(n_act):
                tid = act_tid[a]; mk = t_mk[tid]; ds = t_ds[tid]
                px_w = low_m[mk, h] if ds == 1.0 else high_m[mk, h]
                r_fl = ((px_w - t_ep[tid]) * ds) / t_rp[tid]
                if r_fl < -1.50: r_fl = -1.50
                elif r_fl > t_tc[tid]: r_fl = t_tc[tid]
                fl_mae += r_fl * 100000.0 * t_rw[tid] * act_mu[a]

            eq_mae = cb + fl_mae
            if eq_mae <= 92000.0 or (day_anchor - eq_mae) >= 4000.0:
                out = -phase; break

            pdays_now = prof_days + (1 if day_pnl >= 500.0 else 0)
            if phase == 1 and cb >= 108000.0 and pdays_now >= 3:
                p1_done = dc; d_p1[j] = int(dc - d0)
                phase = 2; cb = 100000.0; day_anchor = 100000.0; day_pnl = 0.0; prof_days = 0; n_act = 0
            elif phase == 2 and cb >= 105000.0 and pdays_now >= 3:
                out = 1; d_p2[j] = int(dc - p1_done); d_tot[j] = int(dc - d0); break
        outcomes[j] = out
    return outcomes, d_p1, d_p2, d_tot


# ==============================================================================
# 3. 10,000-PATH EVAL TIME MC & 5,000-PATH CAREER PAYOUT MC (THE5ERS HIGH STAKES)
# ==============================================================================
@njit
def _mc_the5ers_eval_time_nb(t_rets, d_start, d_end, n_bd, m1, m2, n_sim, seed):
    max_start = n_bd - 21
    np.random.seed(seed)
    single_out = np.zeros(n_sim, dtype=np.int32)
    single_p1_td = np.full(n_sim, -1, dtype=np.int32)
    single_p2_td = np.full(n_sim, -1, dtype=np.int32)
    single_tot_td = np.full(n_sim, -1, dtype=np.int32)
    retry_tot_td = np.zeros(n_sim, dtype=np.int32)
    retry_attempts = np.zeros(n_sim, dtype=np.int32)

    for s in range(n_sim):
        phase = 1; b = 100000.0; cur_td = 0; p1_done_td = -1
        attempts = 1; first_recorded = False; prof_days = 0
        for _ in range(240):
            b0 = np.random.randint(0, max_start)
            done = False
            for dd in range(21):
                day_i = b0 + dd; day_open = b; day_pnl = 0.0; cur_td += 1
                for ti in range(d_start[day_i], d_end[day_i]):
                    pnl = 100000.0 * (t_rets[ti] * (m1 if phase == 1 else m2))
                    b += pnl; day_pnl += pnl
                    if b <= 92000.0 or (day_open - b) >= 4000.0:
                        if not first_recorded:
                            single_out[s] = -phase; first_recorded = True
                        attempts += 1; phase = 1; b = 100000.0; day_open = 100000.0
                        day_pnl = 0.0; prof_days = 0; p1_done_td = -1
                        continue
                    pdays_now = prof_days + (1 if day_pnl >= 500.0 else 0)
                    if phase == 1 and b >= 108000.0 and pdays_now >= 3:
                        p1_done_td = cur_td
                        if not first_recorded: single_p1_td[s] = cur_td
                        phase = 2; b = 100000.0; day_open = 100000.0; day_pnl = 0.0; prof_days = 0
                    elif phase == 2 and b >= 105000.0 and pdays_now >= 3:
                        if not first_recorded:
                            single_out[s] = 1
                            single_p2_td[s] = cur_td - p1_done_td
                            single_tot_td[s] = cur_td
                            first_recorded = True
                        retry_tot_td[s] = cur_td; retry_attempts[s] = attempts
                        done = True; break
                if done: break
                if day_pnl >= 500.0: prof_days += 1
            if done: break
    return single_out, single_p1_td, single_p2_td, single_tot_td, retry_tot_td, retry_attempts


@njit
def _mc_the5ers_horizon_nb(t_rets, d_start, d_end, n_bd, n_blocks, m1, m2, m_fund, n_sim, seed):
    max_start = n_bd - 21
    np.random.seed(seed)
    nets = np.zeros(n_sim, dtype=np.float64)
    gross = np.zeros(n_sim, dtype=np.float64)
    fees_arr = np.zeros(n_sim, dtype=np.float64)
    refs_arr = np.zeros(n_sim, dtype=np.float64)
    chks = np.zeros(n_sim, dtype=np.int32)
    bln_fd = np.zeros(n_sim, dtype=np.int32)
    bln_ev = np.zeros(n_sim, dtype=np.int32)
    fd_pct = np.zeros(n_sim, dtype=np.float64)
    max_chk = n_sim * 300
    chk_vals = np.zeros(max_chk, dtype=np.float64)
    chk_ptr = 0
    total_days = n_blocks * 21

    for s in range(n_sim):
        phase = 1; b = 100000.0; fees = 455.0; refs = 0.0; cash = 0.0
        c_cnt = 0; bf = 0; be = 0; td_since_pay = 0; fd_days = 0; prof_days = 0
        for _ in range(n_blocks):
            b0 = np.random.randint(0, max_start)
            for dd in range(21):
                day_i = b0 + dd; day_open = b; day_pnl = 0.0
                td_since_pay += 1
                if phase == 3: fd_days += 1
                for ti in range(d_start[day_i], d_end[day_i]):
                    mult = m1 if phase == 1 else (m2 if phase == 2 else m_fund)
                    pnl = 100000.0 * (t_rets[ti] * mult)
                    b += pnl; day_pnl += pnl
                    if b <= 92000.0 or (day_open - b) >= 4000.0:
                        if phase == 3: bf += 1
                        else: be += 1
                        fees += 455.0; phase = 1; b = 100000.0; day_open = 100000.0
                        day_pnl = 0.0; prof_days = 0; td_since_pay = 0
                        continue
                    pdays_now = prof_days + (1 if day_pnl >= 500.0 else 0)
                    if phase == 1 and b >= 108000.0 and pdays_now >= 3:
                        phase = 2; b = 100000.0; day_open = 100000.0; day_pnl = 0.0; prof_days = 0
                    elif phase == 2 and b >= 105000.0 and pdays_now >= 3:
                        refs += 455.0
                        phase = 3; b = 100000.0; day_open = 100000.0; day_pnl = 0.0; prof_days = 0; td_since_pay = 0
                    elif phase == 3 and td_since_pay >= 10 and b >= 100625.0:
                        avail = (b - 100000.0) * 0.80
                        if avail >= 4000.0:
                            payout = 4000.0
                            b -= 5000.0
                        else:
                            payout = avail
                            b = 100000.0
                        cash += payout
                        if chk_ptr < max_chk:
                            chk_vals[chk_ptr] = payout; chk_ptr += 1
                        c_cnt += 1; day_open = b; td_since_pay = 0
                if day_pnl >= 500.0: prof_days += 1
        nets[s] = cash + refs - fees; gross[s] = cash; fees_arr[s] = fees; refs_arr[s] = refs
        chks[s] = c_cnt; bln_fd[s] = bf; bln_ev[s] = be; fd_pct[s] = fd_days / total_days * 100.0
    return nets, gross, fees_arr, refs_arr, chks, bln_fd, bln_ev, fd_pct, chk_vals[:chk_ptr]


def print_monthly_ledger(title, res):
    print("\n" + "=" * 134)
    print(title)
    print("=" * 134)
    print("  Events:", " | ".join(res['events']))
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    print(f"{'Year':>4} | " + " | ".join(f"{m:>8}" for m in months) + f" | {'$100kNet':>8} | {'$300kNet':>9}")
    print("-" * 134)
    mc, mn, ms = res['monthly_cash'], res['monthly_checks'], res['monthly_status']
    for y in range(2015, 2027):
        row_s = []; ytot = 0.0
        for mo in range(1, 13):
            ym = y * 100 + mo
            if ym not in mc:
                row_s.append(f"{'---':>8}")
            else:
                c, n, st = mc[ym], mn[ym], ms[ym]
                if c > 0:
                    ytot += c
                    row_s.append(f"${c/1000:4.1f}k({n})" if n > 1 else f" ${c:6,.0f}")
                elif st in ('EVAL_P1', 'EVAL_P2', 'FAIL->P1', 'FUNDED!'):
                    row_s.append(f"{st[:8]:>8}")
                else:
                    row_s.append(f"{'.':>8}")
        print(f"{y:4d} | " + " | ".join(row_s) + f" | ${ytot:7,.0f} | ${ytot*3:8,.0f}")
    cap_hits = int((res['check_sizes'] >= 3999.9).sum()) if len(res['check_sizes']) else 0
    avg_chk = res['wired'] / max(res['chks'], 1)
    print(f"  Summary: Net=${res['net']:,.0f} ($300k=${res['net']*3:,.0f}) | Wired=${res['wired']:,.0f} ({res['chks']} chks, Avg=${avg_chk:,.0f}, Cap$4kHits={cap_hits}) | Ref=${res['refunds']:,.0f} | Fee=${res['fees']:,.0f} | Blow(Ev/Fd)={res['be']}/{res['bf']} | Funded%={res['fund_pct']:.1f}%")


def main():
    t0 = time.time()
    df_b, h1_idx, px_map = build_or_load_rule_b_trades()

    # Build daily trade array sorted by exit_dt for trade-exact block-bootstrap MCs
    df_c = df_b.sort_values('exit_dt').reset_index(drop=True)
    df_c['base_ret'] = df_c['r_mult'] * df_c['risk_weight']
    df_c['bdate'] = df_c['exit_dt'].dt.normalize()

    bdays = pd.bdate_range('2015-01-01', '2026-11-13')
    bd_map = {d: i for i, d in enumerate(bdays)}
    mapped = [bd_map.get(d, min(int(np.searchsorted(bdays.values, np.datetime64(d))), len(bdays) - 1)) for d in df_c['bdate']]
    df_c['bd_idx'] = mapped
    n_bd = len(bdays)
    d_start = np.zeros(n_bd, dtype=np.int32); d_end = np.zeros(n_bd, dtype=np.int32)
    cur = 0
    bd_arr = df_c['bd_idx'].to_numpy(np.int32)
    for d_i in range(n_bd):
        d_start[d_i] = cur
        while cur < len(bd_arr) and bd_arr[cur] == d_i:
            cur += 1
        d_end[d_i] = cur
    t_rets = df_c['base_ret'].to_numpy(np.float64)

    tiers = [
        ("Safe  (1.50/1.25 -> 1.00x)", 1.50, 1.25, 1.00),
        ("Sweet (2.00/1.50 -> 1.25x)", 2.00, 1.50, 1.25),
    ]

    # 1. MONTHLY PAYOUT LEDGERS (1H CONTINUOUS)
    if px_map is not None:
        for name, m1, m2, mf in tiers:
            res = run_1h_the5ers_monthly_ledger(df_b, h1_idx, px_map, m1, m2, mf)
            print_monthly_ledger(f"THE5ERS HIGH STAKES $100K | RULE B | {name} — 1H CONTINUOUS MONTHLY PAYOUT LEDGER", res)

    # 2. ROLLING DAILY COHORTS ("1 ACCOUNT BOUGHT EVERY TRADING DAY", 2015-01-01 -> 2026-09-30)
    print("\n" + "=" * 124)
    print("ROLLING DAILY COHORT ('1 ACCOUNT BOUGHT EVERY TRADING DAY' 2015-01 -> 2026-09) — RULE B | THE5ERS HIGH STAKES")
    print("=" * 124)
    bd_cohort = pd.bdate_range('2015-01-01', '2026-09-30').normalize()
    origin = np.datetime64('2015-01-01', 'D')
    start_days = (bd_cohort.to_numpy(dtype='datetime64[D]') - origin).astype(np.int32)
    en_days = (df_c['entry_dt'].to_numpy(dtype='datetime64[D]') - origin).astype(np.int32)
    ex_days = (df_c['exit_dt'].to_numpy(dtype='datetime64[D]') - origin).astype(np.int32)

    # Sort closed trades by entry_dt for closed cohort pointer
    idx_en_sort = np.argsort(en_days, kind='mergesort')
    en_days_s = en_days[idx_en_sort]; ex_days_s = ex_days[idx_en_sort]; base_r_s = t_rets[idx_en_sort]

    for name, m1, m2, mf in tiers:
        oc, dp1_c, dp2_c, dtot_c = _cohort_daily_closed_the5ers_nb(start_days, en_days_s, ex_days_s, base_r_s, m1, m2)
        dec_c = oc[oc != 0]; pas_c = int((oc == 1).sum())
        p1p_c = int(((oc == 1) | (oc == -2)).sum())
        pr_c = pas_c / len(dec_c) * 100.0
        eff_cost_c = 455.0 * (1.0 - pr_c / 100.0) / (pr_c / 100.0)  # net fee per funded account after P2 refund!
        print(f"  [CLOSED] {name}: Decided={len(dec_c)}/{len(oc)} | Pass={pas_c} ({pr_c:.1f}%) | P1={p1p_c/len(dec_c)*100:.1f}% | P2|P1={pas_c/max(p1p_c,1)*100:.1f}% | "
              f"Med={np.median(dtot_c[oc==1]):.0f}d ({np.median(dp1_c[oc==1]):.0f}+{np.median(dp2_c[oc==1]):.0f}) | Mean={np.mean(dtot_c[oc==1]):.1f}d | NetFailCost/Funded=${eff_cost_c:,.0f} (GrossUpfront=${455.0/(pr_c/100):.0f})")

        if px_map is not None:
            oh, dp1_h, dp2_h, dtot_h = run_cohort_daily_1h_float(df_b, h1_idx, px_map, m1, m2)
            dec_h = oh[oh != 0]; pas_h = int((oh == 1).sum())
            p1p_h = int(((oh == 1) | (oh == -2)).sum())
            pr_h = pas_h / len(dec_h) * 100.0
            eff_cost_h = 455.0 * (1.0 - pr_h / 100.0) / (pr_h / 100.0)
            print(f"  [1H-FLT] {name}: Decided={len(dec_h)}/{len(oh)} | Pass={pas_h} ({pr_h:.1f}%) | P1={p1p_h/len(dec_h)*100:.1f}% | P2|P1={pas_h/max(p1p_h,1)*100:.1f}% | "
                  f"Med={np.median(dtot_h[oh==1]):.0f}d ({np.median(dp1_h[oh==1]):.0f}+{np.median(dp2_h[oh==1]):.0f}) | Mean={np.mean(dtot_h[oh==1]):.1f}d | "
                  f"Passed/Mo(1/BD)={21*pr_h/100:.1f} | NetFailCost/Funded=${eff_cost_h:,.0f} (GrossUpfront=${455.0/(pr_h/100):.0f})")

    # 3. 10,000-PATH EVAL PASS-TIME MONTE CARLO
    CAL = 365.25 / 252.0
    print("\n" + "=" * 124)
    print("10,000-PATH BLOCK-BOOTSTRAP EVAL PASS-TIME MONTE CARLO (CALENDAR DAYS) — RULE B | THE5ERS HIGH STAKES")
    print("=" * 124)
    for name, m1, m2, mf in tiers:
        so, sp1, sp2, stot, rtot, ratt = _mc_the5ers_eval_time_nb(t_rets, d_start, d_end, n_bd, m1, m2, 10000, 42)
        ok = so == 1
        p1_rate = ((so == 1) | (so == -2)).mean() * 100.0
        clean_rate = ok.mean() * 100.0
        print(f"\n  [{name}] Clean Pass={clean_rate:.1f}% (P1={p1_rate:.1f}%, P2|P1={clean_rate/p1_rate*100:.1f}%) | Mean Attempts={ratt.mean():.2f}x (NetFailCost=${455*(ratt.mean()-1):.0f}, GrossUpfront=${455*ratt.mean():.0f})")
        for lbl, arr in [
            ("P1 (+8% & 3d)", sp1[sp1 > 0] * CAL),
            ("P2 (+5% & 3d)", sp2[ok] * CAL),
            ("Clean Total", stot[ok] * CAL),
            ("Funded #1 (w/ Retries)", rtot * CAL),
        ]:
            p10, p25, p50, p75, p90 = np.percentile(arr, [10, 25, 50, 75, 90])
            print(f"    {lbl:22s}: P10={p10:5.1f}d | P25={p25:5.1f}d | Med={p50:5.1f}d | Mean={arr.mean():5.1f}d | P75={p75:5.1f}d | P90={p90:5.1f}d")

    # 4. 5,000-PATH CAREER PAYOUT MONTE CARLO ACROSS HORIZONS
    print("\n" + "=" * 124)
    print("5,000-PATH TRADE-EXACT PAYOUT MONTE CARLO (THE5ERS HIGH STAKES $100K | 14d CYCLE / 80% SPLIT / $4k CAP / $455 REFUND)")
    print("=" * 124)
    mc_summary_plot = {}
    for name, m1, m2, mf in tiers:
        print(f"\n  [{name}]")
        for h_lbl, n_blk, mos in [("1-Yr", 12, 12.0), ("2-Yr", 24, 24.0), ("5-Yr", 60, 60.0), ("11.83-Yr", 142, 142.0)]:
            nets, gross, fees, refs, chks, bf, be, fdp, cvals = _mc_the5ers_horizon_nb(t_rets, d_start, d_end, n_bd, n_blk, m1, m2, mf, 5000, 777 + n_blk)
            p10, p25, p50, p75, p90 = np.percentile(nets, [10, 25, 50, 75, 90])
            c25, c50, c75 = np.percentile(chks, [25, 50, 75])
            cval_med = np.median(cvals) if len(cvals) else 0.0
            cval_mean = np.mean(cvals) if len(cvals) else 0.0
            cap_pct = (cvals >= 3999.9).mean() * 100.0 if len(cvals) else 0.0
            print(f"    {h_lbl:8s}: Chks Med={c50:3.0f} ({c25:.0f}-{c75:.0f}, Mean={chks.mean():.1f}) | Check Med=${cval_med:,.0f} (Mean=${cval_mean:,.0f}, CapHits={cap_pct:.1f}%) | "
                  f"GrossMed=${np.median(gross):,.0f} | FeesMean=${fees.mean():,.0f} (RefMean=${refs.mean():,.0f}) | "
                  f"NetMed=${p50:,.0f} (P10=${p10:,.0f} -> P90=${p90:,.0f}, ${p50/mos:,.0f}/mo) | Blow(Ev/Fd)={be.mean():.2f}/{bf.mean():.2f} | P(>0)={(nets>0).mean()*100:.1f}%")
            if "Sweet" in name and h_lbl in ("1-Yr", "5-Yr", "11.83-Yr"):
                mc_summary_plot[h_lbl] = (nets, chks, cvals)

    # Save MC figure for repo README/docs
    if mc_summary_plot:
        fig, axes = plt.subplots(1, 3, figsize=(16, 4.8), dpi=140)
        fig.patch.set_facecolor('#0d1117')
        for ax in axes:
            ax.set_facecolor('#161b22')
            ax.tick_params(colors='#c9d1d9')
            ax.spines['bottom'].set_color('#30363d')
            ax.spines['left'].set_color('#30363d')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

        nets_1y = mc_summary_plot['1-Yr'][0] / 1000.0
        nets_11y = mc_summary_plot['11.83-Yr'][0] / 1000.0
        cvals_11y = mc_summary_plot['11.83-Yr'][2]

        axes[0].hist(nets_1y, bins=40, color='#58a6ff', alpha=0.85, edgecolor='#0d1117')
        axes[0].axvline(np.median(nets_1y), color='#3fb950', lw=2, ls='--', label=f"Med ${np.median(nets_1y):.1f}k")
        axes[0].set_title("1-Yr Net Payout ($100k | Sweet Rule B)", color='#f0f6fc', fontsize=11)
        axes[0].set_xlabel("Net Cash ($k)", color='#c9d1d9'); axes[0].legend(facecolor='#161b22', labelcolor='#f0f6fc')

        axes[1].hist(nets_11y, bins=40, color='#3fb950', alpha=0.85, edgecolor='#0d1117')
        axes[1].axvline(np.median(nets_11y), color='#f0f6fc', lw=2, ls='--', label=f"Med ${np.median(nets_11y):.1f}k")
        axes[1].set_title("11.83-Yr Net Payout ($100k | 5k Paths)", color='#f0f6fc', fontsize=11)
        axes[1].set_xlabel("Net Cash ($k)", color='#c9d1d9'); axes[1].legend(facecolor='#161b22', labelcolor='#f0f6fc')

        axes[2].hist(cvals_11y, bins=30, color='#d29922', alpha=0.85, edgecolor='#0d1117')
        axes[2].axvline(4000, color='#f85149', lw=2, ls='--', label="$4,000 Payout Cap")
        axes[2].set_title("Bi-Weekly Check Size Distribution", color='#f0f6fc', fontsize=11)
        axes[2].set_xlabel("Payout ($)", color='#c9d1d9'); axes[2].legend(facecolor='#161b22', labelcolor='#f0f6fc')

        plt.tight_layout()
        out_png = ART_DIR / 'the5ers_rule_b_highstakes_mc.png'
        plt.savefig(out_png, facecolor=fig.get_facecolor())
        plt.close(fig)
        print(f"\nSaved MC figure: {out_png}")

    print(f"\nCompleted in {time.time() - t0:.1f}s.")


if __name__ == '__main__':
    main()
