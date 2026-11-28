
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

# ==========================================
# 1. Load Dataset
# ==========================================

df = pd.read_excel(
    "data/employees_with_work_mode.xlsx",
    sheet_name="dataset"
)

# Convert date columns
df["date_of_birth"] = pd.to_datetime(df["date_of_birth"])
df["hire_date"] = pd.to_datetime(df["hire_date"])

# Create output folder
output_dir = Path("Analysis/eda_outputs")
output_dir.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

print("=" * 50)
print("       HR ANALYTICS - EXPLORATORY DATA ANALYSIS")
print("=" * 50)

print("\nDataset Shape:", df.shape)


# ==========================================
# 2. Employees by Department
# ==========================================

print("\n1. EMPLOYEES BY DEPARTMENT")

department_counts = df["department"].value_counts()

department_percentage = (
    df["department"].value_counts(normalize=True) * 100
)

print(department_counts)
print("\nDepartment Percentage:")
print(department_percentage.round(2))

plt.figure(figsize=(12, 6))

sns.barplot(
    x=department_counts.index,
    y=department_counts.values
)

plt.title("Employee Distribution by Department")
plt.xlabel("Department")
plt.ylabel("Number of Employees")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(output_dir / "01_department_distribution.png")
plt.show()


# ==========================================
# 3. Work Mode Analysis
# ==========================================

print("\n2. WORK MODE DISTRIBUTION")

work_mode_counts = df["work_mode"].value_counts()

work_mode_percentage = (
    df["work_mode"].value_counts(normalize=True) * 100
)

print(work_mode_counts)
print("\nWork Mode Percentage:")
print(work_mode_percentage.round(2))

plt.figure(figsize=(8, 6))

plt.pie(
    work_mode_counts,
    labels=work_mode_counts.index,
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Work Mode Distribution")
plt.tight_layout()

plt.savefig(output_dir / "02_work_mode_distribution.png")
plt.show()


# ==========================================
# 4. Employment Status Analysis
# ==========================================

print("\n3. EMPLOYMENT STATUS")

status_counts = df["employment_status"].value_counts()

status_percentage = (
    df["employment_status"].value_counts(normalize=True) * 100
)

print(status_counts)
print("\nEmployment Status Percentage:")
print(status_percentage.round(2))

plt.figure(figsize=(8, 6))

sns.barplot(
    x=status_counts.index,
    y=status_counts.values
)

plt.title("Employment Status Distribution")
plt.xlabel("Employment Status")
plt.ylabel("Number of Employees")
plt.tight_layout()

plt.savefig(output_dir / "03_employment_status.png")
plt.show()


# ==========================================
# 5. Gender Analysis
# ==========================================

print("\n4. GENDER DISTRIBUTION")

gender_counts = df["gender"].value_counts()

gender_percentage = (
    df["gender"].value_counts(normalize=True) * 100
)

print(gender_counts)
print("\nGender Percentage:")
print(gender_percentage.round(2))

plt.figure(figsize=(8, 6))

plt.pie(
    gender_counts,
    labels=gender_counts.index,
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Gender Distribution")
plt.tight_layout()

plt.savefig(output_dir / "04_gender_distribution.png")
plt.show()


# ==========================================
# 6. Country Analysis
# ==========================================

print("\n5. EMPLOYEES BY COUNTRY")

country_counts = df["country"].value_counts()

country_percentage = (
    df["country"].value_counts(normalize=True) * 100
)

print(country_counts)
print("\nCountry Percentage:")
print(country_percentage.round(2))

plt.figure(figsize=(10, 6))

sns.barplot(
    x=country_counts.index,
    y=country_counts.values
)

plt.title("Employee Distribution by Country")
plt.xlabel("Country")
plt.ylabel("Number of Employees")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()

plt.savefig(output_dir / "05_country_distribution.png")
plt.show()


# ==========================================
# 7. Age Analysis
# ==========================================

print("\n6. AGE ANALYSIS")

print("\nAge Statistics:")
print(df["Age"].describe())

plt.figure(figsize=(10, 6))

sns.histplot(
    data=df,
    x="Age",
    bins=15,
    kde=True
)

plt.title("Employee Age Distribution")
plt.xlabel("Age")
plt.ylabel("Number of Employees")
plt.tight_layout()

plt.savefig(output_dir / "06_age_distribution.png")
plt.show()


# Age by Department
plt.figure(figsize=(12, 6))

sns.boxplot(
    data=df,
    x="department",
    y="Age"
)

plt.title("Age Distribution by Department")
plt.xlabel("Department")
plt.ylabel("Age")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(output_dir / "07_age_by_department.png")
plt.show()


# ==========================================
# 8. Hiring Trends
# ==========================================

print("\n7. HIRING TRENDS")

df["hire_year"] = df["hire_date"].dt.year

hiring_trends = df["hire_year"].value_counts().sort_index()

print("\nEmployees Hired by Year:")
print(hiring_trends)

plt.figure(figsize=(12, 6))

sns.lineplot(
    x=hiring_trends.index,
    y=hiring_trends.values,
    marker="o"
)

plt.title("Hiring Trends Over the Years")
plt.xlabel("Hire Year")
plt.ylabel("Number of Employees Hired")
plt.tight_layout()

plt.savefig(output_dir / "08_hiring_trends.png")
plt.show()


# ==========================================
# 9. Cross Analysis
# ==========================================

print("\n8. CROSS ANALYSIS")

# Department vs Work Mode
department_work_mode = pd.crosstab(
    df["department"],
    df["work_mode"]
)

print("\nDepartment vs Work Mode:")
print(department_work_mode)

plt.figure(figsize=(11, 7))

sns.heatmap(
    department_work_mode,
    annot=True,
    fmt="d",
    cmap="Blues"
)

plt.title("Department vs Work Mode")
plt.tight_layout()

plt.savefig(output_dir / "09_department_work_mode.png")
plt.show()


# Department vs Employment Status
department_status = pd.crosstab(
    df["department"],
    df["employment_status"]
)

print("\nDepartment vs Employment Status:")
print(department_status)

plt.figure(figsize=(11, 7))

sns.heatmap(
    department_status,
    annot=True,
    fmt="d",
    cmap="YlGnBu"
)

plt.title("Department vs Employment Status")
plt.tight_layout()

plt.savefig(output_dir / "10_department_status.png")
plt.show()


# Gender vs Employment Status
gender_status = pd.crosstab(
    df["gender"],
    df["employment_status"]
)

print("\nGender vs Employment Status:")
print(gender_status)


# ==========================================
# 10. Work Mode by Country
# ==========================================

country_work_mode = pd.crosstab(
    df["country"],
    df["work_mode"]
)

print("\nCountry vs Work Mode:")
print(country_work_mode)


# ==========================================
# 11. Summary Insights
# ==========================================

print("\n" + "=" * 50)
print("             KEY HR INSIGHTS")
print("=" * 50)

print(
    "\nLargest Department:",
    department_counts.idxmax(),
    "-",
    department_counts.max(),
    "employees"
)

print(
    "\nMost Common Work Mode:",
    work_mode_counts.idxmax(),
    "-",
    work_mode_counts.max(),
    "employees"
)

print(
    "\nMost Common Employment Status:",
    status_counts.idxmax(),
    "-",
    status_counts.max(),
    "employees"
)

print(
    "\nLargest Employee Group by Country:",
    country_counts.idxmax(),
    "-",
    country_counts.max(),
    "employees"
)

print(
    "\nAverage Employee Age:",
    round(df["Age"].mean(), 2)
)

print(
    "\nTotal Employees:",
    len(df)
)

print("\nAll EDA Analyses Completed Successfully!")

print("\nCharts saved in:", output_dir)
