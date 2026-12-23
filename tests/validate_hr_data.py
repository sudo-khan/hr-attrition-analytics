import pandas as pd

def validate():
    print("Running Strategic Workforce & HR Data Contract Assertions...")
    df_depts = pd.read_csv("data/dim_departments.csv")
    df_emp = pd.read_csv("data/fact_employees.csv")

    assert df_depts["dept_id"].is_unique, "Failed: Duplicate dept_id."
    assert df_emp["employee_id"].is_unique, "Failed: Duplicate employee_id."
    assert set(df_emp["dept_id"]).issubset(set(df_depts["dept_id"])), "Failed: Invalid dept_id."
    assert (df_emp["annual_salary_usd"] > 0).all(), "Failed: Non-positive salary."
    assert df_emp["compa_ratio"].between(0.5, 2.0).all(), "Failed: Compa-ratio out of bounds."
    assert df_emp["engagement_score"].between(1.0, 10.0).all(), "Failed: Engagement score out of bounds."
    assert set(df_emp["is_terminated"]).issubset({0, 1}), "Failed: Invalid termination flag."

    print("All 7 Workforce & HR Data Contract Gates Passed!")

if __name__ == "__main__":
    validate()
