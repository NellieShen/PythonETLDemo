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
csv_df["status"] = csv_df["status"].map({1: "Active", 0: "Inactive"})
print("csv df:\n", csv_df)

# 2. Connect to MySQL and extract target department records
connect = mysql.connector.connect(
    host="localhost",
    user="root",
    password="qaqaqaqa",
    database="employees",
)

query = "SELECT dept_no, dept_name, status FROM employees.departments;"

# Load query results into a pandas DataFrame for comparison
target_df = pd.read_sql(query, connect)
print("target df:\n", target_df)

# 3. Compare source and target DataFrames using DataComPy (v1.3.0 PandasCompare)
compare = datacompy.PandasCompare(
    csv_df,
    target_df,
    join_columns=["dept_no"],  # Primary key used to align rows across both DataFrames
    df1_name="csv_df",
    df2_name="target_df",
    abs_tol=0,  # Require exact numeric matches (no absolute tolerance)
    rel_tol=0,  # Require exact numeric matches (no relative tolerance)
)

# 4. Export the comparison report to an HTML file
file_path = Path("department_csv_to_targettable_comparison_report.html")
compare.report(sample_count=200, column_count=200, html_file=str(file_path))