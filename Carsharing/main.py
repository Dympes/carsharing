import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
import sqlite3
import os

DB_NAME = "carsharing.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    if not os.path.exists(DB_NAME):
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


class CarDialog(tk.Toplevel):
    def __init__(self, parent, car_id=None):
        super().__init__(parent)
        self.car_id = car_id
        self.result = False
        self.title("Автомобиль" if car_id else "Новый автомобиль")
        self.geometry("450x550")
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        if car_id:
            self._load_data()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        fields = [
            ("Марка", "brand"),
            ("Модель", "model"),
            ("Год выпуска", "year"),
            ("Гос. номер", "license_plate"),
            ("VIN", "vin"),
            ("Цвет", "color"),
            ("Трансмиссия", "transmission"),
            ("Тип топлива", "fuel_type"),
            ("Объем двигателя", "engine_volume"),
            ("Пробег", "mileage"),
            ("Статус", "status"),
            ("Цена за день", "daily_rate"),
            ("Цена за час", "hourly_rate"),
            ("Страховка", "insurance_number"),
            ("Тех. паспорт", "technical_passport"),
        ]
        
        self.vars = {}
        for i, (label, key) in enumerate(fields):
            ttk.Label(main_frame, text=f"{label}:").grid(row=i, column=0, sticky=tk.W, pady=3)
            if key == "transmission":
                var = tk.StringVar(value="auto")
                ttk.Combobox(main_frame, textvariable=var, width=28, values=["auto", "manual"]).grid(row=i, column=1, pady=3)
            elif key == "fuel_type":
                var = tk.StringVar(value="benzine")
                ttk.Combobox(main_frame, textvariable=var, width=28, values=["benzine", "diesel", "electric", "hybrid"]).grid(row=i, column=1, pady=3)
            elif key == "status":
                var = tk.StringVar(value="available")
                ttk.Combobox(main_frame, textvariable=var, width=28, values=["available", "rented", "maintenance", "repair"]).grid(row=i, column=1, pady=3)
            elif key in ("year", "mileage"):
                var = tk.IntVar()
                ttk.Entry(main_frame, textvariable=var, width=30).grid(row=i, column=1, pady=3)
            elif key in ("engine_volume", "daily_rate", "hourly_rate"):
                var = tk.DoubleVar()
                ttk.Entry(main_frame, textvariable=var, width=30).grid(row=i, column=1, pady=3)
            else:
                var = tk.StringVar()
                ttk.Entry(main_frame, textvariable=var, width=30).grid(row=i, column=1, pady=3)
            self.vars[key] = var
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Сохранить", command=self._save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=5)
    
    def _load_data(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM cars WHERE id = ?", (self.car_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            self.vars["brand"].set(row["brand"] or "")
            self.vars["model"].set(row["model"] or "")
            self.vars["year"].set(row["year"] or 0)
            self.vars["license_plate"].set(row["license_plate"] or "")
            self.vars["vin"].set(row["vin"] or "")
            self.vars["color"].set(row["color"] or "")
            self.vars["transmission"].set(row["transmission"] or "auto")
            self.vars["fuel_type"].set(row["fuel_type"] or "benzine")
            self.vars["engine_volume"].set(row["engine_volume"] or 1.6)
            self.vars["mileage"].set(row["mileage"] or 0)
            self.vars["status"].set(row["status"] or "available")
            self.vars["daily_rate"].set(row["daily_rate"] or 0)
            self.vars["hourly_rate"].set(row["hourly_rate"] or 0)
            self.vars["insurance_number"].set(row["insurance_number"] or "")
            self.vars["technical_passport"].set(row["technical_passport"] or "")
    
    def _save(self):
        if not self.vars["brand"].get() or not self.vars["model"].get():
            messagebox.showwarning("Внимание", "Заполните марку и модель")
            return
        
        conn = get_connection()
        cursor = conn.cursor()
        
        data = {k: v.get() for k, v in self.vars.items()}
        
        if self.car_id:
            cursor.execute("""
                UPDATE cars SET brand=?, model=?, year=?, license_plate=?, vin=?, color=?,
                transmission=?, fuel_type=?, engine_volume=?, mileage=?, status=?, daily_rate=?,
                hourly_rate=?, insurance_number=?, technical_passport=? WHERE id=?
            """, (data["brand"], data["model"], data["year"], data["license_plate"], data["vin"],
                  data["color"], data["transmission"], data["fuel_type"], data["engine_volume"],
                  data["mileage"], data["status"], data["daily_rate"], data["hourly_rate"],
                  data["insurance_number"], data["technical_passport"], self.car_id))
        else:
            cursor.execute("""
                INSERT INTO cars (brand, model, year, license_plate, vin, color, transmission,
                fuel_type, engine_volume, mileage, status, daily_rate, hourly_rate,
                insurance_number, technical_passport) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (data["brand"], data["model"], data["year"], data["license_plate"], data["vin"],
                  data["color"], data["transmission"], data["fuel_type"], data["engine_volume"],
                  data["mileage"], data["status"], data["daily_rate"], data["hourly_rate"],
                  data["insurance_number"], data["technical_passport"]))
        
        conn.commit()
        conn.close()
        self.result = True
        self.destroy()


class CustomerDialog(tk.Toplevel):
    def __init__(self, parent, customer_id=None):
        super().__init__(parent)
        self.customer_id = customer_id
        self.result = False
        self.title("Клиент" if customer_id else "Новый клиент")
        self.geometry("450x500")
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        if customer_id:
            self._load_data()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        fields = [
            ("Фамилия", "last_name"),
            ("Имя", "first_name"),
            ("Отчество", "patronymic"),
            ("Дата рождения", "birth_date"),
            ("Паспорт", "passport_number"),
            ("Кем выдан", "passport_issued_by"),
            ("Дата выдачи паспорта", "passport_issue_date"),
            ("Телефон", "phone"),
            ("Email", "email"),
            ("Водительское удост.", "driver_license"),
            ("Дата выдачи ВУ", "driver_license_date"),
            ("Адрес", "address"),
            ("Статус", "status"),
        ]
        
        self.vars = {}
        for i, (label, key) in enumerate(fields):
            ttk.Label(main_frame, text=f"{label}:").grid(row=i, column=0, sticky=tk.W, pady=3)
            if key == "status":
                var = tk.StringVar(value="active")
                ttk.Combobox(main_frame, textvariable=var, width=28, values=["active", "blocked", "vip"]).grid(row=i, column=1, pady=3)
            else:
                var = tk.StringVar()
                ttk.Entry(main_frame, textvariable=var, width=30).grid(row=i, column=1, pady=3)
            self.vars[key] = var
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Сохранить", command=self._save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=5)
    
    def _load_data(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customers WHERE id = ?", (self.customer_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            for key, var in self.vars.items():
                val = row[key]
                if isinstance(val, (date, datetime)):
                    var.set(val.isoformat())
                else:
                    var.set(val or "")
    
    def _save(self):
        if not self.vars["last_name"].get() or not self.vars["first_name"].get():
            messagebox.showwarning("Внимание", "Заполните фамилию и имя")
            return
        
        conn = get_connection()
        cursor = conn.cursor()
        data = {k: v.get() for k, v in self.vars.items()}
        
        if self.customer_id:
            cursor.execute("""
                UPDATE customers SET last_name=?, first_name=?, patronymic=?, birth_date=?,
                passport_number=?, passport_issued_by=?, passport_issue_date=?, phone=?, email=?,
                driver_license=?, driver_license_date=?, address=?, status=? WHERE id=?
            """, (data["last_name"], data["first_name"], data["patronymic"], data["birth_date"],
                  data["passport_number"], data["passport_issued_by"], data["passport_issue_date"],
                  data["phone"], data["email"], data["driver_license"], data["driver_license_date"],
                  data["address"], data["status"], self.customer_id))
        else:
            cursor.execute("""
                INSERT INTO customers (last_name, first_name, patronymic, birth_date, passport_number,
                passport_issued_by, passport_issue_date, phone, email, driver_license,
                driver_license_date, address, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (data["last_name"], data["first_name"], data["patronymic"], data["birth_date"],
                  data["passport_number"], data["passport_issued_by"], data["passport_issue_date"],
                  data["phone"], data["email"], data["driver_license"], data["driver_license_date"],
                  data["address"], data["status"]))
        
        conn.commit()
        conn.close()
        self.result = True
        self.destroy()


class TariffDialog(tk.Toplevel):
    def __init__(self, parent, tariff_id=None):
        super().__init__(parent)
        self.tariff_id = tariff_id
        self.result = False
        self.title("Тариф" if tariff_id else "Новый тариф")
        self.geometry("400x400")
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        if tariff_id:
            self._load_data()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        fields = [
            ("Название", "name"),
            ("Описание", "description"),
            ("Цена за час", "hourly_rate"),
            ("Цена за день", "daily_rate"),
            ("Мин. возраст", "min_age"),
            ("Депозит", "deposit"),
            ("Лимит пробега", "mileage_limit"),
            ("Цена за км сверх лимита", "overage_price"),
            ("Активен", "is_active"),
        ]
        
        self.vars = {}
        for i, (label, key) in enumerate(fields):
            ttk.Label(main_frame, text=f"{label}:").grid(row=i, column=0, sticky=tk.W, pady=3)
            if key == "is_active":
                var = tk.BooleanVar(value=True)
                ttk.Checkbutton(main_frame, variable=var).grid(row=i, column=1, sticky=tk.W, pady=3)
            elif key in ("hourly_rate", "daily_rate", "deposit", "overage_price"):
                var = tk.DoubleVar()
                ttk.Entry(main_frame, textvariable=var, width=25).grid(row=i, column=1, pady=3)
            elif key == "min_age":
                var = tk.IntVar(value=21)
                ttk.Entry(main_frame, textvariable=var, width=25).grid(row=i, column=1, pady=3)
            elif key == "mileage_limit":
                var = tk.IntVar()
                ttk.Entry(main_frame, textvariable=var, width=25).grid(row=i, column=1, pady=3)
            else:
                var = tk.StringVar()
                ttk.Entry(main_frame, textvariable=var, width=25).grid(row=i, column=1, pady=3)
            self.vars[key] = var
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Сохранить", command=self._save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=5)
    
    def _load_data(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tariffs WHERE id = ?", (self.tariff_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            self.vars["name"].set(row["name"] or "")
            self.vars["description"].set(row["description"] or "")
            self.vars["hourly_rate"].set(row["hourly_rate"] or 0)
            self.vars["daily_rate"].set(row["daily_rate"] or 0)
            self.vars["min_age"].set(row["min_age"] or 21)
            self.vars["deposit"].set(row["deposit"] or 0)
            self.vars["mileage_limit"].set(row["mileage_limit"] or 0)
            self.vars["overage_price"].set(row["overage_price"] or 0)
            self.vars["is_active"].set(bool(row["is_active"]))
    
    def _save(self):
        if not self.vars["name"].get():
            messagebox.showwarning("Внимание", "Введите название тарифа")
            return
        
        conn = get_connection()
        cursor = conn.cursor()
        data = {k: v.get() for k, v in self.vars.items()}
        
        if self.tariff_id:
            cursor.execute("""
                UPDATE tariffs SET name=?, description=?, hourly_rate=?, daily_rate=?,
                min_age=?, deposit=?, mileage_limit=?, overage_price=?, is_active=? WHERE id=?
            """, (data["name"], data["description"], data["hourly_rate"], data["daily_rate"],
                  data["min_age"], data["deposit"], data["mileage_limit"], data["overage_price"],
                  data["is_active"], self.tariff_id))
        else:
            cursor.execute("""
                INSERT INTO tariffs (name, description, hourly_rate, daily_rate, min_age,
                deposit, mileage_limit, overage_price, is_active) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (data["name"], data["description"], data["hourly_rate"], data["daily_rate"],
                  data["min_age"], data["deposit"], data["mileage_limit"], data["overage_price"],
                  data["is_active"]))
        
        conn.commit()
        conn.close()
        self.result = True
        self.destroy()


class ContractDialog(tk.Toplevel):
    def __init__(self, parent, contract_id=None):
        super().__init__(parent)
        self.contract_id = contract_id
        self.result = False
        self.title("Договор аренды" if contract_id else "Новый договор")
        self.geometry("500x450")
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        if contract_id:
            self._load_data()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        conn = get_connection()
        cursor = conn.cursor()
        
        ttk.Label(main_frame, text="Клиент:").grid(row=0, column=0, sticky=tk.W, pady=3)
        cursor.execute("SELECT id, last_name, first_name FROM customers WHERE status = 'active'")
        self.customers = {f"{r['id']}: {r['last_name']} {r['first_name']}": r['id'] for r in cursor.fetchall()}
        self.customer_var = tk.StringVar()
        ttk.Combobox(main_frame, textvariable=self.customer_var, width=35, values=list(self.customers.keys()), state='readonly').grid(row=0, column=1, pady=3)
        
        ttk.Label(main_frame, text="Автомобиль:").grid(row=1, column=0, sticky=tk.W, pady=3)
        cursor.execute("SELECT id, brand, model, license_plate FROM cars WHERE status = 'available'")
        self.cars = {f"{r['id']}: {r['brand']} {r['model']} ({r['license_plate']})": r['id'] for r in cursor.fetchall()}
        self.car_var = tk.StringVar()
        ttk.Combobox(main_frame, textvariable=self.car_var, width=35, values=list(self.cars.keys()), state='readonly').grid(row=1, column=1, pady=3)
        
        ttk.Label(main_frame, text="Тариф:").grid(row=2, column=0, sticky=tk.W, pady=3)
        cursor.execute("SELECT id, name FROM tariffs WHERE is_active = 1")
        self.tariffs = {r['name']: r['id'] for r in cursor.fetchall()}
        self.tariff_var = tk.StringVar()
        ttk.Combobox(main_frame, textvariable=self.tariff_var, width=35, values=list(self.tariffs.keys()), state='readonly').grid(row=2, column=1, pady=3)
        conn.close()
        
        fields = [
            ("Дата начала", "start_date"),
            ("План. дата окончания", "planned_end_date"),
            ("Пробег при выдаче", "start_mileage"),
            ("Место выдачи", "start_location"),
            ("Депозит", "deposit_amount"),
            ("Статус", "status"),
        ]
        
        self.vars = {}
        for i, (label, key) in enumerate(fields, start=3):
            ttk.Label(main_frame, text=f"{label}:").grid(row=i, column=0, sticky=tk.W, pady=3)
            if key == "status":
                var = tk.StringVar(value="active")
                ttk.Combobox(main_frame, textvariable=var, width=33, values=["active", "completed", "cancelled"]).grid(row=i, column=1, pady=3)
            elif key in ("start_mileage", "deposit_amount"):
                var = tk.IntVar()
                ttk.Entry(main_frame, textvariable=var, width=35).grid(row=i, column=1, pady=3)
            else:
                var = tk.StringVar()
                ttk.Entry(main_frame, textvariable=var, width=35).grid(row=i, column=1, pady=3)
            self.vars[key] = var
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=len(fields)+3, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Сохранить", command=self._save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=5)
    
    def _load_data(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT rc.*, c.last_name || ' ' || c.first_name as customer_name,
                   ca.brand || ' ' || ca.model as car_name, t.name as tariff_name
            FROM rental_contracts rc
            JOIN customers c ON rc.customer_id = c.id
            JOIN cars ca ON rc.car_id = ca.id
            JOIN tariffs t ON rc.tariff_id = t.id
            WHERE rc.id = ?
        """, (self.contract_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            for key, var in self.vars.items():
                val = row[key]
                if isinstance(val, (date, datetime)):
                    var.set(val.isoformat())
                else:
                    var.set(val or "")
            self.customer_var.set(f"{row['customer_id']}: {row['customer_name']}")
            self.car_var.set(f"{row['car_id']}: {row['car_name']}")
            self.tariff_var.set(row['tariff_name'])
    
    def _save(self):
        if not self.customer_var.get() or not self.car_var.get() or not self.tariff_var.get():
            messagebox.showwarning("Внимание", "Выберите клиента, автомобиль и тариф")
            return
        
        conn = get_connection()
        cursor = conn.cursor()
        
        customer_id = self.customers[self.customer_var.get()]
        car_id = self.cars[self.car_var.get()]
        tariff_id = self.tariffs[self.tariff_var.get()]
        data = {k: v.get() for k, v in self.vars.items()}
        
        cursor.execute("SELECT hourly_rate, daily_rate FROM tariffs WHERE id = ?", (tariff_id,))
        tariff = cursor.fetchone()
        
        if self.contract_id:
            cursor.execute("""
                UPDATE rental_contracts SET customer_id=?, car_id=?, tariff_id=?,
                start_date=?, planned_end_date=?, start_mileage=?, start_location=?,
                deposit_amount=?, status=? WHERE id=?
            """, (customer_id, car_id, tariff_id, data["start_date"], data["planned_end_date"],
                  data["start_mileage"], data["start_location"], data["deposit_amount"],
                  data["status"], self.contract_id))
        else:
            cursor.execute("SELECT COUNT(*) + 1 as cnt FROM rental_contracts")
            cnt = cursor.fetchone()["cnt"]
            contract_number = f"CAR-{datetime.now().year}-{cnt:05d}"
            
            cursor.execute("""
                INSERT INTO rental_contracts (contract_number, customer_id, car_id, tariff_id,
                start_date, planned_end_date, start_mileage, start_location, deposit_amount,
                status, hourly_rate, daily_rate) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (contract_number, customer_id, car_id, tariff_id, data["start_date"],
                  data["planned_end_date"], data["start_mileage"], data["start_location"],
                  data["deposit_amount"], data["status"], tariff["hourly_rate"], tariff["daily_rate"]))
            
            cursor.execute("UPDATE cars SET status = 'rented' WHERE id = ?", (car_id,))
        
        conn.commit()
        conn.close()
        self.result = True
        self.destroy()


class FineDialog(tk.Toplevel):
    def __init__(self, parent, fine_id=None):
        super().__init__(parent)
        self.fine_id = fine_id
        self.result = False
        self.title("Штраф" if fine_id else "Новый штраф")
        self.geometry("400x400")
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        if fine_id:
            self._load_data()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        conn = get_connection()
        cursor = conn.cursor()
        
        ttk.Label(main_frame, text="Автомобиль:").grid(row=0, column=0, sticky=tk.W, pady=3)
        cursor.execute("SELECT id, brand, model, license_plate FROM cars")
        self.cars = {f"{r['id']}: {r['brand']} {r['model']} ({r['license_plate']})": r['id'] for r in cursor.fetchall()}
        self.car_var = tk.StringVar()
        ttk.Combobox(main_frame, textvariable=self.car_var, width=30, values=list(self.cars.keys()), state='readonly').grid(row=0, column=1, pady=3)
        
        ttk.Label(main_frame, text="Клиент:").grid(row=1, column=0, sticky=tk.W, pady=3)
        cursor.execute("SELECT id, last_name, first_name FROM customers")
        self.customers = {f"{r['id']}: {r['last_name']} {r['first_name']}": r['id'] for r in cursor.fetchall()}
        self.customer_var = tk.StringVar()
        ttk.Combobox(main_frame, textvariable=self.customer_var, width=30, values=list(self.customers.keys()), state='readonly').grid(row=1, column=1, pady=3)
        conn.close()
        
        fields = [
            ("Дата", "fine_date"),
            ("Тип", "fine_type"),
            ("Описание", "description"),
            ("Сумма", "amount"),
            ("Оплачено", "paid_amount"),
            ("Статус", "status"),
            ("Номер документа", "document_number"),
        ]
        
        self.vars = {}
        for i, (label, key) in enumerate(fields, start=2):
            ttk.Label(main_frame, text=f"{label}:").grid(row=i, column=0, sticky=tk.W, pady=3)
            if key == "fine_type":
                var = tk.StringVar()
                ttk.Combobox(main_frame, textvariable=var, width=28, values=["parking", "speed", "damage", "fuel", "other"]).grid(row=i, column=1, pady=3)
            elif key == "status":
                var = tk.StringVar(value="pending")
                ttk.Combobox(main_frame, textvariable=var, width=28, values=["pending", "partial", "paid", "cancelled"]).grid(row=i, column=1, pady=3)
            elif key in ("amount", "paid_amount"):
                var = tk.DoubleVar()
                ttk.Entry(main_frame, textvariable=var, width=30).grid(row=i, column=1, pady=3)
            else:
                var = tk.StringVar()
                ttk.Entry(main_frame, textvariable=var, width=30).grid(row=i, column=1, pady=3)
            self.vars[key] = var
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=len(fields)+2, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Сохранить", command=self._save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=5)
    
    def _load_data(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM fines WHERE id = ?", (self.fine_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            for key, var in self.vars.items():
                val = row[key]
                if isinstance(val, (date, datetime)):
                    var.set(val.isoformat())
                else:
                    var.set(val or "")
            cursor = conn.cursor()
            cursor.execute("SELECT brand, model, license_plate FROM cars WHERE id = ?", (row["car_id"],))
            car = cursor.fetchone()
            if car:
                self.car_var.set(f"{row['car_id']}: {car['brand']} {car['model']} ({car['license_plate']})")
            cursor.execute("SELECT last_name, first_name FROM customers WHERE id = ?", (row["customer_id"],))
            cust = cursor.fetchone()
            if cust:
                self.customer_var.set(f"{row['customer_id']}: {cust['last_name']} {cust['first_name']}")
    
    def _save(self):
        if not self.car_var.get() or not self.customer_var.get():
            messagebox.showwarning("Внимание", "Выберите автомобиль и клиента")
            return
        
        conn = get_connection()
        cursor = conn.cursor()
        car_id = self.cars[self.car_var.get()]
        customer_id = self.customers[self.customer_var.get()]
        data = {k: v.get() for k, v in self.vars.items()}
        
        if self.fine_id:
            cursor.execute("""
                UPDATE fines SET car_id=?, customer_id=?, fine_date=?, fine_type=?,
                description=?, amount=?, paid_amount=?, status=?, document_number=? WHERE id=?
            """, (car_id, customer_id, data["fine_date"], data["fine_type"], data["description"],
                  data["amount"], data["paid_amount"], data["status"], data["document_number"], self.fine_id))
        else:
            cursor.execute("""
                INSERT INTO fines (car_id, customer_id, fine_date, fine_type, description,
                amount, paid_amount, status, document_number) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (car_id, customer_id, data["fine_date"], data["fine_type"], data["description"],
                  data["amount"], data["paid_amount"], data["status"], data["document_number"]))
        
        conn.commit()
        conn.close()
        self.result = True
        self.destroy()


class MaintenanceDialog(tk.Toplevel):
    def __init__(self, parent, maintenance_id=None):
        super().__init__(parent)
        self.maintenance_id = maintenance_id
        self.result = False
        self.title("ТО" if maintenance_id else "Новое ТО")
        self.geometry("400x450")
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        if maintenance_id:
            self._load_data()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        conn = get_connection()
        cursor = conn.cursor()
        
        ttk.Label(main_frame, text="Автомобиль:").grid(row=0, column=0, sticky=tk.W, pady=3)
        cursor.execute("SELECT id, brand, model, license_plate FROM cars")
        self.cars = {f"{r['id']}: {r['brand']} {r['model']} ({r['license_plate']})": r['id'] for r in cursor.fetchall()}
        self.car_var = tk.StringVar()
        ttk.Combobox(main_frame, textvariable=self.car_var, width=30, values=list(self.cars.keys()), state='readonly').grid(row=0, column=1, pady=3)
        conn.close()
        
        fields = [
            ("Тип ТО", "maintenance_type"),
            ("Описание", "description"),
            ("Дата", "maintenance_date"),
            ("Пробег", "mileage"),
            ("Стоимость", "cost"),
            ("След. ТО дата", "next_maintenance_date"),
            ("След. ТО пробег", "next_maintenance_mileage"),
            ("Статус", "status"),
            ("Сервис", "service_center"),
            ("Мастер", "technician"),
        ]
        
        self.vars = {}
        for i, (label, key) in enumerate(fields, start=1):
            ttk.Label(main_frame, text=f"{label}:").grid(row=i, column=0, sticky=tk.W, pady=3)
            if key == "maintenance_type":
                var = tk.StringVar()
                ttk.Combobox(main_frame, textvariable=var, width=28, values=["oil_change", "tire_rotation", "inspection", "repair", "other"]).grid(row=i, column=1, pady=3)
            elif key == "status":
                var = tk.StringVar(value="scheduled")
                ttk.Combobox(main_frame, textvariable=var, width=28, values=["scheduled", "in_progress", "completed", "cancelled"]).grid(row=i, column=1, pady=3)
            elif key in ("mileage", "cost", "next_maintenance_mileage"):
                var = tk.IntVar()
                ttk.Entry(main_frame, textvariable=var, width=30).grid(row=i, column=1, pady=3)
            else:
                var = tk.StringVar()
                ttk.Entry(main_frame, textvariable=var, width=30).grid(row=i, column=1, pady=3)
            self.vars[key] = var
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=len(fields)+1, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Сохранить", command=self._save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=5)
    
    def _load_data(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM maintenance WHERE id = ?", (self.maintenance_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            for key, var in self.vars.items():
                val = row[key]
                if isinstance(val, (date, datetime)):
                    var.set(val.isoformat())
                else:
                    var.set(val or "")
            cursor = conn.cursor()
            cursor.execute("SELECT brand, model, license_plate FROM cars WHERE id = ?", (row["car_id"],))
            car = cursor.fetchone()
            if car:
                self.car_var.set(f"{row['car_id']}: {car['brand']} {car['model']} ({car['license_plate']})")
    
    def _save(self):
        if not self.car_var.get():
            messagebox.showwarning("Внимание", "Выберите автомобиль")
            return
        
        conn = get_connection()
        cursor = conn.cursor()
        car_id = self.cars[self.car_var.get()]
        data = {k: v.get() for k, v in self.vars.items()}
        
        if self.maintenance_id:
            cursor.execute("""
                UPDATE maintenance SET car_id=?, maintenance_type=?, description=?,
                maintenance_date=?, mileage=?, cost=?, next_maintenance_date=?,
                next_maintenance_mileage=?, status=?, service_center=?, technician=? WHERE id=?
            """, (car_id, data["maintenance_type"], data["description"], data["maintenance_date"],
                  data["mileage"], data["cost"], data["next_maintenance_date"], data["next_maintenance_mileage"],
                  data["status"], data["service_center"], data["technician"], self.maintenance_id))
        else:
            cursor.execute("""
                INSERT INTO maintenance (car_id, maintenance_type, description, maintenance_date,
                mileage, cost, next_maintenance_date, next_maintenance_mileage, status, service_center, technician)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (car_id, data["maintenance_type"], data["description"], data["maintenance_date"],
                  data["mileage"], data["cost"], data["next_maintenance_date"], data["next_maintenance_mileage"],
                  data["status"], data["service_center"], data["technician"]))
        
        conn.commit()
        conn.close()
        self.result = True
        self.destroy()


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Каршеринг - Управление")
        self.geometry("1200x700")
        
        self._create_menu()
        self._create_toolbar()
        self._create_content()
        self._create_statusbar()
        
        self.current_view = "cars"
        self.show_cars()
    
    def _create_menu(self):
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Выход", command=self.quit)
        
        carsharing_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Каршеринг", menu=carsharing_menu)
        carsharing_menu.add_command(label="Автомобили", command=self.show_cars)
        carsharing_menu.add_command(label="Клиенты", command=self.show_customers)
        carsharing_menu.add_command(label="Тарифы", command=self.show_tariffs)
        carsharing_menu.add_command(label="Договоры аренды", command=self.show_contracts)
        carsharing_menu.add_separator()
        carsharing_menu.add_command(label="Штрафы", command=self.show_fines)
        carsharing_menu.add_command(label="Техобслуживание", command=self.show_maintenance)
    
    def _create_toolbar(self):
        toolbar = ttk.Frame(self, relief=tk.RAISED, padding=5)
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        ttk.Button(toolbar, text="Добавить", width=10, command=self._add).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Редактировать", width=12, command=self._edit).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Удалить", width=10, command=self._delete).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        ttk.Button(toolbar, text="Обновить", width=10, command=self._refresh).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        ttk.Label(toolbar, text="Поиск:").pack(side=tk.LEFT, padx=5)
        self.search_var = tk.StringVar()
        ttk.Entry(toolbar, textvariable=self.search_var, width=25).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Найти", width=8, command=self._search).pack(side=tk.LEFT, padx=2)
    
    def _create_content(self):
        self.content_frame = ttk.Frame(self)
        self.content_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.tree = ttk.Treeview(self.content_frame, show="headings")
        vsb = ttk.Scrollbar(self.content_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)
    
    def _create_statusbar(self):
        self.statusbar = ttk.Label(self, text="Готов", relief=tk.SUNKEN, anchor=tk.W)
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def _set_status(self, text):
        self.statusbar.config(text=text)
    
    def _get_columns(self, view):
        views = {
            "cars": {'num': 'ID', 'brand': 'Марка', 'model': 'Модель', 'year': 'Год', 'license_plate': 'Госномер', 'status': 'Статус', 'daily_rate': 'Цена/день'},
            "customers": {'num': 'ID', 'last_name': 'Фамилия', 'first_name': 'Имя', 'phone': 'Телефон', 'passport_number': 'Паспорт', 'status': 'Статус'},
            "tariffs": {'num': 'ID', 'name': 'Название', 'hourly_rate': 'Цена/час', 'daily_rate': 'Цена/день', 'deposit': 'Депозит', 'is_active': 'Активен'},
            "contracts": {'num': 'ID', 'contract_number': 'Номер', 'customer_name': 'Клиент', 'car_name': 'Автомобиль', 'start_date': 'Начало', 'status': 'Статус', 'total_amount': 'Сумма'},
            "fines": {'num': 'ID', 'fine_date': 'Дата', 'fine_type': 'Тип', 'amount': 'Сумма', 'status': 'Статус'},
            "maintenance": {'num': 'ID', 'car_name': 'Автомобиль', 'maintenance_type': 'Тип ТО', 'maintenance_date': 'Дата', 'cost': 'Стоимость', 'status': 'Статус'},
        }
        return views.get(view, {})
    
    def show_cars(self):
        self.current_view = "cars"
        self._set_status("Автомобили")
        columns = self._get_columns("cars")
        self._setup_tree(columns)
        self._refresh()
    
    def show_customers(self):
        self.current_view = "customers"
        self._set_status("Клиенты")
        columns = self._get_columns("customers")
        self._setup_tree(columns)
        self._refresh()
    
    def show_tariffs(self):
        self.current_view = "tariffs"
        self._set_status("Тарифы")
        columns = self._get_columns("tariffs")
        self._setup_tree(columns)
        self._refresh()
    
    def show_contracts(self):
        self.current_view = "contracts"
        self._set_status("Договоры аренды")
        columns = self._get_columns("contracts")
        self._setup_tree(columns)
        self._refresh()
    
    def show_fines(self):
        self.current_view = "fines"
        self._set_status("Штрафы")
        columns = self._get_columns("fines")
        self._setup_tree(columns)
        self._refresh()
    
    def show_maintenance(self):
        self.current_view = "maintenance"
        self._set_status("Техобслуживание")
        columns = self._get_columns("maintenance")
        self._setup_tree(columns)
        self._refresh()
    
    def _setup_tree(self, columns):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = list(columns.keys())
        for col, name in columns.items():
            self.tree.heading(col, text=name)
            self.tree.column(col, width=120 if col != 'num' else 50)
    
    def _refresh(self):
        conn = get_connection()
        cursor = conn.cursor()
        
        self.tree.delete(*self.tree.get_children())
        
        if self.current_view == "cars":
            cursor.execute("SELECT * FROM cars ORDER BY brand, model")
            for row in cursor.fetchall():
                self.tree.insert('', tk.END, values=[row['id'], row['brand'], row['model'], row['year'], row['license_plate'], row['status'], row['daily_rate']])
        
        elif self.current_view == "customers":
            cursor.execute("SELECT * FROM customers ORDER BY last_name, first_name")
            for row in cursor.fetchall():
                self.tree.insert('', tk.END, values=[row['id'], row['last_name'], row['first_name'], row['phone'], row['passport_number'], row['status']])
        
        elif self.current_view == "tariffs":
            cursor.execute("SELECT * FROM tariffs ORDER BY name")
            for row in cursor.fetchall():
                self.tree.insert('', tk.END, values=[row['id'], row['name'], row['hourly_rate'], row['daily_rate'], row['deposit'], 'Да' if row['is_active'] else 'Нет'])
        
        elif self.current_view == "contracts":
            cursor.execute("""
                SELECT rc.id, rc.contract_number, c.last_name || ' ' || c.first_name as customer_name,
                       ca.brand || ' ' || ca.model as car_name, rc.start_date, rc.status, rc.total_amount
                FROM rental_contracts rc
                JOIN customers c ON rc.customer_id = c.id
                JOIN cars ca ON rc.car_id = ca.id
                ORDER BY rc.start_date DESC
            """)
            for row in cursor.fetchall():
                self.tree.insert('', tk.END, values=[row['id'], row['contract_number'], row['customer_name'], row['car_name'], row['start_date'], row['status'], row['total_amount']])
        
        elif self.current_view == "fines":
            cursor.execute("""
                SELECT f.id, f.fine_date, f.fine_type, f.amount, f.status,
                       c.last_name || ' ' || c.first_name as customer_name
                FROM fines f
                JOIN customers c ON f.customer_id = c.id
                ORDER BY f.fine_date DESC
            """)
            for row in cursor.fetchall():
                self.tree.insert('', tk.END, values=[row['id'], row['fine_date'], row['fine_type'], row['amount'], row['status']])
        
        elif self.current_view == "maintenance":
            cursor.execute("""
                SELECT m.id, m.maintenance_type, m.maintenance_date, m.cost, m.status,
                       ca.brand || ' ' || ca.model as car_name
                FROM maintenance m
                JOIN cars ca ON m.car_id = ca.id
                ORDER BY m.maintenance_date DESC
            """)
            for row in cursor.fetchall():
                self.tree.insert('', tk.END, values=[row['id'], row['car_name'], row['maintenance_type'], row['maintenance_date'], row['cost'], row['status']])
        
        conn.close()
    
    def _get_selected_id(self):
        selection = self.tree.selection()
        if not selection:
            return None
        item = self.tree.item(selection[0])
        return item['values'][0]
    
    def _add(self):
        dialog = None
        if self.current_view == "cars":
            dialog = CarDialog(self)
        elif self.current_view == "customers":
            dialog = CustomerDialog(self)
        elif self.current_view == "tariffs":
            dialog = TariffDialog(self)
        elif self.current_view == "contracts":
            dialog = ContractDialog(self)
        elif self.current_view == "fines":
            dialog = FineDialog(self)
        elif self.current_view == "maintenance":
            dialog = MaintenanceDialog(self)
        
        if dialog:
            self.wait_window(dialog)
            if dialog.result:
                self._refresh()
    
    def _edit(self):
        selected = self._get_selected_id()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись")
            return
        
        dialog = None
        if self.current_view == "cars":
            dialog = CarDialog(self, selected)
        elif self.current_view == "customers":
            dialog = CustomerDialog(self, selected)
        elif self.current_view == "tariffs":
            dialog = TariffDialog(self, selected)
        elif self.current_view == "contracts":
            dialog = ContractDialog(self, selected)
        elif self.current_view == "fines":
            dialog = FineDialog(self, selected)
        elif self.current_view == "maintenance":
            dialog = MaintenanceDialog(self, selected)
        
        if dialog:
            self.wait_window(dialog)
            if dialog.result:
                self._refresh()
    
    def _delete(self):
        selected = self._get_selected_id()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись")
            return
        
        if not messagebox.askyesno("Подтверждение", "Удалить запись?"):
            return
        
        conn = get_connection()
        cursor = conn.cursor()
        
        try:
            tables = {
                "cars": "cars",
                "customers": "customers",
                "tariffs": "tariffs",
                "contracts": "rental_contracts",
                "fines": "fines",
                "maintenance": "maintenance",
            }
            table = tables[self.current_view]
            cursor.execute(f"DELETE FROM {table} WHERE id = ?", (selected,))
            conn.commit()
            self._refresh()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
        finally:
            conn.close()
    
    def _search(self):
        query = self.search_var.get().strip()
        if not query:
            self._refresh()
            return
        
        conn = get_connection()
        cursor = conn.cursor()
        
        self.tree.delete(*self.tree.get_children())
        
        if self.current_view == "cars":
            cursor.execute("SELECT * FROM cars WHERE brand LIKE ? OR model LIKE ? OR license_plate LIKE ?", (f"%{query}%", f"%{query}%", f"%{query}%"))
            for row in cursor.fetchall():
                self.tree.insert('', tk.END, values=[row['id'], row['brand'], row['model'], row['year'], row['license_plate'], row['status'], row['daily_rate']])
        
        elif self.current_view == "customers":
            cursor.execute("SELECT * FROM customers WHERE last_name LIKE ? OR first_name LIKE ? OR phone LIKE ?", (f"%{query}%", f"%{query}%", f"%{query}%"))
            for row in cursor.fetchall():
                self.tree.insert('', tk.END, values=[row['id'], row['last_name'], row['first_name'], row['phone'], row['passport_number'], row['status']])
        
        elif self.current_view == "tariffs":
            cursor.execute("SELECT * FROM tariffs WHERE name LIKE ? OR description LIKE ?", (f"%{query}%", f"%{query}%"))
            for row in cursor.fetchall():
                self.tree.insert('', tk.END, values=[row['id'], row['name'], row['hourly_rate'], row['daily_rate'], row['deposit'], 'Да' if row['is_active'] else 'Нет'])
        
        conn.close()


if __name__ == "__main__":
    init_db()
    app = MainWindow()
    app.mainloop()
