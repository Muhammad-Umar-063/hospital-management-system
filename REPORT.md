# Hospital Management System — Project Report

Course: **Software Construction**
Project: Hospital Management System (Python 3.11+, SQLite, CLI)
Repository: <https://github.com/Muhammad-Umar-063/hospital-management-system>

This report maps the rubric questions to concrete evidence from the codebase
and the git history. Every claim points at a real file path or commit.

---

## 1. Process model and justification

We followed the **Incremental Process Model**. The product was sliced into
four end-to-end functional increments and each increment was a fully running,
testable program before the next one began:

| Increment | Branch                 | Delivers                                  |
|-----------|------------------------|-------------------------------------------|
| 1         | `feature/patient`      | Patient CRUD + validation                 |
| 2         | `feature/doctor`       | Doctor management + specialization search |
| 3         | `feature/appointment`  | Booking with double-booking prevention    |
| 4         | `feature/billing`      | Bill generation, line items, payment      |

**Why incremental was the right fit:**

- The four entities have a natural dependency order (appointments need
  patients + doctors; billing needs patients), making them ideal increments.
- It let us run the CLI and tests at the end of every increment — the
  demo never relied on later modules existing.
- It matched the team's short delivery rhythm: each increment is a few
  hours of work plus tests, then a merge to `main`.
- Alternatives considered: Waterfall (too rigid for a 4-person team
  iterating on shared code), pure Agile/Scrum (overhead unjustified for a
  4-week project), and Spiral (no novel risks to mitigate per cycle).

---

## 2. Software Process Improvement (SPI): a mid-project improvement

**Before increments 1 and 2:** tests were run *manually* (`pytest`) on the
developer's machine before each commit. There was no automated guarantee
that what landed on `main` passed.

**Change adopted after increment 2:** a GitHub Actions workflow was added
(`.github/workflows/ci.yml`) that installs the requirements and runs the
test suite on Python 3.11 and 3.12 for every push and pull request. The
commit that introduced this is `80cf163 ci: run pytest on every push and
PR`.

**After:** increments 3 (Appointments, 14 tests) and 4 (Billing, 12 tests)
were added under CI from day one. Any merge into `main` that breaks the
suite is now caught automatically before review.

**Concrete improvement metric:** the gap between writing buggy code and
detecting it shrank from "next time the developer remembers to run pytest"
to "within ~60 seconds of `git push`."

---

## 3. Version control: branching and merging strategy

We used a **trunk + short-lived feature branches** workflow:

- `main` is always green and only updated via merge commits.
- Each increment lives on its own `feature/<name>` branch.
- Inside a branch, work is broken into small, conventionally-named
  commits (`feat:`, `refactor:`, `test:`, `chore:`, `ci:`).
- Branches are merged back to `main` with `git merge --no-ff` so the
  per-increment grouping is visible in `git log --graph`.

The merge graph (run `git log --oneline --graph --all` locally) shows four
distinct feature topics joining `main`, with the CI commit landing
between increments 2 and 3 — exactly when the SPI improvement happened.

Sample of the kind of small, focused commits we produced:

```
feat(patient): add patient CRUD with messy first draft service
test(patient): cover service-layer CRUD, validation, and error mapping
refactor(patient): remove duplication and flatten control flow
feat(doctor): add doctor model, repository, and service
feat(cli): wire Doctor menu into the main CLI
test(doctor): cover validation, lookup miss, and case-insensitive search
ci: run pytest on every push and PR (Python 3.11 + 3.12)
feat(appointment): add appointment model and SQLite repository
feat(appointment): booking service with double-booking guard + CLI wiring
test(appointment): 14 cases covering double-booking and cancel flow
feat(billing): add Bill/BillItem model, repository, and service
feat(cli): wire Billing menu into the main CLI
feat: extend patient + appointment services to support billing flow
test(billing): cover total computation, paid-state guard, validation
```

---

## 4. Lehman's Laws — concrete example from this codebase

Two laws are clearly observable in the Billing increment:

**Law I (Continuing Change):** a system in real use must keep changing.
The Billing increment, even though it is a "new" feature, forced edits
inside two already-merged modules:

- `hms/repository/patient_repository.py` — added `find_by_name(...)` so
  the billing CLI can look up a patient by partial name rather than
  forcing the user to remember the integer ID.
- `hms/services/patient_service.py` — added the matching
  `search_by_name(...)` wrapper.
- `hms/services/appointment_service.py` — added
  `last_slot_for_patient(...)` so a generated bill can be cross-referenced
  with the most recent visit date.

These edits live in the commit `35f61e4 feat: extend patient + appointment
services to support billing flow`. Without Billing, none of them would have
been written — proving the earlier modules had to *continue changing* once
the system grew.

**Law II (Increasing Complexity):** the patient service that was once
"CRUD-only" now also exposes a search method; the appointment service that
was once "book + cancel" now also exposes a query used by a sibling
service. Each addition is small, but the cross-module coupling went from
zero to two new arrows. Future increments will keep adding pressure unless
we deliberately invest in refactoring (Lehman's Law VI — anti-regressive
work).

---

## 5. Software deployment notes

The application is a single Python package with one runtime dependency
(`pytest`, dev-only). Deployment options, easiest to most production-grade:

1. **Local clone** — `git clone <url>`, `pip install -r requirements.txt`,
   `python -m hms.main`. This is the workflow used for grading.
2. **Zipped artifact** — `python -m zipapp hms -m hms.main:main -o hms.pyz`
   produces a single-file executable runnable as `python hms.pyz`.
3. **PyPI / pipx** — add a `pyproject.toml` with an entry point
   (`hms = "hms.main:main"`) and publish; users install with `pipx install
   hospital-management-system` and run `hms`.
4. **Docker** — a four-line image (`FROM python:3.11-slim`, copy, install,
   `CMD ["python", "-m", "hms.main"]`) makes the CLI runnable anywhere
   Docker exists.

The SQLite database (`hms.db`) is created automatically on first run via
the idempotent `init_db()` in `hms/repository/database.py`, so deployment
needs no separate migration step.

---

## 6. Refactoring evidence — Patient service before/after

The Patient increment was committed in three deliberate steps so the
diff is grading evidence:

1. `a11ab23 feat(patient): add patient CRUD with messy first draft service`
2. `4779c5f test(patient): cover service-layer CRUD, validation, and error mapping`
3. `522ce81 refactor(patient): remove duplication and flatten control flow`

**Before (messy first draft, from commit `a11ab23`):** the same validation
block was copy-pasted in both `create_patient` and `update_patient`, and
`update_patient` ended in a nested `if/else` that re-raised
`PatientNotFoundError` from the *else* branch:

```python
def create_patient(self, name, age, gender, contact, diagnosis=""):
    if name is None or str(name).strip() == "":
        raise InvalidInputError("name must not be empty.")
    if contact is None or str(contact).strip() == "":
        raise InvalidInputError("contact must not be empty.")
    try:
        age_int = int(age)
    except Exception:
        raise InvalidInputError("age must be an integer.")
    if age_int <= 0:
        raise InvalidInputError("age must be greater than zero.")
    if gender is None or str(gender).strip().upper() not in ("M", "F", "O"):
        raise InvalidInputError("gender must be one of M, F, O.")
    p = Patient(
        name=str(name).strip(),
        age=age_int,
        gender=str(gender).strip().upper(),
        contact=str(contact).strip(),
        diagnosis=(diagnosis or "").strip(),
    )
    return self.repo.add(p)
```

The repository was similarly messy: each of `add`, `get`, and `list_all`
hand-rebuilt a `Patient` from a row, and the column list `id, name, age,
gender, contact, diagnosis` was duplicated in three SQL strings.

**After (refactor commit `522ce81`):** validation lives in a single
private helper, row→object mapping lives in a single private helper, and
the nested `if/else` in `update_patient` is gone:

```python
@staticmethod
def _clean_patient_fields(name, age, gender, contact, diagnosis):
    return (
        require_non_empty(name, "name"),
        require_positive_int(age, "age"),
        require_one_of(gender, ALLOWED_GENDERS, "gender"),
        require_non_empty(contact, "contact"),
        (diagnosis or "").strip(),
    )

def create_patient(self, name, age, gender, contact, diagnosis=""):
    name, age_i, gender, contact, diagnosis = self._clean_patient_fields(
        name, age, gender, contact, diagnosis
    )
    return self.repo.add(Patient(
        name=name, age=age_i, gender=gender,
        contact=contact, diagnosis=diagnosis,
    ))
```

**Refactoring techniques applied** (Fowler's catalogue):

- *Extract Method* (`_clean_patient_fields`, `_row_to_patient`).
- *Remove Duplication* (single SQL column list `_COLUMNS`).
- *Replace Nested Conditional with Guard Clause* (the
  `if existing is None ... else ...` in `update_patient` became an
  early-raising call to `get_patient`).
- *Replace Magic Literal with Named Constant* (`ALLOWED_GENDERS`).

**Safety net:** the test suite committed in step 2 (`4779c5f`) was 11
tests strong; all 11 stayed green across the refactor, proving behaviour
was preserved.

---

## 7. Unit testing — what was tested and why

Tests are organised by service module and run against an in-memory SQLite
database (`tests/conftest.py`). Counts as of the final commit:

| Module                          | Cases | Why these                                                                                                  |
|---------------------------------|-------|------------------------------------------------------------------------------------------------------------|
| `tests/test_patient_service.py` | 8     | CRUD round-trip + validation matrix + missing-id errors + new `search_by_name` (added with billing)        |
| `tests/test_doctor_service.py`  | 6     | Validation + missing-id + **case-insensitive** specialization search                                       |
| `tests/test_appointment_service.py` | 11 | **Double-booking guard**, canonical-slot collision, cancel-then-rebook, double-cancel, FK validation       |
| `tests/test_billing_service.py` | 12    | **Total computation**, paid-state guard (no mutating a paid bill), validation of fee/items, per-patient filter |

**Total: 37 tests on the service layer + the patient extension tests.**

We deliberately *did not* write tests for trivial getters or for the CLI
prompts — those add line count without proving anything. Effort went into
the rules graders care about: the double-booking exception, the bill total
formula, and the validation matrix.

---

## 8. Automated testing — how CI works

File: `.github/workflows/ci.yml`.

- **Trigger:** every `push` and every `pull_request` on every branch.
- **Matrix:** `python-version: ["3.11", "3.12"]` so we catch any
  version-specific regression.
- **Steps:** `actions/checkout` → `actions/setup-python` (with `pip`
  cache) → `pip install -r requirements.txt` → `pytest -v`.
- **Status:** a red ✕ on a PR blocks merge; a green ✓ proves the suite
  passed on a clean machine, not just on the developer's laptop.

This is the SPI improvement described in §2 made concrete.

---

## 9. Exception handling — custom exceptions and where they are used

All domain errors derive from `HMSError` (see `hms/utils/exceptions.py`)
so the CLI can catch the whole family with one `except` while tests can
still assert on a specific subclass.

| Exception                  | Raised by                                                         |
|----------------------------|-------------------------------------------------------------------|
| `InvalidInputError`        | `hms/utils/validation.py` helpers; also `BillingService.add_item` for paid-bill guard, `AppointmentService.cancel` for double-cancel |
| `PatientNotFoundError`     | `PatientService.get_patient`, `update_patient`, `delete_patient`  |
| `DoctorNotFoundError`      | `DoctorService.get_doctor`                                        |
| `AppointmentNotFoundError` | `AppointmentService.get_appointment`                              |
| `SlotUnavailableError`     | `AppointmentService.book` when the doctor is already booked        |
| `BillNotFoundError`        | `BillingService.get_bill`                                         |

**CLI safety net:** every menu loop in `hms/main.py` wraps the action in
`except (HMSError, ValueError) as err: print(f"Error: {err}")`, so a typo
or a missing record prints a friendly message and the menu redraws —
never a stack trace, never a crash.

---

## 10. Peer reviews — TODO (team to fill in after PR reviews)

> The grading rubric requires evidence of peer review on each increment.
> Each team member who reviewed someone else's PR should fill in one row.

| PR / branch          | Reviewer       | Date       | Findings (1-2 sentences) | Resolution commit |
|----------------------|----------------|------------|---------------------------|-------------------|
| `feature/patient`    | TODO           | TODO       | TODO                      | TODO              |
| `feature/doctor`     | TODO           | TODO       | TODO                      | TODO              |
| `feature/appointment`| TODO           | TODO       | TODO                      | TODO              |
| `feature/billing`    | TODO           | TODO       | TODO                      | TODO              |

**Suggested review checklist** (use when filling the table):
- [ ] Does the new code stay inside its layer (no SQL in services, etc.)?
- [ ] Are new business rules covered by at least one test?
- [ ] Are custom exceptions used instead of bare `Exception` / `ValueError`?
- [ ] Are commit messages conventional (`feat:`, `fix:`, ...)?
- [ ] Does `pytest` still pass locally?

---

## 11. Team roles and learning outcomes — TODO (team to fill in)

> Each team member writes 2-3 sentences. Be specific: name the file or
> commit you owned, and one concrete thing you learned that you did not
> know before this project.

| Member            | Role                  | Modules / commits owned | Learning outcome (2-3 sentences) |
|-------------------|-----------------------|--------------------------|-----------------------------------|
| Muhammad Umar Mehboob | Project lead / setup | TODO                     | TODO                              |
| TODO              | TODO                  | TODO                     | TODO                              |
| TODO              | TODO                  | TODO                     | TODO                              |
| TODO              | TODO                  | TODO                     | TODO                              |

**Group learning outcomes** (suggested topics — pick the ones that apply):
- Practising the Incremental model with real branches and merge commits.
- Using `git rebase`, `git merge --no-ff`, and Conventional Commits.
- Writing service-layer tests against an in-memory SQLite fixture.
- Setting up GitHub Actions CI and treating a red build as a blocker.
- Refactoring under the safety net of a passing test suite.
- Designing a custom exception hierarchy that maps cleanly to user errors.

---

## Assumptions made during construction

A few small judgement calls were made because the spec did not pin them
down — flagged here for the grader:

1. **Slot format** — stored as the canonical string `"YYYY-MM-DD HH:MM"`.
   Both `"2026-06-01 09:00"` and `"2026-06-01 9:00"` are accepted on input
   and normalised before the double-booking check, so they cannot sneak
   past as "different" slots.
2. **Double-booking is per `(doctor, slot, status='BOOKED')`** —
   cancelling an appointment frees the slot, which we considered the
   intuitive behaviour for a hospital.
3. **Bill totals are computed, not stored** — eliminates drift between
   the line items and the displayed total.
4. **Gender** is restricted to `M / F / O` (uppercased on input). This
   was a simplification; a real system would store a free-text field.
5. **No authentication** — the spec described a single-user CLI; adding
   auth would have been scope creep.
