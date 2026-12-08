# Executive Summary — KopaFlow Digital Finance Portfolio Audit (Track B)

**Prepared for:** Head of Credit & Portfolio Growth  
**Prepared by:** Owen Sichere, Junior Data Analyst (`plp-capstone-b-owen-sichere`)  
**Scope:** 4,800 loans (KES 202.66M disbursed) across 2,400 borrowers and 16,128 installments (Jan 2025 – Sep 2026)

---

## 1. The Big Idea

KopaFlow’s headline **4.69% net portfolio yield** hides a sharp profitability split: **Mobile App (+7.15% yield)** and **Agent Network (+5.57% yield)** generate **KES 10.12M** in positive net margin, while **USSD lending (-1.17% yield, -KES 0.61M net loss)** and **unverified-KYC / Tier C Emergency Personal loans (36.92% default)** are actively eroding capital. Rebalancing underwriting rules and enforcing pre-disbursement KYC can recover **KES 3.4M–4.8M** in annualised credit losses without slowing prime SME growth.

---

## 2. Key Analytical Findings

1. **Channel Acquisition Quality Drives Profitability ($\chi^2 = 189.85, p = 5.95 \times 10^{-42}$):**
   - **Mobile App** (2,281 loans; KES 107.83M) achieves **98.73% KYC verification**, **11.97% default**, and **+7.15% net yield**.
   - **Agent Network** (938 loans; KES 43.20M) achieves **99.25% KYC verification**, **14.07% default**, and **+5.57% net yield**.
   - **USSD** (1,581 loans; KES 51.64M) drops to **73.81% KYC verification** and **28.72% default**, resulting in a **negative -1.17% net yield**.
2. **Risk Concentrates in Emergency Personal & Tier C Segments:**
   - **Emergency Personal Tier C** records a **36.92% default rate** and **49.23% PAR 30+** (455 loans), compared with **5.63%** for **Asset Finance Tier A** and **6.34%** for **Working Capital Tier A**.
   - Across regions, **Mombasa (36.31%)**, **Kisumu (36.05%)**, and **Eldoret (33.33%)** USSD Emergency Personal loans top the high-risk list (`HAVING COUNT >= 35 AND default_rate > 15%`).
3. **Unverified KYC Doubles Default Risk Everywhere:**
   - Unverified KYC borrowers default at **30.36%–36.11%** across all five regions versus **14.00%–17.99%** for verified borrowers.
4. **Repeat Borrowing & Income Stability Protect Portfolio Quality:**
   - **Repeat borrowers (Loan #2+)** default at **15.25%** (PAR 30+: **19.54%**) vs. **20.54%** (PAR 30+: **27.50%**) for first-time borrowers ($\chi^2 = 22.87, p = 1.73 \times 10^{-6}$).
   - Performing borrowers earn **KES 42,814/month** on average vs. **KES 38,403/month** for defaulted borrowers (Welch $t = 7.24, p = 4.48 \times 10^{-13}$).

---

## 3. Quantified Recommendations

| Priority | Action | Target Segment | Expected Quantified Impact |
| :--- | :--- | :--- | :--- |
| **1. Mandatory KYC Gate** | Require full ID + agent/app KYC verification before any loan disbursement (eliminate unverified USSD instant approvals). | Unverified USSD & first-time applicants (450 loans, KES 15.01M) | Cuts segment defaults from ~32.3% toward ~16.5%, saving **~KES 1.54M** in principal losses. |
| **2. Cap Tier C Emergency Tickets** | Reduce max ticket for Tier C Emergency Personal from KES 65K to KES 10K and restrict USSD Emergency to Tier A/B repeat borrowers. | Tier C & USSD Emergency Personal (KES 15.16M+ exposed) | Reduces high-risk loss exposure by **35%–45%**, lifting net portfolio yield by **+110 to +160 bps**. |
| **3. Graduate Repeat Borrowers** | Introduce +25% credit-line step-ups and 100 bps rate discounts for on-time Loan #1 graduates migrating from USSD to Mobile App. | 2,400 first-time borrowers & Mobile App SMEs | Increases high-margin repeat share from **50% to 62%** and shifts volume into **+7.15% yield** Mobile App loans. |

---

## 4. Business Impact

Implementing all three interventions over Q4 2026 – Q2 2027 is projected to:
- Reduce headline portfolio default rate from **17.90% to ~12.8%–13.5%**.
- Expand net risk-adjusted yield from **4.69% to ~6.5%–7.0%** (+180 to +230 bps), generating **KES 3.6M–4.6M** in incremental net margin on the current KES 202.66M book.

---

## 5. Limitations & Risks

1. **Synthetic Portfolio Calibration:** Data is generated via a calibrated synthetic model (`data/generate_data.py`, `seed=42`) reflecting realistic East African mobile-lending mechanics rather than live production ledger extracts; thresholds should be back-tested on historical production cohorts before rollout.
2. **Assumed Loss Given Default (LGD = 65%):** Net yield uses a uniform 65% LGD assumption on defaulted principal and excludes collection agency costs and funding cost of capital.
3. **Right-Censoring of Recent Vintages:** Loans disbursed in Jul–Aug 2026 have shorter seasoning windows as of `2026-09-30`, which may understate final lifetime default rates for the newest cohort.
