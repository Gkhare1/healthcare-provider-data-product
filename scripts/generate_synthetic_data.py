"""Generate SYNTHETIC provider data for three source systems.

No real people, NPIs or employer data are used. NPIs are randomly generated
10-digit numbers that pass the Luhn check, the format real NPIs use.

Known data quality problems are injected on purpose so the reconciliation and
data quality checks have something to find:
  - providers missing from one system
  - terminated in HR but still active in billing
  - department mismatches between HR and credentialing
  - name formatting differences
  - duplicate billing records
  - missing or badly formatted NPIs
"""
import csv
import random
from pathlib import Path

random.seed(42)
OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)
N = 500

FIRST = ["Ava", "Liam", "Maya", "Noah", "Priya", "Ethan", "Sofia", "Arjun", "Grace", "Lucas",
         "Mei", "Omar", "Elena", "Daniel", "Aisha", "Ryan", "Nora", "Kenji", "Leah", "Mateo"]
LAST = ["Patel", "Nguyen", "Garcia", "Kim", "Johnson", "Shah", "Lopez", "Chen", "Brown", "Rivera",
        "Singh", "Martinez", "Wong", "Davis", "Khan", "Lee", "Torres", "Clark", "Ali", "Moore"]
DEPTS = {
    "Medicine": ["Internal Medicine", "Cardiology", "Nephrology"],
    "Surgery": ["General Surgery", "Orthopedic Surgery", "Urology"],
    "Pediatrics": ["Pediatrics", "Neonatology"],
    "Radiology": ["Diagnostic Radiology"],
    "Psychiatry": ["Psychiatry"],
}


def luhn_ok(npi: str) -> bool:
    digits = [int(d) for d in "80840" + npi]
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def make_npi(used: set) -> str:
    while True:
        base = str(random.choice([1, 2])) + "".join(str(random.randint(0, 9)) for _ in range(8))
        for check in range(10):
            npi = base + str(check)
            if luhn_ok(npi) and npi not in used:
                used.add(npi)
                return npi


used = set()
providers = []
for i in range(1, N + 1):
    dept = random.choice(list(DEPTS))
    providers.append({
        "id": i,
        "npi": make_npi(used),
        "first": random.choice(FIRST),
        "last": random.choice(LAST),
        "dept": dept,
        "specialty": random.choice(DEPTS[dept]),
        "hire_date": f"20{random.randint(10, 25):02d}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
    })

ids = [p["id"] for p in providers]
random.shuffle(ids)
missing_hr = set(ids[0:12])          # credentialed but not in HR
missing_billing = set(ids[12:40])    # not billing (e.g., research-only faculty)
termed_hr = set(ids[40:58])          # terminated in HR
still_billing = set(ids[40:50])      # ...10 of them still active in billing
dept_mismatch = set(ids[58:83])      # HR department differs from credentialing
name_variant = set(ids[83:123])      # name formatted differently in billing
dupes = set(ids[123:131])            # duplicate billing rows
bad_npi_hr = set(ids[131:137])       # NPI missing or malformed in HR

# 1) Credentialing system (source of truth for clinical identity)
with open(OUT / "credentialing_providers.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["cred_id", "npi", "first_name", "last_name", "specialty", "department", "credential_status"])
    for p in providers:
        w.writerow([f"CR{p['id']:05d}", p["npi"], p["first"], p["last"], p["specialty"], p["dept"], "Approved"])

# 2) HR / payroll system (source of truth for employment status and department)
with open(OUT / "hr_employees.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["employee_id", "npi", "full_name", "home_department", "employment_status", "hire_date"])
    for p in providers:
        if p["id"] in missing_hr:
            continue
        npi = p["npi"]
        if p["id"] in bad_npi_hr:
            npi = random.choice(["", npi[:-1], npi[:5] + "-" + npi[5:]])
        dept = p["dept"]
        if p["id"] in dept_mismatch:
            dept = random.choice([d for d in DEPTS if d != p["dept"]])
        status = "Terminated" if p["id"] in termed_hr else "Active"
        w.writerow([f"E{100000 + p['id']}", npi, f"{p['last']}, {p['first']}", dept, status, p["hire_date"]])

# 3) Billing system (who is generating professional charges)
with open(OUT / "billing_providers.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["billing_provider_id", "npi", "provider_name", "billing_status", "ytd_charges"])
    for p in providers:
        if p["id"] in missing_billing:
            continue
        if p["id"] in termed_hr and p["id"] not in still_billing:
            continue
        name = f"{p['first']} {p['last']}"
        if p["id"] in name_variant:
            name = random.choice([name.upper(), f"Dr. {name}", f" {p['first']}  {p['last']} "])
        row = [f"B{p['id']:06d}", p["npi"], name, "Active", round(random.uniform(50_000, 900_000), 2)]
        w.writerow(row)
        if p["id"] in dupes:
            w.writerow([f"B{p['id']:06d}X", p["npi"], name, "Active", 0.0])

print(f"Wrote synthetic data for {N} providers to {OUT}")
