from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Tariff:
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    hourly_rate: float = 0.0
    daily_rate: float = 0.0
    min_age: int = 21
    deposit: float = 0.0
    mileage_limit: int = 0
    overage_price: float = 0.0
    is_active: bool = True
    created_at: Optional[datetime] = None

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'hourly_rate': self.hourly_rate,
            'daily_rate': self.daily_rate,
            'min_age': self.min_age,
            'deposit': self.deposit,
            'mileage_limit': self.mileage_limit,
            'overage_price': self.overage_price,
            'is_active': self.is_active
        }

    @classmethod
    def from_row(cls, row) -> 'Tariff':
        return cls(
            id=row['id'],
            name=row['name'],
            description=row['description'] or '',
            hourly_rate=row['hourly_rate'] or 0.0,
            daily_rate=row['daily_rate'] or 0.0,
            min_age=row['min_age'] or 21,
            deposit=row['deposit'] or 0.0,
            mileage_limit=row['mileage_limit'] or 0,
            overage_price=row['overage_price'] or 0.0,
            is_active=bool(row['is_active']),
            created_at=row['created_at']
        )
