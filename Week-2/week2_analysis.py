from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

sns.set_theme(style="whitegrid")
HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "Week-1" / "ibm_hr_cleaned.csv"
OUT = HERE / "outputs"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
if not DATA.exists():
    raise FileNotFoundError(f"Expected dataset at {DATA}. Keep Week-1 and Week-2 folders side by side.")

df = pd.read_csv(DATA)
required = ["Attrition", "Attrition_Flag", "Age", "MonthlyIncome", "YearsAtCompany",
            "YearsInCurrentRole", "YearsWithCurrManager", "JobSatisfaction",
            "EnvironmentSatisfaction", "WorkLifeBalance", "OverTime", "Department",
            "JobRole", "MaritalStatus", "BusinessTravel", "TotalWorkingYears",
            "DistanceFromHome", "PercentSalaryHike"]
missing = sorted(set(required) - set(df.columns))
if missing:
    raise ValueError(f"Missing required columns: {missing}")

# Audit source data before analysis; no silent imputation or row deletion.
quality = pd.DataFrame({
    "column": df.columns,
    "dtype": [str(df[c].dtype) for c in df.columns],
    "missing_count": [int(df[c].isna().sum()) for c in df.columns],
    "missing_percent": [df[c].isna().mean() * 100 for c in df.columns],
    "unique_values": [int(df[c].nunique()) for c in df.columns]
})
quality.to_csv(OUT / "data_quality_audit.csv", index=False)
(OUT / "duplicate_row_count.txt").write_text(str(int(df.duplicated().sum())))
numeric = df.select_dtypes(include=np.number)
desc = numeric.describe().T
desc["median"] = numeric.median()
desc["variance"] = numeric.var()
desc.to_csv(OUT / "descriptive_statistics.csv")

# Attrition overview and rates by categorical HR groups
counts = df["Attrition"].value_counts().rename_axis("Attrition").reset_index(name="Employees")
counts["Percentage"] = counts["Employees"] / len(df) * 100
counts.to_csv(OUT / "attrition_overview.csv", index=False)
cat_fields = ["OverTime", "Department", "JobRole", "MaritalStatus", "BusinessTravel",
              "JobSatisfaction_Label", "WorkLifeBalance_Label", "AgeGroup"]
cat_fields = [c for c in cat_fields if c in df.columns]
groups = []
for field in cat_fields:
    g = df.groupby(field)["Attrition_Flag"].agg(employees="count", leavers="sum", attrition_rate="mean").reset_index()
    g["attrition_rate_percent"] = g["attrition_rate"] * 100
    g.insert(0, "grouping_variable", field)
    groups.append(g.rename(columns={field: "category"}))
group_table = pd.concat(groups, ignore_index=True)
group_table.to_csv(OUT / "attrition_by_group.csv", index=False)

# Welch tests compare means without assuming equal variances.
test_vars = ["Age", "MonthlyIncome", "YearsAtCompany", "YearsInCurrentRole",
             "YearsWithCurrManager", "JobSatisfaction", "EnvironmentSatisfaction",
             "WorkLifeBalance", "TotalWorkingYears", "DistanceFromHome", "PercentSalaryHike"]
trows = []
for v in test_vars:
    a = df.loc[df.Attrition == "Yes", v].dropna().astype(float)
    b = df.loc[df.Attrition == "No", v].dropna().astype(float)
    result = stats.ttest_ind(a, b, equal_var=False)
    pooled = np.sqrt(((len(a)-1)*a.var(ddof=1) + (len(b)-1)*b.var(ddof=1)) / (len(a)+len(b)-2))
    trows.append({"variable": v, "leavers_n": len(a), "leavers_mean": a.mean(),
                  "retained_n": len(b), "retained_mean": b.mean(),
                  "mean_difference": a.mean()-b.mean(), "welch_t": result.statistic,
                  "p_value": result.pvalue, "cohens_d_approx": (a.mean()-b.mean())/pooled,
                  "significant_at_0_05": bool(result.pvalue < .05)})
ttests = pd.DataFrame(trows).sort_values("p_value")
ttests.to_csv(OUT / "welch_t_test_results.csv", index=False)

# Chi-square tests and Cramer's V for categorical associations.
chi_rows = []
for field in cat_fields:
    table = pd.crosstab(df[field].fillna("Missing"), df["Attrition"])
    chi2, p, dof, expected = stats.chi2_contingency(table)
    n = table.to_numpy().sum()
    v = np.sqrt(chi2 / (n * min(table.shape[0]-1, table.shape[1]-1)))
    chi_rows.append({"factor": field, "chi_square": chi2, "degrees_of_freedom": dof,
                     "p_value": p, "cramers_v": v, "minimum_expected_count": expected.min(),
                     "expected_count_below_5": bool(expected.min() < 5),
                     "significant_at_0_05": bool(p < .05)})
chi = pd.DataFrame(chi_rows).sort_values("p_value")
chi.to_csv(OUT / "chi_square_results.csv", index=False)

# Pearson correlation matrix and pairwise tests.
corr_vars = ["Age", "MonthlyIncome", "YearsAtCompany", "YearsInCurrentRole",
             "YearsSinceLastPromotion", "JobSatisfaction", "EnvironmentSatisfaction",
             "WorkLifeBalance", "TotalWorkingYears", "DistanceFromHome",
             "PercentSalaryHike", "Attrition_Flag"]
corr_vars = [c for c in corr_vars if c in df.columns]
corr = df[corr_vars].corr()
corr.to_csv(OUT / "pearson_correlation_matrix.csv")
crows = []
for i, x in enumerate(corr_vars):
    for y in corr_vars[i+1:]:
        pair = df[[x, y]].dropna()
        r, p = stats.pearsonr(pair[x], pair[y])
        crows.append({"variable_1": x, "variable_2": y, "n": len(pair),
                      "pearson_r": r, "p_value": p, "significant_at_0_05": bool(p < .05)})
pd.DataFrame(crows).assign(abs_r=lambda x: x.pearson_r.abs()).sort_values(
    "abs_r", ascending=False).to_csv(OUT / "pearson_correlation_tests.csv", index=False)

def save(name):
    plt.tight_layout()
    plt.savefig(FIG / name, dpi=220, bbox_inches="tight")
    plt.close()

for v in ["Age", "MonthlyIncome", "YearsAtCompany", "JobSatisfaction"]:
    plt.figure(figsize=(8, 5))
    sns.histplot(data=df, x=v, bins=25, kde=True)
    plt.title(f"Distribution of {v}")
    plt.ylabel("Employee count")
    save(f"histogram_{v.lower()}.png")

for v, filename in [("MonthlyIncome", "boxplot_income_by_attrition.png"),
                    ("YearsAtCompany", "boxplot_tenure_by_attrition.png")]:
    plt.figure(figsize=(8, 5))
    sns.boxplot(data=df, x="Attrition", y=v)
    plt.title(f"{v} by attrition status")
    save(filename)

plt.figure(figsize=(8, 5))
sns.scatterplot(data=df, x="Age", y="MonthlyIncome", hue="Attrition", alpha=.65)
plt.title("Age and monthly income by attrition status")
save("scatter_age_vs_income.png")

plt.figure(figsize=(11, 7))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("Pearson correlation heatmap")
save("correlation_heatmap.png")

for field, filename in [("OverTime", "attrition_rate_overtime.png"),
                        ("Department", "attrition_rate_department.png"),
                        ("JobRole", "attrition_rate_job_role.png"),
                        ("JobSatisfaction_Label", "attrition_rate_satisfaction.png"),
                        ("AgeGroup", "attrition_rate_age_group.png")]:
    if field in df.columns:
        rates = df.groupby(field)["Attrition_Flag"].mean().mul(100).sort_values(ascending=False).reset_index()
        plt.figure(figsize=(10, max(5, len(rates)*.42)))
        sns.barplot(data=rates, x="Attrition_Flag", y=field)
        plt.title(f"Attrition rate by {field}")
        plt.xlabel("Attrition rate (%)")
        save(filename)

with pd.ExcelWriter(OUT / "week2_statistical_analysis.xlsx", engine="openpyxl") as writer:
    quality.to_excel(writer, sheet_name="Data Quality", index=False)
    desc.to_excel(writer, sheet_name="Descriptive Stats")
    counts.to_excel(writer, sheet_name="Attrition Overview", index=False)
    group_table.to_excel(writer, sheet_name="Attrition by Group", index=False)
    ttests.to_excel(writer, sheet_name="Welch T Tests", index=False)
    chi.to_excel(writer, sheet_name="Chi Square", index=False)
    corr.to_excel(writer, sheet_name="Correlation Matrix")

rate = df.Attrition_Flag.mean() * 100
overtime = df.groupby("OverTime").Attrition_Flag.mean() * 100
roles = df.groupby("JobRole").Attrition_Flag.mean().sort_values(ascending=False)
sat = df.groupby("JobSatisfaction_Label").Attrition_Flag.mean() * 100
leavers, retained = df[df.Attrition == "Yes"], df[df.Attrition == "No"]
summary = [
    "# Week 2 — Results generated from the dataset", "",
    f"- Records: {len(df):,}; columns: {df.shape[1]}",
    f"- Overall attrition: {rate:.2f}% ({int(df.Attrition_Flag.sum())} employees)",
    f"- Duplicate rows: {int(df.duplicated().sum())}; missing cells: {int(df.isna().sum().sum())}",
    f"- Mean age: {df.Age.mean():.2f}; mean monthly income: {df.MonthlyIncome.mean():,.2f}",
    f"- Mean company tenure: {df.YearsAtCompany.mean():.2f} years",
    f"- Mean tenure among leavers: {leavers.YearsAtCompany.mean():.2f}; retained employees: {retained.YearsAtCompany.mean():.2f}",
    "", "## Attrition group rates"
]
for k, v in overtime.items():
    summary.append(f"- Overtime {k}: {v:.2f}%")
summary += [f"- Highest role rate: {roles.index[0]} ({roles.iloc[0]*100:.2f}%)",
            f"- Lowest role rate: {roles.index[-1]} ({roles.iloc[-1]*100:.2f}%)"]
for k, v in sat.items():
    summary.append(f"- Job satisfaction {k}: {v:.2f}%")
summary += ["", "## Inferential analysis",
            "See the Welch t-test, chi-square and Pearson correlation CSV files for test statistics, p-values and effect sizes.",
            "A p-value below 0.05 is treated as statistically significant for this exploratory analysis.",
            "", "## Limitations",
            "- This is observational data; association does not establish causation.",
            "- The data represents one organization and may not generalize to other employers.",
            "- Multiple tests are exploratory; interpret p-values alongside effect sizes and sample sizes.",
            "", "## Reproducibility",
            "Run python week2_analysis.py from this folder after installing requirements.txt."]
(OUT / "week2_results_summary.md").write_text("\n".join(summary), encoding="utf-8")
print(f"Analysis complete: {len(df)} records; attrition {rate:.2f}%. Review all outputs in {OUT}")
