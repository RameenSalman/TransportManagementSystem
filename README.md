

# Transport Management System (TMS)

## Overview

Transport Management System (TMS) is a desktop application built with **Python (PyQt5)** and **SQL Server** for managing transport operations. It supports multiple user roles and handles fleet management, trip assignments, passenger bookings, billing, maintenance, and tracking in a structured and scalable architecture.

---

## Features

* Role-based access (Admin, Driver, Passenger, Maintenance)
* Vehicle, driver, and route management
* Assignment and schedule generation
* Passenger booking with capacity checks
* Automated billing and payment tracking
* Fuel and maintenance logging
* GPS-style tracking logs
* Centralized dashboard per role

---

## Tech Stack

* Python
* PyQt5 (Desktop UI)
* SQL Server (pyodbc)
* bcrypt (authentication security)
* matplotlib (reports/visualization)

---

## System Modules

* **Admin:** Fleet, routes, assignments, schedules, tracking, reports
* **Driver:** View schedules, report issues
* **Passenger:** Book transport, view and pay bills
* **Maintenance:** Manage repair requests and completion

---

## Architecture

Layered MVC-style structure:
UI (PyQt5 Views) → Controllers → Services (business logic) → Models (SQL access) → Database layer

---

## Database

* 13 normalized tables including users, vehicles, drivers, routes, bookings, payments, and maintenance
* SQL Server-based schema with transactional operations for assignments, bookings, and payments

---

## Setup Instructions

### Requirements

* Python 3.10+
* SQL Server (localhost\SQLEXPRESS)
* ODBC Driver 17 for SQL Server

### Installation

```bash
pip install -r requirements.txt
```

### Run Project

```bash
python setup_database.py
python main.py
```

---

## Default Logins

* admin / Pass@123 (Administrator)
* passenger01 / Pass@123 (Passenger)
* maint01 / Pass@123 (Maintenance)
* driver accounts created via script

---

## Key Workflows

* Admin creates assignment → system auto-generates schedule
* Passenger books trip → system checks capacity and generates fee
* Payment updates balances automatically
* Driver reports issues → maintenance workflow triggered

---

## Security

* bcrypt password hashing
* Parameterized SQL queries (SQL injection protection)
* Environment-based DB configuration support

---

## Output

* Role-based dashboards
* Booking and billing system
* Maintenance tracking
* Operational reports

---

## Note

This is a full-stack desktop simulation of a real-world transport management system designed for enterprise workflow demonstration and academic use.
