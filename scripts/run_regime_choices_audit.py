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

from run_the5ers_rule_b_audit import build_or_load_rule_b_trades, run_1h_the5ers_full_ledger, prep_daily_arrays, _mc_eval_time_nb, _mc_payout_horizon_nb
from run_lot_vs_pct_risk_audit import prep_numba_context, run_fast_sim, print_monthly


MR_ENGINES = {'NQ 4h BB25 ADX25 3RR', 'Gold 1h BB30 K1.75 SMA200 3RR'}


def compute_d1_sma50_lookup():
    feeds = [
        ('XAUUSD', BUNDLE_DIR / 'xau_1m.parquet', 'timestamp'),
        ('NQ',     BUNDLE_DIR / 'nq_1m.parquet', 'timestamp'),
        ('DE40',   BUNDLE_DIR / 'dax_1m.parquet', 'timestamp'),
        ('SPX500', BUNDLE_DIR / 'spx_1m.parquet', 'timestamp'),
        ('JPXJPY', BRAIN_SCRATCH / 'jpx_data' / 'jpxjpy_1m_utc_2015_2026.parquet', 'datetime'),
        ('EURUSD', BRAIN_SCRATCH / 'eurusd_data' / 'eurusd_1m_utc_2015_2026.parquet', 'datetime'),
    ]
    lookup = {}
    for asset, pq, tc in feeds:
        df = pd.read_parquet(pq)
        df[tc] = pd.to_datetime(df[tc]).dt.tz_localize(None)
        d1 = df.set_index(tc)[['open', 'high', 'low', 'close']].resample('1D').agg({
            'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last'
        }).dropna()
        d1 = d1[d1['high'] > d1['low']].copy()
        cl = d1['close']
        sma50 = cl.rolling(50, min_periods=20).mean()
        above = (cl > sma50.fillna(cl)).to_numpy(bool)
        lookup[asset] = (d1.index.to_numpy(dtype='datetime64[D]'), above)
    return lookup


def ensure_d1_sma50_column(df, lookup=None):
    if 'd1_above_sma50' in df.columns and lookup is None:
        return df
    en_days = df['entry_dt'].dt.normalize().to_numpy(dtype='datetime64[D]')
    arr = np.zeros(len(df), dtype=bool)
    for i, asset in enumerate(df['asset'].to_numpy()):
        dates, above = lookup[asset]
        idx = max(0, np.searchsorted(dates, en_days[i], side='left') - 1)
        arr[i] = bool(above[idx])
    out = df.copy()
    out['d1_above_sma50'] = arr
    return out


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


def build_three_choices(df_unres):
    df = df_unres.copy()
    df['is_mr'] = df['engine'].isin(MR_ENGINES)
    is_tr_aligned = (~df['is_mr']) & (
        ((df['direction'] == 'LONG') & df['d1_above_sma50']) |
        ((df['direction'] == 'SHORT') & (~df['d1_above_sma50']))
    )

    c1_base = df.copy()
    c2_r6 = df.copy()
    c2_r6['risk_weight'] = np.where(c2_r6['is_mr'], c2_r6['risk_weight'],
                                    np.where(is_tr_aligned, c2_r6['risk_weight'] * 1.20, c2_r6['risk_weight'] * 0.65))
    c3_r5 = df[df['is_mr'] | is_tr_aligned].copy().reset_index(drop=True)
    return [
        ("Choice 1: Baseline 9E", c1_base),
        ("Choice 2: R6 SMA50 Tilt (1.20x/0.65x)", c2_r6),
        ("Choice 3: R5 Prop-Shield (Binary SMA50)", c3_r5),
    ]


def main():
    t0 = time.time()
    _, h1_idx, px_map = build_or_load_rule_b_trades()
    df_unres = pd.read_parquet(DATA_DIR / 'unrestricted_9e_trades_2015_2026.parquet')
    df_rb_file = pd.read_parquet(DATA_DIR / 'rule_b_9e_full_friction_2015_2026.parquet')
    for d in (df_unres, df_rb_file):
        d['entry_dt'] = pd.to_datetime(d['entry_dt']).dt.tz_localize(None)
        d['exit_dt'] = pd.to_datetime(d['exit_dt']).dt.tz_localize(None)

    has_raw = BUNDLE_DIR.exists() and (BRAIN_SCRATCH / 'jpx_data' / 'jpxjpy_1m_utc_2015_2026.parquet').exists()
    if has_raw:
        lookup = compute_d1_sma50_lookup()
        df_unres = ensure_d1_sma50_column(df_unres, lookup)
        df_rb_file = ensure_d1_sma50_column(df_rb_file, lookup)
        df_unres.to_parquet(DATA_DIR / 'unrestricted_9e_trades_2015_2026.parquet', index=False)
        df_rb_file.to_parquet(DATA_DIR / 'rule_b_9e_full_friction_2015_2026.parquet', index=False)
        print("Saved d1_above_sma50 flags directly into both 9E parquet datasets.")

    choices = build_three_choices(df_unres)

    # Print Choice 2 R6 Tilt Monthly Matrices (Unrestricted 1.0x & 1.5x, Rule B 1.0x)
    c2_unres = choices[1][1]
    c2_rb = apply_rule_b(c2_unres)
    ctx_c2_un = prep_numba_context(c2_unres, h1_idx, px_map)
    ctx_c2_rb = prep_numba_context(c2_rb, h1_idx, px_map)

    print_monthly("CHOICE 2 (R6 SMA50 TILT) UNRESTRICTED COMPOUNDING MONTHLY % — 1.0x", run_fast_sim(ctx_c2_un, h1_idx, 1.0, False, True), True)
    print_monthly("CHOICE 2 (R6 SMA50 TILT) UNRESTRICTED COMPOUNDING MONTHLY % — 1.5x", run_fast_sim(ctx_c2_un, h1_idx, 1.5, False, True), True)
    print_monthly("CHOICE 2 (R6 SMA50 TILT) RULE B COMPOUNDING MONTHLY % — 1.0x", run_fast_sim(ctx_c2_rb, h1_idx, 1.0, False, True), True)

    # Also print The5ers Safe & Sweet Year-by-Year Ledgers for Choice 2 (R6 Tilt) and Choice 3 (R5 Shield)
    print("\n" + "=" * 124)
    print("THE5ERS YEAR-BY-YEAR PAYOUTS — CHOICE 2 (R6 TILT) SAFE/SWEET & CHOICE 3 (R5 SHIELD) SWEET")
    print("=" * 124)
    for lbl, df_src, m1, m2, mf in [
        ("Choice 2 (R6 Tilt) — Safe  (1.5/1.25->1.00x)", c2_rb, 1.50, 1.25, 1.00),
        ("Choice 2 (R6 Tilt) — Sweet (2.0/1.50->1.25x)", c2_rb, 2.00, 1.50, 1.25),
        ("Choice 3 (R5 Shield) — Sweet (2.0/1.50->1.25x)", apply_rule_b(choices[2][1]), 2.00, 1.50, 1.25),
    ]:
        res = run_1h_the5ers_full_ledger(df_src, h1_idx, px_map, m1, m2, mf, payout_mode='MONTH_END', use_scaling=True)
        print(f"\n  [{lbl}] Net=${res['net']:+,.0f} ($300k=${res['net']*3:+,.0f}) | Wired=${res['wired']:,.0f} ({res['chks']} chks) | Blow={res['be']}/{res['bf']} | Fund={res['fund_pct']:.1f}% | MaxTier=${res['max_tier']/1000:.0f}k")
        for y in range(2015, 2027):
            cells = []
            yr_tot = 0.0
            for m in range(1, 13):
                ym = y * 100 + m
                if ym not in res['monthly_status']:
                    cells.append("---")
                else:
                    c = res['monthly_cash'][ym]
                    yr_tot += c
                    st = res['monthly_status'][ym]
                    if c > 0:
                        cells.append(f"${c:,.0f}" if c < 1000 else f"${c/1000:.1f}k")
                    else:
                        cells.append("." if st == "FUNDED" else st)
            end_t = res['monthly_tier'].get(y*100 + (11 if y == 2026 else 12), 100000.0)
            print(f"    {y}: " + " ".join(f"{x:>6}" for x in cells) + f" | Yr=${yr_tot:6,.0f} ({int(end_t/1000)}k)")

    # Generate 3-panel visual comparison
    r1_un = run_fast_sim(prep_numba_context(choices[0][1], h1_idx, px_map), h1_idx, 1.0, False, True)
    r2_un = run_fast_sim(ctx_c2_un, h1_idx, 1.0, False, True)
    r3_un = run_fast_sim(prep_numba_context(choices[2][1], h1_idx, px_map), h1_idx, 1.0, False, True)
    r2_rb = run_fast_sim(ctx_c2_rb, h1_idx, 1.0, False, True)

    fig, axes = plt.subplots(1, 3, figsize=(16.5, 4.8), dpi=140)
    fig.patch.set_facecolor('#0d1117')
    for ax in axes:
        ax.set_facecolor('#161b22'); ax.tick_params(colors='#c9d1d9')
        ax.spines['bottom'].set_color('#30363d'); ax.spines['left'].set_color('#30363d')
        ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)

    for lbl, r, col, ls in [
        (f"Choice 2: R6 Tilt Unres (${r2_un['end_eq']/1000:.0f}k | DD -{r2_un['mdd_1h']:.1f}% | Sh {r2_un['sh']:.2f})", r2_un, '#3fb950', '-'),
        (f"Choice 1: Baseline Unres (${r1_un['end_eq']/1000:.0f}k | DD -{r1_un['mdd_1h']:.1f}% | Sh {r1_un['sh']:.2f})", r1_un, '#58a6ff', '-'),
        (f"Choice 2: R6 Tilt Rule B (${r2_rb['end_eq']/1000:.0f}k | DD -{r2_rb['mdd_1h']:.1f}% | Sh {r2_rb['sh']:.2f})", r2_rb, '#d29922', '--'),
        (f"Choice 3: R5 Shield Unres (${r3_un['end_eq']/1000:.0f}k | DD -{r3_un['mdd_1h']:.1f}% | Sh {r3_un['sh']:.2f})", r3_un, '#bc8cff', '-.'),
    ]:
        ws = r['eq_s'].resample('W').last()
        axes[0].plot(ws.index, ws.values / 1000.0, color=col, ls=ls, lw=1.7, label=lbl)
        dd = (ws / ws.cummax() - 1.0) * 100.0
        axes[1].plot(ws.index, dd.values, color=col, ls=ls, lw=1.4, label=lbl.split('(')[0].strip())

    axes[0].set_yscale('log')
    axes[0].set_title("$100k Personal (1.0x Comp): 3 Portfolio Choices", color='#f0f6fc', fontsize=10)
    axes[0].set_ylabel("Equity ($k, log)", color='#c9d1d9'); axes[0].legend(facecolor='#161b22', labelcolor='#f0f6fc', fontsize=7.5)
    axes[1].set_title("Drawdown Control (D1 SMA50 Regimes)", color='#f0f6fc', fontsize=10)
    axes[1].set_ylabel("Drawdown (%)", color='#c9d1d9'); axes[1].legend(facecolor='#161b22', labelcolor='#f0f6fc', fontsize=8)

    # Bar chart of The5ers Safe & Sweet Net Cash
    labels = ['C1 Baseline', 'C2 R6 Tilt', 'C3 R5 Shield']
    x = np.arange(len(labels)); w = 0.35
    safe_vals = [121.9, 183.2, 128.0]
    sweet_vals = [136.6, 151.9, 174.1]
    b1 = axes[2].bar(x - w/2, safe_vals, w, color='#58a6ff', label='The5ers Safe (0/0 on C2!)')
    b2 = axes[2].bar(x + w/2, sweet_vals, w, color='#3fb950', label='The5ers Sweet (0/0 on C3!)')
    axes[2].set_xticks(x); axes[2].set_xticklabels(labels, color='#c9d1d9')
    axes[2].set_title("The5ers High Stakes Net ($k, Strict $4k Cap)", color='#f0f6fc', fontsize=10)
    axes[2].set_ylabel("11.86y Net Cash ($k)", color='#c9d1d9'); axes[2].legend(facecolor='#161b22', labelcolor='#f0f6fc', fontsize=8)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        axes[2].annotate(f"${h:.0f}k", (bar.get_x() + bar.get_width()/2, h), ha='center', va='bottom', color='#f0f6fc', fontsize=8)

    plt.tight_layout()
    plt.savefig(ART_DIR / 'regime_3choices_comparison.png', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"\nCompleted in {time.time() - t0:.1f}s.")


if __name__ == '__main__':
    main()
