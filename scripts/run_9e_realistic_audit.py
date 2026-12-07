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
sys.path.insert(0, str(REPO_DIR / 'scripts'))
sys.path.insert(0, r'C:\Users\kingcuber\.gemini\antigravity\brain\60e3a597-47c2-40ce-b2b7-8a790e4fadde\scratch')

from run_the5ers_rule_b_audit import (
    run_1h_the5ers_full_ledger, prep_daily_arrays, _mc_eval_time_nb, _mc_payout_horizon_nb
)


def main():
    t0 = time.time()
    cache_9e = DATA_DIR / 'rule_b_9e_trades_2015_2026.parquet'
    if cache_9e.exists():
        rb = pd.read_parquet(cache_9e)
        rb['entry_dt'] = pd.to_datetime(rb['entry_dt']).dt.tz_localize(None)
        rb['exit_dt'] = pd.to_datetime(rb['exit_dt']).dt.tz_localize(None)
    else:
        from audit_9e_monthly_and_ledgers import build_9e_rule_b_with_swaps
        rb, _, _ = build_9e_rule_b_with_swaps()
        rb.to_parquet(cache_9e, index=False)
        print(f"Saved cached 9E swaps dataset: {cache_9e} ({len(rb)} trades)")

    CAL = 365.25 / 252.0
    t_rets, d_start, d_end, n_bd = prep_daily_arrays(rb)

    print("=== 9E + RULE B + REAL CFD SWAPS: 10,000-PATH EVAL PASS TIME MC ===")
    for lbl, m1, m2 in [("Safe  (1.50/1.25)", 1.50, 1.25), ("Sweet (2.00/1.50)", 2.00, 1.50)]:
        so, sp1, sp2, stot, rtot, ratt = _mc_eval_time_nb(t_rets, d_start, d_end, n_bd, m1, m2, 10000, 42)
        ok = so == 1; p1r = ((so == 1) | (so == -2)).mean() * 100.0; cr = ok.mean() * 100.0
        print(f"\n  [{lbl}] Clean Pass={cr:.1f}% (P1={p1r:.1f}%, P2|P1={cr/p1r*100:.1f}%) | Mean Attempts={ratt.mean():.2f}x (NetFail=${455*(ratt.mean()-1):.0f})")
        for slbl, arr in [("P1 (+8%&3d)", sp1[sp1 > 0] * CAL), ("P2 (+5%&3d)", sp2[ok] * CAL), ("Clean Total", stot[ok] * CAL), ("Funded #1 (w/Retry)", rtot * CAL)]:
            p10, p25, p50, p75, p90 = np.percentile(arr, [10, 25, 50, 75, 90])
            print(f"    {slbl:20s}: P10={p10:5.1f}d | P25={p25:5.1f}d | Med={p50:5.1f}d | Mean={arr.mean():5.1f}d | P75={p75:5.1f}d | P90={p90:5.1f}d")

    print("\n=== 9E + RULE B + REAL SWAPS: 5,000-PATH MC (STRICT $4,000 CAP | MONTH-END + SCALING) ===")
    mc_plot = {}
    for lbl, m1, m2, mf in [("Safe  (1.50/1.25->1.00x)", 1.50, 1.25, 1.00), ("Sweet (2.00/1.50->1.25x)", 2.00, 1.50, 1.25)]:
        print(f"\n  [{lbl}]")
        for h_lbl, n_blk, mos in [("1-Yr", 12, 12.0), ("2-Yr", 24, 24.0), ("5-Yr", 60, 60.0), ("11.83-Yr", 142, 142.0)]:
            nets, gross, fees, refs, chks, bf, be, mt, cvals = _mc_payout_horizon_nb(t_rets, d_start, d_end, n_bd, n_blk, m1, m2, mf, 1, True, 5000, 333 + n_blk)
            p10, p50, p90 = np.percentile(nets, [10, 50, 90])
            print(f"    {h_lbl:8s}: ChksMed={np.median(chks):2.0f} | CheckMed=${np.median(cvals):,.0f} (CapHits={(cvals>=3999.9).mean()*100:.1f}%) | NetMed=${p50:8,.0f} (${p50/mos:,.0f}/mo | P10=${p10:,.0f}->P90=${p90:,.0f}) | Blow={be.mean():.2f}/{bf.mean():.2f} | MedTier=${np.median(mt)/1000:.0f}k | P(>0)={(nets>0).mean()*100:.1f}%")
            if "Sweet" in lbl and h_lbl in ("1-Yr", "5-Yr", "11.83-Yr"):
                mc_plot[h_lbl] = (nets, mt, cvals)

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8), dpi=140)
    fig.patch.set_facecolor('#0d1117')
    for ax in axes:
        ax.set_facecolor('#161b22'); ax.tick_params(colors='#c9d1d9')
        ax.spines['bottom'].set_color('#30363d'); ax.spines['left'].set_color('#30363d')
        ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
    n1 = mc_plot['1-Yr'][0] / 1000.0; n11 = mc_plot['11.83-Yr'][0] / 1000.0; cvals11 = mc_plot['11.83-Yr'][2]
    axes[0].hist(n1, bins=35, color='#58a6ff', alpha=0.85, edgecolor='#0d1117')
    axes[0].axvline(np.median(n1), color='#3fb950', lw=2, ls='--', label=f"Med ${np.median(n1):.1f}k")
    axes[0].set_title("1-Yr Net ($100k | 9E Sweet + Swaps + $4k Cap)", color='#f0f6fc', fontsize=10)
    axes[0].set_xlabel("Net Cash ($k)", color='#c9d1d9'); axes[0].legend(facecolor='#161b22', labelcolor='#f0f6fc')
    axes[1].hist(n11, bins=40, color='#3fb950', alpha=0.85, edgecolor='#0d1117')
    axes[1].axvline(np.median(n11), color='#f0f6fc', lw=2, ls='--', label=f"Med ${np.median(n11):.0f}k")
    axes[1].set_title("11.83-Yr Net Payout (5k MC | Strict $4k Cap)", color='#f0f6fc', fontsize=10)
    axes[1].set_xlabel("Net Cash ($k)", color='#c9d1d9'); axes[1].legend(facecolor='#161b22', labelcolor='#f0f6fc')
    axes[2].hist(cvals11, bins=25, color='#d29922', alpha=0.85, edgecolor='#0d1117')
    axes[2].axvline(4000, color='#f85149', lw=2, ls='--', label="$4,000 Payout Cap")
    axes[2].set_title("Check Distribution (Strict $4k Cap)", color='#f0f6fc', fontsize=10)
    axes[2].set_xlabel("Payout ($)", color='#c9d1d9'); axes[2].legend(facecolor='#161b22', labelcolor='#f0f6fc')
    plt.tight_layout()
    plt.savefig(ART_DIR / 'the5ers_rule_b_highstakes_mc.png', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"\nCompleted in {time.time() - t0:.1f}s.")


if __name__ == '__main__':
    main()
