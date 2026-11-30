import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="VELOOP Rewards | Data Explorer", page_icon="📊", layout="wide")

st.title("📊 VELOOP Rewards – Data Explorer")
st.caption("Exploratory analysis of supplied datasets. Figures shown here describe only the file uploaded in this session; they are not verified live business metrics.")

uploaded_file = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx", "xls"])

if uploaded_file is None:
    st.info("Upload a CSV or Excel workbook to begin exploring its contents.")
    st.markdown("""
    **What this app can do**
    - Preview uploaded data
    - Check missing values and duplicate rows
    - Display summary statistics
    - Create a simple chart for selected numeric columns
    """)
else:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        st.success(f"Loaded {uploaded_file.name}")
        c1, c2, c3 = st.columns(3)
        c1.metric("Rows", f"{len(df):,}")
        c2.metric("Columns", f"{len(df.columns):,}")
        c3.metric("Duplicate rows", f"{int(df.duplicated().sum()):,}")

        tab1, tab2, tab3, tab4 = st.tabs(["Data preview", "Data quality", "Summary", "Charts"])

        with tab1:
            st.subheader("Data preview")
            st.dataframe(df.head(100), use_container_width=True)
            st.download_button(
                "Download uploaded data as CSV",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="data_preview.csv",
                mime="text/csv",
            )

        with tab2:
            st.subheader("Missing values by column")
            missing = df.isna().sum().rename("missing_count").to_frame()
            missing["missing_percent"] = (missing["missing_count"] / max(len(df), 1) * 100).round(2)
            st.dataframe(missing, use_container_width=True)
            st.write("Duplicate rows:", int(df.duplicated().sum()))

        with tab3:
            st.subheader("Descriptive statistics")
            st.dataframe(df.describe(include="all").transpose(), use_container_width=True)

        with tab4:
            numeric_cols = df.select_dtypes(include="number").columns.tolist()
            if not numeric_cols:
                st.warning("No numeric columns are available for charting in this file.")
            else:
                selected = st.selectbox("Choose a numeric column", numeric_cols)
                fig, ax = plt.subplots()
                df[selected].dropna().plot(kind="hist", ax=ax, bins=20)
                ax.set_title(f"Distribution of {selected}")
                ax.set_xlabel(selected)
                st.pyplot(fig)
                plt.close(fig)

    except Exception as exc:
        st.error(f"Could not read this file: {exc}")
        st.caption("Check that the file is a valid CSV or Excel workbook.")
