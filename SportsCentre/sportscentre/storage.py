import csv
from datetime import datetime
from pathlib import Path

from sportscentre.booking import Booking
from sportscentre.centre import SportsCentre
from sportscentre.exceptions import SportsCentreError
from sportscentre.fitness_class import FitnessClass
from sportscentre.member import Member

MEMBER_FIELDS = ["member_id", "name", "email", "plan", "expiry_date"]
CLASS_FIELDS = ["class_id", "name", "instructor", "day", "start_time",
                "capacity"]
BOOKING_FIELDS = ["booking_id", "member_id", "class_id", "booked_on",
                  "status"]


class DataStore:
    def __init__(self, folder, reports_folder=None):
        self.folder = Path(folder)
        if reports_folder is None:
            self.reports_folder = self.folder / "reports"
        else:
            self.reports_folder = Path(reports_folder)
        self.log_path = self.folder / "activity_log.txt"
        self.warnings = []

    def load_centre(self, name):
        self.warnings = []
        centre = SportsCentre(name)
        # Bookings need both IDs to exist, so load them last.
        self._load_rows("members.csv", Member.from_row, centre.add_member)
        self._load_rows("classes.csv", FitnessClass.from_row,
                        centre.add_class)
        self._load_rows("bookings.csv", Booking.from_row,
                        centre.restore_booking)
        return centre

    def save_centre(self, centre):
        self.folder.mkdir(parents=True, exist_ok=True)
        self._write_rows("members.csv", MEMBER_FIELDS,
                         centre.members.values())
        self._write_rows("classes.csv", CLASS_FIELDS,
                         centre.classes.values())
        self._write_rows("bookings.csv", BOOKING_FIELDS, centre.bookings)

    def log(self, message):
        stamp = datetime.now().isoformat(" ", "seconds")
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            with open(self.log_path, "a", encoding="utf-8") as file:
                file.write(f"{stamp}  {message}\n")
        except OSError:
            pass

    def recent_activity(self, count=10):
        try:
            lines = self.log_path.read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            return []
        return lines[-count:]

    def write_report(self, text, today):
        self.reports_folder.mkdir(parents=True, exist_ok=True)
        path = self.reports_folder / f"report_{today.isoformat()}.txt"
        path.write_text(text + "\n", encoding="utf-8")
        return path

    def _load_rows(self, filename, make_record, add_record):
        path = self.folder / filename
        try:
            # Excel sometimes adds a BOM to the first column name.
            with open(path, newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                        if not _row_is_complete(row):
                            raise ValueError("missing or extra values")
                        record = make_record(row)
                        add_record(record)
                    except (KeyError, ValueError, SportsCentreError) as error:
                        reason = f"no column {error}" if isinstance(error, KeyError) else str(error)
                        self.warnings.append(f"{filename} line {reader.line_num}: skipped ({reason})")
        except FileNotFoundError:
            self.warnings.append(f"{filename} was not found, so it starts "
                                 f"empty.")
        except (OSError, csv.Error) as error:
            self.warnings.append(f"{filename} could not be read: {error}")

    def _write_rows(self, filename, fieldnames, records):
        path = self.folder / filename
        # Replace the old file only after all the rows have been written.
        temp_path = path.with_suffix(".csv.tmp")
        with open(temp_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            for record in records:
                writer.writerow(record.to_row())
        temp_path.replace(path)


def _row_is_complete(row):
    if None in row:
        return False
    for value in row.values():
        if value is None or not value.strip():
            return False
    return True
