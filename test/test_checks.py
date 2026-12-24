import json
import sqlite3
import unittest
from pathlib import Path

from seed import build
from run_checks import run, CHECKS, ROOT


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build(ROOT / "results" / "test-shop.db")
        cls.results = {r["name"]: r for r in run(cls.db)}

    def test_every_check_finds_its_planted_defect(self):
        for name, result in self.results.items():
            self.assertEqual(result["missing"], [], f"{name} missed {result['missing']}")

    def test_the_null_total_is_not_invisible(self):
        found = {row["order_id"] for row in self.results["01_order_total_matches_items"]["rows"]}
        self.assertIn(1004, found, "a NULL total with items present must be reported")

    def test_the_naive_comparison_really_does_miss_it(self):
        # Proof that the fix was needed: the <> version returns only 1003.
        con = sqlite3.connect(self.db)
        naive = """
            SELECT o.id FROM orders o
            JOIN (SELECT order_id, SUM(quantity * unit_price_cents) AS s
                  FROM order_items GROUP BY order_id) i ON i.order_id = o.id
            WHERE o.total_cents <> i.s
        """
        found = {row[0] for row in con.execute(naive).fetchall()}
        con.close()
        self.assertEqual(found, {1003}, "the naive check should miss the NULL total")
        self.assertNotIn(1004, found)

    def test_a_clean_database_returns_nothing(self):
        clean = ROOT / "results" / "clean.db"
        if clean.exists():
            clean.unlink()
        con = sqlite3.connect(clean)
        con.executescript((ROOT / "schema.sql").read_text())
        con.execute("INSERT INTO customers VALUES (1,'a@example.test','2026-11-01')")
        con.execute("INSERT INTO orders VALUES (1,1,'paid',1000,'2026-11-05')")
        con.execute("INSERT INTO order_items VALUES (1,1,'SKU-A',1,1000)")
        con.execute("INSERT INTO payments VALUES (1,1,1000,'2026-11-05')")
        con.commit()
        con.close()
        results = {r["name"]: r for r in run(clean)}
        for name, result in results.items():
            self.assertEqual(result["count"], 0, f"{name} reported rows on a clean database: {result['rows']}")

    def test_every_check_file_is_a_select(self):
        for check in CHECKS:
            self.assertTrue(check.read_text().strip().upper().startswith(("SELECT", "--")), check.name)

    def test_expectations_cover_every_check(self):
        expectations = json.loads((ROOT / "expectations.json").read_text())
        for check in CHECKS:
            self.assertIn(check.stem, expectations, f"{check.stem} has no expectation")


if __name__ == "__main__":
    unittest.main()
