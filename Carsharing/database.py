import sqlite3
import os

DB_NAME = "carsharing.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tariffs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            description TEXT,
            hourly_rate REAL DEFAULT 0,
            daily_rate REAL DEFAULT 0,
            min_age INTEGER DEFAULT 21,
            deposit REAL DEFAULT 0,
            mileage_limit INTEGER DEFAULT 0,
            overage_price REAL DEFAULT 0,
            is_active INTEGER DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            last_name VARCHAR(100) NOT NULL,
            first_name VARCHAR(100) NOT NULL,
            patronymic VARCHAR(100),
            birth_date DATE,
            passport_number VARCHAR(50),
            passport_issued_by VARCHAR(200),
            passport_issue_date DATE,
            phone VARCHAR(20),
            email VARCHAR(100),
            driver_license VARCHAR(50),
            driver_license_date DATE,
            address TEXT,
            status VARCHAR(20) DEFAULT 'active',
            total_rentals INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand VARCHAR(50) NOT NULL,
            model VARCHAR(50) NOT NULL,
            year INTEGER,
            license_plate VARCHAR(20) UNIQUE,
            vin VARCHAR(50) UNIQUE,
            color VARCHAR(30),
            transmission VARCHAR(20) DEFAULT 'auto',
            fuel_type VARCHAR(20) DEFAULT 'benzine',
            engine_volume REAL DEFAULT 1.6,
            mileage INTEGER DEFAULT 0,
            status VARCHAR(20) DEFAULT 'available',
            daily_rate REAL DEFAULT 0,
            hourly_rate REAL DEFAULT 0,
            insurance_number VARCHAR(50),
            technical_passport VARCHAR(50),
            image_path VARCHAR(255),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rental_contracts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            contract_number VARCHAR(50) UNIQUE,
            customer_id INTEGER NOT NULL,
            car_id INTEGER NOT NULL,
            tariff_id INTEGER NOT NULL,
            start_date DATE NOT NULL,
            start_time TIME,
            end_date DATE,
            end_time TIME,
            planned_end_date DATE,
            planned_end_time TIME,
            start_mileage INTEGER DEFAULT 0,
            end_mileage INTEGER DEFAULT 0,
            start_location VARCHAR(200),
            end_location VARCHAR(200),
            total_hours REAL DEFAULT 0,
            total_days REAL DEFAULT 0,
            hourly_rate REAL DEFAULT 0,
            daily_rate REAL DEFAULT 0,
            base_amount REAL DEFAULT 0,
            overage_amount REAL DEFAULT 0,
            deposit_amount REAL DEFAULT 0,
            discount_amount REAL DEFAULT 0,
            total_amount REAL DEFAULT 0,
            status VARCHAR(20) DEFAULT 'active',
            notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(id),
            FOREIGN KEY (car_id) REFERENCES cars(id),
            FOREIGN KEY (tariff_id) REFERENCES tariffs(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            contract_id INTEGER,
            car_id INTEGER NOT NULL,
            customer_id INTEGER NOT NULL,
            fine_date DATE,
            fine_type VARCHAR(50),
            description TEXT,
            amount REAL DEFAULT 0,
            paid_amount REAL DEFAULT 0,
            status VARCHAR(20) DEFAULT 'pending',
            payment_date DATE,
            document_number VARCHAR(50),
            notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (contract_id) REFERENCES rental_contracts(id),
            FOREIGN KEY (car_id) REFERENCES cars(id),
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS maintenance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            car_id INTEGER NOT NULL,
            maintenance_type VARCHAR(50),
            description TEXT,
            maintenance_date DATE,
            mileage INTEGER DEFAULT 0,
            cost REAL DEFAULT 0,
            next_maintenance_date DATE,
            next_maintenance_mileage INTEGER DEFAULT 0,
            status VARCHAR(20) DEFAULT 'scheduled',
            service_center VARCHAR(200),
            technician VARCHAR(100),
            parts_replaced TEXT,
            notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (car_id) REFERENCES cars(id)
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO tariffs (id, name, description, hourly_rate, daily_rate, min_age, deposit, mileage_limit, overage_price, is_active) VALUES 
            (1, 'Эконом', 'Базовый тариф для эконом класса', 200, 1500, 21, 3000, 200, 10, 1),
            (2, 'Комфорт', 'Тариф для автомобилей комфорт класса', 350, 2500, 21, 5000, 250, 15, 1),
            (3, 'Премиум', 'Премиальный тариф', 600, 4500, 25, 10000, 300, 20, 1),
            (4, 'Безлимит', 'Тариф с безлимитным пробегом', 500, 3500, 21, 5000, 0, 0, 1),
            (5, 'Выходной', 'Специальный тариф на выходные дни', 150, 1200, 21, 2000, 150, 8, 1)
    """)

    conn.commit()
    conn.close()
    print("Database initialized!")


if __name__ == "__main__":
    init_db()
