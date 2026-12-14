"""Reusable steps: connect to MySQL and load query results into a DataFrame.

Connection settings (host/user/password/database) come from
config/environment.yaml. Any value left out falls back to the MYSQL_* environment
variables.
"""
import os
from contextlib import contextmanager
from pathlib import Path

import mysql.connector
import pandas as pd

from shared_steps.yaml_reader import read_yaml

# <project root>/config/environment.yaml - shared connection settings for all tests
ENV_CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "environment.yaml"


@contextmanager
def get_connection(host=None, user=None, password=None, database=None):
    conn = mysql.connector.connect(
        host=host or os.getenv("MYSQL_HOST", "localhost"),
        user=user or os.getenv("MYSQL_USER", "root"),
        password=password or os.getenv("MYSQL_PASSWORD", ""),
        database=database or os.getenv("MYSQL_DATABASE", "employees"),
    )
    try:
        yield conn
    finally:
        conn.close()


def read_query(query: str, **connection_args) -> pd.DataFrame:
    """Run a SELECT and return the result as a DataFrame."""
    with get_connection(**connection_args) as conn:
        return pd.read_sql(query, conn)


def get_df_db_value(file_path, env_name: str, query_key: str, columns_key: str) -> pd.DataFrame:
    """Load the target DataFrame using settings from <file_path>/data.yaml.

    env_name:    key under `environments` in config/environment.yaml
    query_key:   key under `queries` (the SQL to run)
    columns_key: key under `columns` (columns to keep, in order)
    """
    data = read_yaml(Path(file_path) / "data.yaml")
    environments = read_yaml(ENV_CONFIG_PATH).get("environments", {})

    try:
        env_settings = environments[env_name]
    except KeyError:
        known = ", ".join(environments)
        raise ValueError(
            f"Unknown environment '{env_name}'. Defined in {ENV_CONFIG_PATH.name}: {known}"
        ) from None

    query = data["queries"][query_key]
    columns = data["columns"][columns_key]

    df = read_query(query, **env_settings)
    return df[columns]
