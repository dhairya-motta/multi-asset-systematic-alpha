# The5ers High Stakes `$100K` (`2-Step Standard` | `Rule B` Anti-Hedge + Month-End Scaling Blueprint)

Audited across **`2015-01-01` to `2026-11-13`** (`11.86` years, `4,448` `Rule B` non-hedged trades kept from `5,873` 1m-exact signals) via `python scripts/run_the5ers_rule_b_audit.py`.

---

## 1. Exact Rules for The5ers High Stakes (`$100K` `2-Step Standard`)

| Parameter | Step 1 (Eval P1) | Step 2 (Eval P2) | Pro Trader (Funded & Scaled) |
| :--- | :---: | :---: | :---: |
| **Starting Account Size** | `\$100,000` | `\$100,000` | `\$100,000` → scales up to **`\$500,000`** |
| **Max Trading Period** | **Unlimited** | **Unlimited** | **Unlimited** *(30-day inactivity limit)* |
| **Profit Target** | **`+8%`** (`+\$8,000`) | **`+5%`** (`+\$5,000`) | **`+10%`** per scaling milestone |
| **Min Profitable Days** | **`3` days** (`>= +0.5%` / `+\$500` net closed/day) | **`3` days** (`>= +\$500` net closed/day) | **`3` days** (`>= +0.5%` tier size/day) for scaling |
| **Maximum Daily Loss (`4%`)** | **`-\$4,000`** from `00:00` MT5 `max(Balance, Equity)` | **`-\$4,000`** from `00:00` MT5 `max(Balance, Equity)` | **`4%` of active tier** (`-\$4,000` @ `\$100k`, `-\$5,000` @ `\$125k`, etc.) |
| **Maximum Loss (`8%` Static)** | **`\$92,000` equity floor** (`-\$8,000`) | **`\$92,000` equity floor** (`-\$8,000`) | **`8%` static floor** below active tier (`\$92k` @ `\$100k`) |
| **Cost / Refund** | **`\$455`** upfront | `\$40` Step-1 reward credited | **`\$455` full refund** credited upon Step 2 pass |
| **Profit Share & Payouts** | — | — | **`80% → 100%`**, `14`-day cycle, `\$500` min (`\$4,000` cap on `\$100k` tier) |
| **Scaling Rule (`the5ers.com`)** | — | — | Withdrawing does **NOT** reset scaling progress; every `+10%` cumulative net profit + `3` profitable days steps tier up (`\$100k→\$125k→\$150k→\$175k→\$200k→…→\$500k`) |
| **News Trading Rule** | **Strict `±2 min` prohibition** around high-impact news | Same (`±2 min`) | Same (`±2 min`; applies to market fills **and** pending limit fills!) |
| **EA & Leverage Rules** | Custom EA allowed (`must own source`, visible SL); weekend holding allowed | Same (`~1:25` indices, `1:100` FX) | No tick-scalping, HFT, rollover arb, cross-account/cross-firm hedging, or synthetic hedge day-manufacturing |

---

## 2. How to Trade Your The5ers Account Starting Today (Day-1 Runbook)

Use [`mt5/ConfigE_10Engine_Master_EA.mq5`](../mt5/ConfigE_10Engine_Master_EA.mq5) (`v4.10`, compiled `.ex5` with `0 errors, 0 warnings`) across the 6 portfolio symbols (`XAUUSD`, `NAS100/USTEC`, `SPX500/US500`, `DAX30/DE40`, `JPN225/JP225`, `EURUSD`):

### Step-by-Step Operating Playbook
1. **Before Turning On Live (10-Min MT5 Spec Check):**
   - Attach to a **free The5ers MT5 Demo** first and confirm in the Experts tab log that all 6 symbols resolved (`Au=... NQ=... DAX=... SPX=... JPX=... EUR=...`), check `1:25` index margin & `StopsLevel` on Gold (`E1`), and let it run `2–4` weeks to verify zero errors.
2. **Choose Your Phase Preset (`InpPropRuleMode = PROP_RULE_B` + `InpUseNewsGuard = true` + `InpNewsBufferMin = 5`):**
   - **Recommended Growth (`Sweet` — Faster Pass + Higher Scaling Ceiling: `\$316,577` `1H` / `\$524,488` MC Med):**  
     - Step 1: `InpMode = MODE_5ERS_SWEET_P1` (`2.00×` | `\$700` GM / `\$300` others) | `InpDailyMaxLossUsd = 3600`  
     - Step 2: `InpMode = MODE_5ERS_SWEET_P2` (`1.50×` | `\$525` GM / `\$225` others) | `InpDailyMaxLossUsd = 3600`  
     - Funded (`\$100k`): `InpMode = MODE_5ERS_SWEET_FD` (`1.25×` | `\$438` GM / `\$188` others) | `InpDailyMaxLossUsd = 3600`
   - **Ultra-Safe Alt (`Safe` — `73.1%` Real-Time `1H` Pass Rate, `0` Eval Blows: `\$205,816` `1H` / `\$460,754` MC Med):**  
     - Switch `InpMode` to `MODE_5ERS_SAFE_P1` (`1.50×`) → `MODE_5ERS_SAFE_P2` (`1.25×`) → `MODE_5ERS_SAFE_FD` (`1.00×`).
3. **Rule #1 While Funded — Take Payouts ONLY at Month-End (NOT Every 14 Days!):**
   - Although The5ers unlocks withdrawals every `14` days, **draining profits mid-month strips your drawdown cushion** right above the `8%` (`\$92,000`) static floor (`3/3` blows, `\$87,153` net).
   - **Instead, request your withdrawal ONLY on the last trading day of each calendar month** (when closed balance `>= \$100,625`, i.e., `>= \$500` net payout after `80%` split, and wait if an open trade streak leaves you exposed right before weekend rollover). Leaving intramonth profits inside until month-end cuts real-time `1H` blows from **`3/3` → `1/1`**, raises funded uptime to **`90.1%`**, and jumps net cash from **`\$87k → \$136k` (unscaled) / `\$317k` (scaled)**.
4. **Update Two Inputs Each Time You Scale Up (`+10%` + `3` Profitable Days):**
   - At `\$100K`: `InpPropRefCapital = 100000`, `InpDailyMaxLossUsd = 3600` (`4%` limit = `\$4,000`)
   - At `\$125K`: `InpPropRefCapital = 125000`, `InpDailyMaxLossUsd = 4500` (`4%` limit = `\$5,000`)
   - At `\$150K`: `InpPropRefCapital = 150000`, `InpDailyMaxLossUsd = 5400` (`4%` limit = `\$6,000`)
   - At `\$200K`: `InpPropRefCapital = 200000`, `InpDailyMaxLossUsd = 7200` (`4%` limit = `\$8,000`)

---

## 3. How Long Does It Take to Clear Phases & Get Funded? (`10,000`-Path MC + `1H` Cohorts)

### A. `10,000`-Path Trade-Exact Block-Bootstrap Eval Pass Time (Calendar Days, Enforcing `>= 3` Profitable Days)

| Preset & Stage | Single-Try Pass Rate | `P10` | `P25` | **Median (`P50`)** | **Mean** | `P75` | `P90` | Mean Attempts (`Net Fail Cost`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Rule B Sweet ★` (`2.00/1.50`) — P1 (`+8%`)** | `83.6%` | `17.4d` | `29.0d` | **`52.2d`** (`~1.7m`) | **`67.7d`** (`~2.2m`) | `89.9d` | `140.6d` | — |
| **`Rule B Sweet ★` (`2.00/1.50`) — P2 (`+5%`)** | `90.4% \| P1` | `11.6d` | `21.7d` | **`42.0d`** (`~1.4m`) | **`61.4d`** (`~2.0m`) | `81.2d` | `136.2d` | — |
| **`Rule B Sweet ★` — Clean Total (`P1+P2`)** | **`75.6%`** | `46.4d` | `71.0d` | **`110.2d`** (`~3.6m`) | **`128.9d`** (`~4.2m`) | `166.7d` | `234.8d` | `1.33×` (`\$149`) |
| **`Rule B Sweet ★` — Funded #1 (w/ Retries)** | `100%` | `52.2d` | `81.2d` | **`133.3d`** (`~4.4m`) | **`162.1d`** (`~5.3m`) | `211.6d` | `308.7d` | `\$604` gross upfront |
| **`Rule B Safe` (`1.50/1.25`) — P1 (`+8%`)** | `89.5%` | `26.1d` | `44.9d` | **`78.3d`** (`~2.6m`) | **`102.4d`** (`~3.4m`) | `136.2d` | `210.2d` | — |
| **`Rule B Safe` (`1.50/1.25`) — P2 (`+5%`)** | `93.8% \| P1` | `15.9d` | `27.5d` | **`55.1d`** (`~1.8m`) | **`78.0d`** (`~2.6m`) | `102.9d` | `172.5d` | — |
| **`Rule B Safe` — Clean Total (`P1+P2`)** | **`83.9%`** | `66.7d` | `100.0d` | **`155.1d`** (`~5.1m`) | **`180.4d`** (`~5.9m`) | `233.4d` | `329.0d` | `1.19×` (`\$88`) |
| **`Rule B Safe` — Funded #1 (w/ Retries)** | `100%` | `71.0d` | `108.7d` | **`173.9d`** (`~5.7m`) | **`210.0d`** (`~6.9m`) | `272.5d` | `394.2d` | `\$543` gross upfront |
| `Rule C Sweet` (`2.00/1.50`, Max 2 Idx) | `78.5%` | `71.0d` | `105.8d` | `162.3d` *(w/retry `188.4d`)* | `188.2d` *(`227.0d`)* | `242.1d` | `339.2d` | `1.27×` (`\$125`) |

### B. Rolling Daily Cohort (`1` Account Bought Every Trading Day: `3,065` Starts, `2015–Sep 2026`)

| Mode | Closed Pass Rate (`Med Days`) | **`1H`-Floating MAE Pass Rate** (`P1` / `P2\|P1`) | `1H`-FLT Median (`P1+P2`) | Passed / Mo *(1/BD)* | Net Fail Cost / Funded |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`Rule B Sweet ★` (`2.00/1.50`)** | `72.1%` (`108d`) | `53.7%` (`67.3%` / `79.7%`) | `132d` (`56+56d`) | `11.3 / mo` | `\$393` (`1H`) / `\$176` (Cl) |
| **`Rule B Safe` (`1.50/1.25`)** | **`80.0%`** (`161d`) | **`73.1%`** (`81.3%` / `89.9%`) | `188d` (`85+89d`) | **`15.4 / mo`** | **`\$167`** (`1H`) / `\$114` (Cl) |
| `Rule C Sweet` (`2.00/1.50`, Max 2 Idx) | — | **`71.7%`** (`82.9%` / `86.5%`) | `190d` | — | — |

---

## 4. Month-Wise Prop Firm Ledger WITH Month-End Payouts & Scaling (`1H` Continuous DD)

*(Modeled Scaling Ladder matching `the5ers.com`: `+10%` cumulative net profit + `3` profitable days steps `\$100k→\$125k→\$150k→\$175k→\$200k→\$250k→\$300k→\$350k→\$400k→\$450k→\$500k`; split scales `80%→85%→90%→95%→100%`; `\$4k` cap applies to `\$100k` tier; withdrawals do NOT reset scaling progress.)*

### A. Recommended Growth Profile: **`Rule B | Sweet ★` (`2.00× / 1.50× -> 1.25×`) — Month-End + Scaling**
- **Result (`11.86` yrs, `1H` Continuous):** **`\$316,577` Net Cash** (`\$100k` single) / **`\$949,730`** (`3×` accounts) | `52` Checks (**`Avg \$6,097`**) | **`1 / 1` Blows** | **`90.1%` Career Funded** | **`15` Scale-Ups (Max Tier `\$400k` @ `100%` Split!)**.
- **Timeline:** `P1 2015-03-06` → `FUNDED 2015-05-22` → `125k` (`2016-07`) → `150k` (`2017-09`) → `175k` (`2017-11`) → `200k` (`2019-02`) → `250k` (`2019-07`) → `300k` (`2020-07`) → `350k` (`2020-12`) → **`BLOWN@350k 2022-06-20`** → `BLOWN(P2) 2022-09-22` → **`FUNDED 2023-04-03`** → `125k` (`2023-11`) → `150k` (`2024-03`) → `175k` (`2024-07`) → `200k` (`2024-08`) → `250k` (`2025-07`) → `300k` (`2025-09`) → `350k` (`2025-10`) → **`400k (100%)` (`2026-05`)**.

| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **`\$100k` Net** | **`\$300k` Net** | End Tier |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | `P1` | `P1` | `P1` | `P2` | `FUND` | `.` | `.` | `.` | `.` | `.` | `\$2,997` | `.` | **`\$2,997`** | `\$8,990` | `100k` |
| **2016** | `.` | `.` | `.` | `\$1,833` | `.` | `\$2,855` | `.` | `\$1,543` | `.` | `.` | `.` | `.` | **`\$6,231`** | `\$18,694` | `125k` |
| **2017** | `\$627` | `.` | `\$1,671` | `.` | `.` | `.` | `.` | `.` | **`\$12,858`** | `\$5,939` | `\$3,055` | `.` | **`\$24,151`** | `\$72,453` | `175k` |
| **2018** | `\$4,489` | `.` | `.` | `.` | `.` | `.` | `.` | `\$2,553` | `\$603` | `.` | `.` | `.` | **`\$7,645`** | `\$22,936` | `175k` |
| **2019** | `\$4,544` | `\$1,602` | `\$6,643` | `\$7,320` | `.` | `.` | `\$507` | `.` | `\$1,836` | `\$7,977` | `.` | `\$1,598` | **`\$32,026`** | `\$96,079` | `250k` |
| **2020** | `\$5,705` | `.` | `.` | `.` | `\$6,590` | `.` | `\$9,571` | `\$4,267` | `.` | `.` | `.` | **`\$23,004`** | **`\$49,136`** | `\$147,408` | `350k` |
| **2021** | `\$6,689` | `\$2,466` | `\$1,371` | `.` | `\$3,022` | `.` | `.` | **`\$10,433`** | `.` | `.` | `.` | `.` | **`\$23,981`** | `\$71,942` | `350k` |
| **2022** | `.` | `.` | `\$6,327` | `.` | `.` | `FAIL` | `P1` | `P1` | `FAIL` | `P1` | `P1` | `P1` | **`\$6,327`** | `\$18,982` | `350k` |
| **2023** | `P1` | `P2` | `P2` | `\$1,547` | `\$601` | `\$1,057` | `.` | `.` | `.` | `.` | `\$5,973` | `.` | **`\$9,179`** | `\$27,537` | `125k` |
| **2024** | `.` | `.` | `\$10,915` | `.` | `\$2,554` | `\$5,545` | `\$11,893` | `\$12,189` | `\$687` | `.` | `.` | `.` | **`\$43,783`** | `\$131,349` | `200k` |
| **2025** | `\$918` | `.` | `.` | `\$2,649` | `.` | `\$11,149` | `.` | `\$14,606` | **`\$21,797`** | **`\$20,600`** | `.` | `\$3,238` | **`\$74,958`** | `\$224,875` | `350k` |
| **2026** | `\$6,732` | `.` | `.` | `\$6,883` | **`\$19,439`** | `.` | `.` | `\$3,562` | `.` | `.` | `.` | — | **`\$36,617`** | `\$109,851` | **`400k`** |

### B. Ultra-Safe Comparison: **`Rule B | Safe` (`1.50× / 1.25× -> 1.00×`) — Month-End + Scaling**
- **Result (`11.86` yrs, `1H` Continuous):** **`\$205,816` Net Cash** (`\$617,447` at `3×`) | `49` Checks (`Avg \$4,200`) | **`0 / 1` Blows (`0` eval blows!)** | **`88.1%` Funded** | **`12` Scale-Ups (`\$300k` @ `95%`)**.

| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **`\$100k` Net** | **`\$300k` Net** | End Tier |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | `P1` | `P1` | `P1` | `P1` | `P2` | `P2` | `P2` | `P2` | `P2` | `FUND` | `\$1,884` | `.` | **`\$1,884`** | `\$5,651` | `100k` |
| **2016** | `.` | `.` | `.` | `\$1,467` | `.` | `\$2,284` | `.` | `\$957` | `.` | `.` | `.` | `.` | **`\$4,707`** | `\$14,122` | `125k` |
| **2017** | `\$502` | `.` | `\$1,337` | `.` | `.` | `.` | `.` | `.` | `\$8,978` | `\$4,654` | `\$2,398` | `.` | **`\$17,869`** | `\$53,606` | `150k` |
| **2018** | `\$3,078` | `.` | `.` | `.` | `.` | `.` | `.` | `\$1,751` | `.` | `.` | `.` | `.` | **`\$4,829`** | `\$14,487` | `175k` |
| **2019** | `\$6,539` | `\$1,258` | `\$4,392` | `\$5,089` | `.` | `.` | `\$1,390` | `.` | `\$1,175` | `\$5,105` | `.` | `\$1,023` | **`\$25,971`** | `\$77,913` | `200k` |
| **2020** | `\$3,651` | `.` | `.` | `.` | `\$4,218` | `.` | `\$6,410` | `\$2,695` | `.` | `.` | `.` | `\$14,591` | **`\$31,564`** | `\$94,692` | `250k` |
| **2021** | `\$3,439` | `\$1,691` | `\$940` | `.` | `\$2,072` | `.` | `.` | `\$7,154` | `.` | `.` | `.` | `.` | **`\$15,296`** | `\$45,889` | `300k` |
| **2022** | `.` | `.` | `\$4,339` | `.` | `.` | `.` | `.` | `.` | `FAIL` | `P1` | `P1` | `P1` | **`\$4,339`** | `\$13,017` | `300k` |
| **2023** | `P1` | `P2` | `P2` | `P2` | `FUND` | `\$3,115` | `.` | `.` | `.` | `.` | `\$4,000` | `.` | **`\$7,115`** | `\$21,346` | `125k` |
| **2024** | `.` | `\$569` | `\$3,119` | `.` | `\$1,602` | `\$3,479` | `\$7,982` | `\$7,689` | `.` | `\$2,819` | `.` | `.` | **`\$27,259`** | `\$81,778` | `175k` |
| **2025** | `.` | `.` | `.` | `\$1,370` | `.` | `\$7,371` | `.` | `\$8,504` | `\$12,851` | `\$11,793` | `.` | `\$1,753` | **`\$43,642`** | `\$130,926` | `250k` |
| **2026** | `\$3,644` | `.` | `.` | `\$3,726` | `\$11,939` | `.` | `.` | `\$2,030` | `.` | `.` | `.` | — | **`\$21,340`** | `\$64,020` | **`300k`** |

*(Also tested: `Rule C | Sweet` with Month-End + Scaling produces **`\$175,725`** (`48` checks, `1/1` blow, `84.0%` funded, `MaxTier \$350k`) — `Rule B | Safe` (`\$205,816`, `73.1%` `1H` pass, `0` eval blows) outperforms `Rule C | Sweet` on every metric.)*

---

## 5. Payout Monte Carlo (`5,000` Paths | Month-End + Scaling `\$100K → \$500K`)

| Profile (`Month-End + Scaling`) | Horizon | Checks Med (`Mean`) | Check Med (`Mean`) | **`\$100k` Net Med (`P10 → P90`)** | `$/mo` (`$100k` / `$300k`) | Blows (`Ev/Fd`) | Med Max Tier | `P(Net>0)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Rule B Sweet ★`** (`2.0/1.5->1.25×`) | **`1-Yr`** | `4` (`3.6`) | `\$3,006` (`\$3,604`) | **`\$10,394`** (`\$0 → \$28,396`) | `\$866` / `\$2,598` | `0.33 / 0.14` | `\$125k` | `88.5%` |
| | **`2-Yr`** | `9` (`9.1`) | `\$3,451` (`\$4,426`) | **`\$34,826`** (`\$11,496 → \$75,294`) | `\$1,451` / `\$4,353` | `0.42 / 0.40` | `\$175k` | `99.0%` |
| | **`5-Yr`** | `26` (`26.0`) | `\$4,255` (`\$6,853`) | **`\$148,155`** (`\$66,749 → \$337,818`) | `\$2,469` / `\$7,408` | `0.73 / 1.25` | `\$350k` | `100.0%` |
| | **`11.83-Yr`** | `65` (`64.7`) | `\$5,260` (`\$8,676`) | **`\$524,488`** (`\$263,598 → \$909,719`) | **`\$3,694`** / `\$11,081` | `1.44 / 3.18` | **`\$500k`** | `100.0%` |
| **`Rule B Safe`** (`1.5/1.25->1.00×`) | **`1-Yr`** | `3` (`2.9`) | `\$2,374` (`\$2,792`) | **`\$6,178`** (`-\$455 → \$18,587`) | `\$515` / `\$1,545` | `0.18 / 0.05` | `\$100k` | `80.4%` |
| | **`2-Yr`** | `8` (`8.2`) | `\$2,658` (`\$3,302`) | **`\$24,086`** (`\$7,070 → \$50,228`) | `\$1,004` / `\$3,011` | `0.22 / 0.18` | `\$150k` | `98.0%` |
| | **`5-Yr`** | `25` (`24.9`) | `\$3,575` (`\$5,178`) | **`\$111,613`** (`\$49,694 → \$230,520`) | `\$1,860` / `\$5,581` | `0.32 / 0.63` | `\$300k` | `100.0%` |
| | **`11.83-Yr`** | `64` (`63.5`) | `\$4,745` (`\$7,682`) | **`\$460,754`** (`\$217,326 → \$797,630`) | **`\$3,245`** / `\$9,734` | `0.56 / 1.67` | **`\$500k`** | `100.0%` |
| `Rule C Sweet` (`2.0/1.5->1.25×`) | `11.83-Yr` | `58` (`57.9`) | `\$3,943` (`\$6,381`) | `\$329,886` (`\$160,196 → \$637,797`) | `\$2,323` / `\$6,970` | `0.86 / 2.02` | `\$500k` | `100.0%` |

*(Compare unscaled `14-Day` baseline `Rule B Sweet`: `\$87,153` `1H` / `\$190,648` MC; switching to **Month-End payouts only** lifts `1H` to `\$135,776`, and adding **High Stakes Scaling** lifts it to **`\$316,577` `1H` / `\$524,488` MC**.)*

![The5ers High Stakes Rule B Month-End Scaling MC](../artifacts/the5ers_rule_b_highstakes_mc.png)

---

## 6. Swap-Adjusted Reality Check & Engine Pruning (`ICMarkets` Empirical Swap Rates Applied Across `2015–2026`)

After running MT5 Strategy Tester (`ICMarketsSC-Demo`, `2025.01–2026.11`, `848` trades), real CFD overnight swaps (`DE40 -$10.31/d`, `USTEC -$7.13/d`, `JP225 -$4.24/d`, `US500 -$3.62/d`, `XAUUSD -$1.71/d` per `1.0×` risk unit) cut `10E` `1.0×` profit from `+$206,516` (`1.76` Sharpe) to **`+$141,644` (`PF 1.24`, `1.25` Daily Sharpe)**. Pruning the worst swap-bleeding `4H` MR engines improves risk-adjusted performance cleanly:

| Subset (`Rule B` + **Real CFD Swaps**) | `1.0×` Net (`11.86y`) | `PF` (`Fwd25`) | Daily Sharpe | Closed `1×` DD | `1H` 5ers `Sweet` (`Blows`) | `1H` 5ers `Safe` (`Blows`) | `Sweet` Clean Pass (`Med`) | `1y` / `11.8y` MC Med (`Sweet`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`1) 10E Baseline`** | `\$141,644` | `1.24` (`1.41`) | `1.25` | `-\$17,133` | `\$172,322` (`7/2`) | `\$127,939` (`2/1`) | `63.2%` (`120d`) | `\$5,288` / `\$225,936` |
| **`2) 9E (Drop E10 SPX BB ★)`** | **`\$145,289`** | **`1.25`** (`1.40`) | **`1.30`** | `-\$13,927` | **`\$170,590`** (`5/2`) | **`\$134,086`** (`1/1`) | **`66.4%`** (`126d`) | **`\$5,370` / `\$246,452`** |
| **`3) 8E (Drop E10 + E8 NQ BB)`** | `\$140,043` | `1.25` (`1.38`) | `1.25` | **`-\$12,974`** | `\$141,948` (`3/3`) | `\$117,578` (**`0/1`**) | `66.0%` (`128d`) | `\$4,868` / `\$232,489` |
| `4) 7E (Drop E10, E8, E6 JPX)` | `\$127,538` | `1.25` (`1.34`) | `1.26` | `-\$15,236` | `\$104,244` (`1/4`) | `\$98,670` (`0/2`) | `69.6%` (`154d`) | `\$3,629` / `\$221,379` |
| `5) 6E (Drop E10, E8, E6, E5)` | `\$126,596` | `1.24` (`1.36`) | `1.25` | `-\$15,817` | `\$121,656` (`1/3`) | `\$91,678` (`0/2`) | `70.2%` (`157d`) | `\$3,547` / `\$215,685` |
| `6) 5E (Drop E10, E8, E6, E5, E7)` | `\$111,107` | `1.25` (`1.39`) | `1.15` | `-\$14,457` | `\$96,968` (`2/4`) | `\$85,581` (`0/2`) | `68.1%` (`171d`) | `\$2,366` / `\$170,323` |

- **Takeaway:** Dropping **`E10` (`SPX 4H BB30`, which lost `86%` of profit to swaps)** gives the highest `1.0×` net (`\$145,289`), highest Sharpe (`1.30`), higher `1H Safe` net (`\$134,086`, `1/1` blow), and highest `11.8y` MC median (`\$246,452`); dropping both **`E10 + E8` (`8E`)** cuts closed `1×` Max DD down to **`-\$12,974`** and reaches **`0` eval blows** on `Safe`. See [`docs/BACKTESTING_HOLY_GRAIL.md`](BACKTESTING_HOLY_GRAIL.md) for the full anti-inflation checklist.
