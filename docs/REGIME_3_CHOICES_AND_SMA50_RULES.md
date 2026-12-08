# Portfolio Regime Overlay (`3 Final Choices`: Baseline `9E` vs. `R6 SMA50 Tilt` vs. `R5 Prop-Shield`)

**Reproduce:** [`scripts/run_regime_choices_audit.py`](../scripts/run_regime_choices_audit.py)  
**MT5 EA Implementation (`v4.22`):** [`mt5/ConfigE_10Engine_Master_EA.mq5`](../mt5/ConfigE_10Engine_Master_EA.mq5) (`0 errors, 0 warnings`)  
**Benchmark Basis:** `9-Engine` (`E1–E9`, dropping swap-crushed `E10 SPX BB`) across **`2015-01-01` → `2026-11-13`** (`11.86` years) with full `1m` execution, raw ECN commissions (`$7.05/lot XAUUSD`, `$7.00/lot EURUSD`), empirical directional `ICMarkets` swaps (`3×` Wed incl.), `1H` real-time floating equity MAE, Heavy Live Slippage Stress, and strict `$4,000` The5ers payout caps.

---

## 1. Exact Rules of the 3 Final Choices

All 3 versions trade the exact same `9` engines (`E1–E7` Trend/Breakout + `E8–E9` Counter-Trend Mean Reversion) using **`%` Risk Sizing** (`ATR`-normalized, which beat Fixed-Lot Sizing `1.42 vs 0.98` Sharpe). On completed yesterday's daily candle `[D-1]` (`PERIOD_D1`, shift `1` — strict zero lookahead), each asset computes its 50-day simple moving average of daily closes: **`SMA(50) = mean(Close[1..50])`**.

* **Alignment Definition for Trend/Breakout Engines (`E1–E7`):**
  - `LONG` signal is **Aligned** if `D1_Close[1] > D1_SMA50[1]` (Counter if `<=`).
  - `SHORT` signal is **Aligned** if `D1_Close[1] < D1_SMA50[1]` (Counter if `>=`).
* **Mean Reversion Engines (`E8 NQ 4H BB`, `E9 XAU 1H BB`):** Always remain **`1.00×`** across all 3 choices.
* **Prop No-Hedging Compliance (`Unrestricted` vs. `Rule B`):**
  - **Personal Accounts (`PROP_RULE_NONE`):** Unrestricted — allows all signals including opposing index/gold hedges (`5,559` signals on Choice 1/2, `3,211` on Choice 3).
  - **Prop Firms (`PROP_RULE_B`):** Strictly blocks any entry opposing an open trade on the **same symbol** OR across any **Equity Index (`NQ`, `SPX500`, `DE40`, `JPXJPY`)** (`4,271` trades on Choice 1/2, `2,870` on Choice 3).

| Version | MT5 EA Enum (`InpRegimeMode`) | Rule for Trend (`E1–E7`) | Rule for MR (`E8–E9`) | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Choice 1: `Baseline 9E`** | `REGIME_BASELINE_9E (0)` | `1.00×` base weight (`0.35%` GM / `0.15%` others) | `1.00×` (`0.15%`) | Zero extra parameters; max trade frequency |
| **Choice 2: `R6 SMA50 Tilt` ★** | `REGIME_R6_SMA50_TILT (1)` | **`1.20×` base** (`0.42%` GM / `0.18%` Trend) when aligned w/ `D1 SMA(50)`, **`0.65×` base** (`0.2275%` GM / `0.0975%` Trend) when counter | `1.00×` (`0.15%`) | **Overall winner** (`IS/OOS/Fwd`, Personal `1.0×/1.5×`, AND The5ers `Safe` **`0/0` blows**) |
| **Choice 3: `R5 Prop-Shield`** | `REGIME_R5_PROP_SHIELD (2)` | **`1.00×` base** (`0.35%` / `0.15%`) when aligned w/ `D1 SMA(50)`, **`0.00×` (Skip)** when counter | `1.00×` (`0.15%`) | Lowest drawdown (`-7.2%` to `-8.0%`) & **`81%–89%`** prop pass rate (`0/0` blows on `Sweet`), slower pass time |

### Exact `%` Risk Per Trade (`1.0× Base` vs `1.5× Personal` vs `The5ers Safe / Sweet`)
Yes — **all simulations keep our core `0.35%` (`E1 Gold Manip`) and `0.15%` (`E2–E9`) base risk per trade.** The `1.20×` / `0.65×` / `0.00×` numbers are simply regime multipliers applied *on top of* those base percentages:

| Mode & Preset | Choice 1 (`Baseline 9E`) | Choice 2 (`R6 Tilt`: Aligned / Counter) | Choice 3 (`R5 Shield`: Aligned / Counter) |
| :--- | :---: | :---: | :---: |
| **`1.0×` Personal Safe Base** *(or `5ers Safe Funded`)* | `E1: 0.350%` \| `E2–E9: 0.150%` | `E1: 0.420% / 0.228%` \| `E2–E7: 0.180% / 0.098%` \| `E8–E9: 0.150%` | `E1: 0.350% / 0%` \| `E2–E7: 0.150% / 0%` \| `E8–E9: 0.150%` |
| **`1.25×` Personal Sweet** *(or `5ers Sweet Funded / Safe P2`)* | `E1: 0.438%` \| `E2–E9: 0.188%` | `E1: 0.525% / 0.284%` \| `E2–E7: 0.225% / 0.122%` \| `E8–E9: 0.188%` | `E1: 0.438% / 0%` \| `E2–E7: 0.188% / 0%` \| `E8–E9: 0.188%` |
| **`1.50×` Personal Mildly Risky** *(or `5ers Safe P1 / Sweet P2`)* | `E1: 0.525%` \| `E2–E9: 0.225%` | `E1: 0.630% / 0.341%` \| `E2–E7: 0.270% / 0.146%` \| `E8–E9: 0.225%` | `E1: 0.525% / 0%` \| `E2–E7: 0.225% / 0%` \| `E8–E9: 0.225%` |
| **`2.00×` `5ers Sweet P1`** | `E1: 0.700%` \| `E2–E9: 0.300%` | `E1: 0.840% / 0.455%` \| `E2–E7: 0.360% / 0.195%` \| `E8–E9: 0.300%` | `E1: 0.700% / 0%` \| `E2–E7: 0.300% / 0%` \| `E8–E9: 0.300%` |

> **Why `D1 SMA(50)` Works (`+0.245 R / PF 1.30` vs `+0.139 R / PF 1.15`):** Trend/Breakout trades aligned with the 50-day macro slope deliver nearly double the expectancy (`+$104,578` on `2,484` trades) of counter-SMA50 trend trades (`+$49,295` on `2,348` trades). Choice 2 keeps profitable counter-trend trades at `0.65×` while tilting `1.20×` into macro alignment; Choice 3 cuts counter-trend completely to immunize daily drawdown.

---

## 2. Full Performance Comparison (`Personal $100K` & `The5ers High Stakes`)

### A. Personal `$100K` Account (`% Risk`, Compounding & Heavy Live Stress)
| Choice | Rule Mode | Trades | **`1.0×` Comp** (`CAGR` / **`1H` DD** / **`Sh`** / `Cal`) | **Heavy Stress `1.0×`** | **`1.5×` Comp** (`1H DD`) | Flat `$/mo` | `IS / OOS / Fwd` CAGR (`Sh`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Choice 1: `Baseline 9E`** | `Unrestricted` | `5,559` | `$509,971` (`14.72%` / `-13.8%` / `1.42` / `1.07`) | `$340,382` | `$1,091,104` (`-20.1%`) | `+$1,192` | `11.9% / 13.2% / 27.9%` (`0.86/0.72/0.96`) |
| | `Rule B` | `4,271` | `$389,578` (`12.15%` / `-14.1%` / `1.29` / `0.86`) | `$283,348` | `$730,191` (`-20.5%`) | `+$1,001` | `11.2% / 10.3% / 19.6%` (`0.88/0.61/0.77`) |
| **Choice 2: `R6 Tilt` ★** | **`Unrestricted` ★** | `5,559` | **`$530,144`** (**`15.10%` / `-10.0%` / `1.45` / `1.51`**) | **`$358,991`** | **`$1,158,248`** (**`-14.7%`**) | **`+$1,217`** | **`12.0% / 13.7% / 29.2%`** (`0.87/0.74/0.99`) |
| | `Rule B` | `4,271` | **`$429,521`** (`13.07%` / **`-9.1%`** / **`1.35`** / `1.43`) | **`$313,799`** | `$845,901` (`-13.5%`) | `+$1,069` | `11.7% / 11.5% / 21.7%` (`0.90/0.67/0.80`) |
| **Choice 3: `R5 Prop-Shield`** | `Unrestricted` | `3,211` | `$322,144` (`10.38%` / **`-7.2%`** / `1.32` / `1.43`) | `$252,736` | `$561,078` (`-10.7%`) | `+$847` | `7.9% / 9.7% / 20.7%` (`0.76/0.68/0.92`) |
| | `Rule B` | `2,870` | `$311,079` (`10.05%` / `-8.0%` / `1.30` / `1.26`) | `$249,116` | `$532,267` (`-11.8%`) | `+$823` | `6.9% / 11.2% / 18.3%` (`0.69/0.80/0.84`) |

### B. The5ers High Stakes `$100K` (Strict **`Rule B`** + Strict `$4,000` Cap + Month-End Scaling)
| Choice (`Rule B` Enforced) | Preset (`P1 / P2 -> Funded`) | **`1H` Net** (`$300k` `3×`, Checks, **`Blows`**, `Fund%`, `Tier`) | **Clean Pass%** (`Clean / w/ Retry`) | **`1-Yr` MC Med** (`P>0`) | **`11.83-Yr` MC Med** |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Choice 1: `Baseline 9E`** | `Safe` (`1.50/1.25->1.00×`) | `+$121,908` (`+$365.7k`, `43` chks, `1/1`, `80.2%`, `$250k`) | `73.2%` (`187d / 229d`) | `$2,405` (`62.5%`) | `$209,144` |
| | `Sweet` (`2.00/1.50->1.25×`) | `+$136,613` (`+$409.8k`, `47` chks, `5/2`, `73.2%`, `$250k`) | `65.7%` (`125d / 165d`) | `$4,842` (`74.3%`) | `$269,506` |
| **Choice 2: `R6 Tilt` ★** | **`Safe` ★** (`1.50/1.25->1.00×`) | **`+$183,165`** (`+$549.5k`, `56` chks, **`0/0` blows**, `87.4%`, **`$450k`**) | **`79.1%`** (`194d / 229d`) | `$2,568` (`62.8%`) | `$267,295` |
| | **`Sweet` ★** (`2.00/1.50->1.25×`) | **`+$151,948`** (`+$455.8k`, `50` chks, `3/3`, `78.9%`, `$300k`) | `70.9%` (`135d / 172d`) | **`$5,002`** (**`74.8%`**) | **`$333,868`** |
| **Choice 3: `R5 Prop-Shield`** | `Safe` (`1.50/1.25->1.00×`) | `+$127,961` (`+$383.9k`, `47` chks, `1/0`, `83.1%`, `$350k`) | **`89.0%`** (`293d / 316d`) | `$0` (`45.9%`) | `$199,027` |
| | **`Sweet`** (`2.00/1.50->1.25×`) | **`+$174,051`** (`+$522.2k`, `57` chks, **`0/0` blows**, `83.5%`, `$400k`) | **`81.1%`** (`209d / 238d`) | `$2,220` (`60.9%`) | `$265,755` |

![3 Portfolio Choices Comparison](../artifacts/regime_3choices_comparison.png)

---

## 3. Choice 2 (`R6 SMA50 Tilt`) Complete Monthly Compounding Ledgers (`2015–Nov 2026`)

### 3A. Choice 2 `Unrestricted` — **`1.0×` Safe Base** (`$530,144`, `15.10%` CAGR, `1H DD -10.01%`, `Sharpe 1.45`, `Calmar 1.51`, `65.0%` PosMo)
| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **YrRet** | **EndEq** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | -1.9% | +2.0% | +2.5% | +4.3% | +0.1% | -3.1% | +2.1% | +0.4% | -1.2% | +1.2% | +3.7% | -3.3% | **+6.6%** | `$106,582` |
| **2016** | -3.2% | +6.0% | +0.9% | +1.2% | -0.9% | +2.5% | +0.4% | -0.5% | -3.5% | -0.9% | +1.5% | +5.2% | **+8.6%** | `$115,727` |
| **2017** | +1.3% | -1.1% | +0.7% | -1.5% | -3.7% | +0.8% | +2.5% | +0.9% | +7.2% | +5.1% | +3.1% | -1.6% | **+13.9%** | `$131,792` |
| **2018** | +6.5% | -0.5% | -2.3% | +0.7% | -1.6% | +1.1% | -2.5% | +2.5% | +2.0% | +0.3% | -0.2% | +1.4% | **+7.2%** | `$141,236` |
| **2019** | +3.1% | +2.3% | +2.6% | +5.1% | -3.5% | +2.5% | +0.0% | -0.0% | +1.0% | +0.4% | -0.5% | +2.4% | **+16.3%** | `$164,270` |
| **2020** | +1.2% | +1.3% | -4.0% | -0.7% | +3.2% | +2.8% | +4.9% | +2.5% | -1.8% | -1.5% | +3.5% | +7.5% | **+20.1%** | `$197,255` |
| **2021** | +2.2% | +0.6% | +1.6% | -2.8% | +1.8% | -2.2% | +1.5% | +1.8% | +2.7% | -2.7% | +3.2% | -2.0% | **+5.6%** | `$208,394` |
| **2022** | -1.1% | +3.9% | +3.9% | -4.0% | -0.2% | +1.9% | -1.9% | +1.6% | **-4.8%** | -0.3% | +0.3% | -0.5% | **-1.5%** | `$205,170` |
| **2023** | +4.2% | +0.7% | +3.5% | -0.2% | +2.8% | +3.8% | +1.5% | +1.7% | +1.0% | -2.6% | +7.2% | -2.0% | **+23.5%** | `$253,411` |
| **2024** | +0.2% | +0.2% | +8.1% | -1.2% | +4.7% | +4.6% | **+9.5%** | +4.1% | +2.1% | +0.8% | -2.7% | -3.2% | **+29.8%** | `$328,884` |
| **2025** | +4.4% | -0.7% | -0.8% | +0.8% | +1.7% | +8.0% | -1.1% | +7.4% | +9.2% | +7.1% | +1.5% | -0.6% | **+42.6%** | `$469,139` |
| **2026** | +4.2% | -0.7% | +0.9% | +1.3% | +4.7% | -0.1% | -2.2% | +3.9% | -1.7% | +1.6% | +0.8% | — | **+13.0%** | **`$530,144`** |

### 3B. Choice 2 `Unrestricted` — **`1.5×` Mildly Risky** (`$1,158,248`, `22.93%` CAGR, `1H DD -14.71%`, `Sharpe 1.45`, `Calmar 1.56`)
- **Annual Returns:** `2015 +9.7% ($109.7k)` | `2016 +12.9% ($123.8k)` | `2017 +21.0% ($149.9k)` | `2018 +10.6% ($165.8k)` | `2019 +24.7% ($206.7k)` | `2020 +31.0% ($270.8k)` | `2021 +8.3% ($293.2k)` | `2022 -2.6% ($285.7k)` | `2023 +36.4% ($389.8k)` | `2024 +46.7% ($571.9k)` | `2025 +69.2% ($967.8k)` | `2026 +19.7% ($1,158,248)`.

### 3C. Choice 2 `Rule B` — **`1.0×` Prop-Safe** (`$429,521`, `13.07%` CAGR, `1H DD -9.13%`, `Sharpe 1.35`, `Calmar 1.43`)
| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **YrRet** | **EndEq** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | -1.2% | +1.7% | +0.4% | +1.7% | +1.0% | -1.5% | -0.6% | -1.5% | -0.3% | +2.2% | +3.5% | -3.5% | **+1.6%** | `$101,622` |
| **2016** | -1.8% | +5.2% | +1.5% | +1.2% | -0.8% | +2.7% | +0.7% | +0.6% | -4.1% | -0.5% | +0.0% | +4.0% | **+8.7%** | `$110,494` |
| **2017** | +1.1% | -0.5% | +1.3% | -2.5% | -2.7% | -0.1% | +1.9% | -0.6% | +7.6% | +6.4% | +3.2% | -2.0% | **+13.4%** | `$125,316` |
| **2018** | +5.1% | -2.9% | -1.3% | +1.2% | -1.4% | +0.1% | -1.1% | +1.5% | -0.3% | +0.1% | +0.5% | +1.8% | **+3.1%** | `$129,257` |
| **2019** | +3.9% | +2.5% | +2.4% | +6.8% | -4.0% | +3.7% | +0.2% | -1.3% | +0.8% | +1.7% | -0.8% | +3.9% | **+21.3%** | `$156,795` |
| **2020** | +0.9% | +0.1% | -2.4% | +1.5% | +3.2% | +2.6% | +4.8% | +3.6% | -1.0% | -1.5% | +3.0% | +6.8% | **+23.5%** | `$193,605` |
| **2021** | +2.2% | -0.0% | -0.2% | -1.8% | +2.6% | -2.6% | +1.1% | +2.2% | +0.4% | -0.5% | +3.1% | -2.0% | **+4.3%** | `$201,968` |
| **2022** | -0.6% | +2.1% | +3.0% | -2.9% | -1.3% | -1.2% | +1.1% | +1.5% | **-4.4%** | -0.1% | +1.8% | -1.4% | **-2.7%** | `$196,606` |
| **2023** | +5.2% | +1.0% | +4.2% | +0.8% | -0.3% | +2.5% | +0.8% | -1.3% | -1.7% | -2.4% | +9.1% | -1.7% | **+16.8%** | `$229,598` |
| **2024** | +1.1% | +0.9% | +8.5% | -2.0% | +2.7% | +3.5% | +8.6% | +4.9% | +1.5% | +1.6% | -1.7% | -2.5% | **+29.8%** | `$298,099` |
| **2025** | +3.8% | -0.4% | -0.6% | +0.9% | +3.3% | +5.5% | -0.1% | +5.4% | +6.7% | +5.6% | -0.3% | -0.0% | **+33.9%** | `$399,053` |
| **2026** | +3.7% | +0.3% | -0.5% | +1.3% | +5.7% | -2.1% | -3.4% | +4.9% | -3.3% | +0.5% | +1.0% | — | **+7.6%** | **`$429,521`** |

---

## 4. The5ers High Stakes Year-by-Year Ledgers (`Choice 2 R6 Tilt` & `Choice 3 R5 Shield`)

### Choice 2 (`R6 Tilt`) — **`Safe` (`1.50/1.25 -> 1.00×` | `+$183,165` Net | `+$549,494` @ `3×` | `0 / 0` Blows!)**
| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **Yearly Paid** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015–16** | P1→P2 | P2 | P2 | P2 | P2 | FUND | `.` | `.` | `.` | `.` | `.` | `.` | **`$0`** |
| **2017** | `$566` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `$3.4k` | `$3.5k` | `$1.4k` | `.` | **`$8,826`** |
| **2018** | `$1.8k` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | **`$1,810`** |
| **2019** | `$2.5k` | `$941` | `$2.5k` | `$4.0k` | `.` | `.` | `.` | `.` | `.` | `$1.6k` | `.` | `.` | **`$11,536`** |
| **2020** | `$1.3k` | `.` | `.` | `.` | `$2.8k` | `.` | `$4.0k` | `$1.3k` | `.` | `.` | `.` | `$4.0k` | **`$13,322`** |
| **2021** | `$4.0k` | `$2.3k` | `.` | `.` | `$567` | `.` | `.` | `.` | `.` | `.` | `$4.0k` | `.` | **`$10,860`** |
| **2022** | `.` | `.` | `$4.0k` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | **`$4,000`** |
| **2023** | `.` | `.` | `$4.0k` | `$4.0k` | `.` | `$2.9k` | `.` | `.` | `.` | `.` | `$4.0k` | `.` | **`$14,862`** |
| **2024** | `.` | `$2.2k` | `$4.0k` | `.` | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | `$1.8k` | **`$36,082`** |
| **2025** | `$4.0k` | `$4.0k` | `$2.4k` | `$4.0k` | `$856` | `$4.0k` | `$3.3k` | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | **`$42,574`** |
| **2026** | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | `$4.0k` | `$3.3k` | `.` | — | **`$39,292`** |

- **Choice 2 `Sweet` (`2.00/1.50 -> 1.25×`):** **`+$151,948`** Net (`$153,313` wired, `50` chks, `3/3` blows, `78.9%` funded, `$300k` tier) — `2016 $2,155` | `2017 $6,949` | `2018 $1,321` | `2019 $10,013` | `2020 $13,697` | `2021 $12,145` | `2022 $4,000` | `2023 $7,422` | `2024 $33,304` | `2025 $32,150` | `2026 $30,157`.
- **Choice 3 `R5 Shield Sweet` (`2.00/1.50 -> 1.25×`):** **`+$174,051`** Net (`57` chks, **`0/0` blows**, `83.5%` funded, `$400k` tier) — `2017 $7,074` | `2018 $1,623` | `2019 $8,036` | `2020 $8,011` | `2021 $5,331` | `2022 $4,067` | `2023 $24,717` | `2024 $35,054` | `2025 $40,138` | `2026 $40,000`.

---

## 5. Additional Research Findings (Archived for Zero-Overfitting Discipline)

1. **Prev-Day Body vs. Wick (`D-1` Candle Filter):** Trend engines (`E1–E7`) do average higher expectancy after small-body days (`PF 1.29` on `Body < MaxSingleWick` vs `1.17`), confirming the intuition over Vice Versa (`$273.3k Sh 1.22` vs `$188.8k Sh 0.82`). However, because both sides remain profitable, binary body/wick exclusion cuts `50%` of returns and hurts `Sharpe`.
2. **Textbook `ADX >= 22 -> Trend` Fails:** `Trend (E1–E7)` actually earns **`+0.295 R` (`PF 1.34`)** when `D1 ADX < 22` (`BBW < 40th pct`: `PF 1.32`) vs `+0.099 R` (`PF 1.13`) once `ADX >= 22` is already mature.
3. **`30` Standalone Volatility & Momentum Systems (`Donchian-20`, `Keltner-1.75`, `BB-Squeeze`, `ROC12+ADX25`, `VolSpike+RSI`):** **`0 / 30`** survived all-split green (`IS/OOS/Fwd >= 1.05`, `PF >= 1.15`) after `1m` fills + real CFD swaps (`-$10k` to `-$21k` carry wipeout). Keep `9E`!

---

### MT5 EA `v4.22` Quick Configuration Map
* **Personal `Choice 2 (R6 Tilt)` ★:** `InpMode=MODE_PERSONAL_1X` (or `15X`), `InpPropRuleMode=PROP_RULE_NONE`, `InpRegimeMode=REGIME_R6_SMA50_TILT`, `InpUseDailyLossGuard=false`, `InpEnable_SPX_MR=false`.
* **The5ers `Choice 2 (R6 Tilt)` Safe ★:** `InpMode=MODE_5ERS_SAFE_P1`→`P2`→`FD`, `InpPropRuleMode=PROP_RULE_B`, `InpRegimeMode=REGIME_R6_SMA50_TILT`, `InpUseDailyLossGuard=true`, `InpUseNewsGuard=true`.
* **Classic Choice 1 (`Baseline 9E`) / Ultra-Shield Choice 3 (`R5`):** Simply toggle `InpRegimeMode = REGIME_BASELINE_9E` or `REGIME_R5_PROP_SHIELD`.
