import numpy as np
import pandas as pd

MONTHS = 24  # Start with 1 month. We'll change this to 24 later.

rng = np.random.default_rng(42)  # Fixed seed: same data every time
periods = pd.period_range("2025-01", periods=MONTHS, freq="M")
last_day = periods[-1].end_time.normalize()

vendors = pd.read_csv("data/vendors.csv")
customers = pd.read_csv("data/customers.csv")
lines = []
journal_count = 0


def add_journal(date, source, party, description, entries):
    """Add one transaction. Each entry is (account, department, debit, credit)."""
    global journal_count
    if date > last_day:
        return  # Payment falls after the months we are creating
    journal_count += 1
    for number, (account, department, debit, credit) in enumerate(entries, start=1):
        lines.append({
            "journal_id": f"J{journal_count:06d}",
            "line_id": number,
            "posting_date": date.date(),
            "period": date.strftime("%Y-%m"),
            "account": account,
            "department": department,
            "party_id": party,
            "description": description,
            "debit": round(debit, 2),
            "credit": round(credit, 2),
            "source": source,
        })


def random_day(period):
    return period.start_time + pd.Timedelta(days=int(rng.integers(0, period.days_in_month)))


def days_later(date):
    return date + pd.Timedelta(days=int(rng.integers(15, 45)))


def add_bill(period, vendor, account, department, amount):
    """Record a vendor bill, then the payment a few weeks later."""
    amount = round(amount, 2)
    date = random_day(period)
    add_journal(date, "AP", vendor.vendor_id, f"{vendor.category} bill",
                [(account, department, amount, 0), (2000, "", 0, amount)])
    add_journal(days_later(date), "AP", vendor.vendor_id, "Vendor payment",
                [(2000, "", amount, 0), (1000, "", 0, amount)])


# Sales are lower in winter and higher in spring and autumn
season = [0.88, 0.90, 1.00, 1.04, 1.08, 1.06, 0.98, 0.97, 1.04, 1.08, 1.02, 0.95]

# Vendor type: bills per month, average amount, department ("ANY" = random)
bill_plan = {
    "Freight": (30, 6500, "D20"),
    "Packaging": (6, 5000, "D20"),
    "Landlord": (1, 85000, "D20"),
    "Utilities": (3, 6000, "D20"),
    "Repairs": (5, 2500, "D20"),
    "Advertising": (8, 5000, "D30"),
    "Software": (8, 3000, "ANY"),
    "Office Supplies": (10, 400, "ANY"),
    "Professional Services": (3, 9000, "D40"),
    "Fuel": (10, 1500, "D20"),
}
monthly_salaries = {"D10": 230000, "D20": 330000, "D30": 80000, "D40": 160000}

# Opening balances: what the company had on day one
add_journal(periods[0].start_time, "Manual", "", "Opening balances", [
    (1000, "", 4000000, 0), (1200, "", 7000000, 0), (1500, "", 2000000, 0),
    (1510, "", 1200000, 0), (1520, "", 300000, 0), (1600, "", 0, 1100000),
    (2500, "", 0, 3000000), (3000, "", 0, 2000000), (3100, "", 0, 8400000),
])

for i, period in enumerate(periods):
    activity = season[period.month - 1] * (1 + 0.004 * i)  # Season plus growth
    month_sales = 0
    month_cogs = 0

    # 1. Sales invoices, and the customer payments that follow
    for _ in range(int(260 * activity)):
        customer = customers.iloc[int(rng.integers(len(customers)))]
        date = random_day(period)
        sale = round(19000 * rng.lognormal(-0.125, 0.5), 2)
        cost = round(sale * rng.normal(0.68, 0.02), 2)
        month_sales += sale
        month_cogs += cost
        add_journal(date, "AR", customer.customer_id, "Customer invoice", [
            (1100, "", sale, 0), (4000, "D10", 0, sale),
            (5000, "D20", cost, 0), (1200, "", 0, cost),
        ])
        add_journal(days_later(date), "AR", customer.customer_id, "Customer payment",
                    [(1000, "", sale, 0), (1100, "", 0, sale)])

    # 2. Inventory purchases to replace the goods sold
    suppliers = vendors[vendors["category"] == "Inventory Supplier"]
    for _ in range(40):
        vendor = suppliers.iloc[int(rng.integers(len(suppliers)))]
        add_bill(period, vendor, 1200, "", month_cogs / 40 * rng.normal(1, 0.15))

    # 3. Everyday vendor bills
    for category, (count, average, department) in bill_plan.items():
        group = vendors[vendors["category"] == category]
        for n in range(count):
            vendor = group.iloc[n % len(group)]
            amount = average
            if category != "Landlord":  # Rent is the same every month
                amount = average * rng.normal(1, 0.10)
            if category in ("Freight", "Packaging", "Fuel"):  # Move with sales
                amount = amount * activity
            dept = department
            if department == "ANY":
                dept = str(rng.choice(["D10", "D20", "D30", "D40"]))
            add_bill(period, vendor, vendor.usual_account, dept, amount)

    # 4. Month-end entries: payroll, commissions, depreciation, interest, bank fees
    month_end = period.end_time.normalize()
    for dept, base in monthly_salaries.items():
        salary = round(base * (1 + 0.0025 * i) * rng.normal(1, 0.01), 2)
        taxes = round(salary * 0.08, 2)
        benefits = round(salary * 0.12, 2)
        add_journal(month_end, "Payroll", "", "Monthly payroll", [
            (6000, dept, salary, 0), (6040, dept, taxes, 0), (6050, dept, benefits, 0),
            (1000, "", 0, salary + taxes + benefits),
        ])
    commission = round(month_sales * 0.01, 2)
    add_journal(month_end, "Payroll", "", "Sales commissions",
                [(6030, "D10", commission, 0), (1000, "", 0, commission)])
    add_journal(month_end, "Manual", "", "Monthly depreciation",
                [(7000, "D40", 35000, 0), (1600, "", 0, 35000)])
    add_journal(month_end, "Manual", "", "Loan interest",
                [(7100, "D40", 15000, 0), (1000, "", 0, 15000)])
    add_journal(month_end, "Manual", "", "Bank fees",
                [(6800, "D40", 1200, 0), (1000, "", 0, 1200)])

gl = pd.DataFrame(lines)

# Check that debits equal credits in every journal
totals = gl.groupby("journal_id")[["debit", "credit"]].sum()
unbalanced = (totals["debit"] - totals["credit"]).abs() > 0.005
assert not unbalanced.any(), "Some journals do not balance"

gl.to_csv("data/gl_journal_lines.csv", index=False)

sales = gl.loc[gl["account"] == 4000, "credit"].sum()
print("Months:", MONTHS)
print("Ledger lines:", len(gl))
print("Journals:", gl["journal_id"].nunique())
print(f"Total debits:  {gl['debit'].sum():,.2f}")
print(f"Total credits: {gl['credit'].sum():,.2f}")
print(f"Product sales: {sales:,.2f}")
