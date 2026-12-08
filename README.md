# KopaFlow Digital Finance — Credit Risk & Channel Portfolio Analytics (Track B Capstone)

**Repository:** `plp-capstone-b-owen-sichere`  
**Author:** Owen Sichere (`owenjuniour@gmail.com`)  
**Track:** Track B (FinTech & Digital Financial Services Analytics)  
**Reporting Window:** January 2025 – September 2026 (`as_of_date = 2026-09-30`)

---

## 1. Business Problem & Project Brief (Phase 1 — Ask)

### Stakeholder & Decision Context
- **Primary Stakeholder:** Head of Credit & Portfolio Growth, KopaFlow Digital Finance (Kenya).
- **Business Problem:** KopaFlow scaled monthly loan disbursements more than 22× from KES 1.05M (Jan 2025) to KES 24.02M (Aug 2026), reaching KES 202.66M total principal across 4,800 loans. However, rising late-stage delinquency (17.90% overall default rate; 23.52% PAR 30+) is compressing net portfolio yield to **4.69%**, and leadership lacks segment-level clarity on where losses originate.
- **Decision Informed:** Where to tighten underwriting caps, enforce mandatory KYC verification, and reallocate marketing & capital across acquisition channels (Mobile App, Agent Network, USSD) and loan products for Q4 2026–2027.

### Analytical Questions
1. Which **Product Type × Risk Tier** combinations drive the highest default rates and 30+ DPD exposure?
2. Which **Region × Channel × Product** segments exceed a 15% default threshold at meaningful scale ($\ge 35$ loans)?
3. How have monthly disbursements, month-over-month growth, and default rates evolved across 2025–2026?
4. How do acquisition channels (**Mobile App**, **Agent Network**, **USSD**) rank on KYC verification, credit loss, and net risk-adjusted yield?
5. Do **repeat borrowers (Loan #2+)** outperform first-time borrowers, and is the difference in default rate and borrower income statistically significant?

### Success Criteria
- Deliver a 100% reproducible pipeline (`generate_data.py` $\rightarrow$ `cleaning.py` $\rightarrow$ SQLite $\rightarrow$ SQL & Python notebooks) with zero PII exposure.
- Quantify at least three actionable underwriting/channel policy changes projected to improve net portfolio yield by **+150 to +250 bps** while protecting prime growth.

---

## 2. Key Findings

| Metric / Segment | Verified Finding | Business Implication |
| :--- | :--- | :--- |
| **Portfolio Baseline** | **4,800** clean loans (**KES 202.66M** principal) across **2,400** customers; **17.90%** default rate, **23.52%** PAR 30+, **4.69%** net yield | Headline yield masks severe losses concentrated in unverified USSD & Tier C Emergency loans |
| **Channel Divergence** | **Mobile App** delivers **+7.15% net yield** (11.97% default); **USSD** delivers **-1.17% net yield** (28.72% default, -KES 605K net margin) | USSD is currently value-destructive after credit losses ($\chi^2 = 189.85, p < 0.001$) |
| **Product × Risk Matrix** | **Emergency Personal + Tier C** defaults at **36.92%** (PAR 30+ **49.23%**) vs. **Asset Finance Tier A (5.63%)** & **Working Capital Tier A (6.34%)** | Capping Tier C Emergency Personal tickets and shifting mix to Tier A/B business loans cuts losses sharply |
| **KYC Verification Gap** | Across all 5 regions, **Unverified KYC** borrowers default at **30.36%–36.11%** vs. **14.00%–17.99%** for **Verified KYC** | Enforcing KYC prior to disbursement halves default incidence in every operating county |
| **Repeat Borrower Effect** | **Repeat borrowers** default at **15.25%** vs. **20.54%** for first-time borrowers ($\chi^2 = 22.87, p = 1.73 \times 10^{-6}$) | Graduated credit limits reward proven repayers while keeping initial loan tickets conservative |
| **Income & Default** | Performing borrowers earn **KES 42,814/mo** vs. **KES 38,403/mo** for defaulted borrowers (Welch $t = 7.24, p = 4.48 \times 10^{-13}$) | Incorporating verified income-to-installment thresholds improves Tier B/C screening |

---

## 3. Tools Used

- **Data Engineering & Storage:** Python 3.11, `pandas`, `numpy`, `sqlite3`
- **Statistical Analysis & Visualisation:** `scipy`, `matplotlib`, `seaborn`
- **SQL Analytics:** SQLite (`JOIN`, CTEs, `GROUP BY ... HAVING`, `LAG()`, `SUM() OVER`, `RANK()`)
- **Reporting & BI:** Interactive Web BI Dashboard (Looker Studio-aligned design), `openpyxl` (`stakeholder_summary.xlsx`), PDF Executive & Visual Reports, Slide Deck

---

## 4. Repository Structure

```text
plp-capstone-b-owen-sichere/
├── README.md                          # Project brief, key findings, setup & dashboard link
├── requirements.txt                   # Exact Python dependencies
├── data/
│   ├── README.md                      # Data dictionary, lineage, licence & Ethics/Privacy Statement
│   ├── generate_data.py               # Deterministic raw dataset generator (seed=42)
│   ├── raw/                           # Raw CSVs with realistic defects (customers, loans, repayments)
│   └── capstone.db                    # Clean SQLite analytical database
├── src/
│   └── cleaning.py                    # Reusable 6-dimension audit, pseudonymisation & cleaning module
├── notebooks/
│   ├── 01_cleaning.ipynb              # Six-dimension quality audit, cleaning log & SQLite load
│   ├── 02_eda.ipynb                   # Univariate, bivariate & segmentation EDA with charts
│   └── 03_analysis.ipynb              # pd.read_sql queries, KPI scorecard & statistical tests
├── sql/
│   └── queries.sql                    # 6 commented analytical SQL queries (JOIN, HAVING, Window)
└── reports/
    ├── executive_summary.md           # 1-2 page executive summary (Markdown)
    ├── executive_summary.pdf          # 1-2 page executive summary (PDF)
    ├── visual_report.pdf              # Dashboard & analytical chart report (PDF)
    ├── dashboard.png                  # High-resolution dashboard snapshot
    ├── slides.pdf                     # 10-slide Demo Day presentation deck
    ├── speaker_notes.md               # 7-min story + 3-min code walk-through script & Q&A prep
    └── stakeholder_summary.xlsx       # Filterable multi-sheet Excel summary for stakeholders
```

---

## 5. How to Run (Reproducibility Guide)

```bash
# 1. Clone the repository and enter the directory
git clone https://github.com/owen-sichere/plp-capstone-b-owen-sichere.git
cd plp-capstone-b-owen-sichere

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. (Optional) Regenerate raw CSVs deterministically
python data/generate_data.py

# 4. Run notebooks in order
jupyter notebook notebooks/01_cleaning.ipynb
jupyter notebook notebooks/02_eda.ipynb
jupyter notebook notebooks/03_analysis.ipynb
```

---

## 6. Dashboard Link & Visual Report

- **Interactive BI Dashboard (Live Web App):** Included directly in the project preview (`Overview` & `SQL & Statistics` views with interactive Region, Product, Channel, Risk Tier, and Cohort filters).
- **Static Snapshot & PDF Report:** [`reports/dashboard.png`](reports/dashboard.png) and [`reports/visual_report.pdf`](reports/visual_report.pdf).
- **Looker Studio Export:** Compatible with `data/capstone.db` / `reports/stakeholder_summary.xlsx` following Lab 4.7 KPI scorecard, trend, breakdown, and filter-control design principles.
- **Live Looker Studio Dashboard:** https://datastudio.google.com/reporting/dcc53805-67fc-4459-bc1a-1d502b6251cc
---

## 7. Author Details

- **Name:** Owen Sichere
- **Email:** `owenjuniour@gmail.com`
- **Program:** PLP Data Analytics — Track B End-to-End Capstone (Assignment 6B)
