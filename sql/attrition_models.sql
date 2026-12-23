-- ====================================================================
-- MODEL 1: Departmental Attrition Rate & Replacement Cost Exposure
-- ====================================================================
SELECT 
    d.dept_name,
    COUNT(e.employee_id) AS total_headcount,
    SUM(e.is_terminated) AS terminated_count,
    ROUND((SUM(e.is_terminated)::NUMERIC / COUNT(e.employee_id)) * 100, 2) AS attrition_rate_pct,
    ROUND(AVG(e.compa_ratio), 3) AS avg_compa_ratio,
    ROUND(SUM(e.est_replacement_cost_usd), 2) AS total_replacement_cost_usd
FROM fact_employees e
JOIN dim_departments d ON e.dept_id = d.dept_id
GROUP BY d.dept_name
ORDER BY total_replacement_cost_usd DESC;

-- ====================================================================
-- MODEL 2: Tenure-Cliff Attrition Analysis
-- ====================================================================
WITH tenure_buckets AS (
    SELECT 
        CASE 
            WHEN tenure_months <= 12 THEN '01. 0–12 Months'
            WHEN tenure_months <= 24 THEN '02. 13–24 Months (Cliff)'
            WHEN tenure_months <= 36 THEN '03. 25–36 Months'
            WHEN tenure_months <= 48 THEN '04. 37–48 Months'
            ELSE '05. 49+ Months'
        END AS tenure_band,
        is_terminated,
        est_replacement_cost_usd
    FROM fact_employees
)
SELECT 
    tenure_band,
    COUNT(*) AS headcount,
    SUM(is_terminated) AS exits,
    ROUND((SUM(is_terminated)::NUMERIC / COUNT(*)) * 100, 2) AS attrition_rate_pct,
    ROUND(SUM(est_replacement_cost_usd), 2) AS replacement_cost_usd
FROM tenure_buckets
GROUP BY tenure_band
ORDER BY tenure_band;

-- ====================================================================
-- MODEL 3: Active High-Performer Flight Risk Cohort
-- ====================================================================
SELECT 
    e.employee_id,
    d.dept_name,
    e.job_level,
    e.annual_salary_usd,
    e.compa_ratio,
    e.overtime_hrs_month,
    e.engagement_score,
    e.years_since_promo
FROM fact_employees e
JOIN dim_departments d ON e.dept_id = d.dept_id
WHERE e.is_terminated = 0
  AND e.perf_rating >= 4
  AND (e.compa_ratio < 0.88 OR e.overtime_hrs_month > 20 OR e.years_since_promo >= 3.0)
ORDER BY e.compa_ratio ASC, e.overtime_hrs_month DESC
LIMIT 15;
