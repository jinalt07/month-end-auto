import numpy as np
import pandas as pd

rng = np.random.default_rng(7)

gl = pd.read_csv("data/gl_journal_lines.csv")
coa = pd.read_csv("data/chart_of_accounts.csv")

# Budgets cover revenue and costs only (accounts 4000 and above)
pnl = gl[gl["account"] >= 4000].copy()
pnl["amount"] = pnl["debit"] - pnl["credit"]
is_revenue = pnl["account"] < 5000
pnl.loc[is_revenue, "amount"] *= -1  # Show revenue as a positive number

# Total for 2025, by account and department
actual_2025 = (
    pnl[pnl["period"].str.startswith("2025")]
    .groupby(["account", "department"])["amount"].sum()
)

# These accounts rise and fall with sales. All others are spread evenly.
season = [0.88, 0.90, 1.00, 1.04, 1.08, 1.06, 0.98, 0.97, 1.04, 1.08, 1.02, 0.95]
sales_driven = [4000, 5000, 5200, 5300, 6030, 6600]

rows = []
for (account, department), total in actual_2025.items():
    # 2025: no earlier year exists, so use 2025 with a small planning error
    plan_2025 = total * rng.normal(1, 0.04)
    # 2026: last year's actuals plus expected growth
    growth = 1.05 if account in sales_driven else 1.03
    plan_2026 = total * growth

    for year, plan in [(2025, plan_2025), (2026, plan_2026)]:
        for month in range(1, 13):
            share = 1 / 12
            if account in sales_driven:
                share = season[month - 1] / sum(season)
            rows.append({
                "fiscal_year": year,
                "period": f"{year}-{month:02d}",
                "account": account,
                "department": department,
                "budget_amount": round(plan * share, -2),  # Nearest $100
                "budget_version": "V1",
            })

budget = pd.DataFrame(rows)

# Checks: known accounts only, and one budget per account, department and month
assert budget["account"].isin(coa["account_number"]).all(), "Unknown account"
assert not budget.duplicated(["period", "account", "department"]).any(), "Duplicate budget"

budget.to_csv("data/budget.csv", index=False)

print("Budget rows:", len(budget))
for year in (2025, 2026):
    budget_sales = budget.loc[
        (budget["fiscal_year"] == year) & (budget["account"] == 4000), "budget_amount"
    ].sum()
    actual_sales = pnl.loc[
        pnl["period"].str.startswith(str(year)) & (pnl["account"] == 4000), "amount"
    ].sum()
    print(f"{year} sales: budget {budget_sales:,.0f} | actual {actual_sales:,.0f}")