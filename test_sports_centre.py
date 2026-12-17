import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from sportscentre import Booking, DataStore, FitnessClass, Member, SportsCentre
from sportscentre.exceptions import (AlreadyBookedError, ClassFullError,
    MembershipExpiredError, NotBookedError, NotFoundError)

TODAY = date(2027, 1, 5)


def member(name="Ana Silva", email="ana@example.com", plan="student", expiry=date(2027, 1, 10)):
    return Member("M1001", name, email, plan, expiry)


def spin(capacity=2, day="Monday", time="18:00"):
    return FitnessClass("C101", "Spin", "Leo Costa", day, time, capacity)


def make_centre():
    centre = SportsCentre("Test")
    centre.add_class(spin(1))
    centre.create_class("Yoga", "Mia", "Tuesday", "07:30", 10)
    for name, plan, months in [("Ana", "student", 3), ("Ben", "staff", 3),
                               ("Chloe", "public", 1), ("Dan Wu", "student", 1)]:
        email = name.split()[0] + "@example.com"
        centre.register_member(name, email, plan, months, TODAY)
    centre.find_member("M1003").expiry_date = date(2026, 12, 1)
    return centre


class CentreTests(unittest.TestCase):
    def test_member_validation(self):
        self.assertRaises(ValueError, member, name="   ")
        self.assertRaises(ValueError, member, email="ana.example.com")
        self.assertRaises(ValueError, member, plan="gold")
        ana = member("  Ana Silva ", plan=" Student ")
        self.assertEqual((ana.name, ana.plan), ("Ana Silva", "student"))
        self.assertEqual(member(plan="staff").monthly_fee, 25)
        self.assertTrue(Member.is_valid_email("ana@example.com"))
        for email in ("ana@example", "a na@example.com"):
            self.assertFalse(Member.is_valid_email(email))

    def test_member_renewal(self):
        start = date(2027, 1, 1)
        ana = member()
        self.assertTrue(ana.is_active(date(2027, 1, 10)))
        self.assertFalse(ana.is_active(date(2027, 1, 11)))
        self.assertEqual(ana.days_left(start), 9)
        self.assertEqual(ana.renew(2, start), 30)
        self.assertEqual(ana.expiry_date, date(2027, 3, 11))

        expired = member(expiry=date(2026, 11, 1))
        expired.renew(1, start)
        self.assertEqual(expired.expiry_date, date(2027, 1, 31))
        for months in (0, 13):
            self.assertRaises(ValueError, ana.renew, months, start)

    def test_member_row_round_trip(self):
        ana = member("O'Neill, Ana")
        row = ana.to_row()
        self.assertEqual(row["expiry_date"], "2027-01-10")
        self.assertEqual(vars(Member.from_row(row)), vars(ana))
    def test_class_capacity_and_waiting_list(self):
        session = spin(day="monday", time=" 07:30 ")
        self.assertEqual((session.day, session.start_time), ("Monday", "07:30"))
        for person in ("M1001", "M1002"):
            session.add_member(person)
        self.assertTrue(session.is_full())
        self.assertEqual(session.spaces_left(), 0)
        self.assertRaises(ClassFullError, session.add_member, "M1003")
        with self.assertRaises(ValueError):
            session.capacity = 1

        for person in ("M1003", "M1004"):
            session.add_to_waiting_list(person)
        self.assertEqual(session.waiting_ids(), ["M1003", "M1004"])
        self.assertTrue(session.has_member("M1004"))
        self.assertEqual(session.remove_member("M1001"), "M1003")
        self.assertEqual(session.booked_ids(), ["M1002", "M1003"])
        self.assertEqual(session.waiting_ids(), ["M1004"])
        self.assertIsNone(session.remove_member("M1004"))
        self.assertEqual(session.occupancy(), 100)

    def test_class_validation(self):
        for capacity in ("0", "abc"):
            self.assertRaises(ValueError, spin, capacity)
        for time in ("25:00", "9am", "18:5", "18:60"):
            self.assertRaises(ValueError, spin, time=time)
        self.assertRaises(ValueError, spin, day="Funday")

    def test_class_row_round_trip(self):
        original = spin(12)
        self.assertEqual(vars(FitnessClass.from_row(original.to_row())), vars(original))
    def test_error_messages_are_readable(self):
        self.assertIn("Ana Silva", str(AlreadyBookedError("Ana Silva", "Yoga", False)))
        self.assertIn("waiting list", str(AlreadyBookedError("Ana", "Yoga", True)))
        self.assertIn("2026-11-01", str(MembershipExpiredError("Ana", date(2026, 11, 1))))
        self.assertEqual(str(NotFoundError("member", "M9999")), "No member with ID M9999 was found.")
        self.assertEqual(str(ClassFullError("Spin", 4)), "Spin is full (4 places).")

    def test_booking_status_changes(self):
        booking = Booking("B1001", "M1001", "C101", TODAY, "waiting")
        self.assertTrue(booking.is_active())
        booking.confirm()
        self.assertEqual(booking.status, "confirmed")
        self.assertRaises(ValueError, booking.confirm)
        self.assertEqual(vars(Booking.from_row(booking.to_row())), vars(booking))
        booking.cancel()
        self.assertFalse(booking.is_active())
        self.assertRaises(ValueError, booking.cancel)
        self.assertRaises(ValueError, Booking, "B1002", "M1001", "C101", TODAY, "maybe")

    def test_booking_rules(self):
        centre = make_centre()
        book = centre.book
        ana = book(" m1001 ", "c102", TODAY)
        self.assertEqual((ana.member_id, ana.status), ("M1001", "confirmed"))
        self.assertRaises(AlreadyBookedError, book, "M1001", "C102", TODAY)
        self.assertRaises(MembershipExpiredError, book, "M1003", "C102", TODAY)
        self.assertRaises(NotFoundError, book, "M9999", "C102", TODAY)
        self.assertRaises(NotFoundError, book, "M1001", "C999", TODAY)
        self.assertRaises(ValueError, centre.add_member, member())
        book("M1001", "C101", TODAY)
        self.assertRaises(ClassFullError, book, "M1002", "C101", TODAY)

    def test_cancel_promotes_waiting_member(self):
        centre = make_centre()
        ana = centre.book("M1001", "C101", TODAY)
        ben = centre.book("M1002", "C101", TODAY, join_waiting_list=True)
        self.assertEqual(ben.status, "waiting")
        with self.assertRaises(AlreadyBookedError):
            centre.book("M1002", "C101", TODAY, join_waiting_list=True)

        self.assertIs(centre.cancel_booking("M1001", "C101"), ben)
        self.assertEqual((ana.status, ben.status), ("cancelled", "confirmed"))
        self.assertEqual(ben.member_id, "M1002")
        session = centre.find_class("C101")
        self.assertEqual((session.booked_ids(), session.waiting_ids()), (["M1002"], []))
        self.assertEqual(centre.active_bookings_for("M1001"), [])
        self.assertEqual(centre.active_bookings_for("M1002"), [ben])
        self.assertRaises(NotBookedError, centre.cancel_booking, "M1001", "C101")
        self.assertIsNone(centre.cancel_booking("M1002", "C101"))

    def test_registration_and_new_ids(self):
        centre = make_centre()
        eva = centre.register_member("Eva", "eva@example.com", "staff", 3, TODAY)
        self.assertEqual((eva.member_id, eva.expiry_date), ("M1005", date(2027, 4, 5)))
        with self.assertRaises(ValueError):
            centre.register_member("Eva", "eva@example", "staff", 1, TODAY)
        self.assertEqual(len(centre.members), 5)
        pilates = centre.create_class("Pilates", "Mia", "friday", "12:15", 8)
        self.assertEqual(pilates.class_id, "C103")
        self.assertEqual(centre.book("M1001", "C103", TODAY).booking_id, "B1001")
        self.assertEqual(centre.renew_membership("m1003", 2, TODAY), 70)
        self.assertTrue(centre.find_member("M1003").is_active(TODAY))

    def test_timetable_and_report(self):
        centre = make_centre()
        centre.create_class("Boxing", "Sam", "Monday", "07:00", 6)
        order = [session.class_id for session in centre.timetable()]
        self.assertEqual(order, ["C103", "C101", "C102"])
        centre.book("M1001", "C101", TODAY)
        self.assertEqual([m.name for m in centre.expiring_members(TODAY, 30)], ["Dan Wu"])
        self.assertEqual(centre.monthly_income(TODAY), {"student": 30, "staff": 25, "public": 0})
        report = centre.build_report(TODAY)
        for text in ("Spin", "FULL", "Dan Wu", "55.00"):
            self.assertIn(text, report)


class StorageTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "data"
        self.store = DataStore(self.folder)

    def test_save_and_load_round_trip(self):
        centre = make_centre()
        centre.find_member("M1002").name = "O'Neill, Ana"
        centre.find_member("M1004").name = "José Núñez"
        for person in ("M1001", "M1002", "M1004"):
            centre.book(person, "C101", TODAY, join_waiting_list=True)
        centre.book("M1002", "C102", TODAY)
        centre.cancel_booking("M1002", "C102")
        self.store.save_centre(centre)
        loaded = self.store.load_centre("Test")
        self.assertFalse(self.store.warnings)
        for key, person in centre.members.items():
            self.assertEqual(loaded.find_member(key).name, person.name)
        session = loaded.find_class("C101")
        self.assertEqual(session.booked_ids(), ["M1001"])
        self.assertEqual(session.waiting_ids(), ["M1002", "M1004"])
        states = [b.status for b in loaded.bookings]
        self.assertEqual(states, ["confirmed", "waiting", "waiting", "cancelled"])
        self.assertFalse(list(self.folder.glob("*.tmp")))

    def test_bad_rows_are_skipped(self):
        self.store.save_centre(make_centre())
        self.append("members", "M1005,Ben,b@example.com,staff,30/06/2027\nM1006,Chloe")
        self.append("classes", "C103,Yoga,Mia,Someday,07:30,10")
        self.append("bookings", "B1001,M1001,C101,2027-01-02,confirmed")
        self.append("bookings", "B1002,M1005,C101,2027-01-02,confirmed")
        saved = self.store.load_centre("Test")
        self.assertEqual((len(saved.members), len(saved.classes)), (4, 2))
        self.assertEqual([b.booking_id for b in saved.bookings], ["B1001"])
        warnings = self.store.warnings
        self.assertEqual(len(warnings), 4)
        self.assertIn("members.csv line 6", warnings[0])
        self.assertIn("M1005", warnings[-1])

    def append(self, table, rows):
        with (self.folder / f"{table}.csv").open("a", encoding="utf-8") as file:
            print(rows, file=file)

    def test_missing_files_start_empty(self):
        centre = self.store.load_centre("Test")
        self.assertFalse(centre.members)
        self.assertEqual(len(self.store.warnings), 3)
        self.store.save_centre(centre)
        self.assertTrue((self.folder / "members.csv").exists())

    def test_log_and_reports(self):
        self.assertEqual(self.store.recent_activity(), [])
        for i in range(1, 13):
            self.store.log(f"event {i}")
        recent = self.store.recent_activity(3)
        self.assertEqual([line.split()[-1] for line in recent], ["10", "11", "12"])
        path = self.store.write_report("Hello report", TODAY)
        self.assertEqual(path.name, "report_2027-01-05.txt")
        self.assertEqual(path.read_text(encoding="utf-8"), "Hello report\n")

    def test_files_saved_by_excel_load(self):
        path = self.folder / "members.csv"
        self.store.save_centre(make_centre())
        path.write_text(path.read_text(encoding="utf-8"), encoding="utf-8-sig")
        self.assertEqual(len(self.store.load_centre("Test").members), 4)
        self.assertFalse(self.store.warnings)

    def test_log_problems_never_stop_the_program(self):
        self.folder.touch()  # A file blocks the directory the log needs.
        self.store.log("hello")


if __name__ == "__main__":
    unittest.main()
