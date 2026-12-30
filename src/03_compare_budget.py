## 1. Actuals per Month
import pandas as pd
import duckdb

db = duckdb.connect("data/close.duckdb")
accounts = pd.read_csv("data/chart_of_accounts.csv")
acc = accounts[accounts["account_name"].str.contains("product sales", case=False)]
print(acc[["account_number", "account_name"]])

db.execute("""
CREATE OR REPLACE TABLE actuals AS
SELECT g.period, g.account, c.account_name, c.account_type, g.department,
round(sum(CASE WHEN c.account_type = 'Revenue' THEN g.credit- g.debit
ELSE g.debit - g.credit END),2) AS actual
FROM raw_gl_lines AS g
JOIN raw_coa AS c
ON g.account = c.account_number
WHERE g.account >=  4000
GROUP BY g.period, g.account, c.account_name, c.account_type, g.department
""")

result = db.execute("""
SELECT period, account_name, department, actual
FROM actuals
WHERE period = '2026-10' AND account = 4000
""").df()

print(result)


## 2. Budget Vs Actual

acc = accounts[accounts["account_name"].str.contains("freight out|utilities", case=False)]
print(acc[["account_number", "account_name"]])


db.execute("""
CREATE OR REPLACE TABLE variance AS
SELECT period, account, department, coalesce (a.actual,0) AS actual, coalesce(b.budget_amount, 0) AS budget,
round(coalesce(a.actual,0) - coalesce(b.budget_amount,0),2) AS difference
FROM actuals AS a
FULL JOIN raw_budget AS b
USING (period, account, department)
""")

result = db.execute("""
SELECT * FROM variance
WHERE period = '2026-10' AND account IN (4000, 5200, 6110)
ORDER BY account
""").df()

print(result)

## 3. Large Gaps in Budget vs Actual

result = db.execute("""
SELECT v.period, c.account_name, v.department, v.actual, v.budget, v.difference,
CASE WHEN c.account_type = 'Revenue' AND v.difference >0 THEN 'Good'
WHEN c.account_type != 'Revenue' AND v.difference < 0 THEN 'Good'
ELSE 'Bad' END AS result
FROM variance AS v
JOIN raw_coa AS c
ON v.account = c.account_number
WHERE abs(v.difference) >= 100000
OR (abs(v.difference) >= 25000 AND abs(v.difference) >= 0.10*abs(v.budget))
ORDER BY v.period, abs(v.difference) DESC
""").df()

print(result.to_string())

db.close()