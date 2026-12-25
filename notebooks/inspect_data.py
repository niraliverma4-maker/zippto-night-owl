
from pathlib import Path
import pandas as pd
import json

# Project data directory
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

print("=" * 60)
print("       ZIPPTO NIGHT OWL - DATA INSPECTION")
print("=" * 60)

# Inspect all CSV files
csv_files = sorted(DATA_DIR.glob("*.csv"))

for file_path in csv_files:
    print(f"\nFILE: {file_path.name}")
    print("-" * 50)

    try:
        df = pd.read_csv(file_path)

        print("Rows:", len(df))
        print("Columns:", len(df.columns))
        print("\nColumn names:")
        print(df.columns.tolist())

        print("\nData types:")
        print(df.dtypes.to_string())

        print("\nMissing values:")
        print(df.isnull().sum().to_string())

        print("\nExact duplicate rows:", df.duplicated().sum())

        print("\nFirst 3 records:")
        print(df.head(3).to_string(index=False))

    except Exception as error:
        print("ERROR:", error)

# Inspect JSON cost sheet
json_file = DATA_DIR / "cost_sheet.json"

if json_file.exists():
    print("\nCOST SHEET JSON")
    print("-" * 50)

    with open(json_file, "r", encoding="utf-8") as f:
        cost_data = json.load(f)

    print(json.dumps(cost_data, indent=2))

print("\n" + "=" * 60)
print("DATA INSPECTION COMPLETED")
print("=" * 60)
