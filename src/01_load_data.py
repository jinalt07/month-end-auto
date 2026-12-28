# ## Data Overview
# ##==========================

import pandas as pd

gl_export = pd.read_csv("data/gl_export.csv")
print(gl_export.shape)
print(gl_export.head())
print(gl_export.columns.to_list())

budget = pd.read_csv("data/budget.csv")
print(budget.shape)
print(budget.head())
print(budget.columns.to_list())

accounts = pd.read_csv("data/chart_of_accounts.csv")
print(accounts.shape)
print(accounts.head())
print(accounts.columns.to_list())

departments = pd.read_csv("data/departments.csv")
print(departments.shape)
print(departments.head())
print(departments.columns.to_list())

vendors = pd.read_csv("data/vendors.csv")
print(vendors.shape)
print(vendors.head())
print(vendors.columns.to_list())

customers = pd.read_csv("data/customers.csv")
print(customers.shape)
print(customers.head())
print(customers.columns.to_list())

calendar = pd.read_csv("data/close_calendar.csv")
print(calendar.shape)
print(calendar.head())
print(calendar.columns.to_list())


## Load Data as Database
##===============================

import csv
import duckdb

db= duckdb.connect("data/close.duckdb")

db.execute("CREATE OR REPLACE TABLE raw_coa AS SELECT * FROM 'data/chart_of_accounts.csv'")
db.execute("CREATE OR REPLACE TABLE raw_departments AS SELECT * FROM 'data/departments.csv'")
db.execute("CREATE OR REPLACE TABLE raw_vendors AS SELECT * FROM 'data/vendors.csv'")
db.execute("CREATE OR REPLACE TABLE raw_customers AS SELECT * FROM 'data/customers.csv'")
db.execute("CREATE OR REPLACE TABLE raw_gl_lines AS SELECT * FROM 'data/gl_export.csv'")
db.execute("CREATE OR REPLACE TABLE raw_budget AS SELECT * FROM 'data/budget.csv'")
db.execute("CREATE OR REPLACE TABLE raw_close_calendar AS SELECT * FROM 'data/close_calendar.csv'")

print(db.execute("SELECT count(*) FROM raw_gl_lines").fetchone()[0], "ledger rows")
db.close()




