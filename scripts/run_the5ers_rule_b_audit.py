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

    idx_assets = {'NQ', 'SPX500', 'DE40', 'JPXJPY'}
    keep_B, open_B = [], []
    for i, r in df_all.iterrows():
        et = r['entry_dt']; a = r['asset']; d = r['direction']
        open_B = [o for o in open_B if o['exit_dt'] > et]
        if not any((o['asset'] == a and o['direction'] != d) or ((a in idx_assets) and (o['asset'] in idx_assets) and o['direction'] != d) for o in open_B):
            keep_B.append(i); open_B.append(r)

    df_B = df_all.iloc[keep_B].reset_index(drop=True)
    df_B.to_parquet(cache_pq, index=False)
    return df_B, h1_idx, px_map


def apply_rule_c(df_b):
    idx_assets = {'NQ', 'SPX500', 'DE40', 'JPXJPY'}
    keep_C, open_C = [], []
    for i, r in df_b.sort_values('entry_dt').reset_index(drop=True).iterrows():
        et = r['entry_dt']; a = r['asset']; d = r['direction']
        open_C = [o for o in open_C if o['exit_dt'] > et]
        sdc = sum(1 for o in open_C if (a in idx_assets) and (o['asset'] in idx_assets) and o['direction'] == d)
        if not (a in idx_assets and sdc >= 2):
            keep_C.append(i); open_C.append(r)
    return df_b.sort_values('entry_dt').reset_index(drop=True).iloc[keep_C].reset_index(drop=True)


def run_1h_the5ers_full_ledger(df_tr, h1_idx, px_map, m1, m2, mf, payout_mode='MONTH_END', use_scaling=True):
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
        recs.append((r['asset'], 1 if r['direction'] == 'LONG' else -1, float(r['risk_weight']), float(r['r_mult']), float(r['entry']), float(r['risk_points']), float(r['tp_cap'])))

    day_arr = (h1_idx.asi8 // 86_400_000_000_000).astype(np.int64)
    ym_arr = (h1_idx.year * 100 + h1_idx.month).to_numpy(np.int32)
    is_month_end_hr = np.zeros(n_h, dtype=bool)
    for h in range(n_h - 1):
        if ym_arr[h + 1] != ym_arr[h]:
            is_month_end_hr[h] = True
    is_month_end_hr[n_h - 1] = True

    tiers_ladder  = [100000.0, 125000.0, 150000.0, 175000.0, 200000.0, 250000.0, 300000.0, 350000.0, 400000.0, 450000.0, 500000.0]
    splits_ladder = [0.80, 0.80, 0.85, 0.85, 0.90, 0.90, 0.95, 0.95, 1.00, 1.00, 1.00]

    monthly_cash = {}; monthly_checks = {}; monthly_status = {}; monthly_tier = {}
    events = []

    phase = 'P1'; tier_idx = 0; acc_size = 100000.0
    cb = 100000.0; fees = 455.0; refunds = 0.0; wired = 0.0; chks = 0; bf = 0; be = 0
    cum_tier_profit = 0.0
    anchor_day = int(day_arr[0]); cur_day = -1; day_anchor = 100000.0
    day_closed_pnl = 0.0; prof_days = 0
    active = {}; max_dd_day_pct = 0.0; worst_p1_pct = 0.0; worst_fd_pct = 0.0; min_eq_pct = 100.0
    fd_hours = 0; scale_ups = 0; max_tier_reached = 100000.0; check_sizes = []

    for h in range(n_h):
        dc = int(day_arr[h]); ym = int(ym_arr[h])
        if ym not in monthly_cash:
            monthly_cash[ym] = 0.0; monthly_checks[ym] = 0; monthly_status[ym] = '.'; monthly_tier[ym] = 100.0
        if phase == 'FUNDED':
            fd_hours += 1
        mu_now = m1 if phase == 'P1' else (m2 if phase == 'P2' else mf)
        base_cap = acc_size if phase == 'FUNDED' else 100000.0

        if dc != cur_day:
            if cur_day != -1 and day_closed_pnl >= 0.005 * base_cap:
                prof_days += 1
            cur_day = dc; day_closed_pnl = 0.0; fl_prev = 0.0
            for tid, (mu, cap_at_en) in active.items():
                mkt, ds, rw, _, ep, rp, tp_cap = recs[tid]; ca, _, _ = px_map[mkt]; rkd = cap_at_en * rw * mu
                fl_prev += min(max(((ca[max(h - 1, 0)] - ep) * ds) / rp, -1.50), tp_cap) * rkd
            day_anchor = max(cb, cb + fl_prev)

        if monthly_status[ym] == '.' and phase in ('P1', 'P2'):
            monthly_status[ym] = 'EVAL_P1' if phase == 'P1' else 'EVAL_P2'
        monthly_tier[ym] = max(monthly_tier[ym], acc_size / 1000.0) if phase == 'FUNDED' else monthly_tier[ym]

        for tid in start_at_h[h]:
            active[tid] = (mu_now, base_cap)
        for tid in close_at_h[h]:
            if tid in active:
                mu, cap_at_en = active.pop(tid); tr = recs[tid]
                pnl_d = cap_at_en * tr[2] * tr[3] * mu
                cb += pnl_d; day_closed_pnl += pnl_d
                if phase == 'FUNDED':
                    cum_tier_profit += pnl_d

        fl_mae = 0.0
        for tid, (mu, cap_at_en) in active.items():
            mkt, ds, rw, _, ep, rp, tp_cap = recs[tid]; _, ha, la = px_map[mkt]; rkd = cap_at_en * rw * mu
            px_w = la[h] if ds == 1 else ha[h]
            fl_mae += min(max(((px_w - ep) * ds) / rp, -1.50), tp_cap) * rkd
        eq_mae = cb + fl_mae
        eq_pct = eq_mae / base_cap * 100.0
        if eq_pct < min_eq_pct: min_eq_pct = eq_pct
        dd_pct = (day_anchor - eq_mae) / base_cap * 100.0
        if dd_pct > max_dd_day_pct: max_dd_day_pct = dd_pct
        if phase == 'P1' and dd_pct > worst_p1_pct: worst_p1_pct = dd_pct
        if phase == 'FUNDED' and dd_pct > worst_fd_pct: worst_fd_pct = dd_pct

        static_floor = base_cap * 0.92
        daily_lim = base_cap * 0.04
        dd_t = day_anchor - eq_mae

        if eq_mae <= static_floor or dd_t >= daily_lim:
            events.append(f"BLOWN({phase}@{int(base_cap/1000)}k) {str(h1_idx[h])[:13]} (-{dd_pct:.2f}%d)")
            monthly_status[ym] = 'FAIL->P1'
            if phase == 'FUNDED': bf += 1
            else: be += 1
            fees += 455.0; phase = 'P1'; tier_idx = 0; acc_size = 100000.0
            cb = 100000.0; day_anchor = 100000.0; day_closed_pnl = 0.0; prof_days = 0; cum_tier_profit = 0.0; active.clear()
        elif phase == 'P1' and cb >= 108000.0 and (prof_days + (1 if day_closed_pnl >= 500.0 else 0)) >= 3:
            events.append(f"P1_PASS {str(h1_idx[h])[:10]}")
            phase = 'P2'; cb = 100000.0; day_anchor = 100000.0; day_closed_pnl = 0.0; prof_days = 0; active.clear()
        elif phase == 'P2' and cb >= 105000.0 and (prof_days + (1 if day_closed_pnl >= 500.0 else 0)) >= 3:
            events.append(f"FUNDED {str(h1_idx[h])[:10]}")
            monthly_status[ym] = 'FUNDED!'; refunds += 455.0
            phase = 'FUNDED'; tier_idx = 0; acc_size = 100000.0
            cb = 100000.0; day_anchor = 100000.0; day_closed_pnl = 0.0; prof_days = 0; cum_tier_profit = 0.0
            anchor_day = dc; active.clear()
        elif phase == 'FUNDED':
            pdays_now = prof_days + (1 if day_closed_pnl >= 0.005 * acc_size else 0)
            if use_scaling and tier_idx < len(tiers_ladder) - 1:
                if cum_tier_profit >= 0.10 * acc_size and pdays_now >= 3:
                    excess = max(cb - acc_size, 0.0)
                    tier_idx += 1; acc_size = tiers_ladder[tier_idx]
                    max_tier_reached = max(max_tier_reached, acc_size)
                    cb = acc_size + excess; day_anchor = cb; cum_tier_profit = 0.0; prof_days = 0; day_closed_pnl = 0.0
                    scale_ups += 1
                    events.append(f"SCALE->{int(acc_size/1000)}k({int(splits_ladder[tier_idx]*100)}%) {str(h1_idx[h])[:10]}")

            split = splits_ladder[tier_idx] if use_scaling else 0.80
            cap_usd = 4000.0  # Strict The5ers $4,000 payout cap per withdrawal cycle across all tiers (excess rolls over in balance)
            trig_bal = acc_size + (500.0 / split)
            due = ((dc - anchor_day) >= 14) if payout_mode == '14D' else (is_month_end_hr[h] and (dc - anchor_day) >= 14)
            if due and cb >= trig_bal:
                avail = (cb - acc_size) * split
                if avail >= cap_usd:
                    take = cap_usd; cb -= (cap_usd / split)
                else:
                    take = avail; cb = acc_size
                wired += take; chks += 1; check_sizes.append(take)
                monthly_cash[ym] += take; monthly_checks[ym] += 1
                day_anchor = cb; anchor_day = dc; active.clear()

    return dict(
        net=wired + refunds - fees, wired=wired, refunds=refunds, fees=fees,
        chks=chks, check_sizes=np.array(check_sizes), be=be, bf=bf,
        max_dd_day_pct=max_dd_day_pct, worst_p1_pct=worst_p1_pct, worst_fd_pct=worst_fd_pct,
        min_eq_pct=min_eq_pct, fund_pct=fd_hours / n_h * 100.0,
        monthly_cash=monthly_cash, monthly_checks=monthly_checks, monthly_status=monthly_status,
        monthly_tier=monthly_tier, events=events, max_tier=max_tier_reached, scale_ups=scale_ups
    )


@njit
def _mc_eval_time_nb(t_rets, d_start, d_end, n_bd, m1, m2, n_sim, seed):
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
                        if not first_recorded: single_out[s] = -phase; first_recorded = True
                        attempts += 1; phase = 1; b = 100000.0; day_open = 100000.0; day_pnl = 0.0; prof_days = 0; p1_done_td = -1
                        continue
                    pdays_now = prof_days + (1 if day_pnl >= 500.0 else 0)
                    if phase == 1 and b >= 108000.0 and pdays_now >= 3:
                        p1_done_td = cur_td
                        if not first_recorded: single_p1_td[s] = cur_td
                        phase = 2; b = 100000.0; day_open = 100000.0; day_pnl = 0.0; prof_days = 0
                    elif phase == 2 and b >= 105000.0 and pdays_now >= 3:
                        if not first_recorded:
                            single_out[s] = 1; single_p2_td[s] = cur_td - p1_done_td; single_tot_td[s] = cur_td; first_recorded = True
                        retry_tot_td[s] = cur_td; retry_attempts[s] = attempts; done = True; break
                if done: break
                if day_pnl >= 500.0: prof_days += 1
            if done: break
    return single_out, single_p1_td, single_p2_td, single_tot_td, retry_tot_td, retry_attempts


@njit
def _mc_payout_horizon_nb(t_rets, d_start, d_end, n_bd, n_blocks, m1, m2, m_fund, payout_mode_code, use_scaling, n_sim, seed):
    max_start = n_bd - 21
    np.random.seed(seed)
    tiers = np.array([100000.0, 125000.0, 150000.0, 175000.0, 200000.0, 250000.0, 300000.0, 350000.0, 400000.0, 450000.0, 500000.0])
    splits = np.array([0.80, 0.80, 0.85, 0.85, 0.90, 0.90, 0.95, 0.95, 1.00, 1.00, 1.00])

    nets = np.zeros(n_sim, dtype=np.float64); gross = np.zeros(n_sim, dtype=np.float64)
    fees_arr = np.zeros(n_sim, dtype=np.float64); refs_arr = np.zeros(n_sim, dtype=np.float64)
    chks = np.zeros(n_sim, dtype=np.int32); bln_fd = np.zeros(n_sim, dtype=np.int32); bln_ev = np.zeros(n_sim, dtype=np.int32)
    max_t = np.zeros(n_sim, dtype=np.float64)
    max_chk = n_sim * 300; chk_vals = np.zeros(max_chk, dtype=np.float64); chk_ptr = 0

    for s in range(n_sim):
        phase = 1; tidx = 0; acc = 100000.0
        b = 100000.0; fees = 455.0; refs = 0.0; cash = 0.0
        c_cnt = 0; bf = 0; be = 0; td_since_pay = 0; prof_days = 0; cum_prof = 0.0; mt = 100000.0
        for _ in range(n_blocks):
            b0 = np.random.randint(0, max_start)
            for dd in range(21):
                day_i = b0 + dd; day_open = b; day_pnl = 0.0; td_since_pay += 1
                base_cap = acc if phase == 3 else 100000.0
                for ti in range(d_start[day_i], d_end[day_i]):
                    mult = m1 if phase == 1 else (m2 if phase == 2 else m_fund)
                    pnl = base_cap * (t_rets[ti] * mult)
                    b += pnl; day_pnl += pnl
                    if phase == 3: cum_prof += pnl
                    if b <= base_cap * 0.92 or (day_open - b) >= base_cap * 0.04:
                        if phase == 3: bf += 1
                        else: be += 1
                        fees += 455.0; phase = 1; tidx = 0; acc = 100000.0; base_cap = 100000.0
                        b = 100000.0; day_open = 100000.0; day_pnl = 0.0; prof_days = 0; td_since_pay = 0; cum_prof = 0.0
                        continue
                    pdays_now = prof_days + (1 if day_pnl >= 0.005 * base_cap else 0)
                    if phase == 1 and b >= 108000.0 and pdays_now >= 3:
                        phase = 2; b = 100000.0; day_open = 100000.0; day_pnl = 0.0; prof_days = 0
                    elif phase == 2 and b >= 105000.0 and pdays_now >= 3:
                        refs += 455.0; phase = 3; tidx = 0; acc = 100000.0; b = 100000.0
                        day_open = 100000.0; day_pnl = 0.0; prof_days = 0; td_since_pay = 0; cum_prof = 0.0
                    elif phase == 3:
                        if use_scaling and tidx < 10 and cum_prof >= 0.10 * acc and pdays_now >= 3:
                            ex = b - acc if b > acc else 0.0
                            tidx += 1; acc = tiers[tidx]; base_cap = acc
                            if acc > mt: mt = acc
                            b = acc + ex; day_open = b; cum_prof = 0.0; prof_days = 0; day_pnl = 0.0
                        if payout_mode_code == 0 and td_since_pay >= 10:
                            sp = splits[tidx] if use_scaling else 0.80
                            cap_u = 4000.0
                            if b >= acc + (500.0 / sp):
                                av = (b - acc) * sp
                                if av >= cap_u: pay = cap_u; b -= (cap_u / sp)
                                else: pay = av; b = acc
                                cash += pay; c_cnt += 1; day_open = b; td_since_pay = 0
                                if chk_ptr < max_chk: chk_vals[chk_ptr] = pay; chk_ptr += 1
                if day_pnl >= 0.005 * (acc if phase == 3 else 100000.0): prof_days += 1
            if payout_mode_code == 1 and phase == 3 and td_since_pay >= 10:
                sp = splits[tidx] if use_scaling else 0.80
                cap_u = 4000.0
                if b >= acc + (500.0 / sp):
                    av = (b - acc) * sp
                    if av >= cap_u: pay = cap_u; b -= (cap_u / sp)
                    else: pay = av; b = acc
                    cash += pay; c_cnt += 1; td_since_pay = 0
                    if chk_ptr < max_chk: chk_vals[chk_ptr] = pay; chk_ptr += 1
        nets[s] = cash + refs - fees; gross[s] = cash; fees_arr[s] = fees; refs_arr[s] = refs
        chks[s] = c_cnt; bln_fd[s] = bf; bln_ev[s] = be; max_t[s] = mt
    return nets, gross, fees_arr, refs_arr, chks, bln_fd, bln_ev, max_t, chk_vals[:chk_ptr]


def prep_daily_arrays(df_tr):
    df_c = df_tr.sort_values('exit_dt').reset_index(drop=True)
    df_c['base_ret'] = df_c['r_mult'] * df_c['risk_weight']
    df_c['bdate'] = df_c['exit_dt'].dt.normalize()
    bdays = pd.bdate_range('2015-01-01', '2026-11-13')
    bd_map = {d: i for i, d in enumerate(bdays)}
    df_c['bd_idx'] = [bd_map.get(d, min(int(np.searchsorted(bdays.values, np.datetime64(d))), len(bdays) - 1)) for d in df_c['bdate']]
    n_bd = len(bdays); d_start = np.zeros(n_bd, dtype=np.int32); d_end = np.zeros(n_bd, dtype=np.int32)
    cur = 0; bd_arr = df_c['bd_idx'].to_numpy(np.int32)
    for d_i in range(n_bd):
        d_start[d_i] = cur
        while cur < len(bd_arr) and bd_arr[cur] == d_i: cur += 1
        d_end[d_i] = cur
    return df_c['base_ret'].to_numpy(np.float64), d_start, d_end, n_bd


def print_ledger(title, res):
    print("\n" + "=" * 136)
    print(title)
    print("=" * 136)
    print("  Events:", " | ".join(res['events']))
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    print(f"{'Year':>4} | " + " | ".join(f"{m:>8}" for m in months) + f" | {'$100kNet':>9} | {'$300kNet':>10} | {'Tier':>5}")
    print("-" * 144)
    mc, mn, ms, mt = res['monthly_cash'], res['monthly_checks'], res['monthly_status'], res['monthly_tier']
    for y in range(2015, 2027):
        row_s = []; ytot = 0.0; max_yt = 100.0
        for mo in range(1, 13):
            ym = y * 100 + mo
            if ym not in mc:
                row_s.append(f"{'---':>8}")
            else:
                c, n, st = mc[ym], mn[ym], ms[ym]
                max_yt = max(max_yt, mt[ym])
                if c > 0:
                    ytot += c
                    row_s.append(f"${c/1000:4.1f}k({n})" if n > 1 else f" ${c:6,.0f}")
                elif st in ('EVAL_P1', 'EVAL_P2', 'FAIL->P1', 'FUNDED!'):
                    row_s.append(f"{st[:8]:>8}")
                else:
                    row_s.append(f"{'.':>8}")
        print(f"{y:4d} | " + " | ".join(row_s) + f" | ${ytot:8,.0f} | ${ytot*3:9,.0f} | {int(max_yt):>4}k")
    avg_chk = res['wired'] / max(res['chks'], 1)
    print(f"  Summary: Net=${res['net']:,.0f} ($300k=${res['net']*3:,.0f}) | Chks={res['chks']} (Avg=${avg_chk:,.0f}) | Ref=${res['refunds']:,.0f} | Fee=${res['fees']:,.0f} | Blow(Ev/Fd)={res['be']}/{res['bf']} | Funded%={res['fund_pct']:.1f}% | MaxTier=${res['max_tier']/1000:.0f}k ({res['scale_ups']} ups)")


def main():
    t0 = time.time()
    df_b, h1_idx, px_map = build_or_load_rule_b_trades()
    df_c = apply_rule_c(df_b)
    CAL = 365.25 / 252.0

    # Save cached Rule C dataset too
    df_c.to_parquet(DATA_DIR / 'rule_c_10engine_trades_2015_2026.parquet', index=False)

    profiles = [
        ("Rule B | Sweet (2.00/1.50->1.25x) | Month-End + Scaling", df_b, 2.00, 1.50, 1.25, 'MONTH_END', True),
        ("Rule B | Safe  (1.50/1.25->1.00x) | Month-End + Scaling", df_b, 1.50, 1.25, 1.00, 'MONTH_END', True),
        ("Rule C | Sweet (2.00/1.50->1.25x) | Month-End + Scaling", df_c, 2.00, 1.50, 1.25, 'MONTH_END', True),
    ]

    if px_map is not None:
        for title, dsub, m1, m2, mf, pm, sc in profiles:
            res = run_1h_the5ers_full_ledger(dsub, h1_idx, px_map, m1, m2, mf, payout_mode=pm, use_scaling=sc)
            print_ledger(f"THE5ERS HIGH STAKES — {title} (1H CONTINUOUS)", res)

    print("\n" + "=" * 124)
    print("10,000-PATH BLOCK-BOOTSTRAP EVAL PASS TIME (CALENDAR DAYS) — RULE C SWEET vs RULE B SWEET vs RULE B SAFE")
    print("=" * 124)
    for lbl, dsub, m1, m2 in [
        ("Rule B | Sweet (2.00/1.50)", df_b, 2.00, 1.50),
        ("Rule B | Safe  (1.50/1.25)", df_b, 1.50, 1.25),
        ("Rule C | Sweet (2.00/1.50)", df_c, 2.00, 1.50),
    ]:
        t_rets, d_start, d_end, n_bd = prep_daily_arrays(dsub)
        so, sp1, sp2, stot, rtot, ratt = _mc_eval_time_nb(t_rets, d_start, d_end, n_bd, m1, m2, 10000, 42)
        ok = so == 1; p1r = ((so == 1) | (so == -2)).mean() * 100.0; cr = ok.mean() * 100.0
        print(f"\n  [{lbl}] Clean Pass={cr:.1f}% (P1={p1r:.1f}%, P2|P1={cr/p1r*100:.1f}%) | Mean Attempts={ratt.mean():.2f}x (NetFail=${455*(ratt.mean()-1):.0f})")
        for slbl, arr in [("P1 (+8%&3d)", sp1[sp1 > 0] * CAL), ("P2 (+5%&3d)", sp2[ok] * CAL), ("Clean Total", stot[ok] * CAL), ("Funded #1 (w/Retry)", rtot * CAL)]:
            p10, p25, p50, p75, p90 = np.percentile(arr, [10, 25, 50, 75, 90])
            print(f"    {slbl:20s}: P10={p10:5.1f}d | P25={p25:5.1f}d | Med={p50:5.1f}d | Mean={arr.mean():5.1f}d | P75={p75:5.1f}d | P90={p90:5.1f}d")

    print("\n" + "=" * 124)
    print("5,000-PATH PAYOUT MONTE CARLO (MONTH-END + HIGH STAKES SCALING $100K->$500K)")
    print("=" * 124)
    mc_plot = {}
    for lbl, dsub, m1, m2, mf in [
        ("Rule B | Sweet (2.00/1.50->1.25x)", df_b, 2.00, 1.50, 1.25),
        ("Rule B | Safe  (1.50/1.25->1.00x)", df_b, 1.50, 1.25, 1.00),
        ("Rule C | Sweet (2.00/1.50->1.25x)", df_c, 2.00, 1.50, 1.25),
    ]:
        t_rets, d_start, d_end, n_bd = prep_daily_arrays(dsub)
        print(f"\n  [{lbl} | Month-End + Scaling]")
        for h_lbl, n_blk, mos in [("1-Yr", 12, 12.0), ("2-Yr", 24, 24.0), ("5-Yr", 60, 60.0), ("11.83-Yr", 142, 142.0)]:
            nets, gross, fees, refs, chks, bf, be, mt, cvals = _mc_payout_horizon_nb(t_rets, d_start, d_end, n_bd, n_blk, m1, m2, mf, 1, True, 5000, 999 + n_blk)
            p10, p50, p90 = np.percentile(nets, [10, 50, 90])
            c25, c50, c75 = np.percentile(chks, [25, 50, 75])
            cval_med = np.median(cvals) if len(cvals) else 0.0
            cval_mean = np.mean(cvals) if len(cvals) else 0.0
            print(f"    {h_lbl:8s}: Chks Med={c50:2.0f} ({c25:.0f}-{c75:.0f}, Mean={chks.mean():.1f}) | CheckMed=${cval_med:6,.0f} (Mean=${cval_mean:6,.0f}) | NetMed=${p50:8,.0f} (${p50/mos:5,.0f}/mo | P10=${p10:7,.0f}->P90=${p90:8,.0f}) | Blow={be.mean():.2f}/{bf.mean():.2f} | MedTier=${np.median(mt)/1000:.0f}k | P(>0)={(nets>0).mean()*100:.1f}%")
            if "Rule C | Sweet" in lbl and h_lbl in ("1-Yr", "5-Yr", "11.83-Yr"):
                mc_plot[h_lbl] = (nets, mt, cvals)

    if mc_plot:
        fig, axes = plt.subplots(1, 3, figsize=(16, 4.8), dpi=140)
        fig.patch.set_facecolor('#0d1117')
        for ax in axes:
            ax.set_facecolor('#161b22'); ax.tick_params(colors='#c9d1d9')
            ax.spines['bottom'].set_color('#30363d'); ax.spines['left'].set_color('#30363d')
            ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
        n1 = mc_plot['1-Yr'][0] / 1000.0; n11 = mc_plot['11.83-Yr'][0] / 1000.0; tiers = mc_plot['11.83-Yr'][1] / 1000.0
        axes[0].hist(n1, bins=40, color='#58a6ff', alpha=0.85, edgecolor='#0d1117')
        axes[0].axvline(np.median(n1), color='#3fb950', lw=2, ls='--', label=f"Med ${np.median(n1):.1f}k")
        axes[0].set_title("1-Yr Net ($100k | Rule C Sweet + Month-End + Scale)", color='#f0f6fc', fontsize=10)
        axes[0].set_xlabel("Net Cash ($k)", color='#c9d1d9'); axes[0].legend(facecolor='#161b22', labelcolor='#f0f6fc')
        axes[1].hist(n11, bins=40, color='#3fb950', alpha=0.85, edgecolor='#0d1117')
        axes[1].axvline(np.median(n11), color='#f0f6fc', lw=2, ls='--', label=f"Med ${np.median(n11):.0f}k")
        axes[1].set_title("11.83-Yr Net Payout (5k MC | Month-End + Scale)", color='#f0f6fc', fontsize=10)
        axes[1].set_xlabel("Net Cash ($k)", color='#c9d1d9'); axes[1].legend(facecolor='#161b22', labelcolor='#f0f6fc')
        axes[2].hist(tiers, bins=20, color='#d29922', alpha=0.85, edgecolor='#0d1117')
        axes[2].set_title("Max Scaled Tier Reached ($100k->$500k)", color='#f0f6fc', fontsize=10)
        axes[2].set_xlabel("Account Tier ($k)", color='#c9d1d9')
        plt.tight_layout()
        plt.savefig(ART_DIR / 'the5ers_rule_b_highstakes_mc.png', facecolor=fig.get_facecolor())
        plt.close(fig)

    print(f"\nCompleted in {time.time() - t0:.1f}s.")


if __name__ == '__main__':
    main()
