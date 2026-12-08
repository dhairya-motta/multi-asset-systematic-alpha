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
   - `C1` (`CFD Base`, `N=480`): Mean `+0.480 R` (**`t = +3.56, p < 0.001`**); OLS slope `-0.0465 R/yr` (**`p = 0.372`**, not significant); `2024–2026` expectancy remains **`+0.393 R/trade`**.
   - `C2` (`CFD Base`, `N=82`): Mean `+0.879 R` (**`t = +3.97, p < 0.001`**); `2024–2026` = **`+0.883 R/trade`**.
   - Combined `11E` (`Choice 2 + C1 + C2`, `N=6,121`): Mean **`+0.239 R`** (**`t = +6.54, p < 0.001`**), OLS slope **`+0.0180 R/yr` (`p = 0.099`)**, rising from `+0.192 R` (`<2024`) to **`+0.368 R` (`2024–26`)**.

---

## 2. Clean 2-Account Matrix (`9E + C1 + C2`, Real Frictions & Swaps, `% Risk` Only)

### Way 1 — Personal Account (`ICMarkets MT5`, `Unrestricted`, `BTCUSD CFD Base 20%/yr`)
| Portfolio Choice (`+ C1 + C2` on `BTCUSD` `0.15%` Base Risk) | `2018–26` `1.0×` (`CAGR / 1H DD / Sh`) | `2015–26` `1.0× %` (`1H DD`) | `2015–26` `1.5× %` (`1H DD`) | *(If Crypto on Exchange Perp `1.5×`)* |
| :--- | :---: | :---: | :---: | :---: |
| **Choice 1: `Baseline 9E + C1 + C2`** | `\$603,736` (`22.50% / -10.9% / 1.91`) | `\$792,410` (`-10.9%`) | `\$2,094,580` (`-15.9%`) | `\$2,241,114` (`-15.3%`) |
| **Choice 2: `R6 Tilt ★ + C1 + C2`** | **`\$625,622` (`22.99% / -8.1% / 1.95`)** | **`\$824,636` (`-8.3%`)** | **`\$2,228,684` (`-12.2%`)** | **`\$2,384,711` (`-12.2%`)** |
| **Choice 3: `R5 Prop-Shield + C1 + C2`** | `\$405,497` (`17.12% / -6.2% / 1.86`) | `\$502,625` (`-6.2%`) | `\$1,086,778` (`-9.1%`) | `\$1,163,550` (`-9.0%`) |

### Way 2 — Prop Account (`The5ers High Stakes`, `Rule B`, `Strict $4,000 Cap`, `CFD Base 20%/yr`)
> **Note on The5ers Scaling vs `\$4,000` Cap:** Each `+10%` profit step scales capital (`\$100k → \$500k`), profit split (`80% → 100%`), risk per trade, and daily dollar drawdown allowance (`4%` of active tier = `-\$20,000` at `\$500k`)—allowing a scaled account to reliably hit the **`\$4,000` monthly withdrawal cap** (`\$48,000/yr`) every month instead of `\$1k–\$2k` checks, even though the per-cycle High Stakes withdrawal ceiling stays `\$4,000`.

| Choice (`+ C1 + C2`, `Rule B`) | Preset (`P1/P2 -> Fd`) | `1H` Historical Net (`3×` Accts) | Checks / **Blows (Ev/Fd)** / MaxTier | **Bought Every Day (`2018–26`, `2,135d`)** Clean% \| Clean `Avg / Med` (`P10–P90`) \| Retry `Avg / Med` | **`5,000`-Path MC (`18–26` `11E`)** Clean% \| Clean `Med` \| Retry `Avg / Med` | `1-Yr` / `11.83-Yr` MC Cash Med |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Choice 1: `Baseline 9E`** | `Safe` (`1.50/1.25->1.00×`) | `+\$145,008` (`+\$435.0k`) | `54` / `0/1` / `\$250k` | `80.2%` \| `166.2d / 156.6d` (`58–299d`) \| `195.1d / 174.0d` | `57.9%` \| `143.5d` \| `199.9d / 165.3d` | `\$4,703` / `\$368,608` |
| | `Sweet` (`2.00/1.50->1.25×`) | `+\$160,049` (`+\$480.1k`) | `55` / `5/3` / `\$300k` | `74.2%` \| `122.8d / 103.0d` (`44–244d`) \| `152.2d / 127.6d` | `38.8%` \| `98.6d` \| `153.5d / 121.8d` | `\$7,711` / `\$425,547` |
| **Choice 2: `R6 Tilt` ★** | **`Safe` ★** (`1.50/1.25->1.00×`) | **`+\$226,585`** (`+\$679.8k`) | `69` / **`0/0`** / **`\$500k`** | **`94.7%`** \| `197.4d / 166.8d` (`61–387d`) \| `198.1d / 169.7d` | `72.0%` \| `149.3d` \| `195.3d / 162.4d` | `\$5,138` / `\$400,892` |
| | **`Sweet`** (`2.00/1.50->1.25×`) | `+\$204,681` (`+\$614.0k`) | `65` / `3/2` / **`\$500k`** | **`84.9%`** \| `141.9d / 113.1d` (`45–284d`) \| `153.8d / 124.7d` | `53.2%` \| `104.4d` \| `153.1d / 121.8d` | **`\$8,284`** / **`\$447,134`** |
| **Choice 3: `R5 Prop-Shield`** | `Safe` (`1.50/1.25->1.00×`) | `+\$208,624` (`+\$625.9k`) | `66` / `1/0` / `\$450k` | **`99.1%`** \| `225.7d / 201.5d` (`84–407d`) \| `226.0d / 201.5d` | **`91.9%`** \| `200.1d` \| `236.5d / 204.4d` | `\$2,945` / `\$341,937` |
| | **`Sweet` ★** (`2.00/1.50->1.25×`) | **`+\$264,031`** (**`+\$792.1k`**) | **`75` / `0/0` / `\$500k`** | **`96.3%`** \| `176.9d / 152.2d` (`61–338d`) \| `180.9d / 156.6d` | **`81.8%`** \| `149.3d` \| `186.7d / 156.6d` | `\$5,416` / `\$406,346` |

---

## 3. Exact Nov 30, 2026 The5ers High Stakes Spec Audit (Margin, Swap-Free Pro & Monthly Salary)

Audited via [`scripts/run_the5ers_nov2026_exact_audit.py`](../scripts/run_the5ers_nov2026_exact_audit.py) using The5ers' exact live symbol & payout specification:
* **Commissions:** FX `\$4/lot` RT | Indices `\$0` (`4%` margin = `1:25`, `X3` weekend swap) | Gold `0.002%` per side (`0.004%` RT) | Bitcoin `0.06%` per side (`0.12%` RT) + `0.05%` spread (`50%` margin = `1:2`).
* **Exact Profitable Day:** `min(Midnight Balance, Midnight Equity) - Previous Day Balance >= 0.5%` (`\$500` on `\$100k`).
* **Swap-Free Pro Stage & Official Monthly Fixed Salary (`Nov 30, 2026` FAQ):**
  * **Swap-Free Pro:** P1 & P2 Eval pay standard overnight swaps; upon Funded Pro stage (`help@the5ers.com`), overnight swaps become `\$0` (ask support whether multi-day admin holding fees apply).
  * **Monthly Fixed Salary Paycheck:** Reaching `\$350,000` tier unlocks **`+\$4,000/mo`** fixed paycheck; reaching `\$500,000` tier unlocks **`+\$10,000/mo`** fixed paycheck (on top of the `\$4,000/mo` trading withdrawal cap = `\$14,000/mo` / `\$168,000/yr` at `\$500k` on a single `\$100k` account!).

| Best Choice (`Rule B` Enforced) | Preset (`P1/P2->Fd`) | Peak Margin Used | **1. Standard Swaps ON** (`3×`, Blows, Tier) | **2. Swap-Free PRO** (`\$4k` Cap, `3×`, Chks) | **3. Swap-Free PRO + Official Fixed Salary (`\$350k/\$500k`)** |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Choice 3 (`R5 Shield` + `C1+C2`) ★** | **`Sweet` (`2.00/1.50->1.25`)** | **`30.4%`** | **`+\$258,370`** (`+\$775.1k`, **`0/0`**, `\$500k`) | **`+\$309,174`** (`+\$927.5k`, `86` chks, **`0/0`**) | **`+\$309,174` Trade + `+\$416,000` Salary = `+\$725,174`** (`+\$2.18M` @ `3×`) |
| **Choice 2 (`R6 Tilt` + `C1+C2`) ★** | **`Safe` (`1.50/1.25->1.00`)** | **`30.5%`** | **`+\$226,737`** (`+\$680.2k`, **`0/0`**, `\$500k`) | **`+\$293,381`** (`+\$880.1k`, `85` chks, **`0/0`**) | **`+\$293,381` Trade + `+\$396,000` Salary = `+\$689,381`** (`+\$2.07M` @ `3×`) |
| Choice 2 (`R6 Tilt` + `C1+C2`) | `Sweet` (`2.00/1.50->1.25`) | `37.8%` | `+\$204,771` (`+\$614.3k`, `3/2`, `\$450k`) | `+\$243,593` (`+\$730.8k`, `75` chks, `3/2`) | `+\$243,593` Trade + `+\$196,000` Salary = `+\$439,593` (`+\$1.32M` @ `3×`) |
| Choice 3 (`R5 Shield` + `C1+C2`) | `Safe` (`1.50/1.25->1.00`) | `26.9%` | `+\$207,895` (`+\$623.7k`, `1/0`, `\$450k`) | `+\$270,610` (`+\$811.8k`, `77` chks, `1/0`) | `+\$270,610` Trade + `+\$278,000` Salary = `+\$548,610` (`+\$1.65M` @ `3×`) |
| *Check `12E` (+ `E10 SPX BB`)* | *Choice 3 `Sweet`* | `30.2%` | `+\$263,683` (`1/0` blow) | `+\$288,810` (`1/0` blow — **worse**) | `+\$640,810` (`1/0` blow — keep `E10` OFF) |

### Year-by-Year Ledger (`1×` `\$100K` Account, Swap-Free PRO + Official Fixed Salary)
| Year | **`Choice 3 Sweet` (`0/0` Blows)** Trade \| Salary \| **Total** (Tier) | **`Choice 2 Safe` (`0/0` Blows)** Trade \| Salary \| **Total** (Tier) |
| :---: | :---: | :---: |
| **2015–16** | `\$0` \| `\$0` \| **`\$0`** (`\$100k`) | `\$1,671` \| `\$0` \| **`\$1,671`** (`\$100k`) |
| **2017** | `\$10,555` \| `\$0` \| **`\$10,555`** (`\$125k`) | `\$12,190` \| `\$0` \| **`\$12,190`** (`\$125k`) |
| **2018** | `\$15,762` \| `\$0` \| **`\$15,762`** (`\$150k`) | `\$12,960` \| `\$0` \| **`\$12,960`** (`\$150k`) |
| **2019** | `\$14,804` \| `\$0` \| **`\$14,804`** (`\$175k`) | `\$20,166` \| `\$0` \| **`\$20,166`** (`\$200k`) |
| **2020** | `\$32,955` \| `\$0` \| **`\$32,955`** (`\$250k`) | `\$29,426` \| `\$0` \| **`\$29,426`** (`\$300k`) |
| **2021** | `\$32,573` \| `\$0` \| **`\$32,573`** (`\$300k`) | `\$33,288` \| `\$0` \| **`\$33,288`** (`\$300k`) |
| **2022** | `\$18,525` \| `\$40,000` \| **`\$58,525`** (`\$350k`) | `\$12,000` \| `\$44,000` \| **`\$56,000`** (`\$350k`) |
| **2023** | `\$48,000` \| `\$48,000` \| **`\$96,000`** (`\$450k`) | `\$35,680` \| `\$48,000` \| **`\$83,680`** (`\$400k`) |
| **2024** | `\$48,000` \| `\$108,000` \| **`\$156,000`** (`\$500k`) | `\$48,000` \| `\$84,000` \| **`\$132,000`** (`\$500k`) |
| **2025** | `\$48,000` \| `\$120,000` \| **`\$168,000`** (`\$500k`) | `\$48,000` \| `\$120,000` \| **`\$168,000`** (`\$500k`) |
| **2026** *(10m)* | `\$40,000` \| `\$100,000` \| **`\$140,000`** (`\$500k`) | `\$40,000` \| `\$100,000` \| **`\$140,000`** (`\$500k`) |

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
