class SportsCentreError(Exception):
    pass


class NotFoundError(SportsCentreError):
    def __init__(self, kind, record_id):
        self.kind = kind
        self.record_id = record_id

    def __str__(self):
        return f"No {self.kind} with ID {self.record_id} was found."


class ClassFullError(SportsCentreError):
    def __init__(self, class_name, capacity):
        self.class_name = class_name
        self.capacity = capacity

    def __str__(self):
        return f"{self.class_name} is full ({self.capacity} places)."


class AlreadyBookedError(SportsCentreError):
    def __init__(self, member_name, class_name, waiting):
        self.member_name = member_name
        self.class_name = class_name
        self.waiting = waiting

    def __str__(self):
        if self.waiting:
            return f"{self.member_name} is already on the waiting list for {self.class_name}."
        return f"{self.member_name} is already booked on {self.class_name}."


class NotBookedError(SportsCentreError):
    def __init__(self, member_name, class_name):
        self.member_name = member_name
        self.class_name = class_name

    def __str__(self):
        return (f"{self.member_name} has no booking or waiting list "
                f"place on {self.class_name}.")


class MembershipExpiredError(SportsCentreError):
    def __init__(self, member_name, expiry_date):
        self.member_name = member_name
        self.expiry_date = expiry_date

    def __str__(self):
        return (f"{self.member_name}'s membership expired on "
                f"{self.expiry_date}. Please renew it first.")
