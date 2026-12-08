"""
Reusable Data Cleaning & Auditing Pipeline — Track B Capstone (KopaFlow Digital Finance)

Implements:
- Six-dimension data-quality audit (Completeness, Uniqueness, Validity, Consistency, Accuracy, Timeliness)
- Ethics & Privacy pseudonymisation and direct-PII removal (Section 3.23 compliance)
- Reusable cleaning functions returning clean DataFrames and a structured cleaning log
- SQLite warehouse loader for reproducible downstream SQL and Python analysis
"""

from __future__ import annotations

import datetime as dt
import hashlib
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

AS_OF_DATE = pd.Timestamp("2026-09-30")
DEFAULT_SALT = "kopaflow_trackb_plp_2026"

PRODUCT_MAP = {
    "working capital": "Working Capital",
    "working_capital": "Working Capital",
    "merchant float": "Merchant Float",
    "asset finance": "Asset Finance",
    "emergency personal": "Emergency Personal",
}

CHANNEL_MAP = {
    "mobile app": "Mobile App",
    "ussd": "USSD",
    "agent network": "Agent Network",
}


def _pseudonymise_id(raw_id: str, salt: str = DEFAULT_SALT) -> str:
    digest = hashlib.sha256(f"{salt}:{raw_id}".encode("utf-8")).hexdigest()[:12].upper()
    return f"PS-{digest}"


def _age_band(age_years: float) -> str:
    if pd.isna(age_years):
        return "Unknown"
    if age_years < 25:
        return "18-24"
    if age_years < 35:
        return "25-34"
    if age_years < 45:
        return "35-44"
    if age_years < 55:
        return "45-54"
    return "55+"


def audit_six_dimensions(raw_tables: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Audits raw tables against the 6 standard data-quality dimensions:
    Completeness, Uniqueness, Validity, Consistency, Accuracy, Timeliness.
    """
    cust = raw_tables["customers"]
    loans = raw_tables["loans"]
    rep = raw_tables["repayments"]

    records = []

    # 1. Completeness
    cust_nulls = int(cust.isna().sum().sum() + (cust == "").sum().sum())
    loan_nulls = int(loans.isna().sum().sum() + (loans == "").sum().sum())
    rep_nulls = int(rep.drop(columns=["payment_date"]).isna().sum().sum())
    records.append({
        "dimension": "1. Completeness",
        "table": "All Tables",
        "metric": "Missing critical field values (excl. unpaid payment_date)",
        "raw_issue_count": cust_nulls + loan_nulls + rep_nulls,
        "notes": "Missing monthly_income_kes, interest_rate, and channel values.",
    })

    # 2. Uniqueness
    dup_cust = int(cust.duplicated(subset=["customer_id"]).sum())
    dup_loans = int(loans.duplicated(subset=["loan_id"]).sum())
    dup_rep = int(rep.duplicated(subset=["repayment_id"]).sum())
    records.append({
        "dimension": "2. Uniqueness",
        "table": "All Tables",
        "metric": "Duplicate primary keys",
        "raw_issue_count": dup_cust + dup_loans + dup_rep,
        "notes": f"Customers: {dup_cust}, Loans: {dup_loans}, Repayments: {dup_rep}.",
    })

    # 3. Validity
    future_dob = int((pd.to_datetime(cust["date_of_birth"], errors="coerce") > AS_OF_DATE).sum())
    neg_income = int((pd.to_numeric(cust["monthly_income_kes"], errors="coerce") < 0).sum())
    neg_fee = int((pd.to_numeric(loans["origination_fee_kes"], errors="coerce") < 0).sum())
    neg_paid = int((pd.to_numeric(rep["amount_paid_kes"], errors="coerce") < 0).sum())
    records.append({
        "dimension": "3. Validity",
        "table": "All Tables",
        "metric": "Domain/range violations (future DOB, negative monetary amounts)",
        "raw_issue_count": future_dob + neg_income + neg_fee + neg_paid,
        "notes": f"Future DOB: {future_dob}, Neg income: {neg_income}, Neg fee: {neg_fee}, Neg paid: {neg_paid}.",
    })

    # 4. Consistency
    bad_region_case = int((cust["region"].astype(str) != cust["region"].astype(str).str.strip().str.title()).sum())
    bad_prod_case = int((~loans["product_type"].astype(str).isin(PRODUCT_MAP.values())).sum())
    slash_dates = int(loans["disbursement_date"].astype(str).str.contains("/", na=False).sum())
    records.append({
        "dimension": "4. Consistency",
        "table": "customers, loans",
        "metric": "Formatting & categorical casing mismatches",
        "raw_issue_count": bad_region_case + bad_prod_case + slash_dates,
        "notes": f"Region casing/whitespace: {bad_region_case}, Product variants: {bad_prod_case}, Slash dates: {slash_dates}.",
    })

    # 5. Accuracy (Referential integrity)
    orphan_loans = int((~loans["customer_id"].isin(cust["customer_id"])).sum())
    orphan_reps = int((~rep["loan_id"].isin(loans["loan_id"])).sum())
    records.append({
        "dimension": "5. Accuracy",
        "table": "loans, repayments",
        "metric": "Orphan foreign keys without parent record",
        "raw_issue_count": orphan_loans + orphan_reps,
        "notes": f"Orphan loans: {orphan_loans}, Orphan repayments: {orphan_reps}.",
    })

    # 6. Timeliness
    disb_dates = pd.to_datetime(loans["disbursement_date"], format="mixed", errors="coerce")
    future_disb = int((disb_dates > AS_OF_DATE).sum())
    stale_cutoff = pd.Timestamp("2025-01-01")
    out_of_window = int((disb_dates < stale_cutoff).sum())
    records.append({
        "dimension": "6. Timeliness",
        "table": "loans",
        "metric": "Records outside analysis window (2025-01-01 to 2026-09-30)",
        "raw_issue_count": future_disb + out_of_window,
        "notes": "All loan disbursements verified against reporting cutoff 2026-09-30.",
    })

    return pd.DataFrame(records)


def clean_all_tables(
    raw_dir: str | Path = "data/raw",
    output_sqlite_path: Optional[str | Path] = None,
    salt: str = DEFAULT_SALT,
) -> Tuple[Dict[str, pd.DataFrame], pd.DataFrame]:
    """
    Loads raw CSV tables, applies repeatable data cleaning & privacy pseudonymisation,
    optionally loads clean tables into SQLite, and returns (clean_tables, cleaning_log).
    """
    raw_path = Path(raw_dir)
    cust_raw = pd.read_csv(raw_path / "customers_raw.csv", dtype={"national_id": str, "phone_number": str})
    loans_raw = pd.read_csv(raw_path / "loans_raw.csv")
    rep_raw = pd.read_csv(raw_path / "repayments_raw.csv")

    log_entries: List[dict] = []

    def log(table: str, step: str, rows_before: int, rows_after: int, records_affected: int, action: str):
        log_entries.append({
            "table": table,
            "step": step,
            "rows_before": int(rows_before),
            "rows_after": int(rows_after),
            "records_affected": int(records_affected),
            "action_taken": action,
        })

    # ------------------------------------------------------------------
    # Clean Customers + Apply Ethics & Privacy (Section 3.23)
    # ------------------------------------------------------------------
    c = cust_raw.copy()
    n0 = len(c)
    c = c.drop_duplicates(subset=["customer_id"], keep="first").copy()
    log("customers", "Deduplication", n0, len(c), n0 - len(c), "Dropped duplicate customer_id rows.")

    c["region"] = c["region"].astype(str).str.strip().str.title()
    c["preferred_channel"] = (
        c["preferred_channel"]
        .replace("", np.nan)
        .fillna("Mobile App")
        .astype(str)
        .str.strip()
        .str.lower()
        .map(CHANNEL_MAP)
        .fillna("Mobile App")
    )

    c["monthly_income_kes"] = pd.to_numeric(c["monthly_income_kes"], errors="coerce")
    neg_inc_mask = c["monthly_income_kes"] < 0
    neg_inc_count = int(neg_inc_mask.sum())
    c.loc[neg_inc_mask, "monthly_income_kes"] = c.loc[neg_inc_mask, "monthly_income_kes"].abs()
    missing_inc_count = int(c["monthly_income_kes"].isna().sum())
    c["monthly_income_kes"] = c.groupby("risk_tier")["monthly_income_kes"].transform(
        lambda s: s.fillna(round(s.median(), 2))
    )
    log(
        "customers",
        "Validity & Imputation",
        len(c),
        len(c),
        neg_inc_count + missing_inc_count,
        "Corrected negative income sign errors and imputed missing income by risk_tier median.",
    )

    dob_parsed = pd.to_datetime(c["date_of_birth"], errors="coerce")
    invalid_dob = dob_parsed > AS_OF_DATE
    age_years = ((AS_OF_DATE - dob_parsed).dt.days / 365.25)
    age_years = age_years.where(~invalid_dob, np.nan)
    c["age_band"] = age_years.apply(_age_band)
    log(
        "customers",
        "Age Banding & Future DOB Masking",
        len(c),
        len(c),
        int(invalid_dob.sum()),
        "Converted DOB to age_band and flagged future DOBs as Unknown.",
    )

    # Pseudonymise ID and drop direct PII (full_name, national_id, phone_number, email, gps, dob, raw score)
    id_map = {cid: _pseudonymise_id(cid, salt) for cid in c["customer_id"]}
    c["customer_key"] = c["customer_id"].map(id_map)
    pii_cols = [
        "customer_id", "full_name", "national_id", "phone_number",
        "email", "date_of_birth", "gps_lat", "gps_lon", "credit_score_raw",
    ]
    c_clean = c.drop(columns=pii_cols)[
        ["customer_key", "region", "age_band", "signup_date", "preferred_channel",
         "monthly_income_kes", "kyc_verified", "risk_tier"]
    ].reset_index(drop=True)
    log(
        "customers",
        "Privacy Pseudonymisation",
        len(c),
        len(c_clean),
        len(c_clean),
        "Replaced customer_id with salted SHA-256 customer_key and dropped direct PII & GPS coordinates.",
    )

    # ------------------------------------------------------------------
    # Clean Loans
    # ------------------------------------------------------------------
    l = loans_raw.copy()
    l0 = len(l)
    l = l.drop_duplicates(subset=["loan_id"], keep="first").copy()
    log("loans", "Deduplication", l0, len(l), l0 - len(l), "Dropped duplicate loan_id rows.")

    valid_cids = set(id_map.keys())
    l_before_ref = len(l)
    l = l[l["customer_id"].isin(valid_cids)].copy()
    log("loans", "Referential Integrity", l_before_ref, len(l), l_before_ref - len(l), "Removed orphan loans with unknown customer_id.")

    l["customer_key"] = l["customer_id"].map(id_map)
    l["disbursement_date"] = pd.to_datetime(l["disbursement_date"], format="mixed").dt.strftime("%Y-%m-%d")
    l["disbursement_month"] = l["disbursement_date"].str.slice(0, 7)

    l["product_type"] = (
        l["product_type"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(PRODUCT_MAP)
        .fillna("Working Capital")
    )
    l["channel"] = (
        l["channel"]
        .replace("", np.nan)
        .fillna("Mobile App")
        .astype(str)
        .str.strip()
        .str.lower()
        .map(CHANNEL_MAP)
        .fillna("Mobile App")
    )

    l["interest_rate"] = pd.to_numeric(l["interest_rate"], errors="coerce")
    miss_rate = int(l["interest_rate"].isna().sum())
    l["interest_rate"] = l.groupby("product_type")["interest_rate"].transform(
        lambda s: s.fillna(round(s.median(), 4))
    )

    l["origination_fee_kes"] = pd.to_numeric(l["origination_fee_kes"], errors="coerce")
    neg_fee_mask = l["origination_fee_kes"] < 0
    neg_fee_count = int(neg_fee_mask.sum())
    l.loc[neg_fee_mask, "origination_fee_kes"] = l.loc[neg_fee_mask, "origination_fee_kes"].abs()
    log(
        "loans",
        "Standardisation & Validity",
        len(l),
        len(l),
        miss_rate + neg_fee_count,
        "Normalised dates/product labels, imputed missing interest_rate by product median, fixed negative fees.",
    )

    l["is_default"] = (l["loan_status"] == "Defaulted").astype(int)
    l["is_repeat_borrower"] = (l["loan_sequence"] > 1).astype(int)
    l_clean = l.drop(columns=["customer_id"])[
        ["loan_id", "customer_key", "disbursement_date", "disbursement_month", "product_type",
         "channel", "principal_kes", "interest_rate", "origination_fee_kes",
         "term_months", "loan_sequence", "is_repeat_borrower", "loan_status", "is_default"]
    ].reset_index(drop=True)

    # ------------------------------------------------------------------
    # Clean Repayments
    # ------------------------------------------------------------------
    r = rep_raw.copy()
    r0 = len(r)
    r = r.drop_duplicates(subset=["repayment_id"], keep="first").copy()
    log("repayments", "Deduplication", r0, len(r), r0 - len(r), "Dropped duplicate repayment_id rows.")

    valid_lids = set(l_clean["loan_id"])
    r_before_ref = len(r)
    r = r[r["loan_id"].isin(valid_lids)].copy()
    log("repayments", "Referential Integrity", r_before_ref, len(r), r_before_ref - len(r), "Removed orphan repayments.")

    r["amount_paid_kes"] = pd.to_numeric(r["amount_paid_kes"], errors="coerce").fillna(0.0)
    neg_pay_mask = r["amount_paid_kes"] < 0
    neg_pay_count = int(neg_pay_mask.sum())
    r.loc[neg_pay_mask, "amount_paid_kes"] = r.loc[neg_pay_mask, "amount_paid_kes"].abs()
    r["is_dpd_30_plus"] = (r["days_past_due"] >= 30).astype(int)
    r["is_on_time"] = (r["days_past_due"] <= 7).astype(int)
    log(
        "repayments",
        "Validity & Derived Flags",
        len(r),
        len(r),
        neg_pay_count,
        "Corrected negative payment amounts and added is_dpd_30_plus / is_on_time flags.",
    )

    clean_tables = {
        "customers": c_clean,
        "loans": l_clean,
        "repayments": r.reset_index(drop=True),
    }
    cleaning_log = pd.DataFrame(log_entries)

    if output_sqlite_path is not None:
        db_path = Path(output_sqlite_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(db_path) as conn:
            for table_name, df in clean_tables.items():
                df.to_sql(table_name, conn, if_exists="replace", index=False)

    return clean_tables, cleaning_log
