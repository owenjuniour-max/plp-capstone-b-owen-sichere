# Junior Data Analyst Interview Preparation — OWEN SICHERE

## Part 1: Five Technical Questions

### 1. Explain a `LEFT JOIN` and how you prevent a fan-out join bug
A `LEFT JOIN` returns every row from the left (primary) table and matches rows from the right table where the join condition holds. If no match exists in the right table, the right-table columns return `NULL`, preserving all records from the left table.

**Preventing a fan-out join:** A fan-out occurs when the right table contains multiple matching rows per key (one-to-many or many-to-many), multiplying left-table rows and silently inflating `SUM()` or `COUNT()` metrics. Before joining, I inspect key uniqueness (`COUNT(*) vs. COUNT(DISTINCT key)`) and pre-aggregate the child table inside a CTE (`GROUP BY join_key`) so the join operates at a strict 1:1 grain.

---

### 2. How do you handle missing data in a dataset?
First, I quantify the proportion and pattern of missingness using `df.isna().sum()` in pandas and check whether values are missing completely at random or tied to a specific business process (e.g., unrecorded fields for older cohorts).
- **Drop rows/columns** only when missingness is negligible (<2–5%) or a column is >60–70% empty and non-recoverable.
- **Impute numerically** using the **median** when distributions are skewed (to avoid outlier distortion) or grouped medians by segment, rather than a blind global mean.
- **Impute categorically** with an explicit `"Unknown"` or `"Missing"` label (or flag column `is_missing`) when missingness itself carries analytical signal—such as incomplete onboarding records.

---

### 3. When should you use Mean vs. Median?
Both measure central tendency, but they behave very differently under skew and outliers:
- **Mean** (arithmetic average) uses every value and works best for symmetric, normally distributed metrics without extreme outliers (e.g., daily sensor readings or standardised test scores).
- **Median** (50th percentile) is robust to extreme values and is the right choice for skewed commercial and financial metrics such as transaction values, household income, delivery times, or customer lifetime value—where a handful of whale accounts pull the mean upward and misrepresent the typical customer.

---

### 4. What does a p-value mean in plain business terms?
A p-value measures how likely we would be to observe a difference at least as extreme as our sample result **if the null hypothesis (no real effect or difference) were actually true**.
- Using a standard significance threshold of $\alpha = 0.05$, a p-value of $0.02$ means there is only a 2% chance of seeing that lift purely from random noise under the null hypothesis—giving us statistical evidence to reject the null.
- **Crucial caveat:** Statistical significance ($p < 0.05$) does not automatically mean practical business significance; I always check effect size, confidence intervals, and sample size before recommending action.

---

### 5. How would you investigate a sudden drop in sales?
I follow a structured diagnostic funnel rather than guessing:
1. **Verify Data Integrity First:** Check ETL/pipeline freshness, missing partitions, duplicate/dropped joins, currency conversions, or tracking outage before assuming a real business drop.
2. **Scope the Timeline & Granularity:** Pinpoint the exact date/hour the drop started and check whether it is a sudden step-change or gradual trend, adjusting for seasonality or public holidays.
3. **Segment & Isolate:** Break sales down by region, channel, product category, customer type (new vs. returning), and device to see if the drop is isolated or universal.
4. **Decompose the Metric:** Separate `Revenue = Traffic × Conversion Rate × Average Order Value (AOV)` to locate where the funnel broke (e.g., checkout error vs. traffic decline vs. pricing/promo expiry).
5. **Cross-Check Context & Recommend:** Correlate findings with product releases, stockouts, or competitor moves, and present quantified findings with targeted next steps.

---

## Part 2: Two Behavioural Stories (STAR Method)

### Story 1: Catching and Fixing a Fan-Out Join Inflation Error in the Capstone
- **Situation:** During my PLP Data Analytics Capstone analysing commercial segment performance, initial multi-table SQL joins produced segment revenue totals that looked unusually high compared to summary controls.
- **Task:** Verify the true underlying revenue grain, identify why the figures diverged, and ensure all downstream risk-adjusted growth metrics were accurate before presenting insights.
- **Action:** I ran cardinality diagnostics (`COUNT(*) vs. COUNT(DISTINCT transaction_id)`) across each joined table in SQL and cross-checked row expansion in Python (pandas). I traced the bug to a many-to-many fan-out join on customer/order attributes, refactored the SQL using a deduplicated CTE aggregated at the transaction grain prior to joining, and built automated reconciliation checks comparing pre- and post-join totals.
- **Result:** Eliminated ~34% duplicated revenue inflation across four commercial segments, shifted the ranking of top-performing segments once risk-adjusted growth was recalculated, and established a clean, reproducible pipeline documented in GitHub.

### Story 2: Maintaining 99%+ Quality & Resolving Ambiguous Taxonomy Rules at CloudFactory
- **Situation:** While working on a high-throughput bilingual data annotation and evaluation workflow at CloudFactory with strict 24–48-hour SLAs, a batch of edge-case Finance and Kiswahili language records contained conflicting guideline interpretations that threatened team calibration accuracy.
- **Task:** Maintain my 99%+ quality score and >98% label accuracy while helping prevent cascading annotation errors across the wider squad.
- **Action:** I compiled concrete edge-case examples with timestamped evidence, documented the specific rubric ambiguity in structured audit rationales, and escalated them proactively to team leads during our weekly calibration audit with proposed decision rules.
- **Result:** Client guidelines were clarified for the entire team, calibration variance dropped across subsequent batches, and I sustained a 99%+ quality rating across 2,000+ completed deliverables without missing an SLA deadline.
