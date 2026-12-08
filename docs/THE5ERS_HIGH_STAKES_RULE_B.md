# The5ers High Stakes `$100K` (`9E` + `Rule B` + Real CFD Swaps + Strict `\$4,000` Payout Cap)

Audited across **`2015-01-01` to `2026-11-13`** (`11.86` years, `4,271` `Rule B` trades across `9` surviving engines — dropping `E10 SPX 4H BB30`, which lost `86%` to CFD swaps) with **empirical `ICMarkets` CFD overnight swaps (`-$64,901` over `11.86` yrs)** and **strict `\$4,000` max withdrawal cap across all tiers**. Reproduce via `python scripts/run_9e_realistic_audit.py` and `python scripts/run_the5ers_rule_b_audit.py`.

---

## 1. Exact Rules for The5ers High Stakes (`$100K` `2-Step Standard`)

| Parameter | Step 1 (Eval P1) | Step 2 (Eval P2) | Pro Trader (Funded & Scaled) |
| :--- | :---: | :---: | :---: |
| **Starting Account Size** | `\$100,000` | `\$100,000` | `\$100,000` → scales up to **`\$500,000`** |
| **Max Trading Period** | **Unlimited** | **Unlimited** | **Unlimited** *(30-day inactivity rule)* |
| **Profit Target** | **`+8%`** (`+\$8,000`) | **`+5%`** (`+\$5,000`) | **`+10%`** cumulative profit per scaling step |
| **Min Profitable Days** | **`3` days** (`>= +0.5%` / `+\$500` net closed/day) | **`3` days** (`>= +\$500` net closed/day) | **`3` days** (`>= +0.5%` active tier/day) for scaling |
| **Maximum Daily Loss (`4%`)** | **`-\$4,000`** from `00:00` MT5 `max(Balance, Equity)` | **`-\$4,000`** from `00:00` MT5 `max(Balance, Equity)` | **`4%` of active tier** (`-\$4,000` @ `\$100k`, `-\$5,000` @ `\$125k`, etc.) |
| **Maximum Loss (`8%` Static)** | **`\$92,000` equity floor** (`-\$8,000`) | **`\$92,000` equity floor** (`-\$8,000`) | **`8%` static floor** below active tier (`\$92k` @ `\$100k`) |
| **Cost / Refund** | **`\$455`** upfront | `\$40` Step-1 reward credited | **`\$455` full refund** credited upon Step 2 pass |
| **Payout Cap & Min Withdrawal** | — | — | **`\$4,000` strict payout cap** per cycle (`\$500` min), `14`-day cycle, `80% → 100%` split. Scaling raises tier (`\$100k → \$500k`), profit split, risk & `4%` daily dollar DD (`-\$20,000` @ `\$500k`), **plus official Fixed Monthly Salary (`+\$4k/mo` @ `\$350k`, `+\$10k/mo` @ `\$500k`)** and optional **Swap-Free Pro Stage** via `help@the5ers.com` — pushing `11E` Choice 3 `Sweet` (`0/0` blows) to **`+\$309,174` Trade / `+\$725,174` w/ Salary**! See [`CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md`](CRYPTO_11E_PORTFOLIO_AND_VALIDATION.md). |
| **Scaling Rule (`the5ers.com`)** | — | — | Withdrawals do **NOT** reset scaling progress; every `+10%` cumulative net profit + `3` profitable days steps tier up (`\$100k→\$125k→\$150k→\$175k→\$200k→…→\$500k`) |
| **News Trading Rule** | **Strict `±2 min` ban** around red-folder news | Same (`±2 min`) | Same (`±2 min`; applies to market **and** pending limit fills!) |
| **EA, Swaps & Leverage** | Custom EAs allowed (`must own source`, visible SL); weekend holding allowed (**carries high index swap**) | `~1:25` indices, `1:100` FX | No tick-scalping, HFT, rollover arb, cross-account/cross-firm hedging, or synthetic hedge day-manufacturing |

---

## 2. How to Trade Your The5ers Account Starting Today (Day-1 Runbook)

Use [`mt5/ConfigE_10Engine_Master_EA.mq5`](../mt5/ConfigE_10Engine_Master_EA.mq5) (**`v4.21`**, `0 errors, 0 warnings`) across `9E` (`InpEnable_SPX_MR = false`):

1. **Free The5ers MT5 Demo First (`2–4` Weeks):** Verify all 6 Market Watch symbols (`XAUUSD`, `USTEC/NAS100`, `DE40/DAX30`, `US500/SPX500`, `JP225/JPN225`, `EURUSD`), check **The5ers' live `Swap Long / Swap Short` rates**, verify `1:25` margin & `StopsLevel` on Gold (`E1`), and run `v4.21` in The5ers MT5 Strategy Tester (`1-minute OHLC`) first.
2. **EA Configuration (`InpPropRuleMode = PROP_RULE_B`, `InpUseNewsGuard = true`, `InpNewsBufferMin = 5`):**
   - **Recommended Growth (`Sweet` — `\$146,482` `1H` / `\$291,133` MC Med w/ Real Swaps & `\$4k` Cap):**  
     `MODE_5ERS_SWEET_P1` (`2.00×`) → `MODE_5ERS_SWEET_P2` (`1.50×`) → `MODE_5ERS_SWEET_FD` (`1.25×`) | `InpDailyMaxLossUsd = 3600` (`\$100k` tier).
   - **Conservative (`Safe` — `\$122,993` `1H` / `\$223,350` MC Med w/ Real Swaps & `\$4k` Cap, `1/1` blow):**  
     `MODE_5ERS_SAFE_P1` (`1.50×`) → `MODE_5ERS_SAFE_P2` (`1.25×`) → `MODE_5ERS_SAFE_FD` (`1.00×`).
3. **Rule #1 While Funded — Take Payouts ONLY at Month-End (`<= \$4,000` per Cycle):**  
   Withdrawing every `14` days strips your drawdown cushion and slashes net cash by `~40%` (`\$91.8k` vs `\$146.5k` on `Sweet`; `\$72.5k` vs `\$123.0k` on `Safe`). Leaving intramonth profits in the balance until Month-End absorbs normal pullbacks while excess above `\$4,000` rolls smoothly into the next month's `\$4,000` cap!
4. **Update Two Inputs on Each Tier Upgrade:**  
   `\$100k`: `InpPropRefCapital=100000`, `InpDailyMaxLossUsd=3600` | `\$125k`: `125000` / `4500` | `\$150k`: `150000` / `5400` | `\$200k`: `200000` / `7200`.

---

## 3. Eval Pass Time (`10,000`-Path MC | `9E` + `Rule B` + Real CFD Swaps, Calendar Days)

| Preset & Stage | Single-Try Pass Rate | `P10` | `P25` | **Median (`P50`)** | **Mean** | `P75` | `P90` | Mean Attempts (`Net Fail Cost`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`9E Sweet` (`2.00/1.50`) — P1 (`+8%` & `3d`)** | `76.8%` | `18.8d` | `31.9d` | **`58.0d`** (`~1.9m`) | `76.9d` | `101.5d` | `160.9d` | — |
| **`9E Sweet` (`2.00/1.50`) — P2 (`+5%` & `3d`)** | `86.2% \| P1` | `13.0d` | `24.6d` | **`47.8d`** (`~1.6m`) | `71.5d` | `94.2d` | `162.3d` | — |
| **`9E Sweet` — Clean Total (`P1+P2`)** | **`66.2%`** | `50.7d` | `79.7d` | **`124.6d`** (`~4.1m`) | **`147.8d`** | `192.8d` | `275.4d` | `1.52×` (`\$238`) |
| **`9E Sweet` — Funded #1 (w/ Retries)** | `100%` | `59.4d` | `98.6d` | **`166.7d`** (`~5.5m`) | **`208.5d`** | `273.9d` | `411.6d` | `\$693` gross upfront |
| **`9E Safe` (`1.50/1.25`) — P1 (`+8%` & `3d`)** | `82.7%` | `29.0d` | `50.7d` | **`91.3d`** (`~3.0m`) | `118.5d` | `158.0d` | `243.5d` | — |
| **`9E Safe` (`1.50/1.25`) — P2 (`+5%` & `3d`)** | `88.9% \| P1` | `17.4d` | `31.9d` | **`65.2d`** (`~2.1m`) | `94.2d` | `126.1d` | `208.7d` | — |
| **`9E Safe` — Clean Total (`P1+P2`)** | **`73.5%`** | `76.8d` | `116.0d` | **`182.6d`** (`~6.0m`) | **`213.3d`** | `278.3d` | `391.3d` | `1.36×` (`\$166`) |
| **`9E Safe` — Funded #1 (w/ Retries)** | `100%` | `87.0d` | `136.2d` | **`223.2d`** (`~7.3m`) | **`276.9d`** | `359.5d` | `539.2d` | `\$621` gross upfront |

---

## 4. Month-Wise Prop Firm Ledgers (`9E` + `Rule B` + Real CFD Swaps + Strict `\$4,000` Payout Cap | `1H` Continuous)

### A. **`9E Sweet ★` (`2.00× / 1.50× -> 1.25×` | Month-End + Scaling + Strict `\$4k` Cap)**
- **Result (`11.86` yrs):** **`\$146,482` Net** (`\$439,445` at `3×`) | **`47` Checks** (`Avg \$3,165`, `MaxChk \$4,000`, `25` cap hits) | Fees `\$3,640` / Ref `\$1,365` | `5 / 2` Blows | `73.6%` Funded | `MaxTier \$300k`.
- *(Compare **`14-Day` Cycle** same rules: **`\$91,788` Net**, `67` checks avg `\$1,411`, `6 / 3` blows, `64.1%` funded, `MaxTier \$200k`.)*

| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **`\$100k` Net** | **`\$300k` Net** | End Tier |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | `P1` | `P1` | `FAIL` | `P1` | `P1` | `P2` | `P2` | `P2` | `FAIL` | `P1` | `P1` | `P2` | **`\$0`** | `\$0` | `100k` |
| **2016** | `FAIL` | `P1` | `P1` | `P2` | `P2` | `\$983` | `.` | `\$843` | `.` | `.` | `.` | `FAIL` | **`\$1,826`** | `\$5,479` | `100k` |
| **2017** | `P1` | `P2` | `P2` | `P2` | `FAIL` | `P1` | `P1` | `P1` | `FUND` | `\$3,528` | `\$1,718` | `.` | **`\$5,246`** | `\$15,737` | `100k` |
| **2018** | `\$1,301` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | **`\$1,301`** | `\$3,903` | `125k` |
| **2019** | `\$3,910` | `\$883` | `\$3,496` | `\$3,931` | `.` | `.` | `.` | `.` | `.` | `\$2,365` | `.` | `.` | **`\$14,585`** | `\$43,754` | `150k` |
| **2020** | `\$2,340` | `.` | `.` | `.` | `\$2,250` | `.` | `\$4,000` | `\$1,533` | `.` | `.` | `.` | `\$4,000` | **`\$14,123`** | `\$42,368` | `175k` |
| **2021** | `\$4,000` | `\$4,000` | `.` | `.` | `\$3,406` | `.` | `.` | `\$1,664` | `.` | `.` | `\$3,518` | `.` | **`\$16,588`** | `\$49,764` | `200k` |
| **2022** | `.` | `.` | `\$4,000` | `.` | `.` | `FAIL` | `P1` | `P1` | `FAIL` | `P1` | `P1` | `P1` | **`\$4,000`** | `\$12,000` | `200k` |
| **2023** | `P1` | `P2` | `P2` | `P2` | `FUND` | `\$1,160` | `.` | `.` | `.` | `.` | `\$4,000` | `.` | **`\$5,160`** | `\$15,480` | `100k` |
| **2024** | `.` | `.` | `\$4,000` | `\$2,180` | `\$1,667` | `\$4,000` | `\$4,000` | `\$4,000` | `\$4,000` | `\$4,000` | `.` | `.` | **`\$27,847`** | `\$83,541` | `175k` |
| **2025** | `\$691` | `.` | `.` | `.` | `\$4,000` | `\$4,000` | `\$1,734` | `\$4,000` | `\$4,000` | `\$4,000` | `\$4,000` | `\$4,000` | **`\$30,426`** | `\$91,277` | `250k` |
| **2026** | `\$4,000` | `\$4,000` | `\$3,655` | `\$4,000` | `\$4,000` | `\$4,000` | `.` | `\$4,000` | `.` | `.` | `.` | — | **`\$27,655`** | `\$82,965` | **`300k`** |

### B. **`9E Safe` (`1.50× / 1.25× -> 1.00×` | Month-End + Scaling + Strict `\$4k` Cap)**
- **Result (`11.86` yrs):** **`\$122,993` Net** (`\$368,979` at `3×`) | **`44` Checks** (`Avg \$2,806`, `MaxChk \$4,000`, `14` cap hits) | Fees `\$1,365` / Ref `\$910` | **`1 / 1` Blow** | **`81.3%` Funded** | `MaxTier \$250k`.
- *(Compare **`14-Day` Cycle** same rules: **`\$72,466` Net**, `0 / 3` blows, `65.6%` funded, `MaxTier \$175k`.)*

| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **`\$100k` Net** | **`\$300k` Net** | End Tier |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | `P1` | `P1` | `P1` | `P1` | `P1` | `P2` | `P2` | `P2` | `P2` | `P2` | `P2` | `P2` | **`\$0`** | `\$0` | `100k` |
| **2016** | `P2` | `P2` | `P2` | `P2` | `P2` | `\$786` | `.` | `\$675` | `.` | `.` | `.` | `.` | **`\$1,461`** | `\$4,383` | `100k` |
| **2017** | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `\$3,436` | `\$2,750` | `\$1,718` | `.` | **`\$7,904`** | `\$23,713` | `125k` |
| **2018** | `\$1,778` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | **`\$1,778`** | `\$5,335` | `125k` |
| **2019** | `\$3,128` | `\$706` | `\$2,578` | `\$3,817` | `.` | `.` | `.` | `.` | `.` | `\$1,892` | `.` | `.` | **`\$12,121`** | `\$36,362` | `150k` |
| **2020** | `\$1,872` | `.` | `.` | `.` | `\$1,800` | `.` | `\$3,378` | `\$1,150` | `.` | `.` | `.` | `\$4,000` | **`\$12,199`** | `\$36,598` | `175k` |
| **2021** | `\$4,000` | `\$1,510` | `.` | `.` | `\$2,503` | `.` | `.` | `\$1,100` | `.` | `.` | `\$2,393` | `.` | **`\$11,506`** | `\$34,519` | `200k` |
| **2022** | `.` | `.` | `\$4,000` | `.` | `.` | `.` | `FAIL` | `P1` | `P1` | `FAIL` | `P1` | `P1` | **`\$4,000`** | `\$12,000` | `200k` |
| **2023** | `P1` | `P2` | `P2` | `P2` | `FUND` | `\$928` | `.` | `.` | `.` | `.` | `\$3,732` | `.` | **`\$4,660`** | `\$13,981` | `100k` |
| **2024** | `.` | `.` | `\$4,000` | `.` | `\$3,282` | `\$3,291` | `\$4,000` | `\$4,000` | `\$4,000` | `\$3,216` | `.` | `.` | **`\$25,789`** | `\$77,366` | `150k` |
| **2025** | `.` | `.` | `.` | `.` | `\$2,390` | `\$3,521` | `.` | `\$4,000` | `\$4,000` | `\$4,000` | `\$4,000` | `\$4,000` | **`\$25,911`** | `\$77,734` | `200k` |
| **2026** | `\$4,000` | `\$2,614` | `.` | `\$1,213` | `\$4,000` | `\$970` | `.` | `\$3,320` | `.` | `.` | `.` | — | **`\$16,118`** | `\$48,353` | **`250k`** |

---

## 5. `5,000`-Path Payout Monte Carlo (`9E` + `Rule B` + Real CFD Swaps + Strict `\$4,000` Cap)

| Profile (`Month-End + Scaling + \$4k Cap`) | Horizon | Checks Med | Check Med (`\$4k` Cap%) | **`\$100k` Net Med (`P10 → P90`)** | `$/mo` (`$100k` / `$300k`) | Blows (`Ev/Fd`) | Med Max Tier | `P(Net>0)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`9E Sweet ★`** (`2.0/1.5->1.25×`) | **`1-Yr`** | `2` | `\$2,834` (`34.0%`) | **`\$5,237`** (`-\$910 → \$18,035`) | `\$436` / `\$1,309` | `0.51 / 0.15` | `\$100k` | `75.1%` |
| | **`2-Yr`** | `7` | `\$3,388` (`42.9%`) | **`\$19,144`** (`\$3,914 → \$44,011`) | `\$798` / `\$2,393` | `0.68 / 0.46` | `\$150k` | `96.2%` |
| | **`5-Yr`** | `25` | `\$4,000` (`61.2%`) | **`\$77,469`** (`\$33,337 → \$152,650`) | `\$1,291` / `\$3,873` | `1.15 / 1.24` | `\$250k` | `99.9%` |
| | **`11.83-Yr`** | `83` | `\$4,000` (`77.8%`) | **`\$291,133`** (`\$133,688 → \$472,592`) | **`\$2,050`** / `\$6,151` | `1.83 / 2.41` | **`\$500k`** | `100.0%` |
| **`9E Safe`** (`1.5/1.25->1.00×`) | **`1-Yr`** | `1` | `\$2,178` (`20.1%`) | **`\$2,685`** (`-\$910 → \$12,578`) | `\$224` / `\$671` | `0.30 / 0.05` | `\$100k` | `63.1%` |
| | **`2-Yr`** | `6` | `\$2,432` (`26.5%`) | **`\$13,119`** (`\$1,455 → \$31,947`) | `\$547` / `\$1,640` | `0.39 / 0.23` | `\$125k` | `92.9%` |
| | **`5-Yr`** | `21` | `\$3,541` (`45.2%`) | **`\$58,055`** (`\$23,788 → \$114,849`) | `\$968` / `\$2,903` | `0.61 / 0.77` | `\$200k` | `99.9%` |
| | **`11.83-Yr`** | `68` | `\$4,000` (`67.9%`) | **`\$223,350`** (`\$101,856 → \$412,897`) | **`\$1,573`** / `\$4,719` | `0.97 / 1.65` | `\$450k` | `100.0%` |

> **Strictest Full-Commission, Directional-Swap & `D1 SMA(50)` Regime Upgrades:** Adding the `$7.05/lot` `XAUUSD` Raw ECN commission and directional MT5 swaps (`DE40 -$10.835/d L`, `XAUUSD -$1.955/d L`) refines `Baseline 9E` `1H` Month-End totals to **`$136,613` Net** (`5/2` blows, `Sweet`) / **`$121,908` Net** (`1/1` blow, `Safe`). Adding **`Choice 2: R6 SMA50 Tilt` (`1.20×/0.65×`)** in EA `v4.22` upgrades **`Safe`** to **`$183,165` Net (`0/0` blows, `87.4%` funded, `$450k` tier)** and **`Sweet`** to **`$151,948` (`3/3` blows, `$333,868` MC Med)** — or **`Choice 3: R5 Prop-Shield`** yields **`$174,051` (`0/0` blows on `Sweet`)**. See [`REGIME_3_CHOICES_AND_SMA50_RULES.md`](REGIME_3_CHOICES_AND_SMA50_RULES.md) and [`PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md`](PERSONAL_100K_UNRESTRICTED_VS_RULE_B.md).

![The5ers High Stakes 9E Rule B Strict 4k Cap MC](../artifacts/the5ers_rule_b_highstakes_mc.png)

---

## 6. Why We Pruned `10E → 9E` (Real CFD Swaps Ablation, `2015–2026`)

| Subset (`Rule B` + **Real CFD Swaps**) | `1.0×` Fixed Net (`11.86y`) | `PF` (`Fwd25`) | Daily Sharpe | Closed `1×` DD | `1H` 5ers `Sweet` (`NoCap / \$4kCap`) | `1H` 5ers `Safe` (`NoCap / \$4kCap`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `10E Baseline` | `\$141,644` | `1.24` (`1.41`) | `1.25` | `-\$17,133` | `\$172,322` / — | `\$127,939` / — |
| **`9E (Drop E10 SPX BB ★)`** | **`\$145,289`** | **`1.25`** (`1.40`) | **`1.30`** | `-\$13,927` | `\$170,590` / **`\$146,482`** | `\$134,086` / **`\$122,993`** |
| `8E (Drop E10 + E8 NQ BB)` | `\$140,043` | `1.25` (`1.38`) | `1.25` | **`-\$12,974`** | `\$141,948` (`3/3`) | `\$117,578` (**`0/1`**) |
| `7E / 6E / 5E` *(Drop JPX/SPX/EUR)* | `\$111k–\$128k` | `1.24–1.25` | `1.15–1.26` | `-\$14.5k–\$15.8k` | `\$97.0k–\$121.7k` | `\$85.6k–\$98.7k` |
