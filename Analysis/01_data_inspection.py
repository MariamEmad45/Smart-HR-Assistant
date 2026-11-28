import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Read Employee Dataset
df = pd.read_excel(
    "data/employees_with_work_mode.xlsx",
    sheet_name="dataset"
)

# Display First 5 Rows
print("\nFirst 5 Rows:")
print(df.head())

# Dataset Shape
print("\nDataset Shape:")
print(df.shape)

# Dataset Information
print("\nDataset Information:")
df.info()

# Statistical Summary
print("\nStatistical Summary:")
print(df.describe(include="all"))

# ==============================
# Data Quality Assessment
# ==============================

# 1. Check Missing Values

print("\nMissing Values:")
print(df.isnull().sum())


# 2. Check Total Missing Values

print("\nTotal Missing Values:")
print(df.isnull().sum().sum())


# 3. Check Duplicate Rows

print("\nDuplicate Rows:")
print(df.duplicated().sum())


# 4. Check Duplicate Employee IDs

print("\nDuplicate Employee IDs:")
print(df["employee_id"].duplicated().sum())


# ==============================
# 5. Check Inconsistent Values
# ==============================

columns_to_check = [
    "gender",
    "marital_status",
    "department",
    "employment_status",
    "country",
    "work_mode"
]

for column in columns_to_check:
    print(f"\nUnique values in {column}:")
    print(df[column].unique())

    print(f"Number of unique values: {df[column].nunique()}")



# ==============================
# 6. Date Validation
# ==============================

# Convert columns to datetime
df["date_of_birth"] = pd.to_datetime(
    df["date_of_birth"], errors="coerce"
)

df["hire_date"] = pd.to_datetime(
    df["hire_date"], errors="coerce"
)

# Check invalid dates
print("\nInvalid Date of Birth:")
print(df["date_of_birth"].isnull().sum())

print("\nInvalid Hire Dates:")
print(df["hire_date"].isnull().sum())

# Check future dates
today = pd.Timestamp.today().normalize()

print("\nFuture Date of Birth:")
print((df["date_of_birth"] > today).sum())

print("\nFuture Hire Dates:")
print((df["hire_date"] > today).sum())

# Check hire date before date of birth
print("\nHire Date Before Date of Birth:")
print((df["hire_date"] < df["date_of_birth"]).sum())



# ==============================
# 7. Outlier Detection using IQR
# ==============================

Q1 = df["Age"].quantile(0.25)
Q3 = df["Age"].quantile(0.75)

IQR = Q3 - Q1

lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

outliers = df[
    (df["Age"] < lower_bound) |
    (df["Age"] > upper_bound)
]

print("\nAge Outlier Analysis:")
print("Q1:", Q1)
print("Q3:", Q3)
print("IQR:", IQR)
print("Lower Bound:", lower_bound)
print("Upper Bound:", upper_bound)
print("Number of Outliers:", len(outliers))

print("\nOutlier Employees:")
print(outliers[["employee_id", "full_name", "Age"]])



# ==============================
# 8. Validate Age with Date of Birth
# ==============================

today = pd.Timestamp.today().normalize()

calculated_age = (
    today.year - df["date_of_birth"].dt.year
    - (
        (today.month < df["date_of_birth"].dt.month)
        | (
            (today.month == df["date_of_birth"].dt.month)
            & (today.day < df["date_of_birth"].dt.day)
        )
    )
)

age_mismatch = df[df["Age"] != calculated_age]

print("\nAge Validation:")
print("Age Mismatches:", len(age_mismatch))

print("\nMismatched Records:")
print(
    age_mismatch[
        ["employee_id", "date_of_birth", "Age"]
    ].head(10)
)



# ==============================
# 9. Manager ID Validation
# ==============================

# Get all valid employee IDs
valid_employee_ids = set(df["employee_id"])

# Exclude employees without a manager
manager_ids = df[
    df["manager_id"] != "NO_MANAGER"
]["manager_id"]

# Find manager IDs that do not exist
invalid_managers = manager_ids[
    ~manager_ids.isin(valid_employee_ids)
]

print("\nManager ID Validation:")
print("Total Employees:", len(df))
print("Employees Without Manager:",
      (df["manager_id"] == "NO_MANAGER").sum())
print("Invalid Manager IDs:", len(invalid_managers))

print("\nInvalid Manager Records:")
print(
    df[df["manager_id"].isin(invalid_managers)][
        ["employee_id", "full_name", "manager_id"]
    ].head(10)
)


# ==============================
# 10. Email Validation
# ==============================

email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

valid_email_format = df["email"].str.match(
    email_pattern,
    na=False
)

valid_domain = df["email"].str.endswith("@company.com")

print("\nEmail Validation:")
print("Invalid Email Formats:", (~valid_email_format).sum())
print("Emails Outside Company Domain:", (~valid_domain).sum())

print("\nInvalid Emails:")
print(df.loc[~valid_email_format, ["employee_id", "email"]])
