# Prop Firm Execution & Risk Policy (`FundedNext Static $100k / $300k` | 10-Engine)

All prop simulations enforce FundedNext 2-Step Static mechanics across **`2015-01-01` to `2026-11-13` (`11.86` yrs, `5,907` trades in `exit_dt` close order)** starting in **Phase 1 on Day 1** (`-$499` upfront + `-$499` per breach):

- **Evaluation Rules:** Phase 1 `+8.0%` (`$108,000`) → Phase 2 `+5.0%` (`$105,000`).
- **Hard Breaches:** `-10.0%` Static floor (`<= $90,000`) **or** `-5.0%` Daily Loss (`-$5,000` intra-day drop).
- **Payout Cooldown & Split:** First payout unlocks after **`21` calendar days** funded; subsequent payouts every **`14` calendar days**, triggered at **`>= $102,000`** (`+2%` buffer), withdrawing `80%` profit above `$100k`.

---

## 1. Asymmetric `P1 → P2 → Funded` Versions (`Start-in-P1` Historical + `5,000`-Path Trade-Exact MC)

| Version | `P1` Mult | `P2` Mult | Funded Mult (`GM / 9 Others`) | Hist Net (`$100k`) | `$300k / mo` Avg | **MC Mean (`$100k`)** | MC `P5 → P95` (`$100k`) | Avg Resets (`12y`) | `% Career Funded` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **V1 (Safe Base)** | `2.5×` | `2.0×` | **`1.00×`** (`0.35% / 0.15%`) | **`$191,294`** | **`$4,030/mo`** | `$186,662` | `$143.6k → $231.3k` | `0.91` | **96.1%** |
| **V2a (Mild+)** | `3.0×` | `2.0×` | **`1.25×`** (`0.44% / 0.188%`) | `$240,213` | `$5,061/mo` | `$235,265` | `$182.1k → $291.1k` | `2.25` | 94.3% |
| **V2b-Zero (0-Fail)** | `2.0×` | `2.0×` | **`1.50×`** (`0.525% / 0.225%`) | `$278,460` | `$5,867/mo` | `$275,281` | `$206.9k → $344.3k` | `3.45` | 89.0% |
| **V2b-FloatSafe ★** | **`2.25×`** | **`2.0×`** | **`1.50×`** (`0.525% / 0.225%`) | **`$280,882`** | **`$5,918/mo`** | **`$277,884`** | **`$210.1k → $344.1k`** | `3.60` | **89.7%** |
| **V2b (Closed Ref)** | `3.0×` | `2.5×` | **`1.50×`** (`0.525% / 0.225%`) | **`$294,525`** | **`$6,205/mo`** | **`$284,375`** | `$220.0k → $351.8k` | `4.23` | **92.1%** |
| **V2c (Med Aggr)** | `3.5×` | `2.5×` | **`1.75×`** (`0.61% / 0.263%`) | `$344,175` | `$7,251/mo` | `$333,571` | `$259.4k → $409.1k` | `6.98` | 89.7% |
| **V2d (Full 2× ★)** | `3.5×` | `2.5×` | **`2.00×`** (`0.70% / 0.30%`) | **`$387,512`** | **`$8,164/mo`** | **`$378,929`** | `$292.9k → $467.8k` | `9.69` | **86.1%** |

---

## 2. Rolling Daily Eval Matrix (`3,063` Daily Starts — 1 Account Bought Every Trading Day, `2015–Sep 2026`)

| `P1 → P2` Setting | Full Pass Rate (`Passed/Decided`) | `P1` Pass | `Keep P2 \| P1` | Median / Mean Days | Passed / Mo *(1/BD)* | Cost / Funded |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`1.0× / 1.0×` Base** | **`96.5%`** (`2,763/2,862`, `201` open) | `99.7%` | `96.8%` | `245d` (`155d + 56d`) / `259.2d` | **`19.6/mo`** | **`$517`** |
| `2.0× / 2.0×` *(ZeroFail)* | `81.9%` (`2,432/2,970`, `93` open) | `87.7%` | `93.4%` | `106d` (`63d + 28d`) / `116.4d` | `17.2/mo` | `$609` |
| **`2.25× / 2.0×` (`FINAL FloatSafe ★`)** | **`81.0%`** (`2,413/2,978`, `85` open) | **`85.8%`** | **`94.5%`** | **`98d`** (`55d + 28d`) / `107.3d` | **`17.1/mo`** | **`$616`** |
| **`2.5× / 2.0×` (`V1` Safe Base)** | `77.4%` (`2,312/2,986`, `77` open) | `82.8%` | `93.6%` | `88d` (`49d + 26d`) / `98.3d` | `16.4/mo` | `$644` |
| `3.0× / 2.0×` *(Sweet)* | `71.5%` (`2,152/3,010`, `53` open) | `76.4%` | `93.5%` | `76d` (`39d + 26d`) / `85.8d` | `15.3/mo` | `$698` |
| `3.0× / 2.5×` (`V2b ClosedRef`) | `69.1%` (`2,086/3,018`, `45` open) | `76.5%` | `90.3%` | `69d` (`39d + 19d`) / `78.1d` | `14.8/mo` | `$722` |
| `3.5× / 2.5×` (`V2d`) | `63.7%` (`1,925/3,020`, `43` open) | `70.5%` | `90.5%` | `62d` (`31d + 19d`) / `70.3d` | `13.7/mo` | `$783` |
| `4.0× / 2.5×` *(Sprint)* | `59.5%` (`1,797/3,021`, `42` open) | `65.7%` | `90.5%` | `56d` (`27d + 20d`) / `63.5d` | `12.7/mo` | `$839` |

---

## 3. Final Chosen Blueprint: `V2b-FloatSafe` (`2.25× P1 → 2.0× P2 → 1.50× Funded`)

> **1-Hour Continuous Floating Audit (`2015–2026`, all 10 engines):** **`2.25× P1 → 2.0× P2 → 1.50× Funded` keeps worst intra-day floating drop at `-$4,688` (`-$4,273` P1, `-$4,049` Funded, `0` eval fails, `2` funded resets)** — safely clearing FundedNext's `-$5,000` floating daily loss rule (`$168,792` continuous 1h net, `79` checks).

### A. Time Required to Pass Eval (`10,000` Trade-Exact Block-Bootstrap Paths, Calendar Days)

| Eval Tier & Stage | `P10` | `P25` | **Median (`P50`)** | **`Mean`** | `P75` | `P90` | Pass Rate / Notes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Base (`1.0× / 1.0×`) — P1 (`+8%`)** | `46.4d` | `73.9d` | **`120.3d`** | `150.5d` | `195.7d` | `291.3d` | `98.9%` single-try `P1` pass |
| **Base (`1.0× / 1.0×`) — P2 (`+5%`)** | `21.7d` | `37.7d` | **`69.6d`** | `97.4d` | `127.5d` | `208.7d` | `99.3%` `P2 \| P1` survival |
| **Base (`1.0× / 1.0×`) — Clean Total** | `100.0d` | `144.9d` | **`217.4d`** | `248.0d` | `317.4d` | `436.3d` | `98.3%` first-try full pass (`$499` med / `$508` mean) |
| **Base (`1.0× / 1.0×`) — Funded #1 (w/ Retries)** | `101.5d` | `146.4d` | **`220.3d`** | `253.0d` | `323.2d` | `446.4d` | Mean `1.02×` attempts |
| **`V2b-FloatSafe` (`2.25×/2.0×`) — P1 (`+8%`)** | `13.0d` | `21.7d` | **`42.0d`** | `57.2d` | `75.4d` | `121.8d` | `89.9%` single-try `P1` pass |
| **`V2b-FloatSafe` (`2.25×/2.0×`) — P2 (`+5%`)** | `5.8d` | `13.0d` | **`27.5d`** | `41.0d` | `55.1d` | `94.2d` | `93.1%` `P2 \| P1` survival |
| **`V2b-FloatSafe` — Clean Total** | `31.9d` | `50.7d` | **`82.6d`** | `98.1d` | `129.0d` | `184.1d` | `83.7%` first-try full pass (`$499` med / `$598` mean) |
| **`V2b-FloatSafe` — Funded #1 (w/ Retries)** | `34.8d` | `56.5d` | **`94.2d`** | `116.7d` | `153.6d` | `224.7d` | Mean `1.20×` attempts (`P90 = $998`) |

### B. Payouts, Check Size & Fees Paid Across Horizons (`5,000` Trade-Exact Paths, `21d/14d` Rule)

| Horizon | Payouts Med (`P25–P75`, Mean) | Single Check Med (`Mean`) | `$100k` Gross Med | **`$100k` Fees Med** (`Mean`) | **`$100k` Net Med** (`P10 → P90`) | **`$300k` Net Med** (`$/mo`) | `P(Net>0)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`1-Yr` (`12m`)** | **`7`** (`4–9`, `6.5`) | **`$2,251`** (`$2,725`) | `$17,095` | **`$499`** (`$673`) | **`$16,498`** (`$3,496 → $31,281`) | **`$49,493`** (`$4,124/mo`) | `95.7%` |
| **`2-Yr` (`24m`)** | **`15`** (`12–19`, `15.6`) | **`$2,224`** (`$2,686`) | `$41,036` | **`$499`** (`$831`) | **`$40,207`** (`$20,591 → $62,530`) | **`$120,620`** (`$5,026/mo`) | `99.9%` |
| **`5-Yr` (`60m`)** | **`43`** (`37–49`, `43.1`) | **`$2,221`** (`$2,657`) | `$113,926` | **`$998`** (`$1,267`) | **`$112,623`** (`$80,948 → $147,214`) | **`$337,869`** (`$5,631/mo`) | `100.0%` |
| **`11.83-Yr` (`142m`)** | **`105`** (`96–115`, `105.4`) | **`$2,216`** (`$2,648`) | `$278,547` | **`$1,996`** (`$2,312`) | **`$276,392`** (`$223,326 → $329,667`) | **`$829,175`** (`$5,839/mo`) | `100.0%` |

![V2b Final Blueprint Monte Carlo](../artifacts/v2b_final_blueprint_monte_carlo.png)

---

## 4. Production The5ers High Stakes (`4%` Daily / `8%` Static / Strict `$4,000` Cap) + `9E Rule B` (Real CFD Swaps)

For zero hedging anywhere (**no same-symbol hedge AND no cross-index opposite positions**) under **The5ers High Stakes `$100K` (`2-Step Standard`)**, prune `E10` (`9E` default in `v4.21`), deduct **real empirical CFD overnight swaps (`ICMarkets`)**, take payouts at **Month-End only** (excess stays in balance), and enforce a **strict `$4,000` payout cap across all scaled tiers** (`$100K → $500K`):
- **`9E Rule B Sweet ★` (`2.00× / 1.50× -> 1.25×` | Month-End + Scaling + `$4k` Cap):** **`$146,482`** `1H` continuous net (`$439,445` at `3×`), `47` checks (`$3,165` avg, `25` cap hits), `5/2` blows (`73.6%` funded, `MaxTier $300k`). **Eval Pass Time (`10k` MC):** `66.2%` clean (`124.6d` med / `147.8d` mean; `166.7d` / `208.5d` w/ retries). **MC Payout Med (`11.83-Yr`):** **`$291,133`** (`$2,050/mo`, `MedTier $500k`). *(Pre-swap uncapped reference was `$316,577` `1H` / `$524,488` MC.)*
- **`9E Rule B Safe` (`1.50× / 1.25× -> 1.00×` | Month-End + Scaling + `$4k` Cap):** **`$122,993`** `1H` net (`$368,979` at `3×`), **`1/1` blow** (`81.3%` funded, `MaxTier $250k`), `73.5%` clean pass (`182.6d` med clean), **`$223,350`** `11.83-Yr` MC median.
- **Exact Rules, Day-1 Launch Runbook, Full Month-Wise Ledgers & MC:** See [`docs/THE5ERS_HIGH_STAKES_RULE_B.md`](THE5ERS_HIGH_STAKES_RULE_B.md) and `python scripts/run_9e_realistic_audit.py`.

*(Note: Sections 1–3 above reflect historical **pre-swap `10E` FundedNext `5%/10%`** reference runs without index/gold overnight carry.)*
