"""
Reproduces the Exact Nov 30, 2026 The5ers High Stakes Audit across 11E (9E + BTC C1/C2) and 12E (+ E10):
  - Exact commissions: FX $4/lot RT, Indices $0, Gold 0.002% per side (0.004% RT), BTC 0.06% per side (0.12% RT + 0.05% spread)
  - Exact Profitable Day rule: min(Midnight Balance, Midnight Equity) - Prev Day Balance >= 0.5% * acc_size
  - Exact Margin Utilization: BTC 50% (1:2), Indices 4% (1:25), Gold 5% (1:20), FX 1% (1:100)
  - Standard Swaps ON vs Swap-Free Pro Stage (P1/P2 swaps ON, Funded swaps $0) vs Official Monthly Fixed Salary ($4k @ $350k / $10k @ $500k)
"""
import io, sys, time, zipfile, requests
import numpy as np
import pandas as pd
from pathlib import Path
from numba import njit
from concurrent.futures import ThreadPoolExecutor, as_completed

REPO_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_DIR / 'data'
sys.path.insert(0, str(REPO_DIR / 'scripts'))
from run_the5ers_rule_b_audit import build_or_load_rule_b_trades

BRAIN_CRYPTO = Path(r'C:\Users\kingcuber\.gemini\antigravity\brain\60e3a597-47c2-40ce-b2b7-8a790e4fadde\scratch\crypto_data')
MR_ENGINES = {'NQ 4h BB25 ADX25 3RR', 'Gold 1h BB30 K1.75 SMA200 3RR', 'SPX 4h BB30 K2.50 Both 2RR'}
USD_PT_LOT = {'XAUUSD': 100.0, 'EURUSD': 100000.0, 'NQ': 1.0, 'SPX500': 1.0, 'DE40': 1.1558, 'JPXJPY': 0.0064, 'BTCUSD': 1.0}
MARGIN_PCT = {'EURUSD': 0.01, 'XAUUSD': 0.05, 'NQ': 0.04, 'SPX500': 0.04, 'DE40': 0.04, 'JPXJPY': 0.04, 'BTCUSD': 0.50}


def load_btc_5m():
    pq = DATA_DIR / 'btcusdt_5m_utc_2018_2026.parquet'
    if not pq.exists() and (BRAIN_CRYPTO / 'btcusdt_5m_utc_2018_2026.parquet').exists():
        pq = BRAIN_CRYPTO / 'btcusdt_5m_utc_2018_2026.parquet'
    if pq.exists():
        df = pd.read_parquet(pq)
        df['ts'] = pd.to_datetime(df['ts']).dt.tz_localize(None)
        return df

    print("Downloading BTCUSDT 5m data (2018-01 -> 2026-10) from Binance Vision...")
    months = pd.period_range('2018-01', '2026-10', freq='M').strftime('%Y-%m').tolist()
    def _dl(ym):
        for prefix in ['https://data.binance.vision/data/futures/um/monthly/klines/BTCUSDT/5m',
                       'https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/5m']:
            r = requests.get(f"{prefix}/BTCUSDT-5m-{ym}.zip", timeout=20)
            if r.status_code == 200:
                zf = zipfile.ZipFile(io.BytesIO(r.content))
                d = pd.read_csv(zf.open(zf.namelist()[0]), header=None)
                if str(d.iloc[0, 0]).lower().startswith('open'):
                    d = d.iloc[1:].copy()
                d = d.iloc[:, :5].copy(); d.columns = ['ts', 'open', 'high', 'low', 'close']
                d['ts'] = pd.to_datetime(pd.to_numeric(d['ts'], errors='coerce'), unit='ms', utc=True).dt.tz_localize(None)
                for c in ['open', 'high', 'low', 'close']: d[c] = pd.to_numeric(d[c], errors='coerce')
                return d.dropna()
        return None
    parts = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for f in as_completed([ex.submit(_dl, m) for m in months]):
            if f.result() is not None: parts.append(f.result())
    df = pd.concat(parts, ignore_index=True).sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    df.to_parquet(DATA_DIR / 'btcusdt_5m_utc_2018_2026.parquet', index=False)
    return df


@njit
def ema_nb(arr, period):
    out = np.full(len(arr), np.nan)
    if len(arr) < period: return out
    a = 2.0 / (period + 1.0); s = 0.0
    for i in range(period): s += arr[i]
    out[period - 1] = s / period
    for i in range(period, len(arr)): out[i] = a * arr[i] + (1.0 - a) * out[i - 1]
    return out


@njit
def wilder_atr_nb(hi, lo, cl, period=14):
    n = len(cl); tr = np.empty(n); tr[0] = hi[0] - lo[0]
    for i in range(1, n): tr[i] = max(hi[i] - lo[i], max(abs(hi[i] - cl[i - 1]), abs(lo[i] - cl[i - 1])))
    atr = np.full(n, np.nan)
    if n <= period: return atr
    s = 0.0
    for i in range(1, period + 1): s += tr[i]
    atr[period] = s / period
    for i in range(period + 1, n): atr[i] = (atr[i - 1] * (period - 1) + tr[i]) / period
    return atr


@njit
def sim_crypto_5m_nb(m_op, m_hi, m_lo, m_cl, m_sig, m_atr_prev, is_start, sl_m, rr_v, min_sl_pct):
    n = len(m_op); mx = 20000
    rg = np.empty(mx); ei = np.empty(mx, dtype=np.int32); xi = np.empty(mx, dtype=np.int32)
    ep_a = np.empty(mx); rk_a = np.empty(mx); dr_a = np.empty(mx, dtype=np.int8)
    nt = 0; in_p = False; pdir = 0; ep = 0.0; sl = 0.0; tp = 0.0; rk = 1.0; en_i = 0
    for i in range(2, n):
        if (not in_p) and is_start[i] == 1 and m_sig[i] != 0 and (not np.isnan(m_atr_prev[i])):
            rk = max(sl_m * m_atr_prev[i], m_op[i] * min_sl_pct)
            if rk > 0:
                pdir = m_sig[i]; ep = m_op[i]
                sl = (ep - rk) if pdir == 1 else (ep + rk)
                tp = (ep + rr_v * rk) if pdir == 1 else (ep - rr_v * rk)
                en_i = i; in_p = True
        if in_p:
            ex_px = 0.0; closed = False; is_en = (i == en_i)
            if pdir == 1:
                if (not is_en) and m_op[i] <= sl: ex_px = m_op[i]; closed = True
                elif m_lo[i] <= sl: ex_px = sl; closed = True
                elif m_hi[i] >= tp: ex_px = tp; closed = True
            else:
                if (not is_en) and m_op[i] >= sl: ex_px = m_op[i]; closed = True
                elif m_hi[i] >= sl: ex_px = sl; closed = True
                elif m_lo[i] <= tp: ex_px = tp; closed = True
            if closed:
                rg[nt] = ((ex_px - ep) if pdir == 1 else (ep - ex_px)) / rk
                ei[nt] = en_i; xi[nt] = i; ep_a[nt] = ep; rk_a[nt] = rk; dr_a[nt] = pdir
                nt += 1; in_p = False
                if nt >= mx: break
    return rg[:nt], ei[:nt], xi[:nt], ep_a[:nt], rk_a[:nt], dr_a[:nt]


def generate_c1_c2_trades(df5, the5ers_fee_pct=0.0017, btc_swap_ann=0.20):
    ts_5m = df5['ts'].to_numpy()
    m_op = df5['open'].to_numpy(float); m_hi = df5['high'].to_numpy(float)
    m_lo = df5['low'].to_numpy(float); m_cl = df5['close'].to_numpy(float)
    out = []
    for lbl, tf, ln, km, long_only, rr in [
        ('C1 BTC 1h KC6R', '1h', 20, 3.0, False, 6.0),
        ('C2 BTC 4h KC3R', '4h', 15, 3.0, True,  3.0),
    ]:
        d_tf = df5.set_index('ts')[['open', 'high', 'low', 'close']].resample(tf).agg({
            'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last'
        }).dropna().reset_index()
        op = d_tf['open'].to_numpy(float); hi = d_tf['high'].to_numpy(float)
        lo = d_tf['low'].to_numpy(float); cl = d_tf['close'].to_numpy(float)
        atr = wilder_atr_nb(hi, lo, cl, 14); e = ema_nb(cl, ln)
        up = e + km * atr; dn = e - km * atr
        sig = np.zeros(len(op), dtype=np.int8)
        for i in range(ln + 20, len(op)):
            if np.isnan(up[i - 2]): continue
            b = (cl[i - 2] <= up[i - 2]) and (cl[i - 1] > up[i - 1])
            s = (not long_only) and (cl[i - 2] >= dn[i - 2]) and (cl[i - 1] < dn[i - 1])
            if b: sig[i] = 1
            elif s: sig[i] = -1

        tf_ns = d_tf['ts'].to_numpy(dtype='datetime64[m]')
        m_hb = df5['ts'].dt.floor(tf).to_numpy(dtype='datetime64[m]')
        idx_m = np.clip(np.searchsorted(tf_ns, m_hb), 0, len(op) - 1)
        is_start = np.zeros(len(m_op), dtype=np.int8); is_start[0] = 1
        is_start[1:] = (m_hb[1:] != m_hb[:-1]).astype(np.int8)
        m_atr_prev = np.where(idx_m > 0, atr[np.clip(idx_m - 1, 0, len(atr) - 1)], np.nan)

        rg, ei, xi, ep, rk, dr = sim_crypto_5m_nb(m_op, m_hi, m_lo, m_cl, sig[idx_m], m_atr_prev, is_start, 2.0, rr, 0.0025)
        en_ts = pd.to_datetime(ts_5m[ei]); ex_ts = pd.to_datetime(ts_5m[xi])
        hd = np.asarray((ex_ts - en_ts).total_seconds(), dtype=float) / 86400.0
        fee_r = (the5ers_fee_pct * ep) / rk
        sw_r = (ep * btc_swap_ann * (hd / 365.25)) / rk
        out.append(pd.DataFrame({
            'entry_dt': en_ts, 'exit_dt': ex_ts, 'asset': 'BTCUSD', 'engine': lbl,
            'direction': np.where(dr == 1, 'LONG', 'SHORT'),
            'r_mult': rg - fee_r - sw_r, 'r_th5_swap': rg - fee_r - sw_r, 'r_th5_noswap': rg - fee_r,
            'risk_weight': 0.0015, 'entry': ep, 'risk_points': rk, 'tp_cap': rr, 'd1_above_sma50': True,
        }))
    return out


def apply_rule_b(df):
    idx_assets = {'NQ', 'SPX500', 'DE40', 'JPXJPY'}
    keep, open_pos = [], []
    ds = df.sort_values('entry_dt').reset_index(drop=True)
    for i, r in ds.iterrows():
        et = r['entry_dt']; a = r['asset']; dr_v = r['direction']
        open_pos = [o for o in open_pos if o['exit_dt'] > et]
        if not any((o['asset'] == a and o['direction'] != dr_v) or ((a in idx_assets) and (o['asset'] in idx_assets) and o['direction'] != dr_v) for o in open_pos):
            keep.append(i); open_pos.append(r)
    return ds.iloc[keep].reset_index(drop=True)


def run_the5ers_nov2026_sim(df_tr, h1_idx, px_map, m1, m2, mf, swap_free_pro=False, include_fixed_salary=False):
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
        recs.append((r['asset'], 1 if r['direction'] == 'LONG' else -1, float(r['risk_weight']),
                     float(r['r_th5_swap']), float(r['r_th5_noswap']), float(r['entry']),
                     float(r['risk_points']), float(r['tp_cap']), MARGIN_PCT[r['asset']]))

    day_arr = (h1_idx.asi8 // 86_400_000_000_000).astype(np.int64)
    ym_arr = (h1_idx.year * 100 + h1_idx.month).to_numpy(np.int32)
    is_month_end_hr = np.zeros(n_h, dtype=bool)
    for h in range(n_h - 1):
        if ym_arr[h + 1] != ym_arr[h]: is_month_end_hr[h] = True
    is_month_end_hr[n_h - 1] = True

    tiers_ladder  = [100000.0, 125000.0, 150000.0, 175000.0, 200000.0, 250000.0, 300000.0, 350000.0, 400000.0, 450000.0, 500000.0]
    splits_ladder = [0.80, 0.80, 0.85, 0.85, 0.90, 0.90, 0.95, 0.95, 1.00, 1.00, 1.00]

    monthly_cash = {}; monthly_salary = {}; monthly_tier = {}
    phase = 'P1'; tier_idx = 0; acc_size = 100000.0
    cb = 100000.0; fees = 455.0; refunds = 0.0; wired = 0.0; salary_paid = 0.0; chks = 0; bf = 0; be = 0
    cum_tier_profit = 0.0
    anchor_day = int(day_arr[0]); cur_day = -1; day_anchor = 100000.0; prev_day_bal = 100000.0
    prof_days = 0; active = {}; max_margin_pct = 0.0; max_tier_reached = 100000.0

    for h in range(n_h):
        dc = int(day_arr[h]); ym = int(ym_arr[h])
        if ym not in monthly_cash:
            monthly_cash[ym] = 0.0; monthly_salary[ym] = 0.0; monthly_tier[ym] = 100.0
        mu_now = m1 if phase == 'P1' else (m2 if phase == 'P2' else mf)
        base_cap = acc_size if phase == 'FUNDED' else 100000.0

        if dc != cur_day:
            fl_prev = 0.0
            for tid, (mu, cap_at_en) in active.items():
                mkt, ds, rw, _, _, ep, rp, tp_cap, _ = recs[tid]; ca, _, _ = px_map[mkt]; rkd = cap_at_en * rw * mu
                fl_prev += min(max(((ca[max(h - 1, 0)] - ep) * ds) / rp, -1.50), tp_cap) * rkd
            midnight_eq = cb + fl_prev
            if cur_day != -1 and (min(cb, midnight_eq) - prev_day_bal) >= 0.005 * base_cap:
                prof_days += 1
            cur_day = dc; prev_day_bal = cb; day_anchor = max(cb, midnight_eq)

        if phase == 'FUNDED':
            monthly_tier[ym] = max(monthly_tier[ym], acc_size / 1000.0)

        for tid in start_at_h[h]:
            active[tid] = (mu_now, base_cap)
        for tid in close_at_h[h]:
            if tid in active:
                mu, cap_at_en = active.pop(tid); tr = recs[tid]
                r_use = tr[4] if (swap_free_pro and phase == 'FUNDED') else tr[3]
                pnl_d = cap_at_en * tr[2] * r_use * mu
                cb += pnl_d
                if phase == 'FUNDED': cum_tier_profit += pnl_d

        fl_mae = 0.0; m_used = 0.0
        for tid, (mu, cap_at_en) in active.items():
            mkt, ds, rw, _, _, ep, rp, tp_cap, mpct = recs[tid]; _, ha, la = px_map[mkt]; rkd = cap_at_en * rw * mu
            px_w = la[h] if ds == 1 else ha[h]
            fl_mae += min(max(((px_w - ep) * ds) / rp, -1.50), tp_cap) * rkd
            m_used += (rkd / rp) * ep * mpct
        eq_mae = cb + fl_mae
        if eq_mae > 0:
            max_margin_pct = max(max_margin_pct, m_used / eq_mae * 100.0)

        if eq_mae <= base_cap * 0.92 or (day_anchor - eq_mae) >= base_cap * 0.04:
            if phase == 'FUNDED': bf += 1
            else: be += 1
            fees += 455.0; phase = 'P1'; tier_idx = 0; acc_size = 100000.0
            cb = 100000.0; day_anchor = 100000.0; prev_day_bal = 100000.0; prof_days = 0; cum_tier_profit = 0.0; active.clear()
        else:
            fl_close = 0.0
            for tid, (mu, cap_at_en) in active.items():
                mkt, ds, rw, _, _, ep, rp, tp_cap, _ = recs[tid]; ca, _, _ = px_map[mkt]; rkd = cap_at_en * rw * mu
                fl_close += min(max(((ca[h] - ep) * ds) / rp, -1.50), tp_cap) * rkd
            pdays_now = prof_days + (1 if (min(cb, cb + fl_close) - prev_day_bal) >= 0.005 * base_cap else 0)

            if phase == 'P1' and cb >= 108000.0 and pdays_now >= 3:
                phase = 'P2'; cb = 100000.0; day_anchor = 100000.0; prev_day_bal = 100000.0; prof_days = 0; active.clear()
            elif phase == 'P2' and cb >= 105000.0 and pdays_now >= 3:
                refunds += 455.0; phase = 'FUNDED'; tier_idx = 0; acc_size = 100000.0
                cb = 100000.0; day_anchor = 100000.0; prev_day_bal = 100000.0; prof_days = 0; cum_tier_profit = 0.0; anchor_day = dc; active.clear()
            elif phase == 'FUNDED':
                if tier_idx < len(tiers_ladder) - 1 and cum_tier_profit >= 0.10 * acc_size and pdays_now >= 3:
                    excess = max(cb - acc_size, 0.0)
                    tier_idx += 1; acc_size = tiers_ladder[tier_idx]; max_tier_reached = max(max_tier_reached, acc_size)
                    cb = acc_size + excess; day_anchor = cb; prev_day_bal = cb; cum_tier_profit = 0.0; prof_days = 0

                if is_month_end_hr[h] and (dc - anchor_day) >= 14:
                    split = splits_ladder[tier_idx]
                    if cb >= acc_size + (500.0 / split):
                        avail = (cb - acc_size) * split
                        take = 4000.0 if avail >= 4000.0 else avail
                        if avail >= 4000.0: cb -= (4000.0 / split)
                        else: cb = acc_size
                        wired += take; chks += 1; monthly_cash[ym] += take
                        day_anchor = cb; prev_day_bal = cb; anchor_day = dc; active.clear()
                    if include_fixed_salary and acc_size >= 350000.0:
                        sal = 10000.0 if acc_size >= 500000.0 else 4000.0
                        salary_paid += sal; monthly_salary[ym] += sal

    return dict(net_trade=wired + refunds - fees, salary=salary_paid, net_total=wired + salary_paid + refunds - fees,
                chks=chks, be=be, bf=bf, max_tier=max_tier_reached, max_margin_pct=max_margin_pct,
                monthly_cash=monthly_cash, monthly_salary=monthly_salary, monthly_tier=monthly_tier)


def main():
    t0 = time.time()
    _, h1_idx, px_map = build_or_load_rule_b_trades()
    df_un = pd.read_parquet(DATA_DIR / 'unrestricted_9e_trades_2015_2026.parquet')
    df_un['entry_dt'] = pd.to_datetime(df_un['entry_dt']).dt.tz_localize(None)
    df_un['exit_dt'] = pd.to_datetime(df_un['exit_dt']).dt.tz_localize(None)

    df5 = load_btc_5m()
    px_map_ext = dict(px_map)
    if h1_idx is not None:
        h1_b = df5.set_index('ts')[['close', 'high', 'low']].resample('1h').agg({'close': 'last', 'high': 'max', 'low': 'min'}).reindex(h1_idx).ffill().bfill()
        px_map_ext['BTCUSD'] = (h1_b['close'].to_numpy(float), h1_b['high'].to_numpy(float), h1_b['low'].to_numpy(float))

    # Apply exact The5ers commission deltas ($4/lot FX, 0.004% RT Gold)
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

    is_c = d_11e['asset'].isin(['BTCUSD'])
    is_mr = d_11e['engine'].isin(MR_ENGINES) | is_c
    is_al = (~is_mr) & (((d_11e['direction'] == 'LONG') & d_11e['d1_above_sma50']) | ((d_11e['direction'] == 'SHORT') & (~d_11e['d1_above_sma50'])))
    d_c2 = d_11e.copy(); d_c2['risk_weight'] = np.where(is_mr, d_c2['risk_weight'], np.where(is_al, d_c2['risk_weight']*1.20, d_c2['risk_weight']*0.65))
    d_c2_rb = apply_rule_b(d_c2)
    d_c3_rb = apply_rule_b(d_11e[is_mr | is_al].copy())

    for lbl, drb, m1, m2, mf in [
        ("Choice 2 (R6 Tilt + C1+C2) Safe  (1.50/1.25->1.00)", d_c2_rb, 1.50, 1.25, 1.00),
        ("Choice 2 (R6 Tilt + C1+C2) Sweet (2.00/1.50->1.25)", d_c2_rb, 2.00, 1.50, 1.25),
        ("Choice 3 (R5 Shield+C1+C2) Safe  (1.50/1.25->1.00)", d_c3_rb, 1.50, 1.25, 1.00),
        ("Choice 3 (R5 Shield+C1+C2) Sweet (2.00/1.50->1.25)", d_c3_rb, 2.00, 1.50, 1.25),
    ]:
        r_std = run_the5ers_nov2026_sim(drb, h1_idx, px_map_ext, m1, m2, mf, False, False)
        r_sf  = run_the5ers_nov2026_sim(drb, h1_idx, px_map_ext, m1, m2, mf, True, False)
        r_sal = run_the5ers_nov2026_sim(drb, h1_idx, px_map_ext, m1, m2, mf, True, True)
        print(f"{lbl:52s} | Margin={r_sf['max_margin_pct']:.1f}% | Std=${r_std['net_trade']:+8,.0f}({r_std['be']}/{r_std['bf']}) | SwapFree=${r_sf['net_trade']:+8,.0f} | +Salary=${r_sal['net_total']:+8,.0f}")
    print(f"Done in {time.time()-t0:.1f}s.")


if __name__ == '__main__':
    main()
