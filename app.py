
import streamlit as st
import pandas as pd
import os
import csv
import io

from main import (
    EXPECTED_COLUMNS,
    clean_dataset,
    generate_charts
)

st.set_page_config(
    page_title="Sahulat Data Cleaner",
    page_icon="🧹",
    layout="wide"
)

st.title("🧹 Sahulat Data Cleaner")
st.subheader("Apna Sahulat dataset saaf aur organize karein")

st.write(
    "Yeh tool duplicate records, missing values aur "
    "invalid phone numbers ko identify karta hai."
)

st.divider()

st.header("1. Dataset Upload Karein")

uploaded_file = st.file_uploader(
    "CSV file upload karein",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        dataframe = pd.read_csv(
            uploaded_file,
            dtype=str,
            keep_default_na=False
        )

        if list(dataframe.columns) != EXPECTED_COLUMNS:
            st.error("CSV ke columns sahi format mein nahi hain.")
            st.write("Required columns:", EXPECTED_COLUMNS)

        elif dataframe.empty:
            st.warning("Uploaded CSV mein koi records nahi hain.")

        else:
            st.success("Dataset successfully upload ho gaya!")

            st.header("2. Original Dataset Preview")
            st.dataframe(dataframe, use_container_width=True)

            st.write("Kul Records:", len(dataframe))

            if st.button("🧹 Data Saaf Karein", type="primary"):

                records = dataframe.to_dict(orient="records")

                cleaned_data, stats = clean_dataset(records)

                if not cleaned_data:
                    st.error("Cleaning ke baad koi valid record nahi bacha.")

                else:
                    cleaned_df = pd.DataFrame(cleaned_data)

                    st.session_state["cleaned_df"] = cleaned_df
                    st.session_state["stats"] = stats

                    st.success("Data saaf ho gaya!")

    except (pd.errors.ParserError, UnicodeDecodeError, ValueError) as error:
        st.error(f"Invalid CSV file: {error}")

    except Exception as error:
        st.error(f"File process nahi ho saki: {error}")


if "cleaned_df" in st.session_state:

    cleaned_df = st.session_state["cleaned_df"]
    stats = st.session_state["stats"]

    st.divider()
    st.header("3. Cleaning Results")

    col1, col2, col3 = st.columns(3)

    col1.metric("Kul Records", stats["original_count"])
    col2.metric("Clean Records", stats["final_count"])
    col3.metric(
        "Hataye Gaye Records",
        stats["original_count"] - stats["final_count"]
    )

    st.subheader("Cleaned Dataset Preview")
    st.dataframe(cleaned_df, use_container_width=True)

    csv_buffer = io.StringIO()
    cleaned_df.to_csv(csv_buffer, index=False)

    st.download_button(
        "📥 Clean CSV Download Karein",
        data=csv_buffer.getvalue(),
        file_name="cleaned_data.csv",
        mime="text/csv"
    )

    st.divider()
    st.header("4. Data Visualization")

    records = cleaned_df.to_dict(orient="records")

    if generate_charts(records):

        chart_files = [
            ("charts/service_chart.png", "Service-wise Requests"),
            ("charts/status_chart.png", "Status-wise Requests"),
            ("charts/city_chart.png", "City-wise Requests")
        ]

        for path, title in chart_files:
            if os.path.exists(path):
                st.subheader(title)
                st.image(path, use_container_width=True)

    st.divider()
    st.header("5. Cleaning Summary")

    total_removed = (
        stats["duplicate_count"]
        + stats["missing_count"]
        + stats["invalid_phone_count"]
    )

    percentage = (
        total_removed / stats["original_count"] * 100
        if stats["original_count"] else 0
    )

    summary = pd.DataFrame([
        ["Original Records", stats["original_count"]],
        ["Duplicate Records Removed", stats["duplicate_count"]],
        ["Incomplete Records Removed", stats["missing_count"]],
        ["Invalid Phone Numbers Removed", stats["invalid_phone_count"]],
        ["Total Records Removed", total_removed],
        ["Final Records", stats["final_count"]],
        ["Cleaning Percentage", round(percentage, 2)]
    ], columns=["Metric", "Value"])

    st.dataframe(summary, use_container_width=True)

    summary_csv = summary.to_csv(index=False)

    st.download_button(
        "📥 Summary Report CSV Download Karein",
        data=summary_csv,
        file_name="summary_report.csv",
        mime="text/csv"
    )

else:
    st.info("Pehle apni CSV file upload karein.")

st.divider()
st.caption("Sahulat Data Cleaner | Python • Pandas • NumPy • Matplotlib • Streamlit")
