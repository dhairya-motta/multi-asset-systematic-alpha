# `12-Engine` Config E (`9E + BTC C1 & C2 + N1 M5 Noise-ER20 Gap`): Complete Strategy Specifications (`2015 – Nov 2026`)

All **12 active portfolio engines** (**`E1–E7` FX/Gold/Index Trend & Manipulation + `E8–E9` Mean Reversion + `C1–C2` BTC Keltner Breakouts + `N1` NQ M5 Noise-ER20 Gap**, `7,382` combined trades across `2015-01-01` to `2026-11-13`) execute strictly on `entry_bar + 1` open (or untouched limit midpoint on Gold Daily Manipulation), deduct native broker friction (spreads, commissions, directional overnight swaps incl. `3×` Wednesday/weekend rollovers), cap limit Take-Profits at target `tpp`, and enforce adverse stop-gap slippage at bar open.
*(Legacy `E10 SPX 4H BB30` is disabled by default in `v4.40` due to `-86%` CFD swap drag.)*

---

## Active Portfolio Engines (`12 Active = 9E + 2 Crypto + 1 Intraday NQ`)

### 1. Gold Daily Manipulation (`XAUUSD`)
- **Signal:** Daily outside bar (`Low[i] < Low[i-1]` and `High[i] > High[i-1]`) aligned with `EMA(20)` vs `EMA(50)`.
- **Entry & Stop:** Untouched 50% midpoint limit order valid for `72h` checked bar-by-bar on `15m`; SL at bar extreme (min `$0.50/oz`).
- **Target & Risk:** `1:2.0 R` gross (**`1:1.97 R`** net after spread/commission) | Risk: **`0.35%`** (`$350` on `$100k`).
- **2015–2026 Audited:** `234` trades | `44.0%` WR | **`+71.9 R`**.

### 2. Dhairya `60/180` EMA `10RR` (`NQ`)
- **Setup:** `15m` 24h continuous, **Long-Only** `EMA(60) > EMA(180)` crossover.
- **Stop, Target & Friction:** `max(2.0 × Wilder ATR(14), 5.0 pts)` SL | **`1:10.0 R`** TP | **`0.50 pt`** round-turn friction.
- **Risk & Stats:** **`0.15%`** | `684` trades | `13.3%` WR | **`+286.2 R`**.

### 3. Gold `1H` EMA `5/35` `4RR` (`XAUUSD`)
- **Setup:** `1h` 24h continuous, **Long-Only** `EMA(5) > EMA(35)` crossover (`400`-bar max hold).
- **Stop, Target & Friction:** 5-bar swing low SL (min `$2.00/oz`) | **`1:4.0 R`** TP | **`$0.30/oz`** friction.
- **Risk & Stats:** **`0.15%`** | `620` trades | `24.7%` WR | **`+148.9 R`**.

### 4. DAX `15m` EMA `25/40` `8RR` (`DE40`)
- **Data Audit Fix:** Rebuilt continuous `2015–2026` UTC M1 feed splicing HistData (`NY → UTC`) with **FXOpen clean UTC DAX (`2020-02..2026-06`)** (`3,401,755` bars, `143/143` months).
- **Setup:** `15m` 24h continuous, **Both Directions (Long + Short)** `EMA(25)` / `EMA(40)` crossover (`10`-day max hold).
- **Stop, Target & Friction:** `max(2.0 × Wilder ATR(14), 10.0 pts)` SL | **`1:8.0 R`** capped limit TP | **`2.0 pts`** friction.
- **Risk & Stats:** **`0.15%`** | `1,752` trades | `15.2%` WR | **`+459.6 R`**.

### 5. SPX `4h` EMA `25/50` `6RR` (`SPX500`)
- **Setup:** `4h` 24h continuous (`spxusd`), **Long-Only** `EMA(25) > EMA(50)` crossover (`15`-day max hold).
- **Stop, Target & Friction:** `max(2.0 × Wilder ATR(14), 2.0 pts)` SL | **`1:6.0 R`** capped limit TP | **`0.60 pts`** friction.
- **Risk & Stats:** **`0.15%`** | `142` trades | `38.7%` WR | **`+68.8 R`**.

### 6. Nikkei 225 `30m` EMA `5/15` `10RR` (`JPXJPY`)
- **Data Verification:** Audited HistData `JPXJPY` `2015–Nov 2026` (`3,525,932` EST→UTC 1m bars, prices `14,845–73,495`, zero symbol corruption).
- **Setup:** `30m` 24h continuous, **Long-Only** `EMA(5) > EMA(15)` crossover — **Pure uncapped TP/SL only (zero `max_hold`)**.
- **Stop, Target & Friction:** `max(2.0 × Wilder ATR(14), 20.0 pts)` SL | **`1:10.0 R`** capped limit TP | **`10.0 pts`** round-turn friction (`20.0 pts` stressed).
- **Risk & Stats:** **`0.15%`** | `648` trades | `12.7%` WR | **`+187.8 R`**.

### 7. EURUSD `1H` EMA `30/50` `4RR` (`EURUSD`)
- **Setup:** `1h` 24h continuous, **Both Directions (Long + Short)** `EMA(30)` / `EMA(50)` crossover — **Pure uncapped TP/SL only (zero `max_hold`)**.
- **Stop, Target & Realistic Forex Friction:** `max(2.0 × Wilder ATR(14), 3.0 pips)` SL (`0.00030`) | **`1:4.0 R`** capped limit TP | `1.0 pip` spread + `$7/lot` Raw commission (`-26.7 R`) + overnight rollover swaps (`3.5` avg nights, `-0.70p/nt` Long / `-0.10p/nt` Short with `3×` Wednesday rollover, `-29.8 R`).
- **Plateau & OOS Validation:** `12/12` profitable in `40–80 × 25–35 @ 4R` (`PF 1.14` IS, `PF 1.13` Blind OOS1, `PF 1.25` Forward); Gross `+151.0 R (PF 1.26)` → Net **`+94.5 R` (`PF 1.16`)**.
- **Risk & Stats:** **`0.15%`** | `751` trades | `24.1%` WR | **`+94.5 R`**.

### 8. NQ `4H` Range-Regime Bollinger Band `25/2.50` + `ADX < 25` (`3RR`) *(Mean Reversion)*
- **Setup:** `4h` 24h continuous `NQ`, **Both Directions (Long + Short)**:
  - **Regime Gate:** `Wilder ADX(14)[i-1] < 25.0`.
  - **Entry (`open[i]`):** Long if `Close[i-1] < LowerBB(25, 2.50)`; Short if `Close[i-1] > UpperBB(25, 2.50)`.
- **Stop, Target & Friction:** `max(2.5 × Wilder ATR(14), 5.0 pts)` SL | **`1:3.0 R`** capped limit TP (`300`-bar max hold) | **`0.50 pt`** friction.
- **Plateau & Edge:** `20/49` (`40.8%`) 3-way green (`Med PF 1.28`), `IS 1.68 / Blind OOS1 1.33 / Forward 2.14`; monthly corr `~0.00` to `NQ 60/180`.
- **Risk & Stats:** **`0.15%`** | `205` trades | `35.6%` WR | **`+84.4 R`** (`PF 1.63`).

### 9. Gold `1H` Trend-Filtered BB `30/1.75` Snap-Back (`3RR`) *(Mean Reversion)*
- **Setup:** `1h` 24h continuous `XAUUSD`, **Both Directions (Long + Short)**:
  - **Entry (`open[i]`):** Long if `Close[i-2] < LowerBB(30, 1.75)` **and** `Close[i-1] >= LowerBB(30, 1.75)` **and** `Close[i-1] > SMA(200)`; Short if `Close[i-2] > UpperBB(30, 1.75)` **and** `Close[i-1] <= UpperBB(30, 1.75)` **and** `Close[i-1] < SMA(200)`.
- **Stop, Target & Friction:** `max(3.0 × Wilder ATR(14), $2.00/oz)` SL | **`1:3.0 R`** capped limit TP (`300`-bar max hold) | **`$0.30/oz`** base (`$0.60/oz` stressed).
- **Plateau & Edge:** **`26/49` (`53.1%`)** of `Length 10–50 × StdDev 1.5–3.0` stays 3-way green (`Med PF 1.18`), centered `3×3` has `7/9` green (`IS 1.09 / Blind OOS1 1.37 / Forward 1.46`, Stressed `+78.0 R`, `Corr_8E = +0.10`).
- **Risk & Stats:** **`0.15%`** | `554` trades | `31.0%` WR | **`+92.1 R`** (`PF 1.23`).

### 10. `C1` — Bitcoin `1H` Keltner Channel Breakout (`BTCUSD` `BOTH`, `6RR`) *(Active in `v4.30` — `MAGIC 61011`)*
- **Setup:** `1h` continuous `BTCUSD` (`24/7`, `Sat 22:50–00:10 EET` broker pause handled cleanly), **Both Directions (`LONG` + `SHORT`)**:
  - **Keltner Bands:** `EMA(20)` ± `3.0 × Wilder ATR(14)`.
  - **Entry (`open[i]`):** `LONG` if `Close[i-2] <= Upper[i-2]` **and** `Close[i-1] > Upper[i-1]`; `SHORT` if `Close[i-2] >= Lower[i-2]` **and** `Close[i-1] < Lower[i-1]`.
- **Stop, Target & Friction:** `max(2.0 × Wilder ATR(14), 0.25% of Entry)` SL | **`1:6.0 R`** capped limit TP (no `max_hold`) | **`CFD Base`** (`0.15%` RT spread+comm + `20%/yr` swap 7d/wk BOTH sides; on The5ers: `0.12%` RT comm + `0.05%` spread).
- **Anti-Overfitting & `1m` Verification (`2018–2026`):** `1m` vs `5m` diff = `+0.01 R` across `183` Live (`24–26`) trades; `40/48` (`83.3%`) `7×7` neighbors green under `CFD_BASE` swaps; `21/21` `SL × RR` variants (`2R–10R`) profitable (`PF 1.11–1.59`); beats `100/100` random monkeys; `2018–26` **All `9/9` years profitable (`CFD Base`)**, `IS PF 1.73 / OOS PF 1.47 / Live 24–26 PF 1.43`; `0` statistical edge decay (`t = +3.56, p < 0.001`).
- **Risk & Stats (`2018–2026`):** **`0.15%`** (`$150` @ `1.0×`, flat `1.00×` across Choice 1/2/3) | `480` trades (`4.5/mo` Rule B) | `24.0%` WR | **`+230.2 R`** (`PF 1.54` `CFD Base`; `+259.2 R / PF 1.63` Exchange Perp).

### 11. `C2` — Bitcoin `4H` Keltner Channel Breakout (`BTCUSD` `LONG`, `3RR`) *(Active in `v4.30+` — `MAGIC 61012`)*
- **Setup:** `4h` continuous `BTCUSD`, **`LONG` Only**:
  - **Keltner Band:** `EMA(15) + 3.0 × Wilder ATR(14)`.
  - **Entry (`open[i]`):** `LONG` if `Close[i-2] <= Upper[i-2]` **and** `Close[i-1] > Upper[i-1]`.
- **Stop, Target & Friction:** `max(2.0 × Wilder ATR(14), 0.25% of Entry)` SL | **`1:3.0 R`** capped limit TP | **`CFD Base`** friction (`20%/yr` swap + `0.15%–0.17%` RT comm+spread).
- **Anti-Overfitting & Blind Walk-Forward (`2018–2026`):** `1m` vs `5m` diff = `+0.02 R` (`26` Live trades); **`40/40` (`100%`)** valid `7×7` neighbors green (`Med PF 1.80`); `21/21` `SL × RR` combinations hit `PF 1.95–3.08`; ranked `#5/576` purely in `2018–2021` train and delivered **`PF 2.24 (+34.9 R)`** in blind unseen `2022–2026`; beats `100/100` random monkeys (`t = +3.97, p < 0.001`).
- **Risk & Stats (`2018–2026`):** **`0.15%`** (`$150` @ `1.0×`, flat `1.00×` across Choice 1/2/3) | `82` trades (`0.7/mo` Rule B) | `50.0%` WR | **`+72.1 R`** (`PF 2.58` `CFD Base`; `+74.0 R / PF 2.65` Exchange Perp).

### 12. `N1` — Nasdaq `M5` Noise-Boundary + `ER(20)` + Cash Gap Alignment (`NQ` `BOTH`, Intraday Trail) *(Active in `v4.40` — `MAGIC 61013`)*
- **Clock & Indicators:** Continuous `M5` bid candles on `NQ` converted to `America/New_York` (`NY`): `EMA(16)` on closes, `ER(20) = |Close[t] - Close[t-20]| / sum(|diff(Close)|, 20)`, `ATR(14)` via **Simple Moving Average** of True Range, and 14-full-session clock drift `m(t) = mean(|Close(t) / Open_0930 - 1|)` -> `Upper = max(O, P) × (1 + m)`, `Lower = min(O, P) × (1 - m)` (`O` = today `09:30 NY` open, `P` = prev `16:00 NY` cash close).
- **Cash Gap Alignment (`Zero-Parameter`):** **`Gap = O - P`**. Only **`LONG`** if `Gap > 0`; only **`SHORT`** if `Gap < 0`.
- **Entry (`09:40` inclusive to `15:00` exclusive NY, market at open `[i]`):**
  - `LONG`: `Close > EMA(16)`, `EMA(16) > EMA(16)[t-3]`, `Close > max(High[t-8..t-1])`, `ER(20) > 0.40`, `Close > Upper`, `Gap > 0`.
  - `SHORT`: `Close < EMA(16)`, `EMA(16) < EMA(16)[t-3]`, `Close < min(Low[t-8..t-1])`, `ER(20) > 0.40`, `Close < Lower`, `Gap < 0`.
- **Stop, Trail, EOD Exit & Friction:** `2.0 × ATR14_SMA` initial SL (`2.5 pt` min) | `3.5 × ATR14_SMA` trailing stop behind post-entry extreme (updates on `M5` boundaries; stops only tighten) | **`15:55 NY` EOD flat** (zero overnight swaps) | Inside-channel `M5` close while flat re-arms | **`1.25 pt`** MNQ RT friction.
- **Anti-Overfitting & Stats (`2015–2026`):** **`12/12` profitable years**, `0` edge decay (`Daily Mean t = +4.56`, `Slope t = +0.45`), beats `100%` (`50/50`) random monkeys, retains `+130.8 R` after dropping `-Top20Days` and `+180.3 R (PF 1.26, Sh +0.84)` at `2.50 pt` 2× stress.
- **Risk & Stats (`2015–2026`):** **`0.25%`** (`$250` @ `1.0×`, flat `1.00×` across Choices 1/2/3) | `1,261` trades (`45.1%` Long WR / `34.7%` Short WR) | `40.8%` WR | **`+268.7 R`** (`PF 1.42`, Max DD `-24.5 R`, Sharpe `+1.23`; `+319.0 R / PF 1.52 / Sh +1.46` @ `0.50 pt`).
- Full report: [`NQ_M5_NOISE_ER20_GAP_12E_REPORT.md`](NQ_M5_NOISE_ER20_GAP_12E_REPORT.md).

### Disabled / Rejected Counterparts (`E10` & `C3–C6`)
- **`E10` — SPX `4H` BB `30/2.50` Snap-Back (`2RR`):** Gross `+39.6 R` (`317` trades, `38.2%` WR), but **disabled (`InpEnable_SPX_MR = false`)** because multi-day index overnight swaps ate `-86%` of edge (`11E` beats `12E` even on a Swap-Free Pro account: `+$309.2k` `0/0` blows vs `+$288.8k` `1/0` blow).
- **`C3–C6` & Crypto `MACD` (`0/58`):** Discarded during forensic validation due to `1m` wick slippage (`C3` `-8.89 R` drop & Top-10 outlier collapse), sparse `7×7` 3-way plateaus (`C4/C5`), or `3–4` year CFD swap drawdown stretches (`C6`).

---

## Portfolio Regime & Anti-Hedge Rules (`v4.40` — `3 Final Choices`)
- **Active `12E` Production Portfolio:** Runs `E1–E7` Trend/Manipulation + `E8–E9` Mean Reversion + `C1–C2` BTC Keltner Breakouts + **`N1` NQ M5 Noise-ER20 Gap** (`E10` disabled; **`PROP_RULE_B`** blocks same-symbol hedges across `NQ` / `BTCUSD` and cross-index hedges).
- **D1 `SMA(50)` Macro Regime Overlay (`ENUM_REGIME_MODE` on strictly completed `[D-1]` daily close):**
  1. **Choice 1 (`REGIME_BASELINE_9E`):** `1.00×` weight on all `12` engines (`Personal 1.0×`: `$1,500,695`, `-10.45%` `1H` DD, `Sh 2.02`).
  2. **Choice 2 (`REGIME_R6_SMA50_TILT` ★):** On Trend/Breakout (`E1–E7`), scales risk to **`1.20×`** when aligned with `D1_Close[1] > D1_SMA50[1]` (`<` for Shorts) and **`0.65×`** when counter (`E8–E9`, `C1–C2`, and `N1` remain `1.00×`). Best for **Personal** (`$1,563,080`, `26.08%` CAGR, `-10.86%` `1H` DD, `2.05` Sharpe; `1.5×`: `$5,724,378` at `-15.87%` DD) & **The5ers `Safe`** (`+$285,562` Standard / `+$865,574` Swap-Free PRO + Salary, `0/0` blows).
  3. **Choice 3 (`REGIME_R5_PROP_SHIELD` ★ for Prop):** Binary — `E1–E7` enter **`1.00×`** ONLY when aligned with `D1 SMA(50)` (`0.00×` skip when counter; `E8–E9`, `C1–C2`, and `N1` remain `1.00×`), delivering **`100.0%`** clean daily-buy pass & **`0/0` blows** on The5ers `Safe` (`+$299,996` Standard / `+$856,456` w/ Salary) and **`+$330,135`** Standard (`+$877,852` w/ Salary) on `Sweet`.
- Full rules, matrices & ledgers: [`NQ_M5_NOISE_ER20_GAP_12E_REPORT.md`](NQ_M5_NOISE_ER20_GAP_12E_REPORT.md) | [`CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md`](CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md) | [`REGIME_3_CHOICES_AND_SMA50_RULES.md`](REGIME_3_CHOICES_AND_SMA50_RULES.md).

---

## Multi-Asset Mean-Reversion Research Funnel (`11E` Institutional Variant vs Rejects)
Every remaining market was screened across `16,740` configs (`15m–4h`) + `49`-cell (`Length 10–50 × StdDev 1.5–3.0`) 3-way split grids:
- **Held-Out Passing Sleeve (`11E` Uncapped Variant — `DE40 4H BB(40, 2.25) Snap Both 4RR`):** Passed standalone `49`-cell plateau (`17/49 = 34.7%` 3-way green, `N=168`, `+30.0 R`, `PF 1.24`; runner-up `BB(30, 1.75) 3RR` `13/49` = `+60.0 R`), and adding it to `10E` (`11E`) lifts uncapped personal compounding to **`$1,139,255` (`22.76%` CAGR, `2.01` Sharpe, `-10.14%` Max DD)**. However, it was held out of the unified `10E` live allocation because concurrent intraday overlap under a strict `-5%` continuous hourly daily drawdown constraint hit **`-$5,052`** (exceeding the `-$5,000` breach ceiling, vs **`-$4,688`** for clean `10E`).
- **Rejected Markets:** `JPXJPY` (`14%–20%` thin plateaus, median stressed `PF = 0.96–0.98`) and `EURUSD` (`8%–12%` sparse cells, crushed by `-0.70p/-0.10p` `3×` Wed overnight swaps).
