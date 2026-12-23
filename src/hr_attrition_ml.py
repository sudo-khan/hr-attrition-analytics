import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split

df_emp = pd.read_csv("data/fact_employees.csv")
df_depts = pd.read_csv("data/dim_departments.csv")
df = df_emp.merge(df_depts, on="dept_id")

# 1. Predictive Flight Risk Model (with out-of-fold scoring to prevent in-sample leakage)
model_df = pd.get_dummies(df, columns=["dept_name", "job_level", "work_mode"], drop_first=True)
drop_cols = [
    "employee_id",
    "dept_id",
    "hire_date",
    "is_terminated",
    "termination_type",
    "est_replacement_cost_usd",
    "market_median_usd",
    "replacement_cost_mult",
]
feature_cols = [c for c in model_df.columns if c not in drop_cols]

X = model_df[feature_cols]
y = model_df["is_terminated"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)
clf = RandomForestClassifier(
    n_estimators=150, max_depth=8, random_state=42, class_weight="balanced"
)
clf.fit(X_train, y_train)

y_pred = clf.predict(X_test)
y_prob = clf.predict_proba(X_test)[:, 1]

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
oof_probs = cross_val_predict(
    RandomForestClassifier(
        n_estimators=150, max_depth=8, random_state=42, class_weight="balanced"
    ),
    X,
    y,
    cv=cv,
    method="predict_proba",
)[:, 1]

print("=== HR Attrition Risk Model Evaluation ===")
print(f"Holdout ROC-AUC Score:     {roc_auc_score(y_test, y_prob):.4f}")
print(f"5-Fold OOF ROC-AUC Score:  {roc_auc_score(y, oof_probs):.4f}")
print(classification_report(y_test, y_pred))

# Export Top 25 Active Flight Risks using strictly out-of-fold probabilities
df["flight_risk_score"] = oof_probs.round(4)
watchlist = (
    df[df["is_terminated"] == 0]
    .sort_values(by=["flight_risk_score", "perf_rating"], ascending=[False, False])
    .head(25)
)
watchlist[
    [
        "employee_id",
        "dept_name",
        "job_level",
        "annual_salary_usd",
        "compa_ratio",
        "perf_rating",
        "flight_risk_score",
    ]
].to_csv("data/active_flight_risk_watchlist.csv", index=False)
print("Saved top 25 active flight-risk employees to 'data/active_flight_risk_watchlist.csv'")

# 2. 4-Panel Executive HR Dashboard
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(17, 11))

dept_att = (
    df.groupby("dept_name")["is_terminated"]
    .mean()
    .mul(100)
    .reset_index(name="attrition_pct")
    .sort_values("attrition_pct", ascending=False)
)
sns.barplot(
    data=dept_att,
    x="attrition_pct",
    y="dept_name",
    hue="dept_name",
    palette="Reds_r",
    legend=False,
    ax=ax1,
)
ax1.set_title("Employee Attrition Rate by Department (%)", fontsize=12, fontweight="bold")
ax1.set_xlabel("Attrition Rate (%)", fontsize=10, fontweight="bold")
ax1.set_ylabel("")

df["tenure_band"] = pd.cut(
    df["tenure_months"],
    bins=[0, 12, 24, 36, 48, 72],
    labels=["0–12m", "13–24m", "25–36m", "37–48m", "49–72m"],
)
tenure_att = df.groupby("tenure_band", observed=False)["is_terminated"].mean().mul(100).reset_index()
sns.lineplot(
    data=tenure_att, x="tenure_band", y="is_terminated", marker="o", linewidth=2.5, color="#d95f02", ax=ax2
)
ax2.set_title("Tenure-Cliff Attrition Rate Curve (%)", fontsize=12, fontweight="bold")
ax2.set_xlabel("Tenure Band", fontsize=10, fontweight="bold")
ax2.set_ylabel("Attrition Rate (%)", fontsize=10, fontweight="bold")

sns.kdeplot(data=df[df["is_terminated"] == 0]["compa_ratio"], fill=True, label="Active", color="#1b9e77", ax=ax3)
sns.kdeplot(data=df[df["is_terminated"] == 1]["compa_ratio"], fill=True, label="Terminated", color="#d95f02", ax=ax3)
ax3.axvline(0.88, color="red", linestyle="--", label="Risk Threshold (0.88)")
ax3.set_title("Compensation-to-Market Ratio (Compa-Ratio) Distribution", fontsize=12, fontweight="bold")
ax3.set_xlabel("Compa-Ratio (Salary / Market Median)", fontsize=10, fontweight="bold")
ax3.legend()

imp = (
    pd.DataFrame({"feature": feature_cols, "importance": clf.feature_importances_})
    .sort_values("importance", ascending=False)
    .head(8)
)
sns.barplot(
    data=imp,
    x="importance",
    y="feature",
    hue="feature",
    palette="viridis",
    legend=False,
    ax=ax4,
)
ax4.set_title("Top 8 Random Forest Attrition Drivers", fontsize=12, fontweight="bold")
ax4.set_xlabel("Relative Importance", fontsize=10, fontweight="bold")
ax4.set_ylabel("")

plt.tight_layout()
plt.savefig("hr_attrition_dashboard.png", dpi=300)
print("HR Dashboard saved to 'hr_attrition_dashboard.png'")
