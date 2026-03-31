from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class Customer:
    id: Optional[int] = None
    last_name: str = ""
    first_name: str = ""
    patronymic: str = ""
    birth_date: Optional[date] = None
    passport_number: str = ""
    passport_issued_by: str = ""
    passport_issue_date: Optional[date] = None
    phone: str = ""
    email: str = ""
    driver_license: str = ""
    driver_license_date: Optional[date] = None
    address: str = ""
    status: str = "active"
    total_rentals: int = 0
    created_at: Optional[datetime] = None

    @property
    def full_name(self) -> str:
        parts = [self.last_name, self.first_name, self.patronymic]
        return " ".join(p.strip() for p in parts if p)

    @property
    def age(self) -> Optional[int]:
        if self.birth_date:
            today = date.today()
            return today.year - self.birth_date.year - (
                (today.month, today.day) < (self.birth_date.month, self.birth_date.day)
            )
        return None

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'last_name': self.last_name,
            'first_name': self.first_name,
            'patronymic': self.patronymic,
            'birth_date': self.birth_date.isoformat() if self.birth_date else None,
            'passport_number': self.passport_number,
            'passport_issued_by': self.passport_issued_by,
            'passport_issue_date': self.passport_issue_date.isoformat() if self.passport_issue_date else None,
            'phone': self.phone,
            'email': self.email,
            'driver_license': self.driver_license,
            'driver_license_date': self.driver_license_date.isoformat() if self.driver_license_date else None,
            'address': self.address,
            'status': self.status,
            'total_rentals': self.total_rentals
        }

    @classmethod
    def from_row(cls, row) -> 'Customer':
        return cls(
            id=row['id'],
            last_name=row['last_name'],
            first_name=row['first_name'],
            patronymic=row['patronymic'] or '',
            birth_date=date.fromisoformat(row['birth_date']) if row['birth_date'] else None,
            passport_number=row['passport_number'] or '',
            passport_issued_by=row['passport_issued_by'] or '',
            passport_issue_date=date.fromisoformat(row['passport_issue_date']) if row['passport_issue_date'] else None,
            phone=row['phone'] or '',
            email=row['email'] or '',
            driver_license=row['driver_license'] or '',
            driver_license_date=date.fromisoformat(row['driver_license_date']) if row['driver_license_date'] else None,
            address=row['address'] or '',
            status=row['status'] or 'active',
            total_rentals=row['total_rentals'] or 0,
            created_at=row['created_at']
        )
