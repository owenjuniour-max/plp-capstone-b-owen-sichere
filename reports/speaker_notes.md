# Demo Day Presentation Script & Code Walk-Through Guide (Phase 6 — Act)

**Total Time:** 10 minutes presentation (7 minutes Story + 3 minutes Live Code Walk-Through) + 5 minutes Panel Q&A.  
**Slide Deck:** `reports/slides.pdf` (10 slides)

---

## Part 1: 7-Minute Business Story (Slides 1–8)

### Slide 1 — Title & Problem Context (0:00 – 0:45)
> "Good morning panel. I’m Owen Sichere, and for Track B I analysed **KopaFlow Digital Finance’s** lending portfolio from January 2025 through September 2026. KopaFlow scaled rapidly—disbursing **KES 202.66 million across 4,800 loans**—but rising defaults at **17.90%** have compressed net yield to **4.69%**. My stakeholder, the Head of Credit and Portfolio Growth, needed to know where losses originate and how to protect yield without choking prime growth."

### Slide 2 — Data Scope & Section 3.23 Ethics Safeguards (0:45 – 1:30)
> "The dataset spans three relational tables: 2,400 borrowers, 4,800 loans, and 16,128 repayment installments. Before touching analytics, we applied Section 3.23 privacy controls: raw customer IDs were hashed with a salted SHA-256 `customer_key`, all direct PII—names, national IDs, phone numbers, emails, raw credit scores, and exact GPS coordinates—were stripped, and birth dates were generalised into age bands. Every published chart and Excel table reports strictly aggregated groups of 15 or more loans."

### Slide 3 — Six-Dimension Data Quality Audit (1:30 – 2:15)
> "Auditing the raw exports across the six quality dimensions caught over 1,250 issues: 215 duplicate primary keys, 15 orphan loan records with invalid customer IDs, 329 missing values, 201 validity errors such as negative fees and future birth dates, and 493 formatting inconsistencies. My reusable `clean_all_tables` function in `src/cleaning.py` resolved these deterministically, recorded a 10-step cleaning log, and loaded clean tables into SQLite."

### Slide 4 — The Big Idea & KPI Scorecard (2:15 – 3:15)
> "Here is the headline insight: **KopaFlow does not have a portfolio-wide credit crisis—it has a channel and KYC concentration problem.** Overall net yield is **4.69%**, PAR 30+ is **23.52%**, and on-time installments sit at **81.54%**. But when we slice the book by acquisition channel, the picture splits completely."

### Slide 5 — Channel Profitability Split (3:15 – 4:15)
> "Mobile App loans—our largest channel at KES 107.8 million—default at just **11.97%** and deliver **+7.15% net yield**, generating **KES 7.71 million** in net margin. Agent Network loans earn **+5.57% net yield**. Meanwhile, **USSD loans default at 28.72%** and produce a **negative -1.17% net yield**—destroying KES 605,000 in capital. Why? Only **73.81%** of USSD loans are KYC-verified compared with **99%** on App and Agent."

### Slide 6 — Product × Risk Matrix & KYC Gap (4:15 – 5:15)
> "Drilling down with SQL, **Emergency Personal Tier C** hits a **36.92% default rate** and **49.23% PAR 30+**, versus just **5.63%** on Tier A Asset Finance and **6.34%** on Tier A Working Capital. Across all five Kenyan regions, unverified KYC borrowers default at **30% to 36%**—more than double the **14% to 18%** rate for verified borrowers. Mombasa and Kisumu USSD Emergency loans top the risk list at **36%**."

### Slide 7 — Statistical Validation (5:15 – 6:00)
> "These patterns are statistically robust. Chi-square tests confirm highly significant associations between default and acquisition channel ($\chi^2 = 189.85, p < 10^{-41}$, Cramér’s $V = 0.20$), risk tier ($\chi^2 = 206.28$), and repeat borrowing ($15.25\%$ repeat vs. $20.54\%$ first-time, $p = 1.73 \times 10^{-6}$). A Welch t-test also confirms performing borrowers earn **KES 4,412 more per month** on average ($t = 7.24, p = 4.48 \times 10^{-13}$)."

### Slide 8 — Recommendations, Impact & Limitations (6:00 – 7:00)
> "We recommend three concrete actions: first, enforce a hard KYC gate before disbursement, saving **~KES 1.54 million**; second, cap Tier C Emergency Personal tickets at KES 10,000 and restrict USSD Emergency to verified repeat borrowers; third, graduate on-time Loan #1 borrowers into Mobile App SME lines. Together, these raise net yield by **+180 to +230 bps**—recovering **KES 3.6M–4.6M**. Honest limitations include synthetic calibration, an assumed 65% LGD, and shorter seasoning on July–August 2026 vintages."

---

## Part 2: 3-Minute Live Code Walk-Through (7:00 – 10:00)

1. **Minute 1 — `src/cleaning.py` & `01_cleaning.ipynb`:** Show `audit_six_dimensions()` and `clean_all_tables()`, highlighting the SHA-256 `customer_key` pseudonymisation, orphan removal, and SQLite export.
2. **Minute 2 — `sql/queries.sql`:** Walk through Query 1 (CTE pre-aggregating repayments to prevent 1-to-many fan-out double counting), Query 2 (`GROUP BY ... HAVING COUNT >= 35 AND AVG(is_default) > 0.15`), and Query 3 (`LAG` + cumulative `SUM() OVER` window functions).
3. **Minute 3 — `03_analysis.ipynb` & Dashboard:** Show `pd.read_sql` feeding the KPI scorecard and `scipy.stats` Chi-Square / Welch t-test, then switch briefly to the interactive dashboard filters and `reports/stakeholder_summary.xlsx`.

---

## Part 3: Likely Panel Q&A Prep (5 Minutes)

- **Q: Why did you pre-aggregate repayments in a CTE in Query 1 instead of joining directly?**  
  *A:* Because `repayments` has multiple installments per `loan_id`. Joining directly multiplies `SUM(l.principal_kes)` by the installment count (fan-out error). Pre-aggregating to loan grain inside `loan_dpd` keeps every principal sum exact.
- **Q: Why use Welch’s t-test instead of Student’s t-test for borrower income?**  
  *A:* Sample sizes are unequal (3,941 performing vs. 859 defaulted) and variances may differ; Welch’s t-test does not assume equal variance (`equal_var=False`).
- **Q: Could someone re-identify a borrower from your published Excel or dashboard?**  
  *A:* No—all direct PII and GPS coordinates were dropped prior to SQLite load, `customer_id` was salted SHA-256 hashed, DOB became an age band, and all published tables contain aggregated cells with $n \ge 15$.
