"""CLI entry point for the Hospital Management System.

Run with ``python -m hms.main``. The CLI owns no business rules: every menu
action calls into a service. Exceptions from the :mod:`hms.utils.exceptions`
hierarchy are caught and shown as friendly messages so a typo never crashes
the program.
"""

from __future__ import annotations

from hms.repository.appointment_repository import AppointmentRepository
from hms.repository.bill_repository import BillRepository
from hms.repository.database import get_connection, init_db
from hms.repository.doctor_repository import DoctorRepository
from hms.repository.patient_repository import PatientRepository
from hms.services.appointment_service import AppointmentService
from hms.services.billing_service import BillingService
from hms.services.doctor_service import DoctorService
from hms.services.patient_service import PatientService
from hms.utils.exceptions import HMSError


def _prompt(label: str) -> str:
    return input(f"{label}: ").strip()


def _patient_menu(patients: PatientService) -> None:
    while True:
        print(
            "\n--- Patient Management ---\n"
            "1) Add patient\n"
            "2) View patient\n"
            "3) List patients\n"
            "4) Update patient\n"
            "5) Delete patient\n"
            "0) Back"
        )
        choice = _prompt("Choose")
        try:
            if choice == "1":
                p = patients.create_patient(
                    name=_prompt("Name"),
                    age=_prompt("Age"),
                    gender=_prompt("Gender (M/F/O)"),
                    contact=_prompt("Contact"),
                    diagnosis=_prompt("Diagnosis (optional)"),
                )
                print(f"Created patient #{p.id}.")
            elif choice == "2":
                p = patients.get_patient(int(_prompt("Patient id")))
                print(p)
            elif choice == "3":
                for p in patients.list_patients():
                    print(p)
            elif choice == "4":
                pid = int(_prompt("Patient id"))
                p = patients.update_patient(
                    patient_id=pid,
                    name=_prompt("Name"),
                    age=_prompt("Age"),
                    gender=_prompt("Gender (M/F/O)"),
                    contact=_prompt("Contact"),
                    diagnosis=_prompt("Diagnosis"),
                )
                print(f"Updated patient #{p.id}.")
            elif choice == "5":
                patients.delete_patient(int(_prompt("Patient id")))
                print("Deleted.")
            elif choice == "0":
                return
            else:
                print("Unknown option.")
        except (HMSError, ValueError) as err:
            print(f"Error: {err}")


def _doctor_menu(doctors: DoctorService) -> None:
    while True:
        print(
            "\n--- Doctor Management ---\n"
            "1) Add doctor\n"
            "2) List doctors\n"
            "3) Search by specialization\n"
            "0) Back"
        )
        choice = _prompt("Choose")
        try:
            if choice == "1":
                d = doctors.add_doctor(
                    name=_prompt("Name"),
                    specialization=_prompt("Specialization"),
                )
                print(f"Created doctor #{d.id}.")
            elif choice == "2":
                for d in doctors.list_doctors():
                    print(d)
            elif choice == "3":
                spec = _prompt("Specialization")
                for d in doctors.search_by_specialization(spec):
                    print(d)
            elif choice == "0":
                return
            else:
                print("Unknown option.")
        except (HMSError, ValueError) as err:
            print(f"Error: {err}")


def _appointment_menu(appointments: AppointmentService) -> None:
    while True:
        print(
            "\n--- Appointments ---\n"
            "1) Book appointment\n"
            "2) List all appointments\n"
            "3) List appointments for patient\n"
            "4) Cancel appointment\n"
            "0) Back"
        )
        choice = _prompt("Choose")
        try:
            if choice == "1":
                a = appointments.book(
                    patient_id=int(_prompt("Patient id")),
                    doctor_id=int(_prompt("Doctor id")),
                    slot=_prompt("Slot (YYYY-MM-DD HH:MM)"),
                )
                print(f"Booked appointment #{a.id} at {a.slot}.")
            elif choice == "2":
                for a in appointments.list_appointments():
                    print(a)
            elif choice == "3":
                pid = int(_prompt("Patient id"))
                for a in appointments.list_for_patient(pid):
                    print(a)
            elif choice == "4":
                a = appointments.cancel(int(_prompt("Appointment id")))
                print(f"Cancelled appointment #{a.id}.")
            elif choice == "0":
                return
            else:
                print("Unknown option.")
        except (HMSError, ValueError) as err:
            print(f"Error: {err}")


def _billing_menu(billing: BillingService) -> None:
    while True:
        print(
            "\n--- Billing ---\n"
            "1) Generate bill\n"
            "2) View bill\n"
            "3) List bills for patient\n"
            "4) Add line item to bill\n"
            "5) Mark bill paid\n"
            "0) Back"
        )
        choice = _prompt("Choose")
        try:
            if choice == "1":
                pid = int(_prompt("Patient id"))
                fee = _prompt("Consultation fee")
                items: list = []
                while _prompt("Add line item? (y/N)").lower() == "y":
                    items.append(
                        (_prompt("  Description"), _prompt("  Amount"))
                    )
                bill = billing.generate_bill(pid, fee, items)
                print(f"Created bill #{bill.id} (total = {bill.total:.2f}).")
            elif choice == "2":
                bill = billing.get_bill(int(_prompt("Bill id")))
                print(bill)
                print(f"  total = {bill.total:.2f}")
            elif choice == "3":
                pid = int(_prompt("Patient id"))
                for bill in billing.list_for_patient(pid):
                    print(f"#{bill.id}: total={bill.total:.2f} paid={bill.paid}")
            elif choice == "4":
                bill = billing.add_item(
                    bill_id=int(_prompt("Bill id")),
                    description=_prompt("Description"),
                    amount=_prompt("Amount"),
                )
                print(f"Updated total = {bill.total:.2f}.")
            elif choice == "5":
                bill = billing.mark_paid(int(_prompt("Bill id")))
                print(f"Bill #{bill.id} marked paid.")
            elif choice == "0":
                return
            else:
                print("Unknown option.")
        except (HMSError, ValueError) as err:
            print(f"Error: {err}")


def main() -> None:
    """Application entry point."""
    conn = get_connection()
    init_db(conn)
    patients = PatientService(PatientRepository(conn))
    doctors = DoctorService(DoctorRepository(conn))
    appointments = AppointmentService(
        AppointmentRepository(conn), patients, doctors
    )
    billing = BillingService(BillRepository(conn), patients)
    while True:
        print(
            "\n=== Hospital Management System ===\n"
            "1) Patients\n"
            "2) Doctors\n"
            "3) Appointments\n"
            "4) Billing\n"
            "0) Exit"
        )
        choice = _prompt("Choose")
        if choice == "1":
            _patient_menu(patients)
        elif choice == "2":
            _doctor_menu(doctors)
        elif choice == "3":
            _appointment_menu(appointments)
        elif choice == "4":
            _billing_menu(billing)
        elif choice == "0":
            print("Bye.")
            return
        else:
            print("Unknown option.")


if __name__ == "__main__":
    main()
