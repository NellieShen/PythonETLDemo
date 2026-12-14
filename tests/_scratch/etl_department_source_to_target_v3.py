from pathlib import Path

import datacompy
import mysql.connector
import pandas as pd

# 1. Open MySQL connection using credentials for the 'employees' database
connect = mysql.connector.connect(
    host="localhost",
    user="root",
    password="qaqaqaqa",
    database="employees",
)

# SQL query to extract source records and map integer status codes to text labels
# Note: Ensure target_df maps status the same way, or keep both as 0/1 integers
query_source_table = """
SELECT dept_no, dept_name,
    CASE
        WHEN status = 1 THEN 'Active'
        WHEN status = 0 THEN 'Inactive'
        ELSE 'Unknown'
    END AS status
FROM employees.departments_source_table;
"""

# Execute source query and load results into a pandas DataFrame
source_df = pd.read_sql(query_source_table, connect)
print("source_df:\n", source_df)

# 2. SQL query to extract target records from the target table
query_target_table = (
    "SELECT dept_no, dept_name, status FROM employees.departments_target_table;"
)

# Execute target query and load results into a pandas DataFrame
target_df = pd.read_sql(query_target_table, connect)
print("target_df:\n", target_df)

# Close the database connection once both queries complete
connect.close()

# 3. Compare source and target DataFrames using DataComPy (v1.3.0 PandasCompare)
compare = datacompy.PandasCompare(
    source_df,
    target_df,
    join_columns=["dept_no"],  # Primary key used to match rows across both DataFrames
    df1_name="source_df",
    df2_name="target_df",
    abs_tol=0,  # Zero absolute tolerance for strict comparison
    rel_tol=0,  # Zero relative tolerance for strict comparison
)

# 4. Export the comparison report to an HTML file
file_path = Path("department_sourcetable_to_targettable_comparison_report.html")
compare.report(sample_count=200, column_count=200, html_file=str(file_path))