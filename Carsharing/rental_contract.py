from dataclasses import dataclass
from datetime import datetime, date, time
from typing import Optional


@dataclass
class RentalContract:
    id: Optional[int] = None
    contract_number: str = ""
    customer_id: int = 0
    car_id: int = 0
    tariff_id: int = 0
    start_date: Optional[date] = None
    start_time: Optional[time] = None
    end_date: Optional[date] = None
    end_time: Optional[time] = None
    planned_end_date: Optional[date] = None
    planned_end_time: Optional[time] = None
    start_mileage: int = 0
    end_mileage: int = 0
    start_location: str = ""
    end_location: str = ""
    total_hours: float = 0.0
    total_days: float = 0.0
    hourly_rate: float = 0.0
    daily_rate: float = 0.0
    base_amount: float = 0.0
    overage_amount: float = 0.0
    deposit_amount: float = 0.0
    discount_amount: float = 0.0
    total_amount: float = 0.0
    status: str = "active"
    notes: str = ""
    created_at: Optional[datetime] = None

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'contract_number': self.contract_number,
            'customer_id': self.customer_id,
            'car_id': self.car_id,
            'tariff_id': self.tariff_id,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'planned_end_date': self.planned_end_date.isoformat() if self.planned_end_date else None,
            'planned_end_time': self.planned_end_time.isoformat() if self.planned_end_time else None,
            'start_mileage': self.start_mileage,
            'end_mileage': self.end_mileage,
            'start_location': self.start_location,
            'end_location': self.end_location,
            'total_hours': self.total_hours,
            'total_days': self.total_days,
            'hourly_rate': self.hourly_rate,
            'daily_rate': self.daily_rate,
            'base_amount': self.base_amount,
            'overage_amount': self.overage_amount,
            'deposit_amount': self.deposit_amount,
            'discount_amount': self.discount_amount,
            'total_amount': self.total_amount,
            'status': self.status,
            'notes': self.notes
        }

    @classmethod
    def from_row(cls, row) -> 'RentalContract':
        start_time = None
        end_time = None
        planned_end_time = None
        
        if row['start_time']:
            time_parts = row['start_time'].split(':')
            start_time = time(int(time_parts[0]), int(time_parts[1]))
        if row['end_time']:
            time_parts = row['end_time'].split(':')
            end_time = time(int(time_parts[0]), int(time_parts[1]))
        if row['planned_end_time']:
            time_parts = row['planned_end_time'].split(':')
            planned_end_time = time(int(time_parts[0]), int(time_parts[1]))
            
        return cls(
            id=row['id'],
            contract_number=row['contract_number'] or '',
            customer_id=row['customer_id'],
            car_id=row['car_id'],
            tariff_id=row['tariff_id'],
            start_date=date.fromisoformat(row['start_date']) if row['start_date'] else None,
            start_time=start_time,
            end_date=date.fromisoformat(row['end_date']) if row['end_date'] else None,
            end_time=end_time,
            planned_end_date=date.fromisoformat(row['planned_end_date']) if row['planned_end_date'] else None,
            planned_end_time=planned_end_time,
            start_mileage=row['start_mileage'] or 0,
            end_mileage=row['end_mileage'] or 0,
            start_location=row['start_location'] or '',
            end_location=row['end_location'] or '',
            total_hours=row['total_hours'] or 0.0,
            total_days=row['total_days'] or 0.0,
            hourly_rate=row['hourly_rate'] or 0.0,
            daily_rate=row['daily_rate'] or 0.0,
            base_amount=row['base_amount'] or 0.0,
            overage_amount=row['overage_amount'] or 0.0,
            deposit_amount=row['deposit_amount'] or 0.0,
            discount_amount=row['discount_amount'] or 0.0,
            total_amount=row['total_amount'] or 0.0,
            status=row['status'] or 'active',
            notes=row['notes'] or '',
            created_at=row['created_at']
        )
