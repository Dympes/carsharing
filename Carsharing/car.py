from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional


@dataclass
class Car:
    id: Optional[int] = None
    brand: str = ""
    model: str = ""
    year: int = 0
    license_plate: str = ""
    vin: str = ""
    color: str = ""
    transmission: str = "auto"
    fuel_type: str = "benzine"
    engine_volume: float = 1.6
    mileage: int = 0
    status: str = "available"
    daily_rate: float = 0.0
    hourly_rate: float = 0.0
    insurance_number: str = ""
    technical_passport: str = ""
    image_path: str = ""
    created_at: Optional[datetime] = None

    @property
    def full_name(self) -> str:
        return f"{self.brand} {self.model} ({self.license_plate})"

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'brand': self.brand,
            'model': self.model,
            'year': self.year,
            'license_plate': self.license_plate,
            'vin': self.vin,
            'color': self.color,
            'transmission': self.transmission,
            'fuel_type': self.fuel_type,
            'engine_volume': self.engine_volume,
            'mileage': self.mileage,
            'status': self.status,
            'daily_rate': self.daily_rate,
            'hourly_rate': self.hourly_rate,
            'insurance_number': self.insurance_number,
            'technical_passport': self.technical_passport,
            'image_path': self.image_path
        }

    @classmethod
    def from_row(cls, row) -> 'Car':
        return cls(
            id=row['id'],
            brand=row['brand'],
            model=row['model'],
            year=row['year'],
            license_plate=row['license_plate'],
            vin=row['vin'] or '',
            color=row['color'] or '',
            transmission=row['transmission'] or 'auto',
            fuel_type=row['fuel_type'] or 'benzine',
            engine_volume=row['engine_volume'] or 1.6,
            mileage=row['mileage'] or 0,
            status=row['status'] or 'available',
            daily_rate=row['daily_rate'] or 0.0,
            hourly_rate=row['hourly_rate'] or 0.0,
            insurance_number=row['insurance_number'] or '',
            technical_passport=row['technical_passport'] or '',
            image_path=row['image_path'] or '',
            created_at=row['created_at']
        )
