## 1. Checking Balance
##================================

import duckdb
db=duckdb.connect("data/close.duckdb")

result = db.execute("""
SELECT journal_id, sum(debit) AS debits, sum(credit) AS credits,
round(sum(debit)- sum(credit),2) AS difference
FROM raw_gl_lines
GROUP BY journal_id
HAVING abs(sum(debit)- sum(credit)) > 0.005 
""").df()

print(result)

## 2. Checking Late Enteries
##=================================

result = db.execute("""
SELECT g.journal_id, g.period, g.entry_date, c.close_date, g.debit
FROM raw_gl_lines AS g
JOIN raw_close_calendar AS c
ON g.period= c.period
WHERE g.entry_date > c.close_date
""").df()

print(result)

## 3. Checking Duplicate Bills
##=====================================

result = db.execute("""
SELECT party_id, account, period, debit, count(*) AS times,
min(journal_id) AS first_id, max(journal_id) AS second_id
FROM raw_gl_lines
WHERE source = 'AP' AND debit > 0 AND account !=2000
GROUP BY party_id, account, period, debit
HAVING count(*) >1
""").df()

print(result)

result = db.execute("""
SELECT journal_id, posting_date, description, debit
FROM raw_gl_lines
WHERE journal_id IN ('J015816', 'J018791') AND debit > 0
""").df()

print(result)

## 4. Checking Wrong Accounts
##==============================

result = db.execute("""
SELECT g.journal_id, g.account
FROM raw_gl_lines AS g
LEFT JOIN raw_coa AS a
ON g.account = a.account_number
WHERE a.account_number IS NULL
""").df()

print(result)

## 5. Checking Wrong Departments

result= db.execute("""
SELECT g.journal_id, g.department
FROM raw_gl_lines As g
LEFT JOIN raw_departments AS d
ON g.department = d.department_id
WHERE d.department_id IS NULL
AND g.department IS NOT NULL
""").df()

print(result)
db.close()
                    