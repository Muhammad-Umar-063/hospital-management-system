# Hospital Management System (HMS)

A small, layered Hospital Management System written in pure **Python 3.11+**
and the standard library (no ORM, no web framework). Built as a graded
university **Software Construction** project to demonstrate clean architecture,
incremental development, version control discipline, unit testing, CI, and
refactoring evidence.

---

## Features

| # | Module        | Capabilities                                                       |
|---|---------------|--------------------------------------------------------------------|
| 1 | Patients      | Create, view, list, update, delete; partial-name search            |
| 2 | Doctors       | Add, list, search by specialization (case-insensitive)             |
| 3 | Appointments  | Book, list (all / by patient), cancel; **double-booking blocked**  |
| 4 | Billing       | Generate a bill (consultation fee + line items), mark paid, total  |

Every menu action runs through the service layer; every error is a typed
custom exception caught by the CLI so bad input never crashes the program.

---

## Architecture

A strict three-layer design — the CLI talks to services, services talk to
repositories, repositories talk to SQLite. No layer reaches across.

```
hms/
  models/        # plain dataclasses: Patient, Doctor, Appointment, Bill, BillItem
  repository/    # SQLite data access, one repo per entity + db connection/init
  services/      # business logic: validation, booking rules, billing
  utils/         # custom exceptions + input validation helpers
  main.py        # menu-driven CLI entry point
tests/           # pytest unit tests (in-memory SQLite)
.github/workflows/ci.yml
```

**Rules enforced in the code:**

- `main.py` contains zero business logic; it only calls services.
- `services/` never opens a cursor; it only calls repositories.
- `repository/` never imports `services/`; data access is one-way.
- All input validation lives in `services/` (with helpers in
  `utils/validation.py`); repositories trust their inputs.

---

## Running the app

Requires Python 3.11 or newer.

```bash
# (optional) create a virtualenv
python3 -m venv .venv && source .venv/bin/activate

# install test dependencies
pip install -r requirements.txt

# launch the CLI (creates ./hms.db on first run)
python -m hms.main
```

You'll see the top-level menu:

```
=== Hospital Management System ===
1) Patients
2) Doctors
3) Appointments
4) Billing
0) Exit
```

Pick a sub-menu; every action prompts for the data it needs and prints a
result or a friendly error message.

---

## Running the tests

```bash
pytest -v
```

Tests use an in-memory SQLite database (via the `conn` fixture in
`tests/conftest.py`) so the suite is fast and leaves no files behind.

---

## Continuous integration

`.github/workflows/ci.yml` runs `pytest` on every push and pull request,
against Python 3.11 and 3.12. The badge will appear on the GitHub repo once
the first workflow run completes.

---

## Project layout (current tree)

```
.
├── .github/workflows/ci.yml
├── .gitignore
├── README.md
├── REPORT.md
├── requirements.txt
├── hms/
│   ├── __init__.py
│   ├── main.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── appointment.py
│   │   ├── bill.py
│   │   ├── doctor.py
│   │   └── patient.py
│   ├── repository/
│   │   ├── __init__.py
│   │   ├── appointment_repository.py
│   │   ├── bill_repository.py
│   │   ├── database.py
│   │   ├── doctor_repository.py
│   │   └── patient_repository.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── appointment_service.py
│   │   ├── billing_service.py
│   │   ├── doctor_service.py
│   │   └── patient_service.py
│   └── utils/
│       ├── __init__.py
│       ├── exceptions.py
│       └── validation.py
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_appointment_service.py
    ├── test_billing_service.py
    ├── test_doctor_service.py
    └── test_patient_service.py
```

---

## Screenshots

> _Add screenshots of the CLI here for submission — at minimum: top-level
> menu, a successful booking, a rejected double-booking, and a generated bill._

- `docs/screenshot_menu.png`
- `docs/screenshot_book_ok.png`
- `docs/screenshot_book_conflict.png`
- `docs/screenshot_bill.png`

---

## Course rubric mapping

The full write-up — process model, refactoring before/after, Lehman's-Law
evidence, peer-review template, and team roles — lives in
[`REPORT.md`](REPORT.md).
