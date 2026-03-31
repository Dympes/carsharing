from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional


@dataclass
class Fine:
    id: Optional[int] = None
    contract_id: int = 0
    car_id: int = 0
    customer_id: int = 0
    fine_date: Optional[date] = None
    fine_type: str = ""
    description: str = ""
    amount: float = 0.0
    paid_amount: float = 0.0
    status: str = "pending"
    payment_date: Optional[date] = None
    document_number: str = ""
    notes: str = ""
    created_at: Optional[datetime] = None

    @property
    def remaining_amount(self) -> float:
        return self.amount - self.paid_amount

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'contract_id': self.contract_id,
            'car_id': self.car_id,
            'customer_id': self.customer_id,
            'fine_date': self.fine_date.isoformat() if self.fine_date else None,
            'fine_type': self.fine_type,
            'description': self.description,
            'amount': self.amount,
            'paid_amount': self.paid_amount,
            'status': self.status,
            'payment_date': self.payment_date.isoformat() if self.payment_date else None,
            'document_number': self.document_number,
            'notes': self.notes
        }

    @classmethod
    def from_row(cls, row) -> 'Fine':
        return cls(
            id=row['id'],
            contract_id=row['contract_id'],
            car_id=row['car_id'],
            customer_id=row['customer_id'],
            fine_date=date.fromisoformat(row['fine_date']) if row['fine_date'] else None,
            fine_type=row['fine_type'] or '',
            description=row['description'] or '',
            amount=row['amount'] or 0.0,
            paid_amount=row['paid_amount'] or 0.0,
            status=row['status'] or 'pending',
            payment_date=date.fromisoformat(row['payment_date']) if row['payment_date'] else None,
            document_number=row['document_number'] or '',
            notes=row['notes'] or '',
            created_at=row['created_at']
        )
