import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="Cafeteria Sales Insights", layout="wide")

st.title("Cafeteria Sales Insights App")

# Sidebar navigation
page = st.sidebar.radio("Navigation", ["Upload Sales Report", "Item-wise Sales Report"])

# Session state to store uploaded data
if "data" not in st.session_state:
    st.session_state.data = None

# -------------------------
# PAGE 1: Upload Sales Report
# -------------------------
if page == "Upload Sales Report":
    st.header("Upload Your Sales Excel File")

    uploaded_file = st.file_uploader("Upload Excel file", type=["xlsx"])

    if uploaded_file:
        df = pd.read_excel(uploaded_file)
        st.session_state.data = df

        st.success("File uploaded successfully")
        st.subheader("Preview of Uploaded Data")
        st.dataframe(df.head())

# -------------------------
# PAGE 2: Item-wise Sales Report
# -------------------------
elif page == "Item-wise Sales Report":
    st.header("Item-wise Sales Insights")

    if st.session_state.data is None:
        st.warning("Please upload a sales report first.")
    else:
        df = st.session_state.data

        st.subheader("Select Relevant Columns")
        item_col = st.selectbox("Item Name Column", df.columns)
        qty_col = st.selectbox("Quantity Column", df.columns)
        sales_col = st.selectbox("Sales Amount Column", df.columns)

        if st.button("Generate Report"):
            df["Calculated_Revenue"] = df[qty_col] * df[sales_col]
            item_report = (
                df.groupby(item_col)
                .agg(
                    Total_Quantity_Sold=(qty_col, "sum"),
                    Total_Sales_Amount=("Calculated_Revenue", "sum")
                )
                .reset_index()
            )
            # ---- ADD TOTAL ROW ----
            total_sales = item_report["Total_Sales_Amount"].sum()
            total_quantity = item_report["Total_Quantity_Sold"].sum()

            total_row = pd.DataFrame({
                item_col: ["TOTAL"],
                "Total_Quantity_Sold": [total_quantity],
                "Total_Sales_Amount": [total_sales]
            })

            item_report = pd.concat([item_report, total_row], ignore_index=True)

            st.subheader("Item-wise Sales Report")
            st.dataframe(item_report)

            # Download Excel
            output = BytesIO()
            with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
                item_report.to_excel(writer, index=False, sheet_name="Item_Wise_Sales")

            st.download_button(
                label="Download Report as Excel",
                data=output.getvalue(),
                file_name="item_wise_sales_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
