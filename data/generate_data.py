#!/usr/bin/env python3
"""
Deterministic Synthetic Dataset Generator — Track B Capstone (KopaFlow Digital Finance)
Generates raw relational tables (customers_raw.csv, loans_raw.csv, repayments_raw.csv)
with realistic financial patterns and intentional data-quality defects for Phase 3 auditing.

Usage:
    python data/generate_data.py
"""

from __future__ import annotations

import csv
import datetime as dt
import os
import random
from pathlib import Path

SEED = 42
AS_OF_DATE = dt.date(2026, 9, 30)

FIRST_NAMES = [
    "Amina", "Brian", "Caroline", "David", "Esther", "Felix", "Grace", "Hassan",
    "Irene", "Joseph", "Kendi", "Linet", "Martin", "Nadia", "Oscar", "Purity",
    "Quinton", "Ruth", "Samuel", "Teresia", "Victor", "Wanjiku", "Xavier", "Yvonne", "Zainab"
]
LAST_NAMES = [
    "Ochieng", "Kamau", "Wambui", "Mwangi", "Otieno", "Mutua", "Chebet", "Kiprop",
    "Achieng", "Njoroge", "Kariuki", "Omondi", "Hassan", "Muthoni", "Barasa", "Ruto",
    "Wekesa", "Nyambura", "Korir", "Muriuki", "Gathoni", "Ngugi", "Cheruiyot", "Kilonzo"
]

REGIONS = [
    ("Nairobi", 0.36, -1.2921, 36.8219),
    ("Mombasa", 0.20, -4.0435, 39.6682),
    ("Kisumu", 0.16, -0.0917, 34.7680),
    ("Nakuru", 0.15, -0.3031, 36.0800),
    ("Eldoret", 0.13, 0.5143, 35.2698),
]

CHANNELS = ["Mobile App", "USSD", "Agent Network"]
PRODUCTS = ["Working Capital", "Merchant Float", "Asset Finance", "Emergency Personal"]
RISK_TIERS = ["Tier A (Low)", "Tier B (Medium)", "Tier C (High)"]


def weighted_choice(rng: random.Random, items: list, weights: list[float]):
    return rng.choices(items, weights=weights, k=1)[0]


def generate_dataset(output_dir: str | Path = "data/raw") -> dict[str, int]:
    rng = random.Random(SEED)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # 1. Generate Customers (2,400 unique + 48 intentional duplicates)
    # ------------------------------------------------------------------
    customers = []
    customer_meta = {}

    for idx in range(1, 2401):
        cid = f"CUST-{idx:05d}"
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        full_name = f"{first} {last}"
        national_id = f"{rng.randint(21000000, 39999999)}"
        phone = f"+2547{rng.randint(10000000, 99999999)}"
        email = f"{first.lower()}.{last.lower()}{idx % 97}@example.com"

        reg_name, _, base_lat, base_lon = rng.choices(
            REGIONS, weights=[r[1] for r in REGIONS], k=1
        )[0]
        gps_lat = round(base_lat + rng.uniform(-0.08, 0.08), 6)
        gps_lon = round(base_lon + rng.uniform(-0.08, 0.08), 6)

        age_years = int(max(20, min(67, rng.gauss(34, 8.5))))
        dob = AS_OF_DATE - dt.timedelta(days=age_years * 365 + rng.randint(0, 364))

        signup_offset = rng.randint(0, 620)
        signup_date = dt.date(2024, 10, 1) + dt.timedelta(days=signup_offset)
        if signup_date > AS_OF_DATE:
            signup_date = AS_OF_DATE - dt.timedelta(days=rng.randint(5, 90))

        # Assign risk tier correlated with income & channel
        preferred_channel = weighted_choice(rng, CHANNELS, [0.46, 0.34, 0.20])
        if preferred_channel == "Mobile App":
            risk_tier = weighted_choice(rng, RISK_TIERS, [0.48, 0.36, 0.16])
            income_base = rng.gauss(52000, 16000)
        elif preferred_channel == "Agent Network":
            risk_tier = weighted_choice(rng, RISK_TIERS, [0.36, 0.42, 0.22])
            income_base = rng.gauss(41000, 13000)
        else:
            risk_tier = weighted_choice(rng, RISK_TIERS, [0.22, 0.38, 0.40])
            income_base = rng.gauss(29000, 11000)

        monthly_income = round(max(8500.0, income_base), 2)
        kyc_verified = 1 if (preferred_channel != "USSD" or rng.random() < 0.72) else 0
        credit_score_raw = int(
            max(
                320,
                min(
                    840,
                    (710 if risk_tier.startswith("Tier A") else 610 if risk_tier.startswith("Tier B") else 505)
                    + rng.gauss(0, 32),
                ),
            )
        )

        # Introduce realistic raw defects
        raw_region = reg_name
        if rng.random() < 0.04:
            raw_region = f"  {reg_name.lower()} "
        elif rng.random() < 0.025:
            raw_region = reg_name.upper()

        raw_income: str | float = monthly_income
        if rng.random() < 0.032:
            raw_income = ""  # missing income
        elif rng.random() < 0.008:
            raw_income = -abs(monthly_income)  # negative data-entry error

        raw_dob = dob.isoformat()
        if rng.random() < 0.009:
            raw_dob = "2029-11-15"  # invalid future DOB

        raw_channel = preferred_channel
        if rng.random() < 0.018:
            raw_channel = ""

        row = {
            "customer_id": cid,
            "full_name": full_name,
            "national_id": national_id,
            "phone_number": phone,
            "email": email,
            "date_of_birth": raw_dob,
            "region": raw_region,
            "gps_lat": gps_lat,
            "gps_lon": gps_lon,
            "signup_date": signup_date.isoformat(),
            "preferred_channel": raw_channel,
            "monthly_income_kes": raw_income,
            "kyc_verified": kyc_verified,
            "risk_tier": risk_tier,
            "credit_score_raw": credit_score_raw,
        }
        customers.append(row)
        customer_meta[cid] = {
            "region": reg_name,
            "channel": preferred_channel,
            "risk_tier": risk_tier,
            "income": monthly_income,
            "kyc_verified": kyc_verified,
            "signup_date": signup_date,
        }

    # Inject 48 duplicate customer records
    for dup_row in rng.sample(customers, 48):
        customers.append(dict(dup_row))
    rng.shuffle(customers)

    # ------------------------------------------------------------------
    # 2. Generate Loans (4,800 unique + 72 intentional duplicates)
    # ------------------------------------------------------------------
    loans = []
    loan_meta = {}
    loan_counter = 0
    customer_ids = list(customer_meta.keys())

    # Track loan sequence per customer
    cust_loan_counts: dict[str, int] = {cid: 0 for cid in customer_ids}
    # Sample customers so some have 1 loan and others have 2-4 repeat loans
    assigned_customers = (
        customer_ids
        + rng.choices(customer_ids[:1650], k=2400)
    )
    rng.shuffle(assigned_customers)

    for cid in assigned_customers:
        loan_counter += 1
        lid = f"LN-{loan_counter:06d}"
        meta = customer_meta[cid]
        cust_loan_counts[cid] += 1
        seq_num = cust_loan_counts[cid]

        # Disbursement date after signup_date, within 2025-01-01 to 2026-08-31
        min_disb = max(dt.date(2025, 1, 1), meta["signup_date"] + dt.timedelta(days=1))
        if seq_num > 1:
            min_disb = max(min_disb, dt.date(2025, 4, 1) + dt.timedelta(days=(seq_num - 1) * 45))
        max_disb = dt.date(2026, 8, 31)
        if min_disb > max_disb:
            min_disb = dt.date(2026, 6, 1)
        disb_date = min_disb + dt.timedelta(days=rng.randint(0, max(1, (max_disb - min_disb).days)))

        channel = meta["channel"]
        if rng.random() < 0.12:
            channel = weighted_choice(rng, CHANNELS, [0.45, 0.35, 0.20])

        # Product choice depends on channel & risk tier
        if channel == "USSD":
            product = weighted_choice(rng, PRODUCTS, [0.22, 0.16, 0.08, 0.54])
        elif channel == "Agent Network":
            product = weighted_choice(rng, PRODUCTS, [0.36, 0.34, 0.14, 0.16])
        else:
            product = weighted_choice(rng, PRODUCTS, [0.42, 0.28, 0.16, 0.14])

        # Principal & term by product
        if product == "Working Capital":
            principal = round(max(5000, min(180000, rng.gauss(48000, 18000))), -2)
            term_months = rng.choice([3, 6, 6, 9])
            base_rate = 0.095
        elif product == "Merchant Float":
            principal = round(max(4000, min(140000, rng.gauss(34000, 12000))), -2)
            term_months = rng.choice([1, 2, 3, 3])
            base_rate = 0.075
        elif product == "Asset Finance":
            principal = round(max(20000, min(250000, rng.gauss(95000, 32000))), -2)
            term_months = rng.choice([6, 9, 12])
            base_rate = 0.115
        else:  # Emergency Personal
            principal = round(max(2000, min(65000, rng.gauss(16500, 7500))), -2)
            term_months = rng.choice([1, 2, 3])
            base_rate = 0.135

        risk_tier = meta["risk_tier"]
        tier_adj = 0.0 if risk_tier.startswith("Tier A") else 0.025 if risk_tier.startswith("Tier B") else 0.055
        interest_rate = round(base_rate + tier_adj + rng.uniform(-0.008, 0.012), 4)
        origination_fee = round(principal * 0.025, 2)

        # True underlying default probability driven by domain mechanics
        p_default = 0.055
        if risk_tier.startswith("Tier B"):
            p_default += 0.055
        elif risk_tier.startswith("Tier C"):
            p_default += 0.145

        if channel == "USSD":
            p_default += 0.065
        elif channel == "Agent Network":
            p_default += 0.015

        if product == "Emergency Personal":
            p_default += 0.075
        elif product == "Merchant Float":
            p_default -= 0.015

        if seq_num == 1:
            p_default += 0.045
        else:
            p_default -= 0.035

        if meta["kyc_verified"] == 0:
            p_default += 0.065

        if meta["region"] in ("Mombasa", "Kisumu") and disb_date >= dt.date(2026, 3, 1):
            p_default += 0.045

        p_default = max(0.02, min(0.68, p_default))
        is_default = 1 if rng.random() < p_default else 0
        is_late_30 = 1 if (is_default == 1 or rng.random() < (p_default * 0.55)) else 0

        if is_default == 1:
            loan_status = "Defaulted"
        elif disb_date + dt.timedelta(days=term_months * 30) > AS_OF_DATE:
            loan_status = "Active"
        else:
            loan_status = "Repaid"

        # Inject intentional raw data quality flaws
        raw_product = product
        if rng.random() < 0.035:
            raw_product = product.lower()
        elif product == "Working Capital" and rng.random() < 0.02:
            raw_product = "Working_Capital"

        raw_disb = disb_date.isoformat()
        if rng.random() < 0.025:
            raw_disb = disb_date.strftime("%Y/%m/%d")  # inconsistent date format

        raw_rate: str | float = interest_rate
        if rng.random() < 0.022:
            raw_rate = ""  # missing rate

        raw_fee: float = origination_fee
        if rng.random() < 0.011:
            raw_fee = -abs(origination_fee)  # negative fee anomaly

        raw_channel = channel
        if rng.random() < 0.018:
            raw_channel = ""

        loans.append({
            "loan_id": lid,
            "customer_id": cid,
            "disbursement_date": raw_disb,
            "product_type": raw_product,
            "channel": raw_channel,
            "principal_kes": principal,
            "interest_rate": raw_rate,
            "origination_fee_kes": raw_fee,
            "term_months": term_months,
            "loan_sequence": seq_num,
            "loan_status": loan_status,
        })
        loan_meta[lid] = {
            "customer_id": cid,
            "disb_date": disb_date,
            "principal": principal,
            "interest_rate": interest_rate,
            "origination_fee": origination_fee,
            "term_months": term_months,
            "loan_status": loan_status,
            "is_default": is_default,
            "is_late_30": is_late_30,
        }

    # Inject 72 duplicate loan rows + 15 orphan loan rows (invalid customer_id)
    for dup_row in rng.sample(loans, 72):
        loans.append(dict(dup_row))
    for i in range(1, 16):
        loans.append({
            "loan_id": f"LN-ORPH{i:03d}",
            "customer_id": f"CUST-99{i:03d}",
            "disbursement_date": "2026-04-10",
            "product_type": "Working Capital",
            "channel": "Mobile App",
            "principal_kes": 15000.0,
            "interest_rate": 0.11,
            "origination_fee_kes": 375.0,
            "term_months": 3,
            "loan_sequence": 1,
            "loan_status": "Active",
        })
    rng.shuffle(loans)

    # ------------------------------------------------------------------
    # 3. Generate Repayments (Installments per loan + intentional defects)
    # ------------------------------------------------------------------
    repayments = []
    rep_counter = 0
    for lid, lmeta in loan_meta.items():
        n_inst = lmeta["term_months"]
        total_due = round(lmeta["principal"] * (1.0 + lmeta["interest_rate"]), 2)
        inst_due = round(total_due / n_inst, 2)

        for k in range(1, n_inst + 1):
            due_date = lmeta["disb_date"] + dt.timedelta(days=30 * k)
            if due_date > AS_OF_DATE and lmeta["loan_status"] == "Active":
                continue  # Future installment not yet due

            rep_counter += 1
            rid = f"REP-{rep_counter:06d}"

            if lmeta["is_default"] == 1 and k >= max(1, n_inst - 1):
                # Missed or severely late partial payment
                days_late = rng.randint(35, 95)
                if rng.random() < 0.72:
                    paid = 0.0
                    pay_date = ""
                else:
                    paid = round(inst_due * rng.uniform(0.15, 0.45), 2)
                    pay_date = min(AS_OF_DATE, due_date + dt.timedelta(days=days_late)).isoformat()
                late_fee = round(inst_due * 0.05, 2)
            elif lmeta["is_late_30"] == 1 and k == n_inst:
                days_late = rng.randint(31, 48)
                paid = inst_due
                pay_date = min(AS_OF_DATE, due_date + dt.timedelta(days=days_late)).isoformat()
                late_fee = round(inst_due * 0.04, 2)
            else:
                days_late = rng.choices([0, rng.randint(1, 7), rng.randint(8, 20)], weights=[0.74, 0.18, 0.08])[0]
                paid = inst_due
                pay_date = min(AS_OF_DATE, due_date + dt.timedelta(days=days_late)).isoformat()
                late_fee = round(inst_due * 0.02, 2) if days_late > 7 else 0.0

            raw_paid: float = paid
            if rng.random() < 0.007 and paid > 0:
                raw_paid = -abs(paid)  # negative payment glitch

            repayments.append({
                "repayment_id": rid,
                "loan_id": lid,
                "installment_number": k,
                "due_date": due_date.isoformat(),
                "payment_date": pay_date,
                "amount_due_kes": inst_due,
                "amount_paid_kes": raw_paid,
                "late_fee_kes": late_fee,
                "days_past_due": days_late,
            })

    # Inject 95 duplicate repayment logs
    for dup_rep in rng.sample(repayments, 95):
        repayments.append(dict(dup_rep))
    rng.shuffle(repayments)

    def write_csv(filename: str, rows: list[dict]):
        filepath = out_path / filename
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    write_csv("customers_raw.csv", customers)
    write_csv("loans_raw.csv", loans)
    write_csv("repayments_raw.csv", repayments)

    return {
        "customers_raw": len(customers),
        "loans_raw": len(loans),
        "repayments_raw": len(repayments),
    }


if __name__ == "__main__":
    counts = generate_dataset()
    print("Generated raw tables:", counts)
