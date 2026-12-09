# Week 2 — Statistical Analysis & Trend Identification

## 1. Executive summary
The cleaned IBM HR Employee Attrition dataset contains **1,470 employee records**. It includes **237 employees marked as leavers (16.12%)** and **1,233 retained employees (83.88%)**.

A notable descriptive difference is overtime: employees recorded as working overtime have a **30.53%** attrition rate, compared with **10.44%** for employees not recorded as working overtime. This is an observed association, not evidence that overtime alone causes attrition.

## 2. Objectives
- Summarize age, income, tenure and satisfaction.
- Compare attrition rates across categorical HR groups.
- Test numerical differences between leavers and retained employees.
- Examine categorical associations and numerical correlations.
- Translate results into cautious HR recommendations.

## 3. Dataset and preparation
The analysis uses `Week-1/ibm_hr_cleaned.csv` to maintain continuity with Week 1. The script checks required columns and exports a data-quality audit containing data types, missing counts, missing percentages and unique-value counts. It also reports duplicate rows and missing cells. `Attrition_Flag` is used for group-rate and correlation calculations.

## 4. Descriptive statistics

| Measure | Mean | Median | Standard deviation | Minimum | Maximum |
|---|---:|---:|---:|---:|---:|
| Age (years) | 36.92 | 36 | 9.14 | 18 | 60 |
| Monthly income | 6,502.93 | 4,919 | 4,707.96 | 1,009 | 19,999 |
| Years at company | 7.01 | 5 | 6.13 | 0 | 40 |
| Years in current role | 4.23 | 3 | 3.62 | 0 | 18 |
| Job satisfaction (1–4) | 2.73 | 3 | 1.10 | 1 | 4 |
| Environment satisfaction (1–4) | 2.72 | 3 | 1.09 | 1 | 4 |
| Work-life balance (1–4) | 2.76 | 3 | 0.71 | 1 | 4 |

Monthly income and tenure have means above their medians, suggesting right-skewed distributions. Reporting both measures gives a more balanced description than relying on the mean alone.

## 5. Attrition trends

| Group | Employees | Leavers | Attrition rate |
|---|---:|---:|---:|
| Overtime: Yes | 416 | 127 | 30.53% |
| Overtime: No | 1,054 | 110 | 10.44% |
| Department: Sales | 446 | 92 | 20.63% |
| Department: Research & Development | 961 | 133 | 13.84% |
| Department: Human Resources | 63 | 12 | 19.05% |
| Job satisfaction: Low | 289 | 66 | 22.84% |
| Job satisfaction: Very High | 459 | 52 | 11.33% |
| Age group: 18–25 | 123 | 44 | 35.77% |
| Age group: 36–45 | 468 | 43 | 9.19% |

Sales Representatives have an observed attrition rate of **39.76%** (33 of 83 employees), while Research Directors have **2.50%** (2 of 80). Interpret rates alongside group sizes. Low job satisfaction and the youngest age group also show higher observed rates in this dataset.

## 6. Inferential methods

### Welch independent-samples t-tests
For each numerical measure, the analysis compares the mean among leavers with the mean among retained employees. Welch's t-test does not assume equal population variances.
- H0: the population means are equal for leavers and retained employees.
- H1: the population means differ.
- Alpha: 0.05.

Variables include age, monthly income, tenure, satisfaction, total working years, distance from home and salary hike. The script exports test statistics, p-values, mean differences and approximate Cohen's d effect sizes.

### Chi-square tests of independence
These tests assess whether attrition status is associated with overtime, department, job role, marital status, business travel, satisfaction labels and age group.
- H0: attrition status is independent of the categorical factor.
- H1: attrition status is associated with the categorical factor.
- Alpha: 0.05.

Cramer's V reports association strength. The output flags low expected cell counts, which can weaken the chi-square approximation.

### Pearson correlation
Pearson correlation explores linear relationships between numerical measures. The script exports a correlation matrix and pairwise p-values. Correlation does not establish causation.

## 7. Visualizations
The script generates histograms for age, income, tenure and job satisfaction; boxplots of income and tenure by attrition; a scatterplot of age versus income; a correlation heatmap; and attrition-rate bar charts for overtime, department, job role, satisfaction and age group.

## 8. HR insights and recommendations
1. Review overtime frequency, workload allocation, recovery time and manager practices because the overtime group has a higher observed attrition rate.
2. Investigate early-career retention through onboarding, mentoring, career-path clarity and regular check-ins.
3. Explore low job satisfaction through confidential surveys and exit interviews.
4. Review workload, progression, manager support and compensation in roles with higher observed rates.
5. Avoid one-size-fits-all conclusions; compare counts and rates and validate findings over additional periods.

## 9. Limitations
- Observational data cannot establish causation.
- One organization's data may not generalize to other employers.
- Multiple tests are exploratory; interpret p-values alongside effect sizes and practical significance.
- Small groups can produce unstable percentages.
- Satisfaction scores are ordinal; means are shown for descriptive convenience.

## 10. Reproducibility and deliverables
Run `python week2_analysis.py` from the Week-2 folder after installing `requirements.txt`. The script regenerates quality and descriptive CSV files, attrition summaries, t-test, chi-square and correlation outputs, an Excel workbook, a Markdown results summary and PNG visualizations.

## 11. Conclusion
The dataset shows an overall attrition rate of 16.12%, with descriptive differences across overtime, satisfaction, age group and job role. The overtime comparison is the largest observed contrast among the selected groups. Review the inferential outputs alongside effect sizes, sample sizes and limitations before making HR recommendations.
