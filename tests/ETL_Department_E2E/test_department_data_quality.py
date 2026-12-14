"""Basic data-quality checks on the department tables: row counts, duplicate keys, nulls.

These complement the full comparisons in test_department_e2e.py. With the demo seed data:
  - row counts match (9 vs 9), even though the data differs -> count alone is not enough
  - the target table has a duplicate key (d007)             -> test_no_duplicate_keys_in_target fails
  - no key columns are null                                 -> test_no_nulls_in_key_columns passes
"""
from pathlib import Path

from shared_steps.db_connection import get_df_db_value
from shared_steps.dq_checks import (
    fail_if_duplicate_keys,
    fail_if_nulls,
    fail_if_row_counts_differ,
)
from shared_steps.input_data import input_data_dict


class TestDepartmentDataQuality:
    file_path = Path(__file__).parent  # folder with data.yaml

    def test_row_count_source_vs_target(self, env_name):
        source_df = get_df_db_value(
            self.file_path, env_name, "extract_source_table_raw", "Departments_Columns"
        )
        target_df = get_df_db_value(
            self.file_path, env_name, "extract_target_table", "Departments_Columns"
        )
        fail_if_row_counts_differ(
            source_df, target_df, "departments_source_table", "departments_target_table"
        )

    def test_no_duplicate_keys_in_target(self, data, env_name):
        input_data = input_data_dict(data)
        target_df = get_df_db_value(
            self.file_path, env_name, "extract_target_table", "Departments_Columns"
        )
        fail_if_duplicate_keys(target_df, input_data["join_column"], input_data["target_table"])

    def test_no_nulls_in_key_columns(self, data, env_name):
        input_data = input_data_dict(data)
        target_df = get_df_db_value(
            self.file_path, env_name, "extract_target_table", "Departments_Columns"
        )
        fail_if_nulls(target_df, ["dept_no", "dept_name"], input_data["target_table"])
