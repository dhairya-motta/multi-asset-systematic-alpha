# 10-Engine Config E: Verified Strategy Execution Rules (`2015 – Nov 2026`)

All **10 portfolio engines** (`5,907` trades across `2015-01-01` to `2026-11-13`) execute strictly on `entry_bar + 1` open (or untouched limit midpoint on Gold Daily Manipulation), deduct native asset friction, cap limit Take-Profits at target `tpp` (no positive gap artifacts), and enforce adverse stop-gap slippage at bar open.

---

## Active Portfolio Engines (`7 Trend/Manipulation + 3 Mean-Reversion`)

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

### 10. SPX `4H` Bollinger Band `30/2.50` Snap-Back (`2RR`) *(Mean Reversion)*
- **Setup:** `4h` 24h continuous `SPX500`, **Both Directions (Long + Short)**:
  - **Entry (`open[i]`):** Long if `Close[i-2] < LowerBB(30, 2.50)` **and** `Close[i-1] >= LowerBB(30, 2.50)`; Short if `Close[i-2] > UpperBB(30, 2.50)` **and** `Close[i-1] <= UpperBB(30, 2.50)`.
- **Stop, Target & Friction:** `max(2.5 × Wilder ATR(14), 2.0 pts)` SL | **`1:2.0 R`** capped limit TP (`300`-bar max hold) | **`0.60 pt`** base (`1.00 pt` stressed).
- **Plateau & Edge:** **`13/49` (`26.5%`)** 3-way green with `7/9` centered `3×3` block (`IS 1.22 / Blind OOS1 1.08 / Forward 1.40`, Stressed `+35.9 R`, `Corr_8E = +0.02`).
- **Risk & Stats:** **`0.15%`** | `317` trades | `38.2%` WR | **`+39.6 R`** (`PF 1.20`).

---

## Portfolio Regime & Anti-Hedge Rules (`v4.22` — `3 Final Choices`)
- **Active `9E` Production Subset:** Disables `E10 SPX 4H BB30` (`-86%` swap drag on CFDs); runs `E1–E7` Trend/Manipulation + `E8–E9` Mean Reversion.
- **D1 `SMA(50)` Macro Regime Overlay (`ENUM_REGIME_MODE` on strictly completed `[D-1]` daily close):**
  1. **Choice 1 (`REGIME_BASELINE_9E`):** `1.00×` weight on all `E1–E9` trades.
  2. **Choice 2 (`REGIME_R6_SMA50_TILT` ★):** On Trend/Breakout (`E1–E7`), scales risk to **`1.20×`** when aligned with `D1_Close[1] > D1_SMA50[1]` (`<` for Shorts) and **`0.65×`** when counter (`E8–E9` remain `1.00×`). Lifts Personal `1.0×` Sharpe `1.42 → 1.45` (`1H DD -13.8% → -10.0%`) and The5ers `Safe` to **`$183,165` (`0/0` blows)**.
  3. **Choice 3 (`REGIME_R5_PROP_SHIELD`):** Binary — `E1–E7` enter **`1.00×`** ONLY when aligned with `D1 SMA(50)` (`0.00×` skip when counter; `E8–E9` remain `1.00×`), yielding **`81%–89%`** prop eval pass odds and **`$174,051`** (`0/0` blows) on The5ers `Sweet`.
- Full rules, matrices & ledgers: [`REGIME_3_CHOICES_AND_SMA50_RULES.md`](REGIME_3_CHOICES_AND_SMA50_RULES.md).

---

## Multi-Asset Mean-Reversion Research Funnel (`11E` Institutional Variant vs Rejects)
Every remaining market was screened across `16,740` configs (`15m–4h`) + `49`-cell (`Length 10–50 × StdDev 1.5–3.0`) 3-way split grids:
- **Held-Out Passing Sleeve (`11E` Uncapped Variant — `DE40 4H BB(40, 2.25) Snap Both 4RR`):** Passed standalone `49`-cell plateau (`17/49 = 34.7%` 3-way green, `N=168`, `+30.0 R`, `PF 1.24`; runner-up `BB(30, 1.75) 3RR` `13/49` = `+60.0 R`), and adding it to `10E` (`11E`) lifts uncapped personal compounding to **`$1,139,255` (`22.76%` CAGR, `2.01` Sharpe, `-10.14%` Max DD)**. However, it was held out of the unified `10E` live allocation because concurrent intraday overlap under a strict `-5%` continuous hourly daily drawdown constraint hit **`-$5,052`** (exceeding the `-$5,000` breach ceiling, vs **`-$4,688`** for clean `10E`).
- **Rejected Markets:** `JPXJPY` (`14%–20%` thin plateaus, median stressed `PF = 0.96–0.98`) and `EURUSD` (`8%–12%` sparse cells, crushed by `-0.70p/-0.10p` `3×` Wed overnight swaps).
