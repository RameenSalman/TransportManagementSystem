import pathlib
import re
import pyodbc
from config import (
    MSSQL_DATABASE,
    MSSQL_DRIVER,
    MSSQL_SERVER,
    MSSQL_TRUSTED_CONNECTION,
    MSSQL_USERNAME,
    MSSQL_PASSWORD,
    build_connection_string,
)
from utils.hashing import hash_password
from database.db_handler import DatabaseHandler

_SCRIPT_DIR = pathlib.Path(__file__).resolve().parent

def build_master_connection_string() -> str:
    parts = [
        f'DRIVER={{{MSSQL_DRIVER}}}',
        f'SERVER={MSSQL_SERVER}',
        'DATABASE=master',
        'Encrypt=no',
        'TrustServerCertificate=yes',
    ]
    if MSSQL_TRUSTED_CONNECTION:
        parts.append('Trusted_Connection=yes')
    else:
        parts.append(f'UID={MSSQL_USERNAME}')
        parts.append(f'PWD={MSSQL_PASSWORD}')
    return ';'.join(parts) + ';'

def create_database_if_missing():
    conn = pyodbc.connect(build_master_connection_string(), autocommit=True)
    cursor = conn.cursor()
    try:
        cursor.execute(f"IF DB_ID(N'{MSSQL_DATABASE}') IS NULL CREATE DATABASE [{MSSQL_DATABASE}]")
    finally:
        cursor.close()
        conn.close()

def split_batches(sql_text: str):
    return [batch.strip() for batch in re.split(r'^\s*GO\s*$', sql_text, flags=re.MULTILINE | re.IGNORECASE) if batch.strip()]

def create_schema():
    with open(_SCRIPT_DIR / 'database' / 'schema.sql', 'r', encoding='utf-8') as file:
        schema_sql = file.read()
    
    conn = pyodbc.connect(build_connection_string(), autocommit=False)
    cursor = conn.cursor()
    try:
        for batch in split_batches(schema_sql):
            cursor.execute(batch)
        conn.commit()
    except Exception as e:
        print(f"Error creating schema: {e}")
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

def seed_data():
    db = DatabaseHandler()
    pass_hash = hash_password('Pass@123')

    # Seed Users
    users = [
        ('admin', pass_hash, 'Administrator'),
        ('driver01', pass_hash, 'Driver'),
        ('student01', pass_hash, 'Passenger'),
        ('maint01', pass_hash, 'Maintenance'),
    ]
    for username, p_hash, role in users:
        db.execute_query(
            "IF NOT EXISTS (SELECT 1 FROM users WHERE username = ?) "
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, username, p_hash, role)
        )

    # Seed Vehicles
    vehicles = [
        ('ABC-1234', 'Toyota', 'HiAce', 2020, 15, 'Available', 135000, 'Diesel'),
        ('DEF-5678', 'Suzuki', 'Ravi', 2018, 2, 'Available', 98000, 'Petrol'),
        ('GHI-9012', 'Honda', 'Civic', 2019, 4, 'Maintenance', 112500, 'Petrol'),
    ]
    for plate, make, model, year, cap, status, mil, f_type in vehicles:
        db.execute_query(
            "IF NOT EXISTS (SELECT 1 FROM vehicles WHERE plate_number = ?) "
            "INSERT INTO vehicles (plate_number, make, model, year, capacity, status, mileage, fuel_type) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (plate, plate, make, model, year, cap, status, mil, f_type)
        )

    # Seed Drivers linked to users
    drivers = [
        ('driver01', 'Ahmed Khan', 'DR-001', '+92 300 1112223', 'Available', 1),
    ]
    for uname, name, lic, ph, status, v_id in drivers:
        u_id = db.execute_scalar("SELECT id FROM users WHERE username = ?", (uname,))
        db.execute_query(
            "IF NOT EXISTS (SELECT 1 FROM drivers WHERE license_number = ?) "
            "INSERT INTO drivers (user_id, name, license_number, phone, status, assigned_vehicle_id) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (lic, u_id, name, lic, ph, status, v_id)
        )

    # Seed Passengers linked to users
    passengers = [
        ('student01', 'John Doe', '+92 333 4445556', 500.00),
    ]
    for uname, name, ph, bal in passengers:
        u_id = db.execute_scalar("SELECT id FROM users WHERE username = ?", (uname,))
        db.execute_query(
            "IF NOT EXISTS (SELECT 1 FROM passengers WHERE user_id = ?) "
            "INSERT INTO passengers (user_id, name, phone, outstanding_balance) VALUES (?, ?, ?, ?)",
            (u_id, u_id, name, ph, bal)
        )

    # Seed Routes
    routes = [
        ('Islamabad', 'Peshawar', 180.50, 210),
        ('Lahore', 'Islamabad', 380.00, 360),
    ]
    for orig, dest, dist, dur in routes:
        db.execute_query(
            "IF NOT EXISTS (SELECT 1 FROM routes WHERE origin = ? AND destination = ?) "
            "INSERT INTO routes (origin, destination, distance_km, duration_minutes) VALUES (?, ?, ?, ?)",
            (orig, dest, orig, dest, dist, dur)
        )

def main():
    print('Checking database...')
    create_database_if_missing()
    print('Applying schema...')
    create_schema()
    print('Seeding enterprise data...')
    seed_data()
    print('System initialized successfully.')

if __name__ == '__main__':
    main()
