# The5ers High Stakes `$100K` (`2-Step Standard` | `Rule B` Anti-Hedge + `10-Engine` Portfolio)

Audited across **`2015-01-01` to `2026-11-13`** (`11.86` years, `4,448` non-hedged trades kept from `5,873` 1m-exact signals) via `python scripts/run_the5ers_rule_b_audit.py`.

---

## 1. Exact Rules Enforced (The5ers High Stakes `$100K` + `Rule B` + MQL5 EA `v4.10`)

- **Evaluation Targets & Profitable Days:** Phase 1 **`+8.0%` (`$108,000`)** + `>= 3` profitable closed days (`>= +$500/day`); Phase 2 **`+5.0%` (`$105,000`)** + `>= 3` profitable closed days (`>= +$500/day`).
- **Hard Breaches (1H Continuous Floating MAE):**
  - **Daily Loss (`4%`):** `-$4,000` measured from `00:00` server **`max(Balance, Equity)`** anchor. EA triggers circuit-breaker flatten at **`-$3,600` (`InpDailyMaxLossUsd`)**, persisted in `GlobalVariables`.
  - **Max Static Loss (`8%`):** `$92,000` equity floor.
- **Fees & Payout Mechanics:** `$455` upfront/reset cost (`+$40` Step 1 reward, **`+$455` full fee refund** when Step 2 passes); Pro payouts every **`14` calendar days**, **`$500` min withdrawal** (`$100,625` gross balance before split), **`80%` profit split**, **`$4,000` payout cap per cycle** (profits above cap remain in account balance).
- **Prop Compliance (`Rule B` — Zero Cross-Index Hedging):**
  - Blocks any opposite-direction trade on the **same symbol** (`XAUUSD`, `EURUSD`, `NQ`, `SPX500`, `DE40`, `JPXJPY`), **AND**
  - Blocks any opposite-direction trade across **any two equity indices** (`NQ`, `SPX500`, `DE40`, `JPXJPY`) simultaneously.
  - Allows stacking multiple correlated indices **only in the same direction**: across `Rule B` index entries, `14.8%` have `1` index, `33.4%` have `2`, `37.4%` have `3`, and `14.4%` have `4` indices on the same side.
- **News & Margin Safety (`ConfigE_10Engine_Master_EA.mq5 v4.10`):**
  - High-impact MT5 Economic Calendar guard (`±5 min` window around `USD`, `EUR`, `JPY` red-folder news; cancels `E1` pending limits inside the news window to protect against The5ers' strict `±2 min` rule).
  - Pre-trade `OrderCalcMargin` check (`1:25` index leverage) and `0.25x` spread-to-SL rollover guard.

---

## 2. Preset Risk Tiers & Headline `1H` Continuous Performance (`Rule B`)

| Preset (`P1 / P2 -> Funded`) | Risk (`GM / 9 EMAs & MR`) | `1H` Hist Net (`$100k` / `$300k`) | Checks (`Avg`) | Blows (`Ev / Fd`) | Fees / Refunds | Worst `1H` Day (`P1 / Fd`) | Min Equity | Funded % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Safe` (`1.50× / 1.25× -> 1.00×`)** | P1 `0.525% / 0.225%` → Fd `0.350% / 0.150%` | **`$79,409`** / `$238,227` | `75` (`$1,059`) | **`0 / 2`** | `$1,365 / $1,365` | `-$3,484` (`-$3,484 / -$3,038`) | `$91,911` | `81.7%` |
| **`Sweet ★` (`2.00× / 1.50× -> 1.25×`)** | **P1 `0.700% / 0.300%` → Fd `0.438% / 0.188%`** | **`$87,153`** / **`$261,459`** | **`78` (`$1,135`)** | **`3 / 3`** | `$3,185 / $1,820` | **`-$4,045`** (`-$3,567 / -$3,797`) | `$91,692` | `74.0%` |

*(Plus `+$160` in `$40` Step-1 pass rewards across `4` Step-1 passes on `Sweet`.)*

### Underlying `Rule B` Strategy Quality (`1.0×` Risk, `4,448` Trades)
- **Overall:** `4,448` trades | `WR 22.7%` | `PF_R 1.35` / `PF_W 1.37` | `+1,295.7R` (`+206.5%` at `1.0×`) | Closed Max DD `-11.37%` | `96 / 143` (`67.1%`) positive months | **`11/12` positive years** (`2022` was `-4.9%`).
- **Regimes:** `IS (2015–2020)` `+100.6%` (`PF_W 1.37`, `+16.8%/yr`) | `OOS1 (2021–2023)` `+28.8%` (`PF_W 1.18`, `+9.6%/yr`) | `OOS2 (2024)` `+28.8%` (`PF_W 1.57`, `+29.0%/yr`) | `FWD (2025–2026)` `+48.3%` (`PF_W 1.55`, `+26.0%/yr`).

---

## 3. Eval Pass Time (`10,000`-Path Trade-Exact Block-Bootstrap MC, Calendar Days)

### **`Sweet ★` (`2.00× P1 / 1.50× P2 -> 1.25× Funded`)**
- **Single-Attempt Clean Pass Rate:** **`75.6%`** (`P1 = 83.6%`, `P2 | P1 = 90.4%`)
- **Mean Attempts to Fund:** **`1.33×`** (`$149` net fail cost / `$604` gross upfront before P2 refund)

| Stage | `P10` | `P25` | **Median (`P50`)** | **`Mean`** | `P75` | `P90` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Phase 1 (`+8%` & `3` Prof Days)** | `17.4d` | `29.0d` | **`52.2d`** | **`67.7d`** | `89.9d` | `140.6d` |
| **Phase 2 (`+5%` & `3` Prof Days)** | `11.6d` | `21.7d` | **`42.0d`** | **`61.4d`** | `81.2d` | `136.2d` |
| **Clean Total (`P1 + P2`, No Fails)** | `46.4d` | `71.0d` | **`110.2d`** | **`128.9d`** | `166.7d` | `234.8d` |
| **Funded #1 (Including Retries)** | `52.2d` | `81.2d` | **`133.3d`** | **`162.1d`** | `211.6d` | `308.7d` |

### **`Safe` (`1.50× P1 / 1.25× P2 -> 1.00× Funded`)**
- **Single-Attempt Clean Pass Rate:** **`83.9%`** (`P1 = 89.5%`, `P2 | P1 = 93.8%`) | Mean Attempts **`1.19×`** (`$88` net fail cost)
- **Median / Mean Days:** `P1` `78.3d / 102.4d` | `P2` `55.1d / 78.0d` | Clean Total **`155.1d / 180.4d`** (`P25–P75: 100.0–233.4d`) | Funded #1 (w/ Retries) **`173.9d / 210.0d`**.

---

## 4. Rolling Daily Cohort (`1` Account Bought Every Trading Day: `3,065` Daily Starts, `2015-01 → 2026-09`)

| Setting | Eval Mode | Decided / Total | Full Pass Rate | `P1` Pass / `P2 \| P1` | Median Days (`P1 + P2`) | Mean Days | Passed / Mo *(1/BD)* | Net Fail Cost / Funded *(Gross Upfront)* |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Sweet ★` (`2.00/1.50`)** | **Closed-Trade** | `2,966 / 3,065` | **`72.1%`** (`2,138`) | `81.1%` / `88.9%` | **`108d`** (`56d + 36d`) | `129.7d` | — | `$176` (`$631`) |
| **`Sweet ★` (`2.00/1.50`)** | **`1H` Continuous MAE** | `2,992 / 3,065` | **`53.7%`** (`1,606`) | `67.3%` / `79.7%` | **`132d`** (`56d + 56d`) | `138.4d` | **`11.3 / mo`** | **`$393`** (`$848`) |
| **`Safe` (`1.50/1.25`)** | **Closed-Trade** | `2,901 / 3,065` | **`80.0%`** (`2,321`) | `88.3%` / `90.6%` | **`161d`** (`81d + 52d`) | `178.0d` | — | `$114` (`$569`) |
| **`Safe` (`1.50/1.25`)** | **`1H` Continuous MAE** | `2,889 / 3,065` | **`73.1%`** (`2,112`) | `81.3%` / `89.9%` | **`188d`** (`85d + 89d`) | `201.5d` | **`15.4 / mo`** | **`$167`** (`$622`) |

---

## 5. Monthly Payout Ledgers (`1H` Continuous Floating DD, `2015 – Nov 2026`)

### A. **`Sweet ★` (`2.00× / 1.50× -> 1.25×`)** — **`$87,153` Net** (`$261,459` at `3×`) | `78` Checks (`Avg $1,135`) | `3 / 3` Blows | `74.0%` Funded
- **Key Events:** `P1 2015-03-06 → FUNDED 2015-05-22` | `BLOWN(FD) 2016-01-21` (`$91.7k`) → re-funded `2016-06-09` | `BLOWN(FD) 2016-10-05` (`$91.9k`) → `BLOWN(P2) 2017-05-17` (`-$4,045`) → re-funded `2017-09-29` | `BLOWN(FD) 2021-12-03` (`$92.0k`) → `BLOWN(P2) 2022-06-20` & `2022-09-22` → re-funded **`2023-04-03` (zero blows `2023–2026`!)**.

| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | **`$100k` Net** | **`$300k` Net** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2015** | `P1` | `P1` | `P1` | `P2` | `FUND` | `.` | `.` | `.` | `.` | `$617` | `$2.1k(2)` | `.` | **`$2,714`** | `$8,141` |
| **2016** | `FAIL` | `P1` | `P1` | `P2` | `P2` | `$790` | `$2,207` | `$2.1k(2)` | `.` | `FAIL` | `P1` | `P1` | **`$5,055`** | `$15,165` |
| **2017** | `P1` | `P2` | `P2` | `P2` | `FAIL` | `P1` | `P1` | `P1` | `FUND` | `$1.6k(2)` | `$3.4k(2)` | `.` | **`$5,013`** | `$15,040` |
| **2018** | `$2.0k(2)` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `.` | `$1,450` | `.` | `.` | **`$3,417`** | `$10,251` |
| **2019** | `$1,907` | `$1.7k(2)` | `$1,084` | `$2.1k(2)` | `$683` | `.` | `$1,321` | `.` | `.` | `$1,058` | `.` | `.` | **`$9,860`** | `$29,581` |
| **2020** | `$1,422` | `$1.3k(2)` | `.` | `.` | `$797` | `.` | `$1.5k(2)` | `$1,727` | `$742` | `.` | `$1,178` | `$3.0k(2)` | **`$11,683`** | `$35,048` |
| **2021** | `$1,828` | `$1,239` | `.` | `.` | `$2.0k(2)` | `.` | `.` | `$1.2k(2)` | `$1,331` | `.` | `.` | `FAIL` | **`$7,631`** | `$22,894` |
| **2022** | `P1` | `P1` | `P1` | `P2` | `P2` | `FAIL` | `P1` | `P1` | `FAIL` | `P1` | `P1` | `P1` | **`$0`** | `$0` |
| **2023** | `P1` | `P2` | `P2` | `$800` | `$1,048` | `$1,112` | `.` | `.` | `.` | `.` | `$2.5k(2)` | `.` | **`$5,507`** | `$16,520` |
| **2024** | `$1,574` | `.` | `$1.5k(2)` | `$4.1k(2)` | `$570` | `.` | **`$7.0k(3)`** | `$1.6k(2)` | `.` | `$1.4k(2)` | `.` | `.` | **`$17,730`** | `$53,189` |
| **2025** | `.` | `$792` | `.` | `.` | `$615` | `$2.4k(2)` | `$948` | `$1.3k(2)` | `$2.5k(2)` | `$4.6k(2)` | `$645` | `$669` | **`$14,462`** | `$43,387` |
| **2026** | `$2.4k(2)` | `.` | `.` | `$605` | `$1.7k(2)` | `$768` | `.` | `.` | `.` | `.` | `.` | — | **`$5,446`** | `$16,338` |

### B. **`Safe` (`1.50× / 1.25× -> 1.00×`)** — **`$79,409` Net** (`$238,227` at `3×`) | `75` Checks (`Avg $1,059`) | `0 / 2` Blows | `81.7%` Funded
- `2015: $1,677` | `2016: $5,130` | `2017: $9,530` | `2018: $2,915` | `2019: $8,839` | `2020: $9,006` | `2021: $6,289` | `2022: $0` | `2023: $3,534` | `2024: $16,152` | `2025: $12,490` | `2026: $3,847`.

---

## 6. Payout Monte Carlo Across Horizons (`5,000` Trade-Exact Block-Bootstrap Paths)

| Preset | Horizon | Payouts Med (`P25–P75`, Mean) | Check Med (`Mean`, `$4k` Cap%) | Gross Med | Mean Fees (`Mean Ref`) | **`$100k` Net Med (`P10 → P90`)** | `$/mo` (`$100k` / `$300k`) | Blows (`Ev / Fd`) | `P(Net>0)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Sweet ★`** (`2.0/1.5->1.25×`) | **`1-Yr`** | **`6`** (`3–10`, `6.6`) | **`$1,308`** (`$1,666`, `7.5%`) | `$9,861` | `$685` (`$459`) | **`$9,758`** (`$248 → $21,656`) | `$813` / `$2,440` | `0.33 / 0.18` | **`90.6%`** |
| | **`2-Yr`** | **`17`** (`12–22`, `16.8`) | **`$1,292`** (`$1,661`, `7.7%`) | `$27,267` | `$908` (`$622`) | **`$27,039`** (`$10,697 → $44,995`) | `$1,127` / `$3,380` | `0.47 / 0.53` | **`99.1%`** |
| | **`5-Yr`** | **`48`** (`40–55`, `47.6`) | **`$1,271`** (`$1,641`, `7.5%`) | `$77,558` | `$1,525` (`$1,082`) | **`$77,036`** (`$49,616 → $106,072`) | `$1,284` / `$3,852` | `0.82 / 1.53` | **`100.0%`** |
| | **`11.83-Yr`** | **`117`** (`106–130`, `117.4`) | **`$1,271`** (`$1,639`, `7.4%`) | `$191,708` | `$2,972` (`$2,154`) | **`$191,094`** (`$147,979 → $236,329`) | `$1,346` / `$4,037` | `1.64 / 3.89` | **`100.0%`** |
| **`Safe`** (`1.5/1.25->1.00×`) | **`1-Yr`** | `5` (`2–8`, `5.2`) | `$1,108` (`$1,408`, `3.4%`) | `$6,217` | `$564` (`$408`) | `$6,151` (`-$455 → $15,904`) | `$513` / `$1,538` | `0.18 / 0.06` | `83.3%` |
| | **`2-Yr`** | `15` (`10–20`, `14.8`) | `$1,087` (`$1,397`, `3.4%`) | `$20,253` | `$672` (`$515`) | `$20,157` (`$6,821 → $34,454`) | `$840` / `$2,520` | `0.23 / 0.25` | `98.2%` |
| | **`5-Yr`** | `44` (`36–52`, `44.1`) | `$1,065` (`$1,379`, `3.3%`) | `$60,460` | `$965` (`$759`) | `$60,243` (`$38,148 → $83,574`) | `$1,004` / `$3,012` | `0.35 / 0.77` | `100.0%` |
| | **`11.83-Yr`** | `111` (`99–123`, `110.5`) | `$1,067` (`$1,378`, `3.3%`) | `$151,833` | `$1,668` (`$1,339`) | `$151,597` (`$116,166 → $188,133`) | `$1,068` / `$3,203` | `0.61 / 2.05` | `100.0%` |

![The5ers High Stakes Rule B Monte Carlo](../artifacts/the5ers_rule_b_highstakes_mc.png)
