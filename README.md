# Strategic Workforce & HR Attrition Analytics Pipeline

## Overview
An end-to-end people analytics engineering pipeline modeling **1,500** employees across 6 corporate departments. Tracks tenure-cliff attrition curves, compensation-to-market ratio (`compa_ratio`) pay gaps, estimated replacement cost exposure, and Random Forest flight-risk scoring for proactive retention.

## Architecture & Pipeline Layers
1. **Workforce Data Generator (`src/generate_hr_data.py`):** Simulates 1,500 employees across departments, job levels (`L1`–`L4`), work modes (`Remote`, `Hybrid`, `Onsite`), overtime, performance ratings, and attrition signals.
2. **Data Contract Suite (`tests/validate_hr_data.py`):** Pre-load assertion gates verifying primary key uniqueness, department referential integrity, positive salaries, and bounded compa-ratio / engagement scales.
3. **PostgreSQL Warehouse (`sql/schema.sql`, `sql/attrition_models.sql`):** Computes departmental turnover costs, tenure-cliff survival bands, and active high-performer flight-risk cohorts.
4. **ML Flight-Risk Scorer (`src/hr_attrition_ml.py`):** Trains a balanced Random Forest classifier, exports the top 25 active flight-risk employees (`data/active_flight_risk_watchlist.csv`), and outputs a 4-panel executive dashboard.

## Visualizations
![HR Attrition Dashboard](hr_attrition_dashboard.png)
