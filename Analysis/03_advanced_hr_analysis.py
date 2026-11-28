
import pandas as pd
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

output_dir = Path("Analysis/advanced_outputs")
output_dir.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

print("=" * 60)
print("ADVANCED HR ANALYSIS")
print("=" * 60)

# ==========================================
# 2. Employment Status by Department
# ==========================================

print("\n1. Employment Status by Department (%)")

status_by_department = pd.crosstab(
    df["department"],
    df["employment_status"],
    normalize="index"
) * 100

print(status_by_department.round(2))

status_by_department.to_csv(
    output_dir / "status_by_department.csv"
)

# Inactive employees percentage in each department
inactive_rate = (
    status_by_department["Inactive"]
    .sort_values(ascending=False)
)

print("\nInactive Rate by Department:")
print(inactive_rate.round(2))

plt.figure(figsize=(11, 6))
sns.barplot(
    x=inactive_rate.values,
    y=inactive_rate.index
)
plt.title("Inactive Employees Rate by Department")
plt.xlabel("Inactive Employees (%)")
plt.ylabel("Department")
plt.tight_layout()
plt.savefig(output_dir / "01_inactive_rate_by_department.png")
plt.show()

# ==========================================
# 3. Work Mode by Department
# ==========================================

print("\n2. Work Mode Distribution by Department (%)")

work_mode_department = pd.crosstab(
    df["department"],
    df["work_mode"],
    normalize="index"
) * 100

print(work_mode_department.round(2))

work_mode_department.to_csv(
    output_dir / "work_mode_by_department.csv"
)

work_mode_department.plot(
    kind="bar",
    stacked=True,
    figsize=(12, 6)
)

plt.title("Work Mode Distribution by Department")
plt.xlabel("Department")
plt.ylabel("Employees (%)")
plt.xticks(rotation=45, ha="right")
plt.legend(title="Work Mode")
plt.tight_layout()
plt.savefig(output_dir / "02_work_mode_by_department.png")
plt.show()

# ==========================================
# 4. Work Mode by Country
# ==========================================

print("\n3. Work Mode Distribution by Country (%)")

work_mode_country = pd.crosstab(
    df["country"],
    df["work_mode"],
    normalize="index"
) * 100

print(work_mode_country.round(2))

work_mode_country.to_csv(
    output_dir / "work_mode_by_country.csv"
)

plt.figure(figsize=(11, 6))
sns.heatmap(
    work_mode_country,
    annot=True,
    fmt=".1f",
    cmap="YlGnBu"
)
plt.title("Work Mode Distribution by Country (%)")
plt.tight_layout()
plt.savefig(output_dir / "03_work_mode_by_country.png")
plt.show()

# ==========================================
# 5. Employment Status by Gender
# ==========================================

print("\n4. Employment Status by Gender (%)")

status_by_gender = pd.crosstab(
    df["gender"],
    df["employment_status"],
    normalize="index"
) * 100

print(status_by_gender.round(2))

status_by_gender.to_csv(
    output_dir / "status_by_gender.csv"
)

status_by_gender.plot(
    kind="bar",
    figsize=(9, 5)
)

plt.title("Employment Status by Gender")
plt.xlabel("Gender")
plt.ylabel("Employees (%)")
plt.xticks(rotation=0)
plt.legend(title="Employment Status")
plt.tight_layout()
plt.savefig(output_dir / "04_status_by_gender.png")
plt.show()

# ==========================================
# 6. Age Groups Analysis
# ==========================================

print("\n5. Employee Distribution by Age Group")

df["age_group"] = pd.cut(
    df["Age"],
    bins=[0, 25, 35, 45, 55, 100],
    labels=["18-25", "26-35", "36-45", "46-55", "56+"]
)

age_group_counts = df["age_group"].value_counts().sort_index()

age_group_percentages = (
    df["age_group"].value_counts(normalize=True).sort_index() * 100
)

age_group_analysis = pd.DataFrame({
    "Employees": age_group_counts,
    "Percentage": age_group_percentages
})

print(age_group_analysis.round(2))

age_group_analysis.to_csv(
    output_dir / "age_group_analysis.csv"
)

plt.figure(figsize=(9, 5))
sns.countplot(
    data=df,
    x="age_group",
    order=["18-25", "26-35", "36-45", "46-55", "56+"]
)
plt.title("Employee Distribution by Age Group")
plt.xlabel("Age Group")
plt.ylabel("Number of Employees")
plt.tight_layout()
plt.savefig(output_dir / "05_age_group_distribution.png")
plt.show()

# ==========================================
# 7. Age by Work Mode
# ==========================================

print("\n6. Average Age by Work Mode")

average_age_by_mode = (
    df.groupby("work_mode", observed=True)["Age"]
    .agg(["mean", "median", "min", "max", "count"])
)

print(average_age_by_mode.round(2))

average_age_by_mode.to_csv(
    output_dir / "average_age_by_work_mode.csv"
)

plt.figure(figsize=(9, 5))
sns.boxplot(
    data=df,
    x="work_mode",
    y="Age"
)
plt.title("Age Distribution by Work Mode")
plt.xlabel("Work Mode")
plt.ylabel("Age")
plt.tight_layout()
plt.savefig(output_dir / "06_age_by_work_mode.png")
plt.show()

# ==========================================
# 8. Final Summary
# ==========================================

print("\n" + "=" * 60)
print("ADVANCED ANALYSIS SUMMARY")
print("=" * 60)

print(
    "Department with highest inactive rate:",
    inactive_rate.idxmax(),
    f"({inactive_rate.max():.2f}%)"
)

print(
    "Department with lowest inactive rate:",
    inactive_rate.idxmin(),
    f"({inactive_rate.min():.2f}%)"
)

print(
    "Most common age group:",
    age_group_counts.idxmax(),
    f"({age_group_counts.max()} employees)"
)

print(
    "Work mode with highest average age:",
    average_age_by_mode["mean"].idxmax()
)

print("\nAll Advanced HR Analyses Completed Successfully!")
print("Outputs saved in:", output_dir)
