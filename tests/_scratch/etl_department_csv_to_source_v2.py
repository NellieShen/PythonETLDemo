from pathlib import Path

import datacompy
import mysql.connector
import pandas as pd

# 1. Extract and transform source department data from CSV
csv_df = pd.read_csv("source_file_departments.csv")

# Standardize column names to match the target MySQL table schema
csv_df = csv_df.rename(columns={
    "dept no": "dept_no",
    "dept name": "dept_name",
})

# Convert binary status flags (1/0) into human-readable labels
# source_df["status"] = source_df["status"].map({1: "Active", 0: "Inactive"})
print("csv df:\n", csv_df)

# 2. Connect to MySQL and extract target department records
connect = mysql.connector.connect(
    host="localhost",
    user="root",
    password="qaqaqaqa",
    database="employees",
)

query = "SELECT dept_no, dept_name, status FROM employees.departments_source_table;"

# Load query results into a pandas DataFrame for comparison
source_df = pd.read_sql(query, connect)
print("source table df:\n", source_df)

# 3. Compare source and target DataFrames using DataComPy (v1.3.0 PandasCompare)
compare = datacompy.PandasCompare(
    csv_df,
    source_df,
    join_columns=["dept_no"],  # Primary key used to align rows across both DataFrames
    df1_name="csv_df",
    df2_name="source_df",
    abs_tol=0,  # Require exact numeric matches (no absolute tolerance)
    rel_tol=0,  # Require exact numeric matches (no relative tolerance)
)

# 4. Export the comparison report to an HTML file
file_path = Path("department_csv_to_sourcetable_comparison_report.html")
compare.report(sample_count=200, column_count=200, html_file=str(file_path))