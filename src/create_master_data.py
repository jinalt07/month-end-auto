import pandas as pd
from faker import Faker

# A fixed seed gives you the same made-up names every time
Faker.seed(42)
fake = Faker("en_US")

# Department ID, name, owner, cost center
departments = pd.DataFrame(
    [
        ("D10", "Sales", fake.name(), "CC100"),
        ("D20", "Operations", fake.name(), "CC200"),
        ("D30", "Marketing", fake.name(), "CC300"),
        ("D40", "General & Administrative", fake.name(), "CC400"),
    ],
    columns=["department_id", "department_name", "owner", "cost_center"],
)

# How many vendors to create, and the account each type is usually posted to
vendor_types = [
    ("Inventory Supplier", 12, 1200),
    ("Freight", 4, 5200),
    ("Packaging", 2, 5300),
    ("Landlord", 1, 6100),
    ("Utilities", 3, 6110),
    ("Repairs", 3, 6120),
    ("Advertising", 4, 6200),
    ("Software", 4, 6300),
    ("Office Supplies", 2, 6320),
    ("Professional Services", 3, 6500),
    ("Fuel", 2, 6600),
]

vendor_rows = []
for category, how_many, usual_account in vendor_types:
    for _ in range(how_many):
        vendor_id = f"V{len(vendor_rows) + 1:03d}"
        vendor_rows.append((vendor_id, fake.unique.company(), category, usual_account))

vendors = pd.DataFrame(
    vendor_rows,
    columns=["vendor_id", "vendor_name", "category", "usual_account"],
)

# 60 customers, shared evenly between three types
customer_types = ["Retailer", "Contractor", "Manufacturer"]
customer_rows = []
for i in range(60):
    customer_id = f"C{i + 1:03d}"
    customer_rows.append((customer_id, fake.unique.company(), customer_types[i % 3]))

customers = pd.DataFrame(
    customer_rows,
    columns=["customer_id", "customer_name", "category"],
)

# Check that every vendor's account exists in the chart of accounts
coa = pd.read_csv("data/chart_of_accounts.csv")
assert vendors["usual_account"].isin(coa["account_number"]).all(), "Unknown account"

departments.to_csv("data/departments.csv", index=False)
vendors.to_csv("data/vendors.csv", index=False)
customers.to_csv("data/customers.csv", index=False)

print("Departments:", len(departments))
print("Vendors:", len(vendors))
print("Customers:", len(customers))
print(vendors.head().to_string(index=False))