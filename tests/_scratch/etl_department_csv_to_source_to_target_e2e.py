from pathlib import Path

import datacompy
import mysql.connector
import pandas as pd

# 1. Extract source department records from CSV and standardize column names
csv_df = pd.read_csv("source_file_departments.csv")
csv_df = csv_df.rename(columns={
    "dept no": "dept_no",
    "dept name": "dept_name",
})
# Keep status as raw integers (0/1) to match departments_source_table in Phase 1
print("Phase 1 - csv_df:\n", csv_df)

# TODO: Trigger ETL job here to load CSV data into departments_source_table

# 2. Connect to MySQL and load departments_source_table for Phase 1 comparison
connect = mysql.connector.connect(
    host="localhost",
    user="root",
    password="qaqaqaqa",
    database="employees",
)

query_source_raw = (
    "SELECT dept_no, dept_name, status FROM employees.departments_source_table;"
)
source_df = pd.read_sql(query_source_raw, connect)
print("Phase 1 - source_df:\n", source_df)

# 3. Phase 1: Compare CSV data against departments_source_table
compare_csv_to_source = datacompy.PandasCompare(
    csv_df,
    source_df,
    join_columns=["dept_no"],  # Primary key used to match rows across DataFrames
    df1_name="csv_df",
    df2_name="source_df",
    abs_tol=0,
    rel_tol=0,
)

# 4. Export Phase 1 comparison report to HTML
report_phase1_path = Path("department_csv_to_sourcetable_comparison_e2e_report.html")
compare_csv_to_source.report(
    sample_count=200,
    column_count=200,
    html_file=str(report_phase1_path),
)

# 5. Phase 2: Extract transformed source records and raw target records
# Note: Align status types on both sides (both text labels or both 0/1 integers)
query_source_transformed = """
SELECT dept_no, dept_name,
    CASE
        WHEN status = 1 THEN 'Active'
        WHEN status = 0 THEN 'Inactive'
        ELSE 'Unknown'
    END AS status
FROM employees.departments_source_table;
"""
source_df2 = pd.read_sql(query_source_transformed, connect)
print("Phase 2 - source_df2:\n", source_df2)

# TODO: Trigger ETL job here to transform and load data into departments_target_table

query_target_table = (
    "SELECT dept_no, dept_name, status FROM employees.departments_target_table;"
)
target_df2 = pd.read_sql(query_target_table, connect)
print("Phase 2 - target_df2:\n", target_df2)

# Close the MySQL connection after all queries complete
connect.close()

# 6. Phase 2: Compare transformed source records against departments_target_table
compare_source_to_target = datacompy.PandasCompare(
    source_df2,
    target_df2,
    join_columns=["dept_no"],  # Primary key used to match rows across DataFrames
    df1_name="source_df2",
    df2_name="target_df2",
    abs_tol=0,
    rel_tol=0,
)

# 7. Export Phase 2 comparison report to HTML
report_phase2_path = Path("department_source_to_target_e2e_report.html")
compare_source_to_target.report(
    sample_count=200,
    column_count=200,
    html_file=str(report_phase2_path),
)

print("\n--- Missing in target_df2 (rows only in source_df2) ---")
print(compare_source_to_target.df1_unq_rows)

print("\n--- Extra / duplicate-key rows only in target_df2 ---")
print(compare_source_to_target.df2_unq_rows)

print("\n--- Exact full-row duplicates in target_df2 ---")
print(target_df2[target_df2.duplicated(keep=False)])