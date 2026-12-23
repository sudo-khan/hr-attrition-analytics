DROP TABLE IF EXISTS fact_employees CASCADE;
DROP TABLE IF EXISTS dim_departments CASCADE;

CREATE TABLE dim_departments (
    dept_id INT PRIMARY KEY,
    dept_name VARCHAR(80) NOT NULL,
    market_median_usd NUMERIC(10,2) NOT NULL,
    replacement_cost_mult NUMERIC(4,2) NOT NULL
);

CREATE TABLE fact_employees (
    employee_id INT PRIMARY KEY,
    dept_id INT REFERENCES dim_departments(dept_id),
    job_level VARCHAR(20) NOT NULL,
    work_mode VARCHAR(20) NOT NULL,
    hire_date DATE NOT NULL,
    tenure_months INT NOT NULL,
    annual_salary_usd NUMERIC(10,2) NOT NULL,
    compa_ratio NUMERIC(5,3) NOT NULL,
    overtime_hrs_month INT NOT NULL,
    perf_rating INT NOT NULL,
    engagement_score NUMERIC(3,1) NOT NULL,
    years_since_promo NUMERIC(4,1) NOT NULL,
    is_terminated INT NOT NULL,
    termination_type VARCHAR(20) NULL,
    est_replacement_cost_usd NUMERIC(12,2) NOT NULL
);

CREATE INDEX idx_emp_dept ON fact_employees(dept_id);
CREATE INDEX idx_emp_term ON fact_employees(is_terminated);
CREATE INDEX idx_emp_tenure ON fact_employees(tenure_months);
