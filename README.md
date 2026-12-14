# ETL Source-to-Target Validation (Python, pandas, PyTest)

Automated checks that compare a **source CSV file** and **source database table** against a
**target MySQL table**, report the differences in HTML, and run basic data-quality checks
(row counts, duplicate keys, nulls). Built with [pandas](https://pandas.pydata.org/),
[datacompy](https://capitalone.github.io/datacompy/), and [pytest](https://docs.pytest.org/).

```
data.yaml ──> input_data_dict() ──┐
CSV (rename + value maps) ────────┼─> DATACONVERSIONOBJ ─> df_report/<test_file_name>.html
MySQL (query from data.yaml) ─────┘
```

## What the demo shows

The seed data contains deliberate defects, so you can see the tests catch them:

| Defect in `departments_target_table`  | Caught by                                                  |
|---------------------------------------|------------------------------------------------------------|
| `d001` status is `Unknown` (source is Active) | `test_phase2_source_to_target`                      |
| `d002` and `d004` names differ from the source | `test_phase2_source_to_target`                     |
| `d007` loaded twice (duplicate key)   | `test_no_duplicate_keys_in_target`, `test_phase2_source_to_target` |
| `d008` missing from the target        | `test_phase2_source_to_target`                             |

Row counts are 9 vs 9, so `test_row_count_source_vs_target` passes even though the data is wrong.
That is the point of comparing values and keys, not just counts.

## Expected results (with the demo seed data)

| Test                                   | Expected | Why                                                  |
|----------------------------------------|----------|------------------------------------------------------|
| `test_etl_department`                  | Pass     | CSV matches `departments_simple_target`              |
| `test_phase1_csv_to_source_table`      | Pass     | CSV matches `departments_source_table`               |
| `test_phase2_source_to_target`         | **Fail** | name, status, duplicate, and missing-row defects     |
| `test_row_count_source_vs_target`      | Pass     | 9 rows on both sides                                 |
| `test_no_duplicate_keys_in_target`     | **Fail** | `d007` appears twice                                 |
| `test_no_nulls_in_key_columns`         | Pass     | no nulls in `dept_no` / `dept_name`                  |

## Project structure

```
├── conftest.py                 # --env option, env_name + converter fixtures, pytest report naming
├── config/
│   └── environment.example.yaml  # copy to environment.yaml (git-ignored) and fill in
├── sql/
│   └── setup_departments_tables.sql  # creates and seeds the demo tables
├── pytest.ini
├── requirements.txt
├── shared_steps/               # reusable steps shared across tests
│   ├── csv_reader.py           #   read CSV, rename columns, map coded values
│   ├── db_connection.py        #   MySQL connection, run query, return DataFrame
│   ├── df_compare.py           #   datacompy comparison + HTML report + fail summary
│   ├── dq_checks.py            #   row count, duplicate key, and null checks
│   ├── input_data.py           #   input_data_dict(data)
│   └── yaml_reader.py          #   read_yaml(path) -> dict
├── df_report/                  # datacompy comparison reports (generated)
├── test_report/                # pytest HTML reports (generated)
└── tests/
    ├── ETL_Department/                      # CSV -> target table
    └── ETL_Department_E2E/                  # CSV -> source table -> target table, plus data-quality checks
```

## Setup

You need Python 3.10+ and a MySQL server you can write to.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create the demo tables (this recreates only the `departments_*` demo tables):

```bash
mysql -u <user> -p < sql/setup_departments_tables.sql
```

## Configuration

Copy `config/environment.example.yaml` to `config/environment.yaml` and set the host, user,
and password for each environment. The real file is git-ignored so passwords are not pushed.
A value left out of the YAML falls back to an environment variable (`MYSQL_HOST`, `MYSQL_USER`,
`MYSQL_PASSWORD`, `MYSQL_DATABASE`).

Select an environment with `--env <name>` (default `dev`).

Each test folder has a `data.yaml` with everything specific to that test:

| Section                 | Purpose                                                        |
|-------------------------|----------------------------------------------------------------|
| `source_file_parameter` | CSV name, target table, join column, column renames, value maps |
| `queries`               | SQL queries, looked up by key                                  |
| `columns`               | Column lists (kept in this order), looked up by key            |

## Running the tests

Run from the project root:

```bash
pytest -v                      # default environment: dev
pytest -v --env qa             # use the `qa` entry in config/environment.yaml
TEST_ENV=qa pytest -v          # same, via environment variable
pytest tests/ETL_Department -v
```

## Output (reports)

Both report folders are created automatically on the first run.

| Folder         | Made by       | Contains                                                                 |
|----------------|---------------|--------------------------------------------------------------------------|
| `df_report/`   | datacompy     | one report per comparison: row/column summary, rows only in each dataset, columns with unequal values, sample rows |
| `test_report/` | pytest-html   | one report per test run: every test passed/failed, with its failure message |

`df_report/` files are named after the test file (for example `test_department_e2e_phase2.html`),
and a report is written even when the comparison fails. `test_report/` files are named after
what you ran (a test file, a test folder, or `pytest_report.html` for everything).

A failed comparison prints a short summary in the console: rows only in the source, rows only in
the target, columns with unequal values, and the path of the datacompy report. Duplicate keys are
reported by `test_no_duplicate_keys_in_target`.

## How a comparison test works

1. The `data` fixture loads `data.yaml` into a dictionary.
2. `input_data_dict(data)` pulls out the values the test needs.
3. `CSVREADER.source_csv_creation_rename_column_name(...)` reads the CSV, renames columns, and maps `status` 1/0 to Active/Inactive.
4. `get_df_db_value(...)` runs the query for the chosen environment and returns the listed columns.
5. `converter.compare_and_report_creation(...)` compares on the join column and writes the report to `df_report/`.
6. `converter.fail_if_mismatch(...)` fails the test with a short summary if the data differs.

## Adding a new test

1. Create `tests/ETL_<name>/` with a `data.yaml`, the source CSV, and a `conftest.py` containing the same `data` fixture.
2. Write a test class that reuses `shared_steps/` and takes the `converter` fixture. Give the test file a unique name (for example `test_employee_e2e.py`), since the reports are named after it.
3. Add its `queries` and `columns` entries to its `data.yaml`.

## Troubleshooting

- **`ModuleNotFoundError: shared_steps`**: run `pytest` from the project root.
- **`Access denied for user`**: check the user and password for that environment in `config/environment.yaml`.
- **`Unknown environment`**: the `--env` value must match a key under `environments` in `config/environment.yaml`.
- **`FileNotFoundError` for `environment.yaml`**: copy `config/environment.example.yaml` to `config/environment.yaml`.
- **No `test_report/` folder**: run `pip install pytest-html`, and keep `conftest.py` and `pytest.ini` in the project root.
- **`'PandasCompare'` missing**: run `pip install -U "datacompy>=1.3.0"`.
