import unittest
from pathlib import Path
import tempfile
import json
import sys

# Make the package importable when tests run from the project root
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analyzer import TransactionProcessor


class ProcessorTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = Path(tempfile.mkdtemp())
        self.sample = self.tmpdir / "txs.csv"
        # small sample covering duplicates and invalid rows
        self.sample.write_text(
            """transaction_id,user_id,transaction_type,amount,timestamp,status
1,u1,deposit,100.00,2026-05-27T08:00:00Z,success
2,u1,withdrawal,50.00,2026-05-27T09:00:00Z,success
2,u1,withdrawal,50.00,2026-05-27T09:00:00Z,success
3,u2,deposit,200.00,2026-05-27T09:05:00Z,success
4,u1,withdrawal,-10.00,2026-05-27T09:06:00Z,failed
"""
        )

    def test_process_basic(self):
        proc = TransactionProcessor(config={})
        summary = self.tmpdir / "summary.json"
        fraud = self.tmpdir / "fraud.json"
        proc.process_file(str(self.sample), report_path=str(summary), fraud_path=str(fraud), workers=2)

        # basic assertions
        self.assertIn("u1", proc.users)
        self.assertIn("u2", proc.users)
        u1 = proc.users["u1"]
        # deposit 100, withdrawal 50 => balance 50
        self.assertAlmostEqual(u1.balance, 50.0)
        # duplicate tx '2' should not double-count transactions
        self.assertEqual(u1.txn_count, 2)

    def tearDown(self):
        # best-effort cleanup
        for p in self.tmpdir.iterdir():
            try:
                p.unlink()
            except Exception:
                pass


if __name__ == "__main__":
    unittest.main()
