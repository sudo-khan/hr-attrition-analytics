import pandas as pd


def test_primary_key_uniqueness():
    df_depts = pd.read_csv("data/dim_departments.csv")
    df_emp = pd.read_csv("data/fact_employees.csv")
    assert df_depts["dept_id"].is_unique, "Duplicate dept_id found."
    assert df_emp["employee_id"].is_unique, "Duplicate employee_id found."


def test_department_referential_integrity():
    df_depts = pd.read_csv("data/dim_departments.csv")
    df_emp = pd.read_csv("data/fact_employees.csv")
    assert set(df_emp["dept_id"]).issubset(set(df_depts["dept_id"])), "Invalid dept_id reference."


def test_salary_and_metric_bounds():
    df_emp = pd.read_csv("data/fact_employees.csv")
    assert (df_emp["annual_salary_usd"] > 0).all(), "Non-positive salary detected."
    assert df_emp["compa_ratio"].between(0.5, 2.0).all(), "Compa-ratio out of bounds."
    assert df_emp["engagement_score"].between(1.0, 10.0).all(), "Engagement score out of bounds."
    assert set(df_emp["is_terminated"]).issubset({0, 1}), "Invalid termination flag."


def test_watchlist_contains_only_active_employees():
    df_emp = pd.read_csv("data/fact_employees.csv")
    df_watch = pd.read_csv("data/active_flight_risk_watchlist.csv")
    active_ids = set(df_emp.loc[df_emp["is_terminated"] == 0, "employee_id"])
    assert len(df_watch) == 25, "Expected 25 employees on active flight-risk watchlist."
    assert set(df_watch["employee_id"]).issubset(active_ids), "Terminated employee found in active watchlist."
    assert df_watch["flight_risk_score"].between(0.0, 1.0).all(), "Flight risk score outside [0, 1]."
