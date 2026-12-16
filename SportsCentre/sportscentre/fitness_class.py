from sportscentre.exceptions import ClassFullError

DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
        "Saturday", "Sunday")


class FitnessClass:
    def __init__(self, class_id, name, instructor, day, start_time, capacity):
        self.class_id = class_id
        self.name = name.strip()
        self.instructor = instructor.strip()
        self.day = day
        self.start_time = start_time
        self._booked = set()
        self._waiting_list = []
        self.capacity = capacity

    def __str__(self):
        return (f"{self.class_id}  {self.day:<9} {self.start_time}  "
                f"{self.name:<19} {self.instructor:<13} "
                f"{len(self._booked):>2}/{self.capacity:<2} booked  "
                f"{len(self._waiting_list)} waiting")

    @property
    def capacity(self):
        return self._capacity

    @capacity.setter
    def capacity(self, value):
        try:
            value = int(value)
        except ValueError:
            raise ValueError("The capacity must be a whole number.")
        if value < 1:
            raise ValueError("The capacity must be at least 1.")
        if value < len(self._booked):
            raise ValueError(f"{len(self._booked)} people are already "
                             f"booked, so the capacity cannot be {value}.")
        self._capacity = value

    @property
    def day(self):
        return self._day

    @day.setter
    def day(self, value):
        value = value.strip().capitalize()
        if value not in DAYS:
            raise ValueError(f"'{value}' is not a day of the week.")
        self._day = value

    @property
    def start_time(self):
        return self._start_time

    @start_time.setter
    def start_time(self, value):
        value = value.strip()
        if not FitnessClass.is_valid_time(value):
            raise ValueError(f"'{value}' is not a time like 07:30 or "
                             f"18:00.")
        self._start_time = value

    def spaces_left(self):
        return self.capacity - len(self._booked)

    def is_full(self):
        return self.spaces_left() <= 0

    def has_member(self, member_id):
        return member_id in self._booked or self.is_waiting(member_id)

    def is_waiting(self, member_id):
        return member_id in self._waiting_list

    def add_member(self, member_id):
        if self.is_full():
            raise ClassFullError(self.name, self.capacity)
        self._booked.add(member_id)

    def add_to_waiting_list(self, member_id):
        self._waiting_list.append(member_id)

    def remove_member(self, member_id):
        if self.is_waiting(member_id):
            self._waiting_list.remove(member_id)
            return None
        self._booked.remove(member_id)
        if not self._waiting_list:
            return None

        next_id = self._waiting_list.pop(0)
        self._booked.add(next_id)
        return next_id

    def booked_ids(self):
        return sorted(self._booked)

    def waiting_ids(self):
        return self._waiting_list.copy()

    def occupancy(self):
        return 100 * len(self._booked) / self.capacity

    def to_row(self):
        return {
            "class_id": self.class_id,
            "name": self.name,
            "instructor": self.instructor,
            "day": self.day,
            "start_time": self.start_time,
            "capacity": str(self.capacity),
        }

    @classmethod
    def from_row(cls, row):
        return cls(row["class_id"].strip().upper(), row["name"],
                   row["instructor"], row["day"], row["start_time"],
                   row["capacity"])

    @staticmethod
    def is_valid_time(text):
        # Keep the leading zero so sorting the timetable works for morning classes.
        hour, separator, minute = text.partition(":")
        if not separator or len(hour) != 2 or len(minute) != 2:
            return False
        try:
            return 0 <= int(hour) < 24 and 0 <= int(minute) < 60
        except ValueError:
            return False
