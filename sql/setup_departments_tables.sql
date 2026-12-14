-- Demo data for the department ETL tests. Safe to re-run: it recreates only the demo tables below.

CREATE DATABASE IF NOT EXISTS employees;

-- 1. Simple target table (used by tests/ETL_Department): matches source_file_departments.csv
DROP TABLE IF EXISTS employees.departments_simple_target;
CREATE TABLE employees.departments_simple_target (
    dept_no VARCHAR(10) NOT NULL,
    dept_name VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL
);

INSERT INTO employees.departments_simple_target (dept_no, dept_name, status) VALUES
    ('d001', 'Marketing', 'Active'),
    ('d002', 'Finance', 'Active'),
    ('d003', 'Human Resources', 'Inactive');

-- 2. Source table (used by tests/ETL_Department_E2E): raw integer status codes (0 = Inactive, 1 = Active)
DROP TABLE IF EXISTS employees.departments_source_table;
CREATE TABLE employees.departments_source_table (
    dept_no VARCHAR(10) NOT NULL,
    dept_name VARCHAR(50) NOT NULL,
    status INT NOT NULL
);

INSERT INTO employees.departments_source_table (dept_no, dept_name, status) VALUES
    ('d001', 'Marketing', 1),
    ('d002', 'Finance1', 0),
    ('d003', 'Human Resources', 0),
    ('d004', 'Production1', 1),
    ('d005', 'Development', 1),
    ('d006', 'Quality Management', 0),
    ('d007', 'Sales', 1),
    ('d008', 'Research', 1),
    ('d009', 'Customer Service', 1);

-- 3. Target table (used by tests/ETL_Department_E2E): no primary key, so duplicate keys can be loaded.
-- The seed data contains deliberate defects for the tests to find:
--   d001 status is 'Unknown' (source is 1 = Active)
--   d002 dept_name is 'Finance' (source is 'Finance1')
--   d004 dept_name is 'Production' (source is 'Production1')
--   d007 appears twice (duplicate key)
--   d008 is missing (row dropped)
DROP TABLE IF EXISTS employees.departments_target_table;
CREATE TABLE employees.departments_target_table (
    dept_no VARCHAR(10) NOT NULL,
    dept_name VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL
);

INSERT INTO employees.departments_target_table (dept_no, dept_name, status) VALUES
    ('d001', 'Marketing', 'Unknown'),
    ('d002', 'Finance', 'Inactive'),
    ('d003', 'Human Resources', 'Inactive'),
    ('d004', 'Production', 'Active'),
    ('d005', 'Development', 'Active'),
    ('d006', 'Quality Management', 'Inactive'),
    ('d007', 'Sales', 'Active'),
    ('d009', 'Customer Service', 'Active'),
    ('d007', 'Sales', 'Active');
