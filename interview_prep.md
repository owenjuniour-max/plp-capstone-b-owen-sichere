# Junior Data Analyst Interview Preparation — Owen Sichere

## Part 1 — Five Technical Interview Questions & Answers

### 1. Explain a `LEFT JOIN` (and when it differs from an `INNER JOIN`).
A `LEFT JOIN` returns **all rows from the left table** and matching rows from the right table, filling `NULL` wherever the right table has no match; an `INNER JOIN` returns **only rows that match in both tables**.
- **In practice (from my KopaFlow Capstone):** When joining `loans` (left, 4,800 rows) to pre-aggregated `loan_dpd` (right), `LEFT JOIN` kept every disbursed loan—even newly disbursed loans with zero installments yet—while `COALESCE(had_dpd_30_plus, 0)` avoided dropping active facilities. I also learned to pre-aggregate 1-to-many child tables (`repayments`) inside a CTE first so `JOIN`s never inflate `SUM(principal_kes)`.

### 2. How do you handle missing data in a dataset?
I never blindly drop or zero-fill missing values before diagnosing *why* they are missing:
1. **Audit first:** Quantify missingness per column and check whether missingness correlates with another segment (MCAR vs. MAR).
2. **Choose the right strategy by variable type:**
   - **Skewed numeric features (e.g., `monthly_income_kes`, `interest_rate`):** Impute using the **grouped median** (`risk_tier` median for income, `product_type` median for interest rate) so outliers don't distort typical values.
   - **Categorical fields (e.g., `channel`):** Impute with mode or explicit `'Unknown'` depending on downstream reporting.
   - **Corrupted identifiers / orphan foreign keys (e.g., 15 orphan loans):** Drop and log in the cleaning audit so referential integrity holds.

### 3. When do you use the Mean vs. the Median?
- **Mean** is the arithmetic average and is best for roughly symmetric distributions without extreme outliers—or when total volume matters (e.g., `total_principal / loan_count` gives average ticket KES 42,221).
- **Median** is the 50th percentile and is superior for **skewed distributions or outliers**, such as borrower monthly income or loan amounts (where a few KES 220K Asset Finance loans pull the mean KES 42,221 above the median KES 35,800). In my `src/cleaning.py` pipeline, I used grouped **medians** for imputation specifically to resist outlier bias.

### 4. What does a `p`-value mean?
A `p`-value is the probability of observing a test statistic at least as extreme as the one measured **assuming the null hypothesis ($H_0$: no difference or no relationship) is true**.
- It is **not** the probability that $H_0$ is true; rather, if $p < \alpha$ (typically $0.05$ or $0.001$), the observed pattern is unlikely due to random sampling noise alone, so we reject $H_0$.
- **Example from KopaFlow:** Comparing acquisition channels gave $\chi^2 = 189.85, p = 5.95 \times 10^{-42}$, and comparing performing vs. defaulted borrower income gave Welch $t = 7.24, p = 4.48 \times 10^{-13}$—confirming the default differences are statistically real, not chance fluctuations.

### 5. How would you investigate a sudden drop in sales (or loan disbursements)?
I follow a structured 5-step funnel to isolate root cause before recommending action:
1. **Verify data & pipeline integrity first:** Check ETL timestamps, missing files, schema changes, or duplicate/dropped records so we don't chase a reporting bug.
2. **Segment the drop:** Break volume down by **time** (exact day/week drop started), **channel** (Mobile App vs. USSD vs. Agent), **region/branch**, and **product/tier** (`GROUP BY ...` + `LAG()` MoM comparison) to see if the drop is broad or localised.
3. **Decompose into Drivers:** Check `Volume = Traffic/Applicants × Approval/Conversion Rate × Average Ticket Size`.
4. **Cross-check operational & external causes:** App outage, KYC gate tightening, pricing/interest change, competitor promo, or regional seasonality.
5. **Quantify & report:** Present the affected segment, root cause, KES revenue impact, and immediate recovery test to stakeholders.

---

## Part 2 — Two Behavioural Stories (STAR Method)

### Story 1: Diagnosing and Fixing a SQL Join Fan-Out Inflation Bug
- **Situation:** While building Q1 of my KopaFlow Capstone (`sql/queries.sql`) to report principal and PAR 30+ by Product Type × Risk Tier, the query totals came out ~4× higher than my Python scorecard (KES 86.9M in a single segment instead of KES 13.3M).
- **Task:** Identify why SQLite and Python disagreed and reconcile every KPI across SQL, Python, Excel, and Looker Studio.
- **Action:** I inspected the table grain and realised joining `loans` directly to `repayments` (1-to-many installments) duplicated `l.principal_kes` across every installment row. I refactored Q1 using a `WITH loan_dpd AS (SELECT loan_id, MAX(is_dpd_30_plus) ... GROUP BY loan_id)` CTE to collapse `repayments` to loan grain before `LEFT JOIN`ing.
- **Result:** Total principal reconciled **100% to KES 202.66M** across SQL, Python, Excel, and Looker Studio, and I caught the exact same fan-out pattern early when designing Q5.

### Story 2: Challenging a Vanity Growth Metric with Net Risk-Adjusted Analysis
- **Situation:** USSD accounted for **1,581 loans (33% of loan count)** and looked like a major growth engine on raw volume charts.
- **Task:** Evaluate whether USSD growth was actually profitable for KopaFlow after accounting for KYC verification and credit defaults.
- **Action:** In Q4 (`sql/queries.sql`), I combined interest + fee revenue minus a 65% Loss Given Default (LGD) provision across channels, ranked channels with `RANK() OVER (...)`, and validated the default gap with a Chi-Square test ($\chi^2 = 189.85, p < 0.001$).
- **Result:** Proved USSD generated a **negative -1.17% net yield (-KES 605K margin, 28.72% default, 73.81% KYC)** while Mobile App delivered **+7.15% net yield**, shaping our executive recommendation to enforce mandatory KYC gates and shift repeat volume to Mobile App (**+180 to +230 bps** projected yield gain).
