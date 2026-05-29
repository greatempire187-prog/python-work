from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from .models import Transaction
import logging
import threading

logger = logging.getLogger(__name__)


class FraudDetector:
    def __init__(self):
        # track recent failures per user
        self.failures: Dict[str, deque] = defaultdict(lambda: deque())
        # track recent transfers between (from,to)
        self.transfers: Dict[Tuple[str, str], deque] = defaultdict(lambda: deque())
        self.suspicious: List[dict] = []
        self._lock = threading.RLock()

    def check(self, txn: Transaction, user_balance: float, last_txn_time: datetime = None):
        now = txn.timestamp
        uid = txn.user_id
        with self._lock:
            # failed txns within 1 hour
            if txn.status.lower() != "success":
                dq = self.failures[uid]
                dq.append(now)
                cutoff = now - timedelta(hours=1)
                while dq and dq[0] < cutoff:
                    dq.popleft()
                if len(dq) > 3:
                    self.suspicious.append({"user": uid, "reason": "many_failures", "time": now.isoformat()})

            # withdrawal >90% of balance
            if txn.transaction_type == "withdrawal" and txn.status.lower() == "success":
                if user_balance > 0 and txn.amount / user_balance > 0.9:
                    self.suspicious.append({"user": uid, "reason": "large_withdrawal", "txn": txn.transaction_id})

            # rapid transactions (same user)
            if last_txn_time is not None:
                if (now - last_txn_time).total_seconds() < 2:
                    self.suspicious.append({"user": uid, "reason": "rapid_txn", "txn": txn.transaction_id})

            # multiple rapid transfers between same users
            if txn.transaction_type == "transfer":
                # assume 'status' still required
                parts = (txn.user_id, getattr(txn, "target_user", ""))
                dq2 = self.transfers[parts]
                dq2.append(now)
                cutoff2 = now - timedelta(minutes=5)
                while dq2 and dq2[0] < cutoff2:
                    dq2.popleft()
                if len(dq2) >= 3:
                    self.suspicious.append({"user": uid, "reason": "rapid_transfers", "peer": parts[1], "count": len(dq2)})

    def export(self):
        with self._lock:
            return list(self.suspicious)
