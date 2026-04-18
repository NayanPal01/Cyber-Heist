import sqlite3
import random
from datetime import datetime, timedelta

def create_database():
    print("Initiating Project Database Build...")
    
    # 1. Connect to SQLite file (creates it if it doesn't exist)
    conn = sqlite3.connect('heist.db')
    cursor = conn.cursor()

    # 2. Setup the Schema (The Structure of our logic)
    print("Building schema...")
    cursor.executescript('''
        DROP TABLE IF EXISTS employees;
        DROP TABLE IF EXISTS server_logs;
        DROP TABLE IF EXISTS vpn_connections;

        CREATE TABLE employees (
            employee_id INTEGER PRIMARY KEY,
            first_name TEXT,
            last_name TEXT,
            department TEXT
        );

        CREATE TABLE server_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip_address TEXT,
            access_time DATETIME,
            action TEXT,
            file_accessed TEXT
        );

        CREATE TABLE vpn_connections (
            connection_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            assigned_ip TEXT,
            login_time DATETIME
        );
    ''')
    
    # 3. Generate "Noise" Data (The fake distractors)
    print("Generating noise data...")
    departments = ['Engineering', 'Marketing', 'HR', 'Sales', 'IT']
    first_names = ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve', 'Frank', 'Grace', 'Heidi', 'Nayan', 'Jack']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis']

    # Insert random employees (IDs 101 to 150)
    for i in range(101, 151):
        fn = random.choice(first_names)
        ln = random.choice(last_names)
        dept = random.choice(departments)
        cursor.execute('INSERT INTO employees (employee_id, first_name, last_name, department) VALUES (?, ?, ?, ?)', 
                       (i, fn, ln, dept))

    # Insert noise VPN logs and Server logs
    for _ in range(200):
        fake_ip = f"192.168.1.{random.randint(10, 99)}"
        emp_id = random.randint(101, 150)
        # Random time between 00:00 and 06:00
        t = datetime(2026, 4, 18, random.randint(0,6), random.randint(0,59))
        
        cursor.execute("INSERT INTO vpn_connections (employee_id, assigned_ip, login_time) VALUES (?, ?, ?)", 
                       (emp_id, fake_ip, t))
        cursor.execute("INSERT INTO server_logs (ip_address, access_time, action, file_accessed) VALUES (?, ?, ?, ?)", 
                       (fake_ip, t + timedelta(minutes=5), 'DOWNLOAD', 'marketing_assets.zip'))


    # 4. INJECT THE STORY CLUES (The Signal)
    print("Injecting story clues...")
    # The Culprit
    hacker_id = 142 
    cursor.execute("UPDATE employees SET first_name = 'Victor', last_name = 'Shadow', department = 'IT' WHERE employee_id = ?", (hacker_id,))
    
    # The VPN Connection Clue (Assigned IP 10.0.0.99)
    hacker_ip = "10.0.0.99"
    hacker_time = datetime(2026, 4, 18, 2, 14, 0) # 2:14 AM
    cursor.execute("INSERT INTO vpn_connections (employee_id, assigned_ip, login_time) VALUES (?, ?, ?)", 
                   (hacker_id, hacker_ip, hacker_time))

    # The Server Log Clue (Downloading the secret project from that IP)
    server_time = datetime(2026, 4, 18, 2, 17, 45) # 2:17 AM
    cursor.execute("INSERT INTO server_logs (ip_address, access_time, action, file_accessed) VALUES (?, ?, ?, ?)", 
                   (hacker_ip, server_time, 'DOWNLOAD', 'project_zenith_source.zip'))

    conn.commit()
    conn.close()
    print("Database built successfully into 'heist.db'!")

if __name__ == '__main__':
    create_database()
