from datetime import date


class Booking:
    STATUSES = ("confirmed", "waiting", "cancelled")

    def __init__(self, booking_id, member_id, class_id, booked_on, status="confirmed"):
        self.booking_id = booking_id
        self.member_id = member_id
        self.class_id = class_id
        self.booked_on = booked_on
        self.status = status

    def __str__(self):
        return (f"{self.booking_id}  {self.booked_on}  {self.member_id} "
                f"-> {self.class_id}  {self.status}")

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        value = value.strip().lower()
        if value not in self.STATUSES:
            raise ValueError(f"'{value}' is not a booking status.")
        self._status = value

    def is_active(self):
        return self.status != "cancelled"

    def confirm(self):
        if self.status != "waiting":
            raise ValueError(f"Booking {self.booking_id} is "
                             f"{self.status}, not waiting.")
        self.status = "confirmed"

    def cancel(self):
        # Cancelled rows stay in the CSV as booking history.
        if self.status == "cancelled":
            raise ValueError(f"Booking {self.booking_id} is already "
                             f"cancelled.")
        self.status = "cancelled"

    def to_row(self):
        return {
            "booking_id": self.booking_id,
            "member_id": self.member_id,
            "class_id": self.class_id,
            "booked_on": self.booked_on.isoformat(),
            "status": self.status,
        }

    @classmethod
    def from_row(cls, row):
        booked_on = date.fromisoformat(row["booked_on"].strip())
        return cls(
            row["booking_id"].strip().upper(),
            row["member_id"].strip().upper(),
            row["class_id"].strip().upper(),
            booked_on,
            row["status"]
        )
