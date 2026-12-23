# Strategic Workforce & HR Attrition Analytics Pipeline

[![Pipeline & Data Contract CI](https://github.com/sudo-khan/hr-attrition-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/sudo-khan/hr-attrition-analytics/actions/workflows/ci.yml)

## Overview
An end-to-end people analytics engineering pipeline modeling **1,500** employees across 6 corporate departments. Tracks tenure-cliff attrition curves, compensation-to-market ratio (`compa_ratio`) pay gaps, estimated replacement cost exposure, and out-of-fold Random Forest flight-risk scoring for proactive retention.

## Visualizations
![HR Attrition Dashboard](hr_attrition_dashboard.png)

## Architecture & Pipeline Layers
1. **Workforce Data Generator (`src/generate_hr_data.py`):** Deterministically simulates 1,500 employees across departments, job levels (`L1`–`L4`), work modes (`Remote`, `Hybrid`, `Onsite`), overtime, performance ratings, and attrition signals.
2. **Data Contract Suite (`tests/test_hr_data.py`):** Pytest assertion gates verifying primary key uniqueness, department referential integrity, positive salaries, bounded compa-ratio/engagement scales, and watchlist integrity.
3. **PostgreSQL Warehouse (`sql/schema.sql`, `sql/attrition_models.sql`):** Computes departmental turnover replacement costs, tenure-cliff survival bands, and active high-performer flight-risk cohorts.
4. **ML Flight-Risk Scorer (`src/hr_attrition_ml.py`):** Trains a class-balanced Random Forest classifier, computes strictly out-of-fold 5-fold cross-validated flight-risk probabilities (preventing in-sample scoring leakage), exports the top 25 active flight-risk employees (`data/active_flight_risk_watchlist.csv`), and outputs a 4-panel executive dashboard.

## Tech Stack
* **Language & ML:** Python 3.10+ (Pandas, NumPy, scikit-learn, Matplotlib, Seaborn)
* **Database:** PostgreSQL (Star schema DDL, CTEs, cohort aggregation queries)
* **Quality & CI:** Pytest, GitHub Actions

## Repository Structure
```text
.
├── .github/workflows/ci.yml              # Automated pipeline & pytest CI
├── data/
│   ├── dim_departments.csv               # Department benchmarks & replacement multipliers
│   ├── fact_employees.csv                # 1,500 employee roster & attrition records
│   └── active_flight_risk_watchlist.csv  # Top 25 active high-risk employees (OOF scored)
├── sql/
│   ├── schema.sql                        # PostgreSQL DDL & indexes
│   └── attrition_models.sql              # Departmental cost, tenure-cliff & watchlist SQL
├── src/
│   ├── generate_hr_data.py               # Synthetic workforce dataset generator
│   └── hr_attrition_ml.py                # Random Forest flight-risk model & dashboard
├── tests/
│   └── test_hr_data.py                   # Pytest data contract & watchlist checks
├── hr_attrition_dashboard.png            # 4-panel executive HR dashboard
├── requirements.txt
└── README.md
```

## How to Run Locally
```bash
git clone https://github.com/sudo-khan/hr-attrition-analytics.git
cd hr-attrition-analytics
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. Generate dataset, train flight-risk model, and render dashboard
python src/generate_hr_data.py
python src/hr_attrition_ml.py

# 2. Run data-contract tests
pytest -v
```
