-- Create database if it does not already exist
CREATE DATABASE IF NOT EXISTS employees;

-- 1. Source table: holds raw integer status codes (0 = Inactive, 1 = Active)
CREATE TABLE IF NOT EXISTS employees.departments_source_table (
    dept_no VARCHAR(10) NOT NULL,
    dept_name VARCHAR(50) NOT NULL,
    status INT(1) NOT NULL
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

-- 2. Target table: no primary key so ETL test scenarios can include duplicate keys
CREATE TABLE IF NOT EXISTS employees.departments_target_table (
    dept_no VARCHAR(10) NOT NULL,
    dept_name VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL
);

-- Seed data intentionally includes a duplicate d007 row and omits d008 for comparison testing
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