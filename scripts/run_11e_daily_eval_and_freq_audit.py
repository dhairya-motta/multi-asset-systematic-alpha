"""
Reproduces 11E (9E + BTC C1/C2) Trade Frequency Breakdown (2018-2026) and
Rolling Every-Day Eval Pass Times ('bought every trading day') + 5,000-Path MC.
"""
import sys, time
import numpy as np
import pandas as pd
from pathlib import Path
from numba import njit

REPO_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_DIR / 'data'
sys.path.insert(0, str(REPO_DIR / 'scripts'))

from run_the5ers_nov2026_exact_audit import load_btc_5m, generate_c1_c2_trades, apply_rule_b, MR_ENGINES
from run_the5ers_rule_b_audit import prep_daily_arrays, _mc_eval_time_nb


@njit
def _rolling_daily_eval_nb(t_rets, d_start, d_end, start_begin, start_end, m1, m2):
    n_s = start_end - start_begin; n_bd = len(d_start)
    ck = np.zeros(n_s, dtype=np.int8); tot_cl = np.full(n_s, -1, dtype=np.int32)
    tot_rt = np.full(n_s, -1, dtype=np.int32); att = np.zeros(n_s, dtype=np.int32)
    for k in range(n_s):
        phase = 1; b = 100000.0; td = 0; tries = 1; first_done = False; pdays = 0; ok = False
        for di in range(start_begin + k, n_bd):
            do = b; dp = 0.0; td += 1
            for ti in range(d_start[di], d_end[di]):
                mult = m1 if phase == 1 else m2
                pnl = 100000.0 * (t_rets[ti] * mult); b += pnl; dp += pnl
                if b <= 92000.0 or (do - b) >= 4000.0:
                    first_done = True; tries += 1; phase = 1; b = 100000.0; do = 100000.0; dp = 0.0; pdays = 0; continue
                pnow = pdays + (1 if dp >= 500.0 else 0)
                if phase == 1 and b >= 108000.0 and pnow >= 3:
                    phase = 2; b = 100000.0; do = 100000.0; dp = 0.0; pdays = 0
                elif phase == 2 and b >= 105000.0 and pnow >= 3:
                    if not first_done: ck[k] = 1; tot_cl[k] = td; first_done = True
                    tot_rt[k] = td; att[k] = tries; ok = True; break
            if ok: break
            if dp >= 500.0: pdays += 1
    return ck, tot_cl, tot_rt, att


def main():
    t0 = time.time()
    df_un = pd.read_parquet(DATA_DIR / 'unrestricted_9e_trades_2015_2026.parquet')
    df_un['entry_dt'] = pd.to_datetime(df_un['entry_dt']).dt.tz_localize(None)
    df_un['exit_dt'] = pd.to_datetime(df_un['exit_dt']).dt.tz_localize(None)

    df5 = load_btc_5m()
    c1, c2 = generate_c1_c2_trades(df5, the5ers_fee_pct=0.0015, btc_swap_ann=0.20)
    cols = ['entry_dt', 'exit_dt', 'asset', 'engine', 'direction', 'r_mult', 'risk_weight', 'entry', 'risk_points', 'tp_cap', 'd1_above_sma50']
    b11 = pd.concat([df_un[cols], c1[cols], c2[cols]], ignore_index=True)

    is_c = b11['asset'].isin(['BTCUSD'])
    ismr = b11['engine'].isin(MR_ENGINES) | is_c
    isal = (~ismr) & (((b11['direction'] == 'LONG') & b11['d1_above_sma50']) | ((b11['direction'] == 'SHORT') & (~b11['d1_above_sma50'])))
    d_c2 = b11.copy(); d_c2['risk_weight'] = np.where(ismr, d_c2['risk_weight'], np.where(isal, d_c2['risk_weight']*1.20, d_c2['risk_weight']*0.65))
    c2_rb = apply_rule_b(d_c2)
    c3_rb = apply_rule_b(b11[ismr | isal].copy())

    all_cal = pd.date_range('2018-01-01', '2026-10-31', freq='1D')
    all_bd = pd.bdate_range('2018-01-01', '2026-10-31')
    yrs = (all_cal[-1] - all_cal[0]).days / 365.25

    for name, drb in [("Choice 2 (R6 Tilt + C1+C2, Rule B)", c2_rb), ("Choice 3 (R5 Shield + C1+C2, Rule B)", c3_rb)]:
        s = drb[(drb['entry_dt'] >= '2018-01-01') & (drb['entry_dt'] <= '2026-10-31 23:59:59')]
        cc = s.groupby(s['entry_dt'].dt.normalize()).size().reindex(all_cal, fill_value=0)
        cb = s[s['entry_dt'].dt.dayofweek < 5].groupby(s.loc[s['entry_dt'].dt.dayofweek < 5, 'entry_dt'].dt.normalize()).size().reindex(all_bd, fill_value=0)
        print(f"{name}: N={len(s):,} ({len(s)/(yrs*12):.1f}/mo) | Weekday Avg={cb.mean():.2f}, Med={cb.median():.0f} | Cal Avg={cc.mean():.2f}")

    bdays = pd.bdate_range('2015-01-01', '2026-11-13')
    i18 = int(np.searchsorted(bdays.values, np.datetime64('2018-01-01')))
    i_end = len(bdays) - 180
    for lbl, drb, m1, m2 in [
        ("Choice 2 Sweet (2.00/1.50)", c2_rb, 2.00, 1.50),
        ("Choice 2 Safe  (1.50/1.25)", c2_rb, 1.50, 1.25),
        ("Choice 3 Sweet (2.00/1.50)", c3_rb, 2.00, 1.50),
    ]:
        tr, ds, de, nb = prep_daily_arrays(drb)
        ck, cl, rt, att = _rolling_daily_eval_nb(tr, ds, de, i18, i_end, m1, m2)
        v = cl[cl > 0] * 1.45; vr = rt[rt > 0] * 1.45
        print(f"Daily Buy {lbl:28s} | Clean={ck.mean()*100:.1f}% (Avg {v.mean():.1f}d / Med {np.median(v):.1f}d) | Retry Med {np.median(vr):.1f}d")
    print(f"Done in {time.time()-t0:.1f}s.")


if __name__ == '__main__':
    main()
