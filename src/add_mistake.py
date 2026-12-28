import pandas as pd

gl = pd.read_csv("data/gl_journal_lines.csv", keep_default_na=False)
vendors = pd.read_csv("data/vendors.csv")

# The date each entry was typed in. Normally the same as the posting date.
gl["entry_date"] = gl["posting_date"]

next_number = int(gl["journal_id"].str[1:].astype(int).max()) + 1
new_lines = []
answers = []


def add_journal(posting_date, entry_date, source, party, description, entries):
    """Add one new journal. Each entry is (account, department, debit, credit)."""
    global next_number
    journal_id = f"J{next_number:06d}"
    next_number += 1
    for number, (account, department, debit, credit) in enumerate(entries, start=1):
        new_lines.append({
            "journal_id": journal_id, "line_id": number,
            "posting_date": posting_date, "period": posting_date[:7],
            "account": account, "department": department, "party_id": party,
            "description": description, "debit": debit, "credit": credit,
            "source": source, "entry_date": entry_date,
        })
    return journal_id


def record_answer(mistake, period, account, amount, journal_ids):
    answers.append({
        "mistake": mistake, "period": period, "account": account,
        "amount": round(amount, 2), "journal_ids": " ".join(journal_ids),
    })


def find_bills(period, account):
    return gl[(gl["period"] == period) & (gl["account"] == account)
              & (gl["source"] == "AP") & (gl["debit"] > 0)]


# 1. The same consulting or legal bill entered twice
bill = find_bills("2026-08", 6500).iloc[0]
new_id = add_journal("2026-08-28", "2026-08-28", "AP", bill["party_id"], bill["description"],
                     [(6500, "D40", bill["debit"], 0), (2000, "", 0, bill["debit"])])
record_answer("Duplicate vendor bill", "2026-08", 6500, bill["debit"],
              [bill["journal_id"], new_id])

# 2. September utilities recorded in October by mistake
bills = find_bills("2026-09", 6110)
for _, late in bills.iterrows():
    is_bill = gl["journal_id"] == late["journal_id"]
    gl.loc[is_bill, ["posting_date", "entry_date"]] = "2026-10-06"
    gl.loc[is_bill, "period"] = "2026-10"
    # Make sure the bill is not paid before it is recorded
    payments = gl[(gl["description"] == "Vendor payment") & (gl["account"] == 2000)
                  & (gl["party_id"] == late["party_id"]) & (gl["debit"] == late["debit"])]
    early = payments.loc[payments["posting_date"] < "2026-10-06", "journal_id"]
    is_early = gl["journal_id"].isin(early)
    gl.loc[is_early, ["posting_date", "entry_date"]] = "2026-10-20"
    gl.loc[is_early, "period"] = "2026-10"
record_answer("Missed utilities accrual", "2026-09", 6110, bills["debit"].sum(),
              bills["journal_id"])

# 3. The largest July advertising bill charged to the wrong department
bills = find_bills("2026-07", 6200)
bill = bills.loc[bills["debit"].idxmax()]
is_line = (gl["journal_id"] == bill["journal_id"]) & (gl["account"] == 6200)
gl.loc[is_line, "department"] = "D40"
record_answer("Wrong department", "2026-07", 6200, bill["debit"], [bill["journal_id"]])

# 4. A one-off annual bonus
new_id = add_journal("2026-12-18", "2026-12-18", "Payroll", "", "Annual bonus", [
    (6020, "D10", 110000, 0), (6020, "D20", 90000, 0),
    (6020, "D40", 50000, 0), (1000, "", 0, 250000),
])
record_answer("One-off annual bonus", "2026-12", 6020, 250000, [new_id])

# 5. A jump in freight costs, all from one carrier
carrier = vendors.loc[vendors["category"] == "Freight", "vendor_id"].iloc[0]
ids = []
for day, amount in [("08", 31500), ("14", 27800), ("21", 34200), ("27", 29500)]:
    date = f"2026-10-{day}"
    ids.append(add_journal(date, date, "AP", carrier, "Expedited freight bill",
                           [(5200, "D20", amount, 0), (2000, "", 0, amount)]))
record_answer("Freight cost spike", "2026-10", 5200, 123000, ids)

# 6. A manual journal that does not balance (5,400 typed as 4,500)
new_id = add_journal("2026-12-22", "2026-12-22", "Manual", "", "Office supplies accrual",
                     [(6320, "D40", 5400, 0), (2100, "", 0, 4500)])
record_answer("Unbalanced journal", "2026-12", 6320, 900, [new_id])

# 7. An entry typed in December but posted back to June, which was closed
new_id = add_journal("2026-06-30", "2026-12-15", "Manual", "", "Late repairs adjustment",
                     [(6120, "D20", 7800, 0), (2100, "", 0, 7800)])
record_answer("Posting to closed period", "2026-06", 6120, 7800, [new_id])

export = pd.concat([gl, pd.DataFrame(new_lines)], ignore_index=True)
export.to_csv("data/gl_export.csv", index=False)
pd.DataFrame(answers).to_csv("data/answer_key.csv", index=False)

# Close calendar: each month closes 5 business days after it ends
calendar = pd.DataFrame({"period": pd.period_range("2025-01", "2026-12", freq="M")})
month_end = calendar["period"].dt.end_time.dt.normalize()
calendar["close_date"] = (month_end + pd.offsets.BusinessDay(5)).dt.date
calendar["status"] = "Closed"
calendar.loc[calendar.index[-1], "status"] = "Open"
calendar.to_csv("data/close_calendar.csv", index=False)

difference = export["debit"].sum() - export["credit"].sum()
print("Ledger lines:", len(export))
print("Mistakes planted:", len(answers))
print(f"Debits minus credits: {difference:,.2f}")
print(pd.DataFrame(answers)[["mistake", "period", "account", "amount"]].to_string(index=False))