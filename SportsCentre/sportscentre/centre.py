from sportscentre.booking import Booking
from sportscentre.exceptions import (
    AlreadyBookedError,
    MembershipExpiredError,
    NotBookedError,
    NotFoundError,
)
from sportscentre.fitness_class import DAYS, FitnessClass
from sportscentre.member import Member

RENEWAL_WARNING_DAYS = 30


class SportsCentre:
    def __init__(self, name):
        self.name = name
        self.members = {}
        self.classes = {}
        self.bookings = []

    def __str__(self):
        active = len(self._active_bookings())
        return (f"{self.name}: {len(self.members)} members, "
                f"{len(self.classes)} classes, {active} active bookings")

    def add_member(self, member):
        if member.member_id in self.members:
            raise ValueError(f"member ID {member.member_id} is used twice")
        self.members[member.member_id] = member

    def add_class(self, fitness_class):
        if fitness_class.class_id in self.classes:
            raise ValueError(f"class ID {fitness_class.class_id} is used "
                             f"twice")
        self.classes[fitness_class.class_id] = fitness_class

    def restore_booking(self, booking):
        member = self.find_member(booking.member_id)
        fitness_class = self.find_class(booking.class_id)
        if booking.is_active():
            self._check_duplicate(member, fitness_class)

        if booking.status == "confirmed":
            fitness_class.add_member(member.member_id)
        elif booking.status == "waiting":
            fitness_class.add_to_waiting_list(member.member_id)
        self.bookings.append(booking)

    def find_member(self, member_id):
        member_id = member_id.strip().upper()
        if member_id not in self.members:
            raise NotFoundError("member", member_id)
        return self.members[member_id]

    def find_class(self, class_id):
        class_id = class_id.strip().upper()
        if class_id not in self.classes:
            raise NotFoundError("class", class_id)
        return self.classes[class_id]

    def timetable(self):
        return sorted(self.classes.values(),
                      key=lambda fc: (DAYS.index(fc.day), fc.start_time))

    def active_bookings_for(self, member_id):
        member = self.find_member(member_id)
        return [b for b in self.bookings if b.member_id == member.member_id and b.is_active()]

    def expiring_members(self, today, within_days=RENEWAL_WARNING_DAYS):
        due = []
        for member in self.members.values():
            if 0 <= member.days_left(today) <= within_days:
                due.append(member)
        due.sort(key=lambda member: member.expiry_date)
        return due

    def monthly_income(self, today):
        income = {plan: 0.0 for plan in Member.PLAN_PRICES}
        for member in self.members.values():
            if member.is_active(today):
                income[member.plan] += member.monthly_fee
        return income

    def register_member(self, name, email, plan, months, today):
        member_id = self._next_id("M", self.members)
        member = Member(member_id, name, email, plan, today)
        member.renew(months, today)
        self.add_member(member)
        return member

    def create_class(self, name, instructor, day, start_time, capacity):
        class_id = self._next_id("C", self.classes, start=100)
        fitness_class = FitnessClass(class_id, name, instructor, day,
                                     start_time, capacity)
        self.add_class(fitness_class)
        return fitness_class

    def renew_membership(self, member_id, months, today):
        return self.find_member(member_id).renew(months, today)

    def book(self, member_id, class_id, today, join_waiting_list=False):
        member = self.find_member(member_id)
        fitness_class = self.find_class(class_id)
        if not member.is_active(today):
            raise MembershipExpiredError(member.name, member.expiry_date)
        self._check_duplicate(member, fitness_class)

        if fitness_class.is_full() and join_waiting_list:
            fitness_class.add_to_waiting_list(member.member_id)
            status = "waiting"
        else:
            fitness_class.add_member(member.member_id)
            status = "confirmed"

        ids = [b.booking_id for b in self.bookings]
        booking_id = self._next_id("B", ids)
        booking = Booking(booking_id, member.member_id, fitness_class.class_id, today, status)
        self.bookings.append(booking)
        return booking

    def cancel_booking(self, member_id, class_id):
        member = self.find_member(member_id)
        fitness_class = self.find_class(class_id)
        booking = self._find_active_booking(member.member_id,
                                            fitness_class.class_id)
        if booking is None:
            raise NotBookedError(member.name, fitness_class.name)

        booking.cancel()
        promoted_id = fitness_class.remove_member(member.member_id)
        if promoted_id is None:
            return None
        promoted = self._find_active_booking(promoted_id,
                                             fitness_class.class_id)
        promoted.confirm()
        return promoted

    def build_report(self, today):
        lines = [f"{self.name} - report for {today}", "=" * 64, "",
                 "Class occupancy"]
        classes = self.timetable()
        for session in classes:
            lines.append("  " + self._occupancy_line(session))

        if not classes:
            lines.append("  (no classes on the timetable)")
        else:
            busiest = max(classes, key=lambda session: session.occupancy())
            lines.append(f"  Busiest: {busiest.name} on {busiest.day} "
                         f"({busiest.occupancy():.0f}% full)")

        lines.append("")
        lines.append(f"Memberships ending in the next "
                     f"{RENEWAL_WARNING_DAYS} days")
        expiring = self.expiring_members(today)
        for member in expiring:
            lines.append(f"  {member.member_id}  {member.name:<22} ends "
                         f"{member.expiry_date} "
                         f"({member.days_left(today)} days left)")
        if not expiring:
            lines.append("  (none)")

        lines.append("")
        lines.append("Expected monthly income from active members")
        income = self.monthly_income(today)
        for plan, amount in income.items():
            lines.append(f"  {plan:<8} € {amount:8.2f}")
        total = sum(income.values())
        lines.append(f"  total    € {total:8.2f}")

        active = 0
        for member in self.members.values():
            if member.is_active(today):
                active += 1
        lines.append("")
        lines.append(f"Members: {len(self.members)} ({active} active, "
                     f"{len(self.members) - active} expired)")
        return "\n".join(lines)

    def _occupancy_line(self, fitness_class):
        booked = len(fitness_class.booked_ids())
        waiting = len(fitness_class.waiting_ids())
        if fitness_class.is_full():
            note = "FULL"
        else:
            note = f"{fitness_class.spaces_left()} free"
        if waiting > 0:
            note += f", {waiting} waiting"
        return (f"{fitness_class.class_id}  {fitness_class.day:<9} "
                f"{fitness_class.start_time}  {fitness_class.name:<19} "
                f"{booked:>2}/{fitness_class.capacity:<3} "
                f"{fitness_class.occupancy():5.1f}%  {note}")

    def _active_bookings(self):
        return [booking for booking in self.bookings if booking.is_active()]

    def _check_duplicate(self, member, session):
        if session.has_member(member.member_id):
            waiting = session.is_waiting(member.member_id)
            raise AlreadyBookedError(member.name, session.name, waiting)

    def _find_active_booking(self, member_id, class_id):
        for booking in reversed(self.bookings):
            if booking.member_id == member_id and booking.class_id == class_id:
                if booking.is_active():
                    return booking
        return None

    @staticmethod
    def _next_id(prefix, existing_ids, start=1000):
        # CSV rows can be out of order or have gaps.
        highest = start
        for record_id in existing_ids:
            try:
                number = int(record_id[1:])
            except ValueError:
                continue
            if number > highest:
                highest = number
        return prefix + str(highest + 1)
