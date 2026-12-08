# `11-Engine` Portfolio (`9E + BTC C1 + BTC C2`) — Forensic Validation & Live Competition Runbook

**MT5 Production EA (`v4.30`, `0 errors, 0 warnings`):** [`mt5/ConfigE_10Engine_Master_EA.mq5`](../mt5/ConfigE_10Engine_Master_EA.mq5)  
**Crypto Audit Scripts (Scratch / Reproducible):** Binance Vision `BTCUSDT` `5m` (`2018-01 -> 2026-10`, `927,482` bars) & `1m` (`2024-01 -> 2026-10`, `1,490,400` bars, `0` gaps)

---

## 1. The Two Promoted Crypto Trend-Breakout Engines (`C1` & `C2`)

After testing `58` Crypto `MACD` configs (`0/58` survived) and `3,924` `EMA / Bollinger / Keltner / Donchian` combinations across `BTCUSDT` & `ETHUSDT` (`30m`, `1h`, `4h`), **`4` initial finalists (`C3–C6`) were rejected** for `1m` execution slippage (`C3`), Top-10 outlier fragility (`C3/C5`), thin `7×7` 3-way plateaus (`C4/C5`), or `3–4` year CFD swap drawdown stretches (`C4/C6`). Only **`C1` and `C2`** cleared every forensic gate:

| Engine | Market & TF | Exact Causal Signal (`Bar [i-1]` Close -> Open `[i]`) | Stop-Loss & Target | `2018–26` Trades (WR%) | **`CFD Base` (`20%/yr` Swap)** PF (`Net R`) | `1m` vs `5m` Diff (`24–26`) |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **`C1`** (`MAGIC 61011`) | `BTCUSD` `1H` | `Close` crosses outside `EMA(20) ± 3.0 × ATR(14)` (**`BOTH`** Long & Short) | `2.0 × ATR(14)` (min `0.25%`) \| **`6.0 R`** | `480` (`24.0%`) | **`1.54` (`+230.2 R`)** *(Exch `1.63 / +259.2R`)* | **`+0.01 R`** |
| **`C2`** (`MAGIC 61012`) | `BTCUSD` `4H` | `Close` crosses above `EMA(15) + 3.0 × ATR(14)` (**`LONG` Only**) | `2.0 × ATR(14)` (min `0.25%`) \| **`3.0 R`** | `82` (`50.0%`) | **`2.58` (`+72.1 R`)** *(Exch `2.65 / +74.0R`)* | **`+0.02 R`** |

### Overfitting Defense & Objective Mathematical Edge-Decay Check
1. **`7×7` Parameter Plateaus:** Under real `CFD_BASE` swaps (`-20%/yr` 7d/wk both Long & Short + `0.15%` RT spread), **`40/48` (`83.3%`)** neighbors around `C1` stay profitable (`Med PF 1.40`), and **`40/40` (`100%`)** valid neighbors around `C2` stay profitable (`Med PF 1.80`). ![Crypto 7x7 Heatmaps](../artifacts/crypto_6strat_heatmaps.png)
2. **`RR × SL` Sensitivity (`21` Variants Each):** Every single combination (`SL ∈ [1.5×, 2.0×, 2.5×]` × `RR ∈ [2R, 3R, 4R, 5R, 6R, 8R, 10R]`) stayed profitable for **`C1` (`PF 1.11–1.59`, `+61R` to `+243R`)** and **`C2` (`PF 1.95–3.08`, `+52R` to `+87R`)**.
3. **True Zero-Peek Blind Walk-Forward (`Train 2018–2021 ONLY` -> `Test Blind 2022–2026`):** **`14 / 15` (`93.3%`)** top picks ranked purely on `2018–2021` stayed profitable across unseen `2022–2026` (`Med Blind Test PF 1.34`; `C2` ranked `#5/576` in `2018–21` and printed **`PF 2.24 / +34.9R`** in unseen `2022–26`).
4. **Statistical Edge Decay (`0/11` Decaying Engines):**

| Strategy / Engine (`2015–2026`, `C1/C2 2018–26`) | `N` | Mean `R` (`t-stat / p`) | Slope `R/yr` (`p`) | Half 1 → Half 2 `R` (`p`) | `<2024` → `24–26` `R` | Math Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `E1` Gold Daily Manipulation | `234` | `+0.289` (`t=+3.00, p=0.003`) | `+0.0093` (`0.752`) | `+0.325 → +0.253` (`0.707`) | `+0.223 → +0.492` | `STABLE` |
| `E2` NQ `15m` EMA `60/180` `10RR` | `684` | `+0.303` (`t=+2.18, p=0.030`) | `-0.0037` (`0.928`) | `+0.426 → +0.180` (`0.378`) | `+0.275 → +0.392` | `STABLE` |
| `E3` Gold `1H` EMA `5/35` `4RR` | `620` | `+0.239` (`t=+2.78, p=0.006`) | **`+0.0426` (`0.087`)** | `+0.174 → +0.304` (`0.451`) | **`+0.118 → +0.600`** | **`STRENGTHENING`** |
| `E4` DAX `15m` EMA `25/40` `8RR` | `1,752` | `+0.179` (`t=+2.38, p=0.017`) | `+0.0173` (`0.454`) | `+0.149 → +0.208` (`0.696`) | `+0.136 → +0.289` | `STABLE` |
| `E5` SPX `4h` EMA `25/50` `6RR` | `142` | `+0.234` (`t=+1.40, p=0.164`) | `+0.0385` (`0.398`) | `+0.190 → +0.277` (`0.795`) | `+0.192 → +0.360` | `STABLE` |
| `E6` JPX `30m` EMA `5/15` `10RR` | `649` | `+0.110` (`t=+0.80, p=0.424`) | `+0.0249` (`0.531`) | `+0.051 → +0.170` (`0.665`) | `+0.038 → +0.325` | `STABLE` |
| `E7` EURUSD `1h` EMA `30/50` `4RR` | `751` | `+0.126` (`t=+1.62, p=0.105`) | `+0.0031` (`0.892`) | `+0.115 → +0.137` (`0.887`) | `+0.120 → +0.144` | `STABLE` |
| `E8` NQ `4h` BB `25/2.5` `ADX<25` | `195` | `+0.214` (`t=+1.60, p=0.110`) | `+0.0043` (`0.911`) | `+0.170 → +0.258` (`0.743`) | `+0.155 → +0.387` | `STABLE` |
| `E9` Gold `1h` BB `30/1.75` `SMA200` | `532` | `+0.129` (`t=+1.63, p=0.105`) | `+0.0164` (`0.464`) | `+0.038 → +0.219` (`0.254`) | `+0.095 → +0.227` | `STABLE` |
| **`C1` BTC `1h` KC `6R` [`CFD 20%`]** | `480` | **`+0.480` (`t=+3.56, p<0.001`)** | `-0.0465` (`0.372`) | `+0.611 → +0.348` (`0.329`) | `+0.533 → +0.393` | `STABLE` *(p=0.37)* |
| **`C2` BTC `4h` KC `3R` [`CFD 20%`]** | `82` | **`+0.879` (`t=+3.97, p<0.001`)** | `-0.0355` (`0.715`) | `+0.830 → +0.928` (`0.827`) | `+0.877 → +0.883` | `STABLE` *(Zero decay)* |
| **`PORTFOLIO: 11E Choice 2 [CFD]`** | **`6,121`** | **`+0.239` (`t=+6.54, p<0.001`)** | **`+0.0180` (`0.099`)** | `+0.206 → +0.272` (`0.367`) | **`+0.192 → +0.368`** | **`STRENGTHENING`** |

### `RR × SL` Sensitivity (`CFD Base 20%/yr` Swaps) & Time-of-Day Spread Audit (`9E + C1 + C2`)
* **`C1` `SL × RR` Grid (`21 / 21` Green):** At `SL = 2.0×`: `2R: 1.12 (+61R)` | `3R: 1.27 (+141R)` | `4R: 1.30 (+151R)` | `5R: 1.37 (+174R)` | `6R: 1.54 (+230R)` | `8R: 1.54 (+222R)` | `10R: 1.57 (+187R)`.
* **`C2` `SL × RR` Grid (`21 / 21` Green):** Across `SL ∈ [1.5×, 2.0×, 2.5×]` × `RR ∈ [2R..10R]`, every single cell prints **`PF 1.95 – 3.08` (`+52R` to `+87R`)**.
* **Why `C3–C6` & `MACD` (`0/58`) Were Rejected:** `C3 ETH 4h EMA(50/80)` dropped `-8.89R` under `1m` verification and collapsed to `-57.0R` removing Top-20 wins; `C4 BTC BB` suffered `687–861d` CFD underwater stretches (`37.5%` 3-way heatmap); `C5 ETH BB` was an overfit spike (`20.4%` 3-way plateau); `C6 ETH KC_MR` averaged `10.02d` holds causing `1,105–1,500d` CFD underwater bleed.
* **Rollover / Time-of-Day Spread Stress (`9E Choice 2`, `2015–2026`):** `NQ 15m` (`-6.7R`), `Gold 1H` (`-10.6R`), and `JPX 30m` (`-23.7R`) actually lost money during `21:00–23:59 UTC` rollover. Blocking `21:00–22:59 UTC` entries retains **`96.6%` (`$512,073 / $530,144`)** of `9E` equity (`14.76%` CAGR, `1.44` Sharpe); charging **`4.0×` rollover spread + `1.75×` off-hours + `1.5×` rollover SL slippage** retains **`$464,849`** (`13.83%` CAGR, `1.34` Sharpe).

### `11E` Choice 2 (`R6 Tilt + C1 + C2`) Personal Monthly Compounding Ledger (`1.0× CFD Base` | `12/12` Green Years!)
* **`$100,000 → $824,636`** (`19.46%` CAGR | `-8.38%` Closed DD | **`-8.33%` `1H` Floating DD** | **`1.74` Sharpe** | **`2.34` Calmar** | `100/143 = 69.9%` PosMo | *(Exchange Perp: `$863,041`, `19.92%` CAGR, `1.78` Sharpe)*)

| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **YrRet** | **EndEq** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | -1.9% | +2.0% | +2.5% | +4.3% | +0.1% | -3.1% | +2.1% | +0.4% | -1.2% | +1.2% | +3.7% | -3.3% | **+6.6%** | `$106,582` |
| **2016** | -3.2% | +6.0% | +0.9% | +1.2% | -0.9% | +2.5% | +0.4% | -0.5% | -3.5% | -0.9% | +1.5% | +5.2% | **+8.6%** | `$115,727` |
| **2017** | +1.3% | -1.1% | +0.7% | -1.5% | -3.7% | +0.8% | +2.5% | +0.9% | +7.2% | +5.1% | +3.1% | -1.6% | **+13.9%** | `$131,792` |
| **2018** | +5.5% | +1.1% | -2.1% | +1.6% | -0.9% | +2.3% | -1.1% | +2.9% | +2.0% | +0.6% | +0.9% | +2.2% | **+15.9%** | `$152,808` |
| **2019** | +2.7% | +1.5% | +1.7% | +5.8% | -2.0% | +5.0% | -0.1% | +0.1% | +1.2% | +0.6% | -0.6% | +1.9% | **+19.0%** | `$181,822` |
| **2020** | +1.6% | +2.7% | -3.1% | +1.3% | +2.4% | +2.8% | +6.8% | +2.1% | -1.6% | +1.3% | +3.5% | +8.9% | **+32.0%** | `$239,927` |
| **2021** | +2.5% | +1.4% | +1.3% | -3.7% | +2.4% | -2.7% | +2.5% | +1.4% | +2.8% | -0.3% | +3.4% | -1.4% | **+9.6%** | `$263,051` |
| **2022** | -0.5% | +5.4% | +2.5% | -3.8% | +0.5% | +3.3% | -2.7% | +1.4% | **-3.5%** | -0.3% | +0.3% | +0.1% | **+2.2%** | `$268,957` |
| **2023** | +6.5% | +1.0% | +4.2% | +0.1% | +2.2% | +4.3% | +1.2% | +1.7% | -0.1% | -2.4% | +7.7% | -1.1% | **+27.8%** | `$343,762` |
| **2024** | -0.4% | +3.2% | +7.4% | -1.1% | +5.9% | +5.8% | **+10.6%** | +4.7% | +2.0% | +1.0% | -0.8% | -3.7% | **+39.6%** | `$480,026` |
| **2025** | +3.2% | +0.4% | -0.1% | +1.9% | +2.3% | +6.5% | -0.6% | +8.8% | +9.2% | +8.5% | +2.7% | -2.0% | **+48.3%** | `$711,825` |
| **2026** | +4.8% | -1.7% | +0.5% | +1.8% | +4.9% | +1.2% | -3.2% | +5.6% | -1.5% | +1.9% | +0.8% | — | **+15.8%** | **`$824,636`** |

---

## 2. Clean 2-Account Matrix (`9E + C1 + C2`, Real Frictions & Swaps, `% Risk` Only)

### Way 1 — Personal Account (`ICMarkets MT5`, `Unrestricted`, `BTCUSD CFD Base 20%/yr`)
| Portfolio Choice (`+ C1 + C2` on `BTCUSD` `0.15%` Base Risk) | `2018–26` `1.0×` (`CAGR / 1H DD / Sh`) | `2015–26` `1.0× %` (`1H DD`) | `2015–26` `1.5× %` (`1H DD`) | *(If Crypto on Exchange Perp `1.5×`)* |
| :--- | :---: | :---: | :---: | :---: |
| **Choice 1: `Baseline 9E + C1 + C2`** | `$603,736` (`22.50% / -10.9% / 1.91`) | `$792,410` (`-10.9%`) | `$2,094,580` (`-15.9%`) | `$2,241,114` (`-15.3%`) |
| **Choice 2: `R6 Tilt ★ + C1 + C2`** | **`$625,622` (`22.99% / -8.1% / 1.95`)** | **`$824,636` (`-8.3%`)** | **`$2,228,684` (`-12.2%`)** | **`$2,384,711` (`-12.2%`)** |
| **Choice 3: `R5 Prop-Shield + C1 + C2`** | `$405,497` (`17.12% / -6.2% / 1.86`) | `$502,625` (`-6.2%`) | `$1,086,778` (`-9.1%`) | `$1,163,550` (`-9.0%`) |

### Way 2 — Prop Account (`The5ers High Stakes`, `Rule B`, `Strict $4,000 Cap`, `CFD Base 20%/yr`)
> **Note on The5ers Scaling vs `$4,000` Cap:** Each `+10%` profit step scales capital (`$100k → $500k`), profit split (`80% → 100%`), risk per trade, and daily dollar drawdown allowance (`4%` of active tier = `-$20,000` at `$500k`)—allowing a scaled account to reliably hit the **`$4,000` monthly withdrawal cap** (`$48,000/yr`) every month instead of `$1k–$2k` checks, even though the per-cycle High Stakes withdrawal ceiling stays `$4,000`.

| Choice (`+ C1 + C2`, `Rule B`) | Preset (`P1/P2 -> Fd`) | `1H` Historical Net (`3×` Accts) | Checks / **Blows (Ev/Fd)** / MaxTier | **Bought Every Day (`2018–26`, `2,135d`)** Clean% \| Clean `Avg / Med` (`P10–P90`) \| Retry `Avg / Med` | **`5,000`-Path MC (`18–26` `11E`)** Clean% \| Clean `Med` \| Retry `Avg / Med` | `1-Yr` / `11.83-Yr` MC Cash Med |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Choice 1: `Baseline 9E`** | `Safe` (`1.50/1.25->1.00×`) | `+$145,008` (`+$435.0k`) | `54` / `0/1` / `$250k` | `80.2%` \| `166.2d / 156.6d` (`58–299d`) \| `195.1d / 174.0d` | `57.9%` \| `143.5d` \| `199.9d / 165.3d` | `$4,703` / `$368,608` |
| | `Sweet` (`2.00/1.50->1.25×`) | `+$160,049` (`+$480.1k`) | `55` / `5/3` / `$300k` | `74.2%` \| `122.8d / 103.0d` (`44–244d`) \| `152.2d / 127.6d` | `38.8%` \| `98.6d` \| `153.5d / 121.8d` | `$7,711` / `$425,547` |
| **Choice 2: `R6 Tilt` ★** | **`Safe` ★** (`1.50/1.25->1.00×`) | **`+$226,585`** (`+$679.8k`) | `69` / **`0/0`** / **`$500k`** | **`94.7%`** \| `197.4d / 166.8d` (`61–387d`) \| `198.1d / 169.7d` | `72.0%` \| `149.3d` \| `195.3d / 162.4d` | `$5,138` / `$400,892` |
| | **`Sweet`** (`2.00/1.50->1.25×`) | `+$204,681` (`+$614.0k`) | `65` / `3/2` / **`$500k`** | **`84.9%`** \| `141.9d / 113.1d` (`45–284d`) \| `153.8d / 124.7d` | `53.2%` \| `104.4d` \| `153.1d / 121.8d` | **`$8,284`** / **`$447,134`** |
| **Choice 3: `R5 Prop-Shield`** | `Safe` (`1.50/1.25->1.00×`) | `+$208,624` (`+$625.9k`) | `66` / `1/0` / `$450k` | **`99.1%`** \| `225.7d / 201.5d` (`84–407d`) \| `226.0d / 201.5d` | **`91.9%`** \| `200.1d` \| `236.5d / 204.4d` | `$2,945` / `$341,937` |
| | **`Sweet` ★** (`2.00/1.50->1.25×`) | **`+$264,031`** (**`+$792.1k`**) | **`75` / `0/0` / `$500k`** | **`96.3%`** \| `176.9d / 152.2d` (`61–338d`) \| `180.9d / 156.6d` | **`81.8%`** \| `149.3d` \| `186.7d / 156.6d` | `$5,416` / `$406,346` |

---

## 3. Exact Nov 30, 2026 The5ers High Stakes Spec Audit (Margin, Swap-Free Pro & Monthly Salary)

Audited via [`scripts/run_the5ers_nov2026_exact_audit.py`](../scripts/run_the5ers_nov2026_exact_audit.py) using The5ers' exact live symbol & payout specification:
* **Commissions:** FX `$4/lot` RT | Indices `$0` (`4%` margin = `1:25`, `X3` weekend swap) | Gold `0.002%` per side (`0.004%` RT) | Bitcoin `0.06%` per side (`0.12%` RT) + `0.05%` spread (`50%` margin = `1:2`).
* **Exact Profitable Day:** `min(Midnight Balance, Midnight Equity) - Previous Day Balance >= 0.5%` (`$500` on `$100k`).
* **Swap-Free Pro Stage & Official Monthly Fixed Salary (`Nov 30, 2026` FAQ):**
  * **Swap-Free Pro:** P1 & P2 Eval pay standard overnight swaps; upon Funded Pro stage (`help@the5ers.com`), overnight swaps become `$0` (ask support whether multi-day admin holding fees apply).
  * **Monthly Fixed Salary Paycheck:** Reaching `$350,000` tier unlocks **`+$4,000/mo`** fixed paycheck; reaching `$500,000` tier unlocks **`+$10,000/mo`** fixed paycheck (on top of the `$4,000/mo` trading withdrawal cap = `$14,000/mo` / `$168,000/yr` at `$500k` on a single `$100k` account!).

| Best Choice (`Rule B` Enforced) | Preset (`P1/P2->Fd`) | Peak Margin Used | **1. Standard Swaps ON** (`3×`, Blows, Tier) | **2. Swap-Free PRO** (`$4k` Cap, `3×`, Chks) | **3. Swap-Free PRO + Official Fixed Salary (`$350k/$500k`)** |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Choice 3 (`R5 Shield` + `C1+C2`) ★** | **`Sweet` (`2.00/1.50->1.25`)** | **`30.4%`** | **`+$258,370`** (`+$775.1k`, **`0/0`**, `$500k`) | **`+$309,174`** (`+$927.5k`, `86` chks, **`0/0`**) | **`+$309,174` Trade + `+$416,000` Salary = `+$725,174`** (`+$2.18M` @ `3×`) |
| **Choice 2 (`R6 Tilt` + `C1+C2`) ★** | **`Safe` (`1.50/1.25->1.00`)** | **`30.5%`** | **`+$226,737`** (`+$680.2k`, **`0/0`**, `$500k`) | **`+$293,381`** (`+$880.1k`, `85` chks, **`0/0`**) | **`+$293,381` Trade + `+$396,000` Salary = `+$689,381`** (`+$2.07M` @ `3×`) |
| Choice 2 (`R6 Tilt` + `C1+C2`) | `Sweet` (`2.00/1.50->1.25`) | `37.8%` | `+$204,771` (`+$614.3k`, `3/2`, `$450k`) | `+$243,593` (`+$730.8k`, `75` chks, `3/2`) | `+$243,593` Trade + `+$196,000` Salary = `+$439,593` (`+$1.32M` @ `3×`) |
| Choice 3 (`R5 Shield` + `C1+C2`) | `Safe` (`1.50/1.25->1.00`) | `26.9%` | `+$207,895` (`+$623.7k`, `1/0`, `$450k`) | `+$270,610` (`+$811.8k`, `77` chks, `1/0`) | `+$270,610` Trade + `+$278,000` Salary = `+$548,610` (`+$1.65M` @ `3×`) |
| *Check `12E` (+ `E10 SPX BB`)* | *Choice 3 `Sweet`* | `30.2%` | `+$263,683` (`1/0` blow) | `+$288,810` (`1/0` blow — **worse**) | `+$640,810` (`1/0` blow — keep `E10` OFF) |

### Year-by-Year Ledger (`1×` `$100K` Account, Swap-Free PRO + Official Fixed Salary)
| Year | **`Choice 3 Sweet` (`0/0` Blows)** Trade \| Salary \| **Total** (Tier) | **`Choice 2 Safe` (`0/0` Blows)** Trade \| Salary \| **Total** (Tier) |
| :---: | :---: | :---: |
| **2015–16** | `$0` \| `$0` \| **`$0`** (`$100k`) | `$1,671` \| `$0` \| **`$1,671`** (`$100k`) |
| **2017** | `$10,555` \| `$0` \| **`$10,555`** (`$125k`) | `$12,190` \| `$0` \| **`$12,190`** (`$125k`) |
| **2018** | `$15,762` \| `$0` \| **`$15,762`** (`$150k`) | `$12,960` \| `$0` \| **`$12,960`** (`$150k`) |
| **2019** | `$14,804` \| `$0` \| **`$14,804`** (`$175k`) | `$20,166` \| `$0` \| **`$20,166`** (`$200k`) |
| **2020** | `$32,955` \| `$0` \| **`$32,955`** (`$250k`) | `$29,426` \| `$0` \| **`$29,426`** (`$300k`) |
| **2021** | `$32,573` \| `$0` \| **`$32,573`** (`$300k`) | `$33,288` \| `$0` \| **`$33,288`** (`$300k`) |
| **2022** | `$18,525` \| `$40,000` \| **`$58,525`** (`$350k`) | `$12,000` \| `$44,000` \| **`$56,000`** (`$350k`) |
| **2023** | `$48,000` \| `$48,000` \| **`$96,000`** (`$450k`) | `$35,680` \| `$48,000` \| **`$83,680`** (`$400k`) |
| **2024** | `$48,000` \| `$108,000` \| **`$156,000`** (`$500k`) | `$48,000` \| `$84,000` \| **`$132,000`** (`$500k`) |
| **2025** | `$48,000` \| `$120,000` \| **`$168,000`** (`$500k`) | `$48,000` \| `$120,000` \| **`$168,000`** (`$500k`) |
| **2026** *(10m)* | `$40,000` \| `$100,000` \| **`$140,000`** (`$500k`) | `$40,000` \| `$100,000` \| **`$140,000`** (`$500k`) |

---

## 4. Exact Daily / Weekly / Monthly Trade Frequency (`2018–2026` Overlap, `Rule B`)

Reproduced via [`scripts/run_11e_daily_eval_and_freq_audit.py`](../scripts/run_11e_daily_eval_and_freq_audit.py) across `2018-01 → 2026-10` (`8.83` years):

| Metric | **Choice 2 (`R6 Tilt` ★ + `C1 + C2`, `Rule B`)** | **Choice 3 (`R5 Prop-Shield` + `C1 + C2`, `Rule B`)** |
| :--- | :---: | :---: |
| **Total Trades (`8.83` yrs)** | **`3,827`** (`433.4/yr`) | **`2,743`** (`310.7/yr`) |
| **Trades / Trading Day (`Mon–Fri`)** | **`1.59` avg** \| Med **`1`** (`P90 = 3`, Max **`8`**) | **`1.14` avg** \| Med **`1`** (`P90 = 3`, Max **`6`**) |
| **Zero-Trade Weekdays (`Mon–Fri`)** | `22.0%` quiet weekdays | `33.5%` quiet weekdays |
| **Trades / Calendar Day (`incl. Weekends`)** | **`1.19` avg** (`40.2%` zero-trade days) | **`0.85` avg** (`49.2%` zero-trade days) |
| **Trades / Week & / Month** | **`8.3 / wk`** \| **`36.1 / mo`** | **`6.0 / wk`** \| **`25.9 / mo`** |

* **Choice 2 (`36.1/mo`):** `DAX 15m` `7.4/mo` (`783`), `EURUSD 1h` `5.3/mo` (`557`), `NQ 15m` `4.8/mo` (`507`), `JPX 30m` `4.5/mo` (`480`), `C1 BTC 1h` `4.5/mo` (`478`), `Gold 1H EMA` `4.0/mo` (`420`), `Gold 1H BB` `2.2/mo` (`238`), `Gold Manip` `1.2/mo` (`127`), `SPX 4h` `0.9/mo` (`95`), `C2 BTC 4h` `0.7/mo` (`78`), `NQ 4h BB` `0.6/mo` (`64`).
* **Choice 3 (`25.9/mo`):** `DAX 15m` `5.2/mo` (`547`), `C1 BTC 1h` `4.5/mo` (`478`), `Gold 1H BB` `3.1/mo` (`333`), `JPX 30m` `2.8/mo` (`297`), `NQ 15m` `2.7/mo` (`288`), `Gold 1H EMA` `2.3/mo` (`243`), `EURUSD 1h` `2.0/mo` (`216`), `Gold Manip` `1.3/mo` (`136`), `C2 BTC 4h` `0.7/mo` (`78`), `NQ 4h BB` `0.7/mo` (`74`), `SPX 4h` `0.5/mo` (`53`).

---

## 5. Running `v4.30` on Your The5ers Competition / Eval Account (`Day-1 Setup`)
Attach [`mt5/ConfigE_10Engine_Master_EA.mq5`](../mt5/ConfigE_10Engine_Master_EA.mq5) (`v4.30`) to a single clean chart (`XAUUSD M15` or `H1`):
1. **`InpMode`:** Pick **`MODE_5ERS_SWEET_P1`** (`2.00×` aggressive test / competition growth: `0.84%/0.46%` GM, `0.36%/0.20%` Trend, `0.30%` MR & `BTC C1/C2`) OR **`MODE_5ERS_SAFE_P1`** (`1.50×`).
2. **`InpPropRuleMode`:** Keep default **`PROP_RULE_B`** (blocks same-symbol opposite trades across `BTCUSD` `C1/C2` and cross-index hedges).
3. **`InpRegimeMode`:** Pick **`REGIME_R6_SMA50_TILT` (Choice 2, Default)** for fastest cash/MC, or **`REGIME_R5_PROP_SHIELD` (Choice 3)** for `96%` zero-blow safety at `2.00×` P1 size (`0/0` blows across 12 yrs).
4. **Engines:** `E1–E9` = `true`, `E10 (SPX_MR)` = `false`, **`InpEnable_BTC_C1 = true`**, **`InpEnable_BTC_C2 = true`**.
5. **Check Market Watch Symbol Names on Login:** Verify the dashboard (`Comment`) resolves **`BTC:`** (`BTCUSD`, `BTCUSDT`, etc.) plus all 6 FX/Metal/Index symbols!
6. **Guards:** Keep `InpUseDailyLossGuard = true` (`InpDailyMaxLossUsd = 3600` for `$100k`), `InpUseNewsGuard = true` (`±5 min`), `InpMaxSpreadRiskFrac = 0.25`. Once Funded (`Pro`), contact `help@the5ers.com` to confirm Swap-Free Pro eligibility & multi-day holding policy.
