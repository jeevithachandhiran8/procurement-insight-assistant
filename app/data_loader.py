
import csv
from pathlib import Path

import pandas as pd


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# CSV file location
DATA_FILE = BASE_DIR / "data" / "suppliers.csv"

# Expected CSV columns
EXPECTED_COLUMNS = [
    "supplier_name",
    "category",
    "region",
    "risk_score",
    "price_index",
    "contract_end_date",
    "notes",
]


def load_supplier_data(file_path=DATA_FILE):
    """
    Load supplier records from CSV and handle malformed rows.

    Extra comma-separated fields are merged into the notes column.
    Rows with missing fields are reported as errors.
    """

    records = []

    with open(file_path, mode="r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)

        headers = next(reader, None)

        if headers is None:
            raise ValueError("The CSV file is empty.")

        headers = [column.strip() for column in headers]

        if headers != EXPECTED_COLUMNS:
            raise ValueError(
                f"Unexpected CSV columns. Found: {headers}"
            )

        for line_number, row in enumerate(reader, start=2):

            # Skip completely empty lines
            if not row:
                continue

            # Handle extra fields by merging them into notes
            if len(row) > len(EXPECTED_COLUMNS):
                row = row[:6] + [",".join(row[6:])]

            # Do not silently accept incomplete rows
            if len(row) != len(EXPECTED_COLUMNS):
                raise ValueError(
                    f"Malformed row at line {line_number}: "
                    f"Expected 7 fields, found {len(row)}"
                )

            # Remove unnecessary whitespace
            row = [value.strip() for value in row]

            records.append(row)

    # Create a Pandas DataFrame
    df = pd.DataFrame(records, columns=EXPECTED_COLUMNS)

    # Convert numeric columns
    df["risk_score"] = pd.to_numeric(
        df["risk_score"], errors="raise"
    )

    df["price_index"] = pd.to_numeric(
        df["price_index"], errors="raise"
    )

    # Convert contract dates safely
    df["contract_end_date"] = pd.to_datetime(
        df["contract_end_date"].replace("", pd.NA),
        errors="coerce"
    )

    # Handle empty notes
    df["notes"] = df["notes"].replace("", pd.NA)

    return df


if __name__ == "__main__":

    suppliers = load_supplier_data()

    print("\nDATA INGESTION SUCCESSFUL")

    print("\nDataset shape:", suppliers.shape)

    print("\nColumn names:")
    print(suppliers.columns.tolist())

    print("\nFirst 5 supplier records:")
    print(suppliers.head().to_string(index=False))

    print("\nMissing values:")
    print(suppliers.isnull().sum())

    print("\nData types:")
    print(suppliers.dtypes)
