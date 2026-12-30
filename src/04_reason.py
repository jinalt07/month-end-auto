## 1. Sales & Cost
# has cost really increased? 
#===========================================

import duckdb
import pandas as pd

accounts = pd.read_csv("data/chart_of_accounts.csv")
db = duckdb.connect("data/close.duckdb")

acc = accounts[accounts["account_name"].str.contains("products sold", case=False)]
print(acc[["account_number", "account_name"]])

result = db.execute("""
SELECT v1.period, v1.difference AS sales_gap, v2.difference AS cost_gap,
round(100* v2.budget/ v1.budget, 1) AS planned_cost_pct,
round(100* v2.actual / v1.actual, 1) AS actual_cost_pct
FROM variance AS v1
JOIN variance AS v2
ON v1.period = v2.period
WHERE v1.account = 4000 AND v2.account = 5000
ORDER BY v1.period
""").df()

print(result.to_string())

# Finding: goods cost about 68% of sales in every month.
# So cost went up or down mainly because sales did, not because goods got pricier.
# The ledger does not show why customers bought more or less.

## 2. Frieght Out - Oct 2026
# which delivery company caused the increment?
#=================================================

result = db.execute("""
SELECT v.vendor_name, g.description, count(*) AS bills, round(sum(g.debit),2) AS total
FROM raw_gl_lines AS g
JOIN raw_vendors AS v
ON g.party_id = v.vendor_id
WHERE period = '2026-10' AND g.account = 5200
GROUP BY v.vendor_name, g.description
ORDER BY total DESC
""").df()

print(result.to_string())

# Finding: 4 rush delivery bills from Galloway-Wyatt cost $123,000.
# They explain almost all of the $125,085 gap. Normal delivery was close to plan.
# To ask Operations: why was rush delivery needed, and who approved it?

## 3. Bonus -Dec 2026
# are they recurring for every year?
#===========================================

acc = accounts[accounts["account_name"].str.contains("bonus", case=False)]
print(acc[["account_number", "account_name"]])

result = db.execute("""
SELECT g.period, g.department, d.department_name, g.description, sum(g.debit) AS bonus
FROM raw_gl_lines AS g
JOIN raw_departments AS d
ON g.department = d.department_id
WHERE account = 6020
GROUP BY g.period, g.department, d.department_name, g.description
ORDER BY g.period, g.department
""").df()

print(result)

# Finding: the company paid a $250,000 annual bonus in December 2026.
# Sales got $110,000, Operations $90,000 and General & Administrative $50,000.
# Is it recurring? There was no bonus in 2025, so not so far.
# It was not in the budget, which is why it shows as a big gap.
# To ask: who approved it, and will it be paid every year?

## 4. Smaller Gaps
# Studying Smaller gaps
#=======================================

result = db.execute("""
SELECT v.period, v.account, c.account_name, d.department_name, v.actual, v.budget, v.difference
FROM variance AS v
JOIN raw_coa AS c
ON v.account = c.account_number
JOIN raw_departments AS d
ON v.department = d.department_id
WHERE abs(v.difference) >= 5000
AND abs(v.difference) >= 0.25 * v.budget
AND v.account NOT IN (5200, 6020)
ORDER BY v.account, v.period
""").df()

print(result.to_string())

## 5. Utilities, September and October 2026
# Why is September zero and October too high?
#===========================================

result = db.execute("""
SELECT g.period, g.posting_date, v.vendor_name, g.description, g.debit
FROM raw_gl_lines AS g
JOIN raw_vendors AS v
ON g.party_id = v.vendor_id
WHERE g.account = 6110
AND g.period BETWEEN '2026-08' AND '2026-11'
ORDER BY g.period, v.vendor_name
""").df()

print(result.to_string())

# Finding: September has no utility bills and October has 6 instead of 3.
# The 3 bills dated October 6 ($16,313) are most likely September's.
# This is a timing mistake, not overspending.
# To fix: record an estimate in September when bills arrive late (an accrual).
# To ask: check the service dates on those 3 bills.

## 6. Repairs, Advertising and Office Supplies
# Is there one odd entry behind each gap?
#===========================================

result= db.execute("""
SELECT g.period, g.account, d.department_name, g.posting_date, g.entry_date, g.source, g.description, g.debit
FROM raw_gl_lines AS g
JOIN raw_departments AS d
ON g.department = d.department_id
WHERE (g.account = 6120 AND g.period = '2026-06')
OR (g.account = 6200 AND g.period = '2026-07')
OR (g.account = 6320 AND g.period = '2026-12' AND g.department = 'D40')
ORDER BY g.account, g.debit DESC
""").df()

print(result.to_string())
db.close()
