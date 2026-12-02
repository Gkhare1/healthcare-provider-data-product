"""Run the provider data pipeline end to end with SQLite (no install needed).

    python scripts/generate_synthetic_data.py
    python scripts/run_pipeline.py

Outputs go to results/: CSV extracts plus summary.md.
"""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, SQL, RESULTS = ROOT / "data", ROOT / "sql", ROOT / "results"
RESULTS.mkdir(exist_ok=True)

con = sqlite3.connect(":memory:")

# Load raw CSVs as text, exactly as received
for name in ["credentialing_providers", "hr_employees", "billing_providers"]:
    with open(DATA / f"{name}.csv", newline="") as f:
        rows = list(csv.reader(f))
    cols = ", ".join(f'"{c}" TEXT' for c in rows[0])
    con.execute(f"CREATE TABLE raw_{name} ({cols})")
    con.executemany(f"INSERT INTO raw_{name} VALUES ({', '.join('?' * len(rows[0]))})", rows[1:])

for sql_file in sorted(SQL.glob("*.sql")):
    con.executescript(sql_file.read_text())
    print(f"ran {sql_file.name}")


def export(table: str):
    cur = con.execute(f"SELECT * FROM {table}")
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    with open(RESULTS / f"{table}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)
    return cols, rows


def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(f"{v:,.0f}" if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(out)


export("provider_master")
export("reconciliation_exceptions")
dq_cols, dq_rows = export("dq_results")
rs_cols, rs_rows = export("reconciliation_summary")

dq_rows = [(*r, f"{100 * (1 - r[3] / r[4]):.1f}%") for r in dq_rows]
providers = con.execute("SELECT COUNT(*) FROM provider_master").fetchone()[0]
flagged = con.execute("SELECT COUNT(DISTINCT npi) FROM reconciliation_exceptions").fetchone()[0]
critical = con.execute(
    "SELECT COUNT(*), ROUND(SUM(ytd_charges),0) FROM reconciliation_exceptions WHERE severity='Critical'"
).fetchone()

summary = f"""# Pipeline results

- Providers in master: **{providers}**
- Providers with at least one exception: **{flagged}** ({100 * flagged / providers:.1f}%)
- Critical exceptions (terminated but billing): **{critical[0]}**, with **${critical[1]:,.0f}** in YTD charges to review

## Data quality checks

{md_table(dq_cols + ["pass_rate"], dq_rows)}

## Reconciliation exceptions

{md_table(rs_cols, rs_rows)}
"""
(RESULTS / "summary.md").write_text(summary)
print(summary)
