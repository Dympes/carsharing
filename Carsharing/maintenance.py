from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional


@dataclass
class Maintenance:
    id: Optional[int] = None
    car_id: int = 0
    maintenance_type: str = ""
    description: str = ""
    maintenance_date: Optional[date] = None
    mileage: int = 0
    cost: float = 0.0
    next_maintenance_date: Optional[date] = None
    next_maintenance_mileage: int = 0
    status: str = "scheduled"
    service_center: str = ""
    technician: str = ""
    parts_replaced: str = ""
    notes: str = ""
    created_at: Optional[datetime] = None

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'car_id': self.car_id,
            'maintenance_type': self.maintenance_type,
            'description': self.description,
            'maintenance_date': self.maintenance_date.isoformat() if self.maintenance_date else None,
            'mileage': self.mileage,
            'cost': self.cost,
            'next_maintenance_date': self.next_maintenance_date.isoformat() if self.next_maintenance_date else None,
            'next_maintenance_mileage': self.next_maintenance_mileage,
            'status': self.status,
            'service_center': self.service_center,
            'technician': self.technician,
            'parts_replaced': self.parts_replaced,
            'notes': self.notes
        }

    @classmethod
    def from_row(cls, row) -> 'Maintenance':
        return cls(
            id=row['id'],
            car_id=row['car_id'],
            maintenance_type=row['maintenance_type'] or '',
            description=row['description'] or '',
            maintenance_date=date.fromisoformat(row['maintenance_date']) if row['maintenance_date'] else None,
            mileage=row['mileage'] or 0,
            cost=row['cost'] or 0.0,
            next_maintenance_date=date.fromisoformat(row['next_maintenance_date']) if row['next_maintenance_date'] else None,
            next_maintenance_mileage=row['next_maintenance_mileage'] or 0,
            status=row['status'] or 'scheduled',
            service_center=row['service_center'] or '',
            technician=row['technician'] or '',
            parts_replaced=row['parts_replaced'] or '',
            notes=row['notes'] or '',
            created_at=row['created_at']
        )
