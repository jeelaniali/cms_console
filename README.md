# Crime Management System — Python Console Application

A complete, production-quality **Python 3 + MySQL** console application demonstrating:

- OOP (Abstraction, Inheritance, Encapsulation, Polymorphism)
- DAO Pattern
- Service Layer Architecture
- bcrypt Password Hashing
- Role-Based Authentication (USER / OFFICER / STATION_HEAD)
- Session Management
- Custom Exception Hierarchy
- Python Logging (file + console)
- Input Validation with Regex
- SQL Injection Protection (parameterised queries only)

---

## Project Structure

```
CrimeManagementSystem/
├── main.py                        ← Entry point
├── requirements.txt
├── sql/
│   └── schema.sql                 ← Database schema
├── logs/
│   └── cms.log                    ← Runtime log (auto-created)
├── models/
│   ├── person.py                  ← Abstract base class (ABC)
│   ├── user.py
│   ├── officer.py
│   ├── station_head.py
│   └── incident.py
├── dao/
│   ├── db_connection.py           ← MySQL connection factory
│   ├── user_dao.py
│   ├── officer_dao.py
│   ├── incident_dao.py
│   └── station_head_dao.py
├── services/
│   ├── auth_service.py
│   ├── user_service.py
│   ├── officer_service.py
│   ├── incident_service.py
│   └── station_head_service.py
├── exceptions/
│   └── cms_exceptions.py
└── utils/
    ├── logger.py
    ├── password_utils.py
    └── validation.py
```

---

## Prerequisites

| Tool    | Version     |
|---------|-------------|
| Python  | 3.9+        |
| MySQL   | 8.0+        |
| pip     | latest      |

---

## Installation

### 1. Clone / download the project

```bash
cd CrimeManagementSystem
```

### 2. (Recommended) Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

---

## MySQL Setup

### 4. Log in to MySQL

```bash
mysql -u root -p
```

### 5. Run the schema script

```sql
SOURCE /full/path/to/CrimeManagementSystem/sql/schema.sql;
```

Or from the shell:

```bash
mysql -u root -p < sql/schema.sql
```

### 6. Update database credentials

Open `dao/db_connection.py` and update:

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",       # ← your MySQL username
    "password": "root",   # ← your MySQL password
    "database": "cms_db",
    ...
}
```

---

## Running the Application

```bash
python main.py
```

On first run, the application automatically seeds the default Station Head:

```
Username : admin
Password : admin123
```

---

## Sample Console Output

```
==================================================
      CRIME MANAGEMENT SYSTEM  –  MAIN MENU
==================================================
  1. Register User
  2. User Login
  3. Officer Login
  4. Station Head Login
  5. Exit

  Choose an option: 1

==================================================
  USER REGISTRATION
==================================================
  Full Name: Ravi Kumar
  Address: 12, Anna Nagar, Chennai
  Date of Birth (DD-MM-YYYY): 15-08-1995
  Aadhaar Number (12 digits): 987654321098
  PAN Number (e.g. ABCDE1234F): ABCDE1234F
  Email: ravi@example.com
  Password: ********
  Confirm Password: ********

  [✓] Registration successful! Your User ID is: 1
```

---

## Status Flow Rules

```
INITIATED  →  ACTIVE  →  CLOSED  →  VERIFIED
```

| Transition         | Who Does It    | How                       |
|--------------------|----------------|---------------------------|
| INITIATED → ACTIVE | Station Head   | Assign Incident (menu 6)  |
| ACTIVE → CLOSED    | Officer        | Close Incident (menu 3)   |
| CLOSED → VERIFIED  | Station Head   | Verify Incident (menu 7)  |

Any other transition raises a `CMSException`.

---

## OOP Concepts Explained

### Abstraction

`models/person.py` defines `Person` as an abstract class using `ABC` and `@abstractmethod`:

```python
class Person(ABC):
    @abstractmethod
    def display_details(self) -> None: ...

    @abstractmethod
    def get_role(self) -> str: ...
```

This forces every subclass to implement these methods; you cannot instantiate `Person` directly.

### Inheritance

```
Person (ABC)
├── User          → citizen who reports incidents
├── Officer       → police officer who investigates
└── StationHead   → administrator
```

Each subclass calls `super().__init__(name)` and inherits `_name` and `name` property.

### Encapsulation

Private attributes are prefixed with `__` (Python name-mangling):

```python
class User(Person):
    def __init__(self, ...):
        self.__password_hash = password_hash  # private

    @property
    def password_hash(self) -> str:
        return self.__password_hash           # controlled access
```

The password hash can never be set externally after construction.

### Polymorphism

All three subclasses implement `display_details()` differently:

```python
user.display_details()         # shows email, DOB, Aadhaar (masked), PAN
officer.display_details()      # shows rank, username, active_cases
station_head.display_details() # shows head_id, username, role
```

---

## Security Implementation

### bcrypt Password Hashing

- `utils/password_utils.py` wraps `bcrypt.hashpw()` with salt rounds=12.
- Plaintext passwords are **never stored** anywhere.
- Verification uses `bcrypt.checkpw()` — timing-safe.

### SQL Injection Protection

Every query uses parameterised placeholders:

```python
cursor.execute(
    "SELECT * FROM users WHERE email = %s",
    (email,)          # tuple of params — never string-concatenated
)
```

### Role-Based Session Management

After login, the application holds the typed model object:

```python
current_user    : User
current_officer : Officer
current_head    : StationHead
```

Each menu is only reachable after the corresponding login.

---

## Logging

Logs are written to `logs/cms.log`:

```
2025-01-15 10:23:45 | INFO     | user_service              | New user registered: ID=1, email='ravi@example.com'
2025-01-15 10:24:10 | INFO     | auth_service              | User 'ravi@example.com' logged in successfully.
2025-01-15 10:24:33 | INFO     | incident_service          | Incident created: ID=1, title='Laptop Stolen'
2025-01-15 10:30:00 | WARNING  | auth_service              | Failed officer login attempt for username='unknown'
```

---

## Custom Exceptions

| Exception                | Raised When                                 |
|--------------------------|---------------------------------------------|
| `CMSException`           | Base; general system errors                 |
| `ValidationException`    | Input fails format/business rules           |
| `DatabaseException`      | MySQL query/connection error                |
| `AuthenticationException`| Wrong credentials                           |
| `AuthorizationException` | Forbidden action for current role           |
| `UserNotFoundException`  | User ID lookup returns nothing              |
| `OfficerNotFoundException`| Officer ID lookup returns nothing          |
| `IncidentNotFoundException`| Incident ID lookup returns nothing        |

---

## Validation Rules

| Field    | Rule                                                        |
|----------|-------------------------------------------------------------|
| Aadhaar  | Exactly 12 digits                                           |
| PAN      | Regex `^[A-Z]{5}\d{4}[A-Z]$`                               |
| Email    | Standard email regex                                        |
| Password | ≥8 chars, uppercase, lowercase, digit, special character    |
| DOB      | DD-MM-YYYY, must be in the past                             |
| Title    | Non-empty                                                   |
| Desc     | Non-empty                                                   |
