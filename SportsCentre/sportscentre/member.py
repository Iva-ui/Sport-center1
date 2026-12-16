from datetime import date, timedelta


class Member:
    PLAN_PRICES = {"student": 15.0, "staff": 25.0, "public": 35.0}
    DAYS_PER_MONTH = 30
    MAX_MONTHS = 12

    def __init__(self, member_id, name, email, plan, expiry_date):
        self.member_id = member_id
        self.name = name
        self.email = email
        self.plan = plan
        self.expiry_date = expiry_date

    def __str__(self):
        return (f"{self.member_id}  {self.name:<22} {self.plan:<8} "
                f"until {self.expiry_date}")

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        value = value.strip()
        if not value:
            raise ValueError("The name cannot be empty.")
        self._name = value

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        value = value.strip().lower()
        if not self.is_valid_email(value):
            raise ValueError(f"'{value}' is not a valid e-mail address.")
        self._email = value

    @property
    def plan(self):
        return self._plan

    @plan.setter
    def plan(self, value):
        value = value.strip().lower()
        if value not in self.PLAN_PRICES:
            plans = ", ".join(self.PLAN_PRICES)
            raise ValueError(f"The plan must be one of: {plans}.")
        self._plan = value

    @property
    def monthly_fee(self):
        return self.PLAN_PRICES[self.plan]

    def is_active(self, today):
        return today <= self.expiry_date

    def days_left(self, today):
        return (self.expiry_date - today).days

    def renew(self, months, today):
        if not 1 <= months <= self.MAX_MONTHS:
            raise ValueError(f"A membership can be renewed for 1 to {self.MAX_MONTHS} months.")

        # Renewing early shouldn't cost anyone the days they've already paid for.
        start = max(today, self.expiry_date)
        extra_days = months * self.DAYS_PER_MONTH
        self.expiry_date = start + timedelta(days=extra_days)
        return months * self.monthly_fee

    def to_row(self):
        return {
            "member_id": self.member_id,
            "name": self.name,
            "email": self.email,
            "plan": self.plan,
            "expiry_date": self.expiry_date.isoformat(),
        }

    @classmethod
    def from_row(cls, row):
        return cls(row["member_id"].strip().upper(), row["name"],
                   row["email"], row["plan"],
                   date.fromisoformat(row["expiry_date"].strip()))

    @staticmethod
    def is_valid_email(text):
        user, at, domain = text.partition("@")
        if not user or not at or "@" in domain or " " in text:
            return False
        return "." in domain.strip(".")
