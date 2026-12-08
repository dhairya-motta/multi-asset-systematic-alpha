"""
Engine 12 (N1): NQ/MNQ M5 Noise-Boundary + ER(20) + Cash Gap Alignment Strategy.

Exact Rules (America/New_York clock, continuous M5 bid candles incl. overnight):
  1. Cash Gap Alignment:
       Gap = Today 09:30 NY Open - Prev Full Cash Session 16:00 NY Close.
       LONG allowed only if Gap > 0; SHORT allowed only if Gap < 0.
  2. Noise Boundary:
       m(clock_time) = rolling 14-full-session mean of |M5_close(t) / Open_0930 - 1|
       Upper = max(Open_0930, Prev_Close_1600) * (1 + m)
       Lower = min(Open_0930, Prev_Close_1600) * (1 - m)
  3. Signal (completed M5 bar completing in [09:40, 15:00) NY):
       Long:  Close > EMA16, EMA16 > EMA16[t-3], Close > max(High[t-8:t]), ER20 > 0.40, Close > Upper, Gap > 0
       Short: Close < EMA16, EMA16 < EMA16[t-3], Close < min(Low[t-8:t]),  ER20 > 0.40, Close < Lower, Gap < 0
     where ER20 = |Close[t] - Close[t-20]| / sum_{k=t-19..t} |Close[k] - Close[k-1]|
  4. Execution & Risk (0.25% base risk @ 1.0x, flat across Choices 1/2/3):
       Initial SL = 2.0 * SMA(TrueRange, 14) on M5.
       Trail = 3.5 * current SMA(TrueRange, 14) behind post-entry extreme (updates M5 boundaries; stops only tighten).
       EOD Exit = 15:55 NY market close (zero overnight swaps).
       Re-arming = 1 position at a time; rearm after an inside-channel M5 close while flat, or new NY date.
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / 'data'


def load_nq_m5_noise_er20_gap_trades(risk_weight: float = 0.0025) -> pd.DataFrame:
    pq = DATA_DIR / 'nq_m5_noise_er20_gap_trades_2015_2026.parquet'
    df = pd.read_parquet(pq)
    df['entry_dt'] = pd.to_datetime(df['entry_dt']).dt.tz_localize(None)
    df['exit_dt'] = pd.to_datetime(df['exit_dt']).dt.tz_localize(None)
    df['risk_weight'] = float(risk_weight)
    return df.sort_values('exit_dt').reset_index(drop=True)
