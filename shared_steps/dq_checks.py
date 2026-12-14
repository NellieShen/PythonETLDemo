"""Reusable data-quality checks on DataFrames: row counts, duplicate keys, null values."""
import pandas as pd
import pytest


def _as_list(columns) -> list:
    return [columns] if isinstance(columns, str) else list(columns)


def fail_if_row_counts_differ(
    source_df: pd.DataFrame,
    target_df: pd.DataFrame,
    source_name: str = "source",
    target_name: str = "target",
) -> None:
    """Fail when the two DataFrames do not have the same number of rows."""
    if len(source_df) != len(target_df):
        pytest.fail(
            f"Row count differs: {source_name}={len(source_df)}, {target_name}={len(target_df)}",
            pytrace=False,
        )


def fail_if_duplicate_keys(
    df: pd.DataFrame, key_columns, name: str = "target", max_rows: int = 20
) -> None:
    """Fail when any key value appears more than once, and print every duplicated row."""
    keys = _as_list(key_columns)
    duplicated = df[df.duplicated(subset=keys, keep=False)].sort_values(keys)
    if duplicated.empty:
        return
    key_count = len(duplicated.drop_duplicates(subset=keys))
    shown = duplicated.head(max_rows)
    more = len(duplicated) - len(shown)
    footer = f"\n... and {more} more duplicated row(s)" if more > 0 else ""
    pytest.fail(
        f"Duplicate keys in {name}: {key_count} key value(s) appear more than once "
        f"({len(duplicated)} rows in total)\n"
        f"{shown.to_string(index=False)}{footer}",
        pytrace=False,
    )


def fail_if_nulls(df: pd.DataFrame, columns, name: str = "target") -> None:
    """Fail when any of the given columns contains a null/empty value."""
    cols = _as_list(columns)
    null_counts = df[cols].isna().sum()
    null_counts = null_counts[null_counts > 0]
    if null_counts.empty:
        return
    summary = ", ".join(f"{col} ({int(n)})" for col, n in null_counts.items())
    pytest.fail(f"Null values in {name}: {summary}", pytrace=False)
