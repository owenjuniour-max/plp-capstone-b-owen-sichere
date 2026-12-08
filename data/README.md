# Data Documentation, Lineage & Ethics Statement (Phase 2 — Prepare)

## 1. Data Source, Licence & Access Details

- **Dataset Name:** KopaFlow Digital Finance — Track B Lending & Repayment Portfolio (Synthetic Generator)
- **Source / Generator Script:** `data/generate_data.py` (deterministic generation with `SEED = 42`, producing raw CSVs under `data/raw/`).
- **Licence:** CC0 1.0 Universal (Public Domain Dedication — synthetic analytical dataset created for educational & portfolio evaluation).
- **Date Accessed / Generated:** `2026-12-07` (portfolio reporting cutoff `AS_OF_DATE = 2026-09-30`).
- **Warehouse Output:** `data/capstone.db` (SQLite 3 database populated by `src/cleaning.py` / `notebooks/01_cleaning.ipynb`).

---

## 2. Table Grain & Schema

| Table | Raw Rows | Clean Rows | Grain (One Row Per...) | Key Fields Used |
| :--- | :---: | :---: | :--- | :--- |
| `customers` | 2,448 | 2,400 | Unique pseudonymised borrower (`customer_key`) | `customer_key`, `region`, `age_band`, `signup_date`, `preferred_channel`, `monthly_income_kes`, `kyc_verified`, `risk_tier` |
| `loans` | 4,887 | 4,800 | Unique disbursed loan facility (`loan_id`) | `loan_id`, `customer_key`, `disbursement_date`, `disbursement_month`, `product_type`, `channel`, `principal_kes`, `interest_rate`, `origination_fee_kes`, `term_months`, `loan_sequence`, `is_repeat_borrower`, `loan_status`, `is_default` |
| `repayments` | 16,223 | 16,128 | Scheduled/collected loan installment (`repayment_id`) | `repayment_id`, `loan_id`, `installment_number`, `due_date`, `payment_date`, `amount_due_kes`, `amount_paid_kes`, `late_fee_kes`, `days_past_due`, `is_dpd_30_plus`, `is_on_time` |

---

## 3. Ethics & Privacy Statement (Applying Section 3.23)

Financial lending records contain sensitive personally identifiable information (PII) and quasi-identifiers that could expose individual borrowers to identity theft, financial embarrassment, or discriminatory profiling if published raw. To uphold Section 3.23 data-minimisation and privacy standards:

### A. Personal & Sensitive Fields Identified in Raw Data
- **Direct Identifiers:** `full_name`, `national_id`, `phone_number`, `email`, and raw operational `customer_id`.
- **High-Precision Quasi-Identifiers:** `date_of_birth` (exact birth date) and `gps_lat` / `gps_lon` (home/disbursement coordinates).
- **Sensitive Financial Attributes:** `credit_score_raw` (proprietary raw bureau score) and `monthly_income_kes`.

### B. Transformations, Removals & Pseudonymisation Applied (`src/cleaning.py`)
1. **Salted Cryptographic Pseudonymisation:** Raw `customer_id` values are deterministically hashed using salted SHA-256 (`PS-<12-hex-chars>`) to create `customer_key` for relational joins without retaining operational customer IDs.
2. **Direct PII Stripping:** `full_name`, `national_id`, `phone_number`, `email`, `gps_lat`, `gps_lon`, and `credit_score_raw` are permanently dropped prior to loading `data/capstone.db`.
3. **Generalisation of Quasi-Identifiers:** Exact `date_of_birth` is converted into broad `age_band` buckets (`18-24`, `25-34`, `35-44`, `45-54`, `55+`), and GPS coordinates are excluded in favour of macro-level `region` (`Nairobi`, `Mombasa`, `Kisumu`, `Nakuru`, `Eldoret`).

### C. Why Published Outputs Cannot Identify Individuals
- All files under `reports/` (`executive_summary.pdf`, `visual_report.pdf`, `slides.pdf`, `stakeholder_summary.xlsx`, `dashboard.png`) and the interactive BI dashboard publish **strictly aggregated metrics** (region, channel, product, risk tier, and monthly cohort summaries).
- Every reported breakdown cell respects a minimum group size threshold ($k \ge 15$ loans; SQL risk flagging in Query 2 enforces `HAVING COUNT(*) >= 35`), preventing singling-out or attribute disclosure.
- No raw row-level borrower PII appears in any notebook chart, SQL export, Excel table, or presentation slide.
