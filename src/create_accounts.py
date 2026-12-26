import pandas as pd

# Each line: account number, name, type, normal balance
accounts = [
    # Assets: what the company owns
    (1000, "Cash", "Asset", "Debit"),
    (1100, "Accounts Receivable", "Asset", "Debit"),
    (1150, "Allowance for Doubtful Accounts", "Asset", "Credit"),
    (1200, "Inventory", "Asset", "Debit"),
    (1300, "Prepaid Insurance", "Asset", "Debit"),
    (1310, "Prepaid Software", "Asset", "Debit"),
    (1500, "Warehouse Equipment", "Asset", "Debit"),
    (1510, "Vehicles", "Asset", "Debit"),
    (1520, "Office Equipment", "Asset", "Debit"),
    (1600, "Accumulated Depreciation", "Asset", "Credit"),
    # Liabilities: what the company owes
    (2000, "Accounts Payable", "Liability", "Credit"),
    (2100, "Accrued Expenses", "Liability", "Credit"),
    (2110, "Accrued Payroll", "Liability", "Credit"),
    (2200, "Payroll Taxes Payable", "Liability", "Credit"),
    (2210, "Sales Tax Payable", "Liability", "Credit"),
    (2300, "Income Tax Payable", "Liability", "Credit"),
    (2500, "Bank Loan", "Liability", "Credit"),
    # Equity: the owners' share
    (3000, "Common Stock", "Equity", "Credit"),
    (3100, "Retained Earnings", "Equity", "Credit"),
    # Revenue: money earned from sales
    (4000, "Product Sales", "Revenue", "Credit"),
    (4100, "Service Revenue", "Revenue", "Credit"),
    (4200, "Freight Revenue", "Revenue", "Credit"),
    (4900, "Sales Returns and Discounts", "Revenue", "Debit"),
    # COGS: direct cost of the goods sold
    (5000, "Cost of Products Sold", "COGS", "Debit"),
    (5100, "Freight In", "COGS", "Debit"),
    (5200, "Freight Out", "COGS", "Debit"),
    (5300, "Packaging Supplies", "COGS", "Debit"),
    (5400, "Inventory Adjustments", "COGS", "Debit"),
    # Opex: cost of running the business
    (6000, "Salaries and Wages", "Opex", "Debit"),
    (6010, "Overtime", "Opex", "Debit"),
    (6020, "Bonuses", "Opex", "Debit"),
    (6030, "Sales Commissions", "Opex", "Debit"),
    (6040, "Payroll Taxes", "Opex", "Debit"),
    (6050, "Employee Benefits", "Opex", "Debit"),
    (6100, "Rent", "Opex", "Debit"),
    (6110, "Utilities", "Opex", "Debit"),
    (6120, "Repairs and Maintenance", "Opex", "Debit"),
    (6130, "Property Insurance", "Opex", "Debit"),
    (6200, "Advertising", "Opex", "Debit"),
    (6210, "Trade Shows", "Opex", "Debit"),
    (6300, "Software Subscriptions", "Opex", "Debit"),
    (6310, "Telephone and Internet", "Opex", "Debit"),
    (6320, "Office Supplies", "Opex", "Debit"),
    (6400, "Travel", "Opex", "Debit"),
    (6410, "Meals and Entertainment", "Opex", "Debit"),
    (6500, "Legal and Accounting Fees", "Opex", "Debit"),
    (6510, "Consulting Fees", "Opex", "Debit"),
    (6600, "Vehicle Fuel", "Opex", "Debit"),
    (6700, "Training", "Opex", "Debit"),
    (6800, "Bank Fees", "Opex", "Debit"),
    (6900, "Bad Debt Expense", "Opex", "Debit"),
    (7000, "Depreciation Expense", "Opex", "Debit"),
    (7100, "Interest Expense", "Opex", "Debit"),
    (7200, "Income Tax Expense", "Opex", "Debit"),
]

columns = ["account_number", "account_name", "account_type", "normal_balance"]
coa = pd.DataFrame(accounts, columns=columns)

# Stop if the same account number was used twice
assert coa["account_number"].is_unique, "Duplicate account number found"

coa.to_csv("data/chart_of_accounts.csv", index=False)

print("Accounts created:", len(coa))
print(coa["account_type"].value_counts(sort=False).to_string())