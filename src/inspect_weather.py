import pandas as pd
from pathlib import Path

# --------------------------------------------------
# SIH26077 - WEATHER DATA INSPECTION
# --------------------------------------------------

file_path = Path("data/raw/hyderabad_weather.csv")

print("=" * 60)
print("SIH26077 - WEATHER DATA INSPECTION")
print("=" * 60)

# Load dataset
df = pd.read_csv(file_path)

print("\n1. DATASET SIZE")
print("-" * 60)
print("Rows    :", df.shape[0])
print("Columns :", df.shape[1])

print("\n2. COLUMN NAMES")
print("-" * 60)

for column in df.columns:
    print("-", column)

print("\n3. DATA TYPES")
print("-" * 60)
print(df.dtypes)

print("\n4. MISSING VALUES")
print("-" * 60)
print(df.isnull().sum())

print("\n5. DUPLICATE ROWS")
print("-" * 60)
print("Duplicates:", df.duplicated().sum())

print("\n6. STATISTICAL SUMMARY")
print("-" * 60)
print(df.describe().T)

print("\n7. FIRST 10 RECORDS")
print("-" * 60)
print(df.head(10).to_string())

print("\n8. LAST 10 RECORDS")
print("-" * 60)
print(df.tail(10).to_string())

print("\n9. DATE RANGE")
print("-" * 60)

df["timestamp"] = pd.to_datetime(df["timestamp"])

print("Start:", df["timestamp"].min())
print("End  :", df["timestamp"].max())

print("\n" + "=" * 60)
print("DATA INSPECTION COMPLETED")
print("=" * 60)