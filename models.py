from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Transaction:
    transaction_id: str
    user_id: str
    transaction_type: str
    amount: float
    timestamp: datetime
    status: str
    target_user: Optional[str] = None


@dataclass
class UserStats:
    user_id: str
    balance: float = 0.0
    total_deposits: float = 0.0
    total_withdrawals: float = 0.0
    failed_count: int = 0
    largest_txn: float = 0.0
    txn_count: int = 0

    def record(self, txn: Transaction):
        self.txn_count += 1
        if txn.amount > self.largest_txn:
            self.largest_txn = txn.amount
        if txn.status.lower() == "success":
            if txn.transaction_type == "deposit":
                self.total_deposits += txn.amount
                self.balance += txn.amount
            elif txn.transaction_type == "withdrawal":
                self.total_withdrawals += txn.amount
                self.balance -= txn.amount
            elif txn.transaction_type == "transfer":
                # For transfers we only debit the sender here. Receiver's credit would be a separate txn.
                self.balance -= txn.amount
        else:
            self.failed_count += 1
