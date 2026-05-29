import unittest
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analyzer.fraud import FraudDetector
from analyzer.models import Transaction


class FraudDetectorTests(unittest.TestCase):
    def test_many_failures_trigger_alert(self):
        detector = FraudDetector()
        user = "u1"
        now = datetime(2026, 5, 27, 9, 0, 0)
        for index in range(5):
            txn = Transaction(
                transaction_id=str(index),
                user_id=user,
                transaction_type="withdrawal",
                amount=10.0,
                timestamp=now + timedelta(minutes=index * 10),
                status="failed",
            )
            detector.check(txn, user_balance=100.0, last_txn_time=now if index else None)

        suspicious = detector.export()
        reasons = {item["reason"] for item in suspicious}
        self.assertIn("many_failures", reasons)

    def test_large_withdrawal_flagged(self):
        detector = FraudDetector()
        txn = Transaction(
            transaction_id="tx100",
            user_id="u2",
            transaction_type="withdrawal",
            amount=91.0,
            timestamp=datetime(2026, 5, 27, 10, 0, 0),
            status="success",
        )
        detector.check(txn, user_balance=100.0, last_txn_time=None)
        self.assertEqual(detector.export()[0]["reason"], "large_withdrawal")

    def test_rapid_transactions_flag_user(self):
        detector = FraudDetector()
        base = datetime(2026, 5, 27, 11, 0, 0)
        first = Transaction(
            transaction_id="a",
            user_id="rapid",
            transaction_type="deposit",
            amount=20.0,
            timestamp=base,
            status="success",
        )
        second = Transaction(
            transaction_id="b",
            user_id="rapid",
            transaction_type="deposit",
            amount=30.0,
            timestamp=base + timedelta(seconds=1),
            status="success",
        )
        detector.check(first, user_balance=0.0, last_txn_time=None)
        detector.check(second, user_balance=20.0, last_txn_time=first.timestamp)
        self.assertEqual(detector.export()[0]["reason"], "rapid_txn")

    def test_rapid_transfers_between_same_users(self):
        detector = FraudDetector()
        base = datetime(2026, 5, 27, 12, 0, 0)
        for i in range(3):
            txn = Transaction(
                transaction_id=f"t{i}",
                user_id="sender",
                transaction_type="transfer",
                amount=10.0,
                timestamp=base + timedelta(seconds=i * 30),
                status="success",
                target_user="receiver",
            )
            detector.check(txn, user_balance=100.0, last_txn_time=base if i else None)

        suspicious = detector.export()
        self.assertTrue(any(item["reason"] == "rapid_transfers" for item in suspicious))


if __name__ == "__main__":
    unittest.main()
