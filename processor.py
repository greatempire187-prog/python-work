import logging
import json
import threading
from concurrent.futures import ThreadPoolExecutor, Future, as_completed
from typing import Dict, Optional, Set
from collections import defaultdict
from .utils import csv_rows, timeit
from .models import Transaction, UserStats
from .validators import validate_row, parse_amount, parse_timestamp
from .fraud import FraudDetector
from datetime import datetime

logger = logging.getLogger(__name__)


class TransactionProcessor:
    """Process transactions from CSV efficiently and safely.

    Uses a bounded submission strategy so very large files don't exhaust memory.
    """

    def __init__(self, config: Dict):
        self.config = config
        self.users: Dict[str, UserStats] = {}
        self.seen_txn: Set[str] = set()
        self.fraud = FraudDetector()
        self.last_txn_time: Dict[str, datetime] = {}
        self._lock = threading.RLock()

    def _parse_row(self, row: dict) -> Optional[Transaction]:
        if not validate_row(row):
            return None
        txn_id = row["transaction_id"].strip()
        with self._lock:
            if txn_id in self.seen_txn:
                logger.warning("Duplicate txn %s", txn_id)
                return None
            # tentatively mark seen to avoid races
            self.seen_txn.add(txn_id)
        amount = parse_amount(row.get("amount"))
        ts = parse_timestamp(row.get("timestamp"))
        try:
            return Transaction(
                transaction_id=txn_id,
                user_id=row.get("user_id", "").strip(),
                transaction_type=row.get("transaction_type", "").lower(),
                amount=amount,
                timestamp=ts,
                status=row.get("status", "failed").lower(),
                target_user=row.get("target_user") and row.get("target_user").strip(),
            )
        except Exception:
            logger.exception("Error building Transaction for row %s", txn_id)
            return None

    def _handle_txn(self, txn: Transaction):
        uid = txn.user_id
        if not uid:
            logger.debug("Skipping txn with empty user: %s", txn.transaction_id)
            return
        with self._lock:
            stats = self.users.setdefault(uid, UserStats(user_id=uid))
            pre_balance = stats.balance
            last_time = self.last_txn_time.get(uid)
            # fraud check runs before applying the transaction, using pre-balance
            try:
                self.fraud.check(txn, pre_balance, last_time)
            except Exception:
                logger.exception("Fraud check failed for %s", txn.transaction_id)
            # apply transaction
            stats.record(txn)
            self.last_txn_time[uid] = txn.timestamp

    @timeit
    def process_file(self, path: str, report_path: str = None, fraud_path: str = None, workers: int = 4):
        # Use a semaphore to bound the number of queued tasks and keep memory small
        sem = threading.Semaphore(workers * 4)
        futures = set()

        def submit_row(row):
            sem.acquire()

            def _job(r):
                try:
                    txn = self._parse_row(r)
                    if txn:
                        self._handle_txn(txn)
                finally:
                    sem.release()

            return ex.submit(_job, row)

        with ThreadPoolExecutor(max_workers=workers) as ex:
            try:
                for row in csv_rows(path):
                    # schedule and keep set of futures for progress
                    fut = submit_row(row)
                    futures.add(fut)
                    # clean up completed futures to avoid growth
                    done = {f for f in futures if f.done()}
                    for f in done:
                        futures.discard(f)
            finally:
                # wait for remaining tasks to finish
                for f in as_completed(futures):
                    try:
                        f.result()
                    except Exception:
                        logger.exception("Background task failed")

        # export reports
        if report_path:
            summary = {u: vars(s) for u, s in self.users.items()}
            try:
                with open(report_path, "w", encoding="utf8") as fh:
                    json.dump(summary, fh, default=str, indent=2)
            except Exception:
                logger.exception("Failed writing summary report")
        if fraud_path:
            try:
                with open(fraud_path, "w", encoding="utf8") as fh:
                    json.dump(self.fraud.export(), fh, indent=2)
            except Exception:
                logger.exception("Failed writing fraud report")

        # console dashboard
        print("Processed users:", len(self.users))
        top = sorted(self.users.values(), key=lambda s: s.balance, reverse=True)[:5]
        for s in top:
            print(f"{s.user_id}: balance={s.balance:.2f}, txns={s.txn_count}, failed={s.failed_count}")
