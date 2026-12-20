#Cleans the original Olist CSV datasets before storing them in the database

import pandas as pd
import json
from pathlib import Path

# Define folder paths
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# Load all CSV files
csv_files = list(RAW_DIR.glob("*.csv"))

if not csv_files:
    raise FileNotFoundError(
        f"No CSV files found in {RAW_DIR}"
    )

print("Loading datasets...\n")

datasets = {}

for file in csv_files:

    df = pd.read_csv(file)

    # Use filename without extension as table name
    table_name = file.stem

    datasets[table_name] = df

    print(f"{table_name}: {df.shape}")


# Preprocessing function
def clean_dataset(df):

    df = df.copy()

    # Clean column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # Remove exact duplicate rows
    duplicate_count = int(df.duplicated().sum())
    df = df.drop_duplicates()

    # Remove leading/trailing spaces from text
    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].str.strip()

    # Convert date and timestamp columns
    for column in df.columns:

        if column.endswith("_date") or column.endswith("_timestamp"):

            df[column] = pd.to_datetime(
                df[column],
                errors="coerce"
            )

    return df, duplicate_count


# Clean every dataset
cleaned_datasets = {}
report = {}

for name, df in datasets.items():

    cleaned_df, duplicates = clean_dataset(df)

    cleaned_datasets[name] = cleaned_df

    # Missing value information
    missing_values = (
        cleaned_df.isnull()
        .sum()
        .to_dict()
    )

    report[name] = {
        "rows": int(cleaned_df.shape[0]),
        "columns": int(cleaned_df.shape[1]),
        "duplicates_removed": duplicates,
        "missing_values": {
            col: int(count)
            for col, count in missing_values.items()
            if count > 0
        }
    }


# Save cleaned datasets
for name, df in cleaned_datasets.items():

    output_path = PROCESSED_DIR / f"{name}.csv"

    df.to_csv(output_path, index=False)

    print(f"Saved: {output_path.name}")


# Save preprocessing report
report_path = PROCESSED_DIR / "preprocessing_report.json"

with open(report_path, "w", encoding="utf-8") as file:

    json.dump(report, file, indent=4, default=str)


# Display final summary
print("\n PREPROCESSING COMPLETE ")

for name, df in cleaned_datasets.items():

    print(
        f"{name}: "
        f"{df.shape[0]} rows, "
        f"{df.shape[1]} columns"
    )

print("\nReport saved:", report_path)
print("Cleaned files saved in:", PROCESSED_DIR)
