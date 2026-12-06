
import csv
import os
from collections import Counter

import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


FILENAME = "sahulat_messy_data.csv"

EXPECTED_COLUMNS = [
    "request_id",
    "customer_name",
    "phone",
    "service",
    "status",
    "city"
]


# STEP 1: Validate and load CSV
def load_data(filename):
    try:
        with open(
            filename, "r", newline="", encoding="utf-8-sig"
        ) as file:

            reader = csv.reader(file, strict=True)
            rows = list(reader)

        if not rows:
            print("Error: CSV file is empty!")
            return None

        headers = [item.strip() for item in rows[0]]

        if headers != EXPECTED_COLUMNS:
            print("Error: CSV headers are incorrect!")
            print("Found:", headers)
            return None

        data = []

        for line_number, row in enumerate(rows[1:], start=2):
            if not row:
                continue

            if len(row) != len(EXPECTED_COLUMNS):
                print("Error: Incorrect columns at line", line_number)
                return None

            data.append(dict(zip(EXPECTED_COLUMNS, row)))

        if not data:
            print("Error: CSV has no data records!")
            return None

        print("Dataset loaded successfully!")
        return data

    except FileNotFoundError:
        print("Error: CSV file not found!")
        return None

    except (csv.Error, UnicodeDecodeError) as error:
        print("CSV reading error:", error)
        return None

    except OSError as error:
        print("File error:", error)
        return None


# STEP 2: Inspect dataset
def inspect_data(data):
    print("\n========== DATA INSPECTION ==========")
    print("Total records:", len(data))

    for row in data:
        print(row)

    print("\nMissing Values:")

    for column in EXPECTED_COLUMNS:
        missing = sum(
            1 for row in data
            if str(row[column]).strip() == ""
        )
        print(column, ":", missing)


# STEP 3: Remove duplicate IDs
def remove_duplicates(data):
    unique_data = []
    seen_ids = set()
    duplicate_count = 0

    for row in data:
        request_id = str(row["request_id"]).strip()

        if request_id not in seen_ids:
            seen_ids.add(request_id)
            unique_data.append(row)
        else:
            duplicate_count += 1

    print("Duplicate records removed:", duplicate_count)
    return unique_data, duplicate_count


# STEP 4: Remove records with missing required values
def handle_missing_values(data):
    clean_data = []
    removed_count = 0

    required_fields = [
        "request_id",
        "customer_name",
        "phone",
        "status"
    ]

    for row in data:
        missing_fields = [
            field for field in required_fields
            if str(row[field]).strip() == ""
        ]

        if missing_fields:
            print(
                "Removed record:", row["request_id"],
                "- Missing:", ", ".join(missing_fields)
            )
            removed_count += 1
        else:
            clean_data.append(row)

    print("Incomplete records removed:", removed_count)
    return clean_data, removed_count


# STEP 5: Validate phone numbers
def validate_phone_numbers(data):
    valid_data = []
    invalid_count = 0

    for row in data:
        phone = str(row["phone"]).strip()

        if (
            len(phone) == 11
            and phone.startswith("03")
            and phone.isdigit()
        ):
            valid_data.append(row)
        else:
            print("Invalid phone number:", row["request_id"])
            invalid_count += 1

    print("Invalid phone numbers removed:", invalid_count)
    return valid_data, invalid_count


# STEP 6: Standardize text
def standardize_data(data):
    status_mapping = {
        "pending": "Pending",
        "complete": "Completed",
        "completed": "Completed",
        "in progress": "In Progress"
    }

    for row in data:
        row["request_id"] = str(row["request_id"]).strip()
        row["customer_name"] = row["customer_name"].strip().title()
        row["phone"] = row["phone"].strip()
        row["service"] = row["service"].strip().title()
        row["city"] = row["city"].strip().title()

        old_status = row["status"].strip().lower()
        row["status"] = status_mapping.get(old_status, "Unknown")

    print("Text and status standardization completed!")
    return data


# STEP 7: Export cleaned CSV
def export_data(data, filename="cleaned_data.csv"):
    try:
        with open(
            filename, "w", newline="", encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file, fieldnames=EXPECTED_COLUMNS
            )
            writer.writeheader()
            writer.writerows(data)

        print("Cleaned CSV exported:", filename)
        return True

    except OSError as error:
        print("CSV export error:", error)
        return False


# STEP 8: Generate charts using Pandas
def generate_charts(data, output_dir="charts"):
    try:
        os.makedirs(output_dir, exist_ok=True)

        dataframe = pd.DataFrame(data)

        chart_details = [
            ("service", "Service-wise Requests",
             "Service", "service_chart.png"),

            ("status", "Status-wise Requests",
             "Status", "status_chart.png"),

            ("city", "City-wise Requests",
             "City", "city_chart.png")
        ]

        for column, title, x_label, filename in chart_details:
            counts = dataframe[column].value_counts()

            plt.figure(figsize=(8, 5))
            bars = plt.bar(counts.index, counts.values)

            plt.title(title)
            plt.xlabel(x_label)
            plt.ylabel("Number of Requests")
            plt.xticks(rotation=20)

            for bar, value in zip(bars, counts.values):
                plt.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height(),
                    str(value),
                    ha="center",
                    va="bottom"
                )

            plt.tight_layout()
            plt.savefig(os.path.join(output_dir, filename))
            plt.close()

            print("Chart created:", filename)

        return True

    except (OSError, ValueError, KeyError) as error:
        print("Chart generation error:", error)
        return False


# STEP 9: Create TXT and CSV reports using NumPy
def cleaning_report(
    original_count,
    final_count,
    duplicate_count,
    missing_count,
    invalid_phone_count
):
    total_removed = (
        duplicate_count + missing_count + invalid_phone_count
    )

    percentage = 0

    if original_count > 0:
        percentage = float(
            np.round((total_removed / original_count) * 100, 2)
        )

    report_data = [
        ["Original Records", original_count],
        ["Duplicate Records Removed", duplicate_count],
        ["Incomplete Records Removed", missing_count],
        ["Invalid Phone Numbers Removed", invalid_phone_count],
        ["Total Records Removed", total_removed],
        ["Final Records", final_count],
        ["Cleaning Percentage", percentage]
    ]

    print("\n========== CLEANING REPORT ==========")

    for label, value in report_data:
        print(label + ":", value)

    try:
        with open(
            "cleaning_report.txt", "w", encoding="utf-8"
        ) as file:
            file.write("SAHULAT DATA CLEANING REPORT\n")
            file.write("============================\n")

            for label, value in report_data:
                file.write(f"{label}: {value}\n")

        summary_df = pd.DataFrame(
            report_data,
            columns=["Metric", "Value"]
        )

        summary_df.to_csv(
            "summary_report.csv",
            index=False,
            encoding="utf-8"
        )

        print("\nTXT report saved!")
        print("CSV summary saved!")

    except OSError as error:
        print("Report export error:", error)


# STEP 10: Reusable cleaning function
def clean_dataset(data):
    original_count = len(data)

    data, duplicate_count = remove_duplicates(data)

    data, missing_count = handle_missing_values(data)

    data, invalid_phone_count = validate_phone_numbers(data)

    data = standardize_data(data)

    stats = {
        "original_count": original_count,
        "final_count": len(data),
        "duplicate_count": duplicate_count,
        "missing_count": missing_count,
        "invalid_phone_count": invalid_phone_count
    }

    return data, stats


# STEP 11: Main program
def main():
    print("\n===================================")
    print("       SAHULAT DATA CLEANER")
    print("===================================")

    data = load_data(FILENAME)

    if data is None:
        print("Program stopped. Check your CSV file.")
        return

    inspect_data(data)

    cleaned_data, stats = clean_dataset(data)

    if not cleaned_data:
        print("No valid records remain!")
        return

    csv_saved = export_data(cleaned_data)
    charts_saved = generate_charts(cleaned_data)

    cleaning_report(
        stats["original_count"],
        stats["final_count"],
        stats["duplicate_count"],
        stats["missing_count"],
        stats["invalid_phone_count"]
    )

    print("\n========== FINAL OUTPUT ==========")
    print("Cleaned CSV:", csv_saved)
    print("Charts:", charts_saved)
    print("Summary CSV: summary_report.csv")
    print("Cleaning Report: cleaning_report.txt")
    print("\nCleaning process completed!")


if __name__ == "__main__":
    main()
