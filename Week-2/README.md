# Week 2 — Statistical Analysis & Trend Identification

This extends Week 1's cleaned IBM HR Employee Attrition dataset.

## Questions
1. What are the distributions of age, income, tenure and satisfaction?
2. Does attrition differ across overtime, department, job role, travel, age and satisfaction groups?
3. Do leavers and retained employees differ in numerical HR measures?
4. Which numerical variables have stronger linear relationships?

## Dataset
Input: `../Week-1/ibm_hr_cleaned.csv`. The script audits data types, missing values and duplicate rows before analysis.

## Methods
- Descriptive statistics: count, mean, standard deviation, quartiles, median, minimum, maximum and variance.
- Visualizations: histograms, boxplots, scatterplot, correlation heatmap and group attrition bar charts.
- Welch independent-samples t-tests compare numerical measures between leavers and retained employees.
- Chi-square tests examine categorical associations; Cramer's V reports association strength.
- Pearson correlation examines linear relationships between numerical variables.
- Significance threshold: alpha = 0.05. Interpret p-values with effect sizes and group sizes.

## Run on Windows PowerShell
Open PowerShell in this Week-2 folder:
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python week2_analysis.py
```
If activation is blocked, use `.\.venv\Scripts\python.exe` to install dependencies and run the script.

## Generated outputs
The script creates an `outputs` folder containing a multi-sheet Excel workbook, data-quality audit, descriptive statistics, attrition summaries, Welch t-test results, chi-square results, Pearson correlation results, generated Markdown summary and high-resolution PNG figures.

## Interpretation
This is observational data. Association does not prove causation. Interpret rates with group counts; small groups can produce unstable percentages. Multiple comparisons are exploratory.

## Reproducibility checklist
- Keep Week-1 and Week-2 folders side by side.
- Install dependencies from requirements.txt.
- Run `python week2_analysis.py` from this folder.
- Review the generated workbook, tables, summary and charts before submission.
