from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd

np.random.seed(505)
Path("data").mkdir(parents=True, exist_ok=True)

# --- 1. Dimension: Departments & Market Salary Benchmarks (USD Annual) ---
departments = [
    {"dept_id": 1, "dept_name": "Engineering", "market_median_usd": 115000.0, "replacement_cost_mult": 1.50},
    {"dept_id": 2, "dept_name": "Data & Analytics", "market_median_usd": 105000.0, "replacement_cost_mult": 1.45},
    {"dept_id": 3, "dept_name": "Sales & GTM", "market_median_usd": 90000.0, "replacement_cost_mult": 1.25},
    {"dept_id": 4, "dept_name": "Customer Success", "market_median_usd": 72000.0, "replacement_cost_mult": 0.90},
    {"dept_id": 5, "dept_name": "Product & Design", "market_median_usd": 108000.0, "replacement_cost_mult": 1.40},
    {"dept_id": 6, "dept_name": "Operations & G&A", "market_median_usd": 75000.0, "replacement_cost_mult": 0.85},
]
df_depts = pd.DataFrame(departments)
df_depts.to_csv("data/dim_departments.csv", index=False)

# --- 2. Dimension & Fact: Employee Roster & Attrition Signals (1,500 Employees) ---
num_employees = 1500
levels = ["L1_Junior", "L2_Mid", "L3_Senior", "L4_Lead"]
level_mult = {"L1_Junior": 0.72, "L2_Mid": 0.95, "L3_Senior": 1.25, "L4_Lead": 1.55}
work_modes = ["Remote", "Hybrid", "Onsite"]

rows = []
ref_date = datetime(2026, 12, 1)

for emp_id in range(10001, 10001 + num_employees):
    dept = departments[int(np.random.randint(0, len(departments)))]
    level = np.random.choice(levels, p=[0.25, 0.35, 0.28, 0.12])
    work_mode = np.random.choice(work_modes, p=[0.40, 0.40, 0.20])

    # Tenure between 2 and 72 months
    tenure_months = int(np.random.randint(2, 73))
    hire_date = (ref_date - timedelta(days=tenure_months * 30)).strftime("%Y-%m-%d")

    # Compa-ratio relative to market median * level multiplier
    target_market = dept["market_median_usd"] * level_mult[level]
    compa_ratio = round(float(np.clip(np.random.normal(0.98, 0.13), 0.70, 1.35)), 3)
    annual_salary_usd = round(target_market * compa_ratio, 2)

    # Overtime, performance rating & engagement
    overtime_hrs_month = max(0, int(np.random.normal(10, 8)))
    perf_rating = int(np.random.choice([1, 2, 3, 4, 5], p=[0.04, 0.10, 0.42, 0.32, 0.12]))
    engagement_score = round(float(np.clip(np.random.normal(7.2, 1.6), 1.0, 10.0)), 1)
    years_since_promo = round(min(tenure_months / 12.0, float(np.random.uniform(0.2, 4.5))), 1)

    # Realistic attrition propensity driven by low compa-ratio, burnout, tenure cliffs (12-24m) & stagnation
    logit = -2.2
    if compa_ratio < 0.88:
        logit += 1.35
    if overtime_hrs_month > 20:
        logit += 0.95
    if engagement_score < 5.5:
        logit += 1.15
    if 11 <= tenure_months <= 24:
        logit += 0.65
    if years_since_promo >= 3.0 and perf_rating >= 4:
        logit += 0.85
    if work_mode == "Onsite":
        logit += 0.35

    attrition_prob = 1.0 / (1.0 + np.exp(-logit))
    is_terminated = int(np.random.rand() < attrition_prob)
    termination_type = ""
    if is_terminated:
        termination_type = np.random.choice(["Voluntary", "Involuntary"], p=[0.82, 0.18])

    est_replacement_cost_usd = (
        round(annual_salary_usd * dept["replacement_cost_mult"], 2) if is_terminated else 0.0
    )

    rows.append({
        "employee_id": emp_id,
        "dept_id": dept["dept_id"],
        "job_level": level,
        "work_mode": work_mode,
        "hire_date": hire_date,
        "tenure_months": tenure_months,
        "annual_salary_usd": annual_salary_usd,
        "compa_ratio": compa_ratio,
        "overtime_hrs_month": overtime_hrs_month,
        "perf_rating": perf_rating,
        "engagement_score": engagement_score,
        "years_since_promo": years_since_promo,
        "is_terminated": is_terminated,
        "termination_type": termination_type,
        "est_replacement_cost_usd": est_replacement_cost_usd,
    })

df_emp = pd.DataFrame(rows)
df_emp.to_csv("data/fact_employees.csv", index=False)

print("Generated HR Attrition Dataset:")
print(f" - {len(df_depts)} Departments")
print(
    f" - {len(df_emp):,} Employees ({df_emp['is_terminated'].sum()} Terminated, "
    f"{df_emp['is_terminated'].mean() * 100:.1f}% Attrition Rate)"
)
