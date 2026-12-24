"""Run every check against the test database and write a report."""
import json
import sqlite3
from pathlib import Path

from seed import build

ROOT = Path(__file__).parent
CHECKS = sorted((ROOT / "checks").glob("*.sql"))


def run(db: Path) -> list[dict]:
    expectations = json.loads((ROOT / "expectations.json").read_text())
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    results = []
    for check in CHECKS:
        name = check.stem
        rows = [dict(row) for row in con.execute(check.read_text()).fetchall()]
        expected = expectations.get(name, {})
        found = {next(iter(r.values())) for r in rows} if rows else set()
        missing = [i for i in expected.get("must_find", []) if i not in found]
        results.append({
            "name": name,
            "rows": rows,
            "count": len(rows),
            "missing": missing,
            "why": expected.get("why", ""),
        })
    con.close()
    return results


def main() -> int:
    db = build(ROOT / "results" / "shop.db")
    results = run(db)
    lines = ["# Data checks", "",
             f"{len(results)} checks against a database with {sum(1 for _ in json.loads((ROOT / 'expectations.json').read_text()))} planted defects.", "",
             "| Check | Rows returned | Planted defect found |", "| --- | --- | --- |"]
    failures = 0
    for r in results:
        ok = not r["missing"]
        failures += 0 if ok else 1
        lines.append(f"| {r['name']} | {r['count']} | {'yes' if ok else 'MISSED ' + str(r['missing'])} |")
    lines += ["", "## What each check is looking for", ""]
    for r in results:
        lines.append(f"- **{r['name']}**: {r['why']}. Returned {r['count']} row(s).")
    lines += ["", "## Rows", ""]
    for r in results:
        if not r["rows"]:
            continue
        lines.append(f"### {r['name']}")
        lines.append("")
        cols = list(r["rows"][0].keys())
        lines.append("| " + " | ".join(cols) + " |")
        lines.append("| " + " | ".join("---" for _ in cols) + " |")
        for row in r["rows"]:
            lines.append("| " + " | ".join("" if row[c] is None else str(row[c]) for c in cols) + " |")
        lines.append("")
    report = ROOT / "results" / "report.md"
    report.parent.mkdir(exist_ok=True)
    report.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
