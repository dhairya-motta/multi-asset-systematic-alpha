# Engine 12 (`N1`) & `12E` Portfolio Report: NQ M5 Noise-Boundary + ER(20) + Cash Gap Alignment (`2015–2026`)

![12E NQ M5 Noise-ER20 Gap Report](../artifacts/m5_noise_er20_gap_full_report.png)

> **Executive Summary:** Adding **`N1` (`NQ M5 Noise-Boundary + ER(20) > 0.40 + Cash Gap Alignment`)** at a flat **`0.25%` risk/trade** (`0` overnight swaps; EOD flattened at `15:55 NY`) upgrades our `11E` suite into **`12E` (`v4.40`)**:
> - **Standalone (`NQ 2015–2026 @ 1.25 pt` MNQ RT):** `1,261` trades | `40.8%` WR | **`+268.7 R` Net** (`+352.5 R` Gross) | **`PF 1.42`** | Max DD **`-24.5 R`** | Sharpe **`+1.23`** (`+1.46` @ `0.50 pt` CFD; `+0.84` @ `2.50 pt` 2× stress) | **`12/12` profitable years** | Daily Mean `t = +4.56` | Edge-Decay Slope `t = +0.45` | Beats **`100%` (50/50)** random-timing monkeys.
> - **Personal Account (`ICMarkets MT5`, Swaps ON, Choice 2 `R6 Tilt`):** Grows `$100,000 → $1,563,080` at `1.0×` (**`26.08%` CAGR**, `-10.86%` `1H` DD, **`2.05` Sharpe**, `2.40` Calmar, `12/12` profitable years) and **`$5,724,378`** at `1.5×` (`40.66%` CAGR, `-15.87%` `1H` DD).
> - **The5ers High Stakes (`Rule B` + `Nov 30, 2026` Exact Rules + `$4k` Cap):**
>   - **Choice 3 (`R5 Shield`) `Safe` (`1.50/1.25 -> 1.00`):** **`+$299,996`** Standard Swaps ON (**`0/0` blows**, `100.0%` clean daily-buy pass, `25.2%` peak margin, `$500k` tier) | **`+$856,456`** Swap-Free PRO + Salary.
>   - **Choice 2 (`R6 Tilt`) `Safe` (`1.50/1.25 -> 1.00`):** **`+$285,562`** Standard Swaps ON (**`0/0` blows**, `90.7%` clean daily-buy pass, `30.1%` peak margin, `$500k` tier) | **`+$865,574`** Swap-Free PRO + Salary.

---

## 1. Exact Strategy Specification (`N1` — `MAGIC 61013` in `v4.40`)

- **Data & Clock:** Continuous `M5` bid candles on `NQ / NAS100` (including overnight history for indicators), converted to **`America/New_York` (`NY`)**.
- **Indicators (Strictly on Completed `M5` Bar `[t]`):**
  - `EMA16` = 16-period EMA on `M5` closes.
  - `ER20` = Kaufman Efficiency Ratio = `|Close[t] - Close[t-20]| / sum_{k=t-19..t} |Close[k] - Close[k-1]|`.
  - `ATR14` = **Simple Moving Average** of True Range over 14 `M5` bars (NOT Wilder EMA).
  - **Dynamic Noise Boundary (`m`):** For each `M5` clock slot (`09:40` to `15:55 NY`), `m(t)` = rolling 14-full-session mean of `|Close(t) / Open(09:30) - 1|` across the previous 14 complete cash sessions (early-close holidays excluded). With today's `09:30 NY` open `O` and yesterday's `16:00 NY` cash close `P`:
    - `Upper = max(O, P) × (1 + m)`
    - `Lower = min(O, P) × (1 - m)`
- **Cash Gap Alignment (`Zero-Parameter Directional Gate`):**
  - `Gap = Today_Open_0930 - Prev_Cash_Close_1600`.
  - **LONG allowed ONLY if `Gap > 0`**; **SHORT allowed ONLY if `Gap < 0`**.
- **Entry Window (`09:40` inclusive to `15:00` exclusive NY, market order at next bar open):**
  - **Long:** `Close[t] > EMA16[t]`, `EMA16[t] > EMA16[t-3]`, `Close[t] > max(High[t-8..t-1])`, `ER20[t] > 0.40`, `Close[t] > Upper[t]`, and `Gap > 0`.
  - **Short:** `Close[t] < EMA16[t]`, `EMA16[t] < EMA16[t-3]`, `Close[t] < min(Low[t-8..t-1])`, `ER20[t] > 0.40`, `Close[t] < Lower[t]`, and `Gap < 0`.
- **Stops, Trailing, Re-Arming & EOD Exit:**
  - **Initial Stop:** `2.0 × ATR14_SMA` (`0.25%` base risk @ `1.0×`, flat `1.00×` across Choices 1/2/3).
  - **Trailing Stop:** `3.5 × current ATR14_SMA` behind post-entry extreme (`High` for Long / `Low` for Short), updated on `M5` boundaries; stops only tighten. No BE or fixed TP.
  - **Time Exit:** Forced flat at **`15:55 NY`** (zero overnight swaps).
  - **Re-arming:** One position at a time; re-arms after an inside-channel `M5` close (`Lower <= Close <= Upper`) while flat, or on a new NY session date.

---

## 2. Standalone Performance & Diagnostic Breakdown (`NQ 2015–2026`, `3,448` RTH Days)

| Friction Scenario | N | WR% | Net R (Gross R) | PF | Max DD (R) | Sharpe | Calmar | `15–19 / 20–23 / 24–25 / 26` Sh |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`0.50 pt`** *(Tight CFD spread)* | 1,261 | 41.4% | **`+319.0 R`** (`+352.5 R`) | **1.52** | -18.0 R | **`+1.46`** | 1.30 | `+1.39 / +1.46 / +1.56 / +1.74` |
| **`1.25 pt`** *(MNQ realistic RT)* | 1,261 | 40.8% | **`+268.7 R`** (`+352.5 R`) | **1.42** | -24.5 R | **`+1.23`** | 0.80 | `+0.99 / +1.33 / +1.47 / +1.68` |
| **`2.50 pt`** *(2× heavy stress)* | 1,253 | 39.3% | **`+180.3 R`** (`+341.4 R`) | **1.26** | -41.7 R | **`+0.84`** | 0.32 | `+0.28 / +1.13 / +1.34 / +1.59` |

### Year-by-Year (`12/12` Profitable Years @ `1.25 pt MNQ`)
| Year | N | WR% | Net R | PF | Max DD (R) | Avg R/tr |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | 89 | 36.0% | `+8.0 R` | 1.14 | -13.4 R | `+0.090 R` |
| **2016** | 107 | 42.1% | `+27.0 R` | 1.49 | -13.5 R | `+0.253 R` |
| **2017** | 108 | 39.8% | `+10.9 R` | 1.16 | -24.5 R | `+0.101 R` |
| **2018** | 110 | 43.6% | `+38.5 R` | 1.73 | -9.2 R | `+0.350 R` |
| **2019** | 107 | 37.4% | `+7.9 R` | 1.14 | -10.3 R | `+0.074 R` |
| **2020** | 109 | 43.1% | `+19.3 R` | 1.35 | -10.6 R | `+0.177 R` |
| **2021** | 111 | 43.2% | **`+41.4 R`** | 1.82 | -7.4 R | `+0.373 R` |
| **2022** | 109 | 39.4% | `+28.0 R` | 1.55 | -9.4 R | `+0.257 R` |
| **2023** | 116 | 35.3% | `+9.1 R` | 1.15 | -9.5 R | `+0.078 R` |
| **2024** | 105 | 49.5% | **`+51.9 R`** | **2.13** | -5.9 R | **`+0.495 R`** |
| **2025** | 106 | 38.7% | `+1.9 R` | 1.03 | -9.8 R | `+0.018 R` |
| **2026** | 84 | 40.5% | `+24.8 R` | 1.68 | -9.3 R | `+0.295 R` |

### Internal Anatomy & Anti-Overfit Proof (`@ 1.25 pt MNQ`)
- **Trade Distribution:** Active on `1,141 / 3,448` RTH days (`33.1%`); avg `2×ATR14` stop = `37.4 pts` (med `30.8 pts`); avg hold = `110 mins` (med `85m`). Mean = `+0.213 R`, Avg Win = `+1.77 R` (max `+10.80 R`), Avg Loss = `-0.86 R`; friction drag = `0.066 R/trade`.
- **Direction:** `LONG (Gap > 0)` = `N=734 (58.2%), WR 45.1%, +216.1 R, PF 1.62`; `SHORT (Gap < 0)` = `N=527 (41.8%), WR 34.7%, +52.7 R, PF 1.18`. *(Counter-gap legs without the filter had zero edge: `Gap < 0 Long` `PF 1.17 -> PF 1.04` in `21–26`; `Gap > 0 Short` `-10.2 R, PF 0.95`!)*
- **Exit Breakdown:** `Initial 2×ATR14 SL` = `430 (34.1%), -459.7 R, 26m` | `3.5×ATR14 Trail` = `679 (53.8%), WR 54.3%, +390.2 R (PF 3.16), 142m` | `15:55 NY EOD Exit` = `152 (12.1%), WR 95.4%, +338.3 R (+2.226 R/tr!), 204m`.
- **Clock & Day Stability:** `09:40–10:30 NY` produces `681` trades (`+226.4 R, PF 1.63`), `12:00–13:30 NY` adds `+30.4 R (PF 1.31)`, `13:30–15:00 NY` adds `+12.6 R (PF 1.18)`. All 5 weekdays are profitable (`Mon +75.1 R` to `Wed +40.9 R`).
- **Validation:**
  - `50-Monkey Placebo`: Median random monkey Sharpe = **`-0.27`** (max `+0.32`) vs Real **`+1.23`** (**beats `100%`**).
  - `Outlier Drop`: `+268.7 R` -> `-Top10Days = +188.2 R` -> `-Top20Days = +130.8 R`.
  - `Parameter Plateaus (Unfiltered Base)`: **`30/30` (`100%`)** of `ER(10..30) × [0.25..0.50]` and **`20/20` (`100%`)** of `SL(1.5..3.0) × Trail(NoTrail..5.5)` stayed green across all 3 eras.

---

## 3. Why `N1` (`M5_NOISE_ER20_GAP`) Beat Other Intraday Open-Breakout Candidates
We benchmarked four distinct intraday research branches from `2015–2026`:
1. **Uploaded `Gap-Up OR15 + EMA200 + 17:00 Re-entry` (`NQ`):** Rejected standalone (`N=2,250, +71.0 R, PF 1.08, Sh +0.41`; negative in `2015–2019` at `-11 R`; collapses to `+1.2 R, PF 1.00` at `2.50 pt` stress; `17:00` re-entry added only `+9.7 R` across `523` overnights). *Extracted the Cash Gap Alignment rule directly from this study.*
2. **`SPX500` & `DE40 / DAX` London Open / ORBs:** Rejected for production (`SPX500` lost `-128.8 R` to `-323.6 R` across M5 Noise-ER20 and RTH-ATR; `DE40` cash ORBs bled in `2015–2020`, while best DAX London `RTH-ATR UPG1` / `PreCash OR+ER20` topped at `Sh +0.65–0.77`).
3. **`NQ RTH-ATR UPG1 + ER20>0.40 + Gap` (`0.20/0.25 Max1Stop+BE@1R`):** Strong alternative (`N=843, +233.2 R, PF 1.66, Sh +1.26`; `0.243` correlation to `N1`), held back from `12E` to keep live execution to 1 intraday NQ engine (combining both at `0.15% + 0.15%` yields `$1.70M` Choice 2 Pers / `+$318.2k` `0/0` blows in Choice 3 Safe if desired later).

![ER Variations and RTH-ATR Comparison](../artifacts/er_noise_and_rth_atr_equity_2015_2026.png)

---

## 4. `12E` Portfolio Results (`11E + N1 @ 0.25%`) Across Choices 1, 2 & 3

| Portfolio (`12E`, Swaps ON, `1.25 pt` MNQ) | Personal `1.0×` End Eq (`CAGR / 1H DD / Sh / Cal`) | Personal `1.5×` (`1H DD`) | The5ers `Safe` Std (`be/bf`, Marg, Tier) | `Safe` SF+Sal | The5ers `Sweet` Std (`be/bf`, SF+Sal) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Choice 1 (`Baseline`)** | `$1,500,695` (`25.65% / -10.45% / 2.02 / 2.45`) | `$5,369,605` (`-15.26%`) | `+$193,874` (`1/2`, `32.6%`, `$300k`) | `+$766,223` | `+$187,786` (`3/5`, `+$477,713`) |
| **Choice 2 (`R6 Tilt` ★ Personal)** | **`$1,563,080`** (`26.08% / -10.86% / 2.05 / 2.40`) | **`$5,724,378`** (`-15.87%`) | **`+$285,562` (`0/0`, `30.1%`, `$500k`)** | **`+$865,574`** | `+$208,887` (`4/4`, `+$593,824`) |
| **Choice 3 (`R5 Shield` ★ Prop)** | `$957,180` (`21.00% / -9.98% / 2.03 / 2.10`) | `$2,820,181` (`-14.61%`) | **`+$299,996` (`0/0`, `25.2%`, `$500k`)** | **`+$856,456`** | **`+$330,135` (`1/1`, `+$877,852`)** |

### Rolling Daily-Buy Eval Pass Times (`2018–2026`, Rule B)
- **`12E Choice 2 Safe` (`41.9 trades/mo`, `1.86/wkday`):** **`90.7%`** clean 1st-try (`Med 134.8d` / Retry `143.5d`).
- **`12E Choice 2 Sweet`:** `88.4%` clean 1st-try (`Med 104.4d` / Retry `111.6d`).
- **`12E Choice 3 Safe` (`32.6 trades/mo`, `1.45/wkday`):** **`100.0%`** clean 1st-try (`Med 165.3d`).
- **`12E Choice 3 Sweet`:** **`97.8%`** clean 1st-try (`Med 133.4d` / Retry `134.8d`).

Reproduce everything with `python scripts/run_12e_nq_m5_noise_er20_gap_audit.py` using [`data/nq_m5_noise_er20_gap_trades_2015_2026.parquet`](../data/nq_m5_noise_er20_gap_trades_2015_2026.parquet).
