from datetime import date

from sportscentre.exceptions import ClassFullError, SportsCentreError
from sportscentre.fitness_class import DAYS, FitnessClass
from sportscentre.member import Member

MAX_CAPACITY = 100


def ask_text(prompt):
    while True:
        answer = input(prompt).strip()
        if answer:
            return answer
        print("  Please type something.")


def ask_int(prompt, minimum, maximum):
    while True:
        answer = input(prompt).strip()
        try:
            number = int(answer)
        except ValueError:
            print("  Please type a whole number.")
            continue
        if minimum <= number <= maximum:
            return number
        print(f"  Please type a number from {minimum} to {maximum}.")


def ask_choice(prompt, options):
    while True:
        answer = input(f"{prompt} ({'/'.join(options)}): ").strip().lower()
        for option in options:
            if answer == option.lower():
                return option
        print("  Please type one of: " + ", ".join(options))


def ask_yes_no(prompt):
    return ask_choice(prompt, ("y", "n")) == "y"


def save_and_log(centre, store, message):
    try:
        store.save_centre(centre)
        store.log(message)
    except OSError as error:
        print(f"  WARNING: the change could not be saved ({error}).")
        print("  It is kept for now and saved with the next change.")


def show_timetable(centre, store):
    print(f"\nTimetable ({len(centre.classes)} classes)")
    for fitness_class in centre.timetable():
        print("  " + str(fitness_class))
    if not centre.classes:
        print("  No classes yet - add one with option 8.")


def show_members(centre, store):
    today = date.today()
    print(f"\nMembers ({len(centre.members)})")
    for member in centre.members.values():
        status = "active" if member.is_active(today) else "EXPIRED"
        print(f"  {member}  {status}")
    if not centre.members:
        print("  No members yet - register one with option 3.")


def register_member(centre, store):
    print("\nRegister a new member")
    name = ask_text("Full name: ")
    email = ask_text("E-mail: ")
    while not Member.is_valid_email(email.lower()):
        print("  That does not look like an e-mail address.")
        email = ask_text("E-mail: ")
    for plan, price in Member.PLAN_PRICES.items():
        print(f"  {plan:<8} € {price:.2f} a month")
    plan = ask_choice("Plan", Member.PLAN_PRICES)
    months = ask_int(f"Months to pay for (1-{Member.MAX_MONTHS}): ", 1,
                     Member.MAX_MONTHS)

    try:
        member = centre.register_member(name, email, plan, months, date.today())
    except ValueError as error:
        print(f"  Not registered: {error}")
        return

    cost = months * member.monthly_fee
    details = f"{plan}, {months} months, € {cost:.2f}"
    save_and_log(centre, store, f"Registered {member.member_id} {member.name} ({details})")
    print(f"  {member.name} is now member {member.member_id}.")
    print(f"  Please charge € {cost:.2f}. The membership is valid until {member.expiry_date}.")


def renew_membership(centre, store):
    print("\nRenew a membership")
    try:
        member = centre.find_member(ask_text("Member ID: "))
    except SportsCentreError as error:
        print(f"  {error}")
        return
    print(f"  {member.name}: {member.plan} plan, € {member.monthly_fee:.2f}"
          f" a month, currently ends {member.expiry_date}")
    months = ask_int(f"Months to add (1-{Member.MAX_MONTHS}): ", 1,
                     Member.MAX_MONTHS)
    cost = centre.renew_membership(member.member_id, months, date.today())
    save_and_log(centre, store, f"Renewed {member.member_id} for {months} "
                                f"months (€ {cost:.2f})")
    print(f"  Please charge € {cost:.2f}. {member.name}'s membership now "
          f"ends {member.expiry_date}.")


def book_class(centre, store):
    print("\nBook a member onto a class")
    member_id = ask_text("Member ID: ")
    class_id = ask_text("Class ID: ")
    today = date.today()

    try:
        booking = centre.book(member_id, class_id, today)
    except ClassFullError as error:
        print(f"  {error}")
        if not ask_yes_no("  Add the member to the waiting list?"):
            print("  No booking was made.")
            return
        booking = centre.book(member_id, class_id, today,
                              join_waiting_list=True)
    except SportsCentreError as error:
        print(f"  {error}")
        return

    member = centre.find_member(booking.member_id)
    fitness_class = centre.find_class(booking.class_id)
    if booking.status == "waiting":
        position = len(fitness_class.waiting_ids())
        message = (f"{member.name} is number {position} on the waiting "
                   f"list for {fitness_class.name}.")
    else:
        message = (f"{member.name} is booked on {fitness_class.name}, "
                   f"{fitness_class.day} at {fitness_class.start_time}.")
    save_and_log(centre, store, f"{booking.booking_id}: {message}")
    print("  " + message)


def cancel_booking(centre, store):
    print("\nCancel a booking")
    try:
        member = centre.find_member(ask_text("Member ID: "))
    except SportsCentreError as error:
        print(f"  {error}")
        return
    bookings = centre.active_bookings_for(member.member_id)
    if not bookings:
        print(f"  {member.name} has no bookings to cancel.")
        return
    print(f"  Bookings for {member.name}:")
    for booking in bookings:
        fitness_class = centre.find_class(booking.class_id)
        print(f"    {fitness_class.class_id}  {fitness_class.name} on "
              f"{fitness_class.day} at {fitness_class.start_time} "
              f"({booking.status})")

    try:
        fitness_class = centre.find_class(ask_text("Class ID to cancel: "))
        promoted = centre.cancel_booking(member.member_id,
                                         fitness_class.class_id)
    except SportsCentreError as error:
        print(f"  {error}")
        return

    message = f"Cancelled {member.name} on {fitness_class.name}."
    if promoted is not None:
        next_member = centre.find_member(promoted.member_id)
        message += (f" {next_member.name} moved up from the waiting list "
                    f"and now has the place.")
    save_and_log(centre, store, message)
    print("  " + message)


def show_class_list(centre, store):
    print("\nClass list")
    try:
        fitness_class = centre.find_class(ask_text("Class ID: "))
    except SportsCentreError as error:
        print(f"  {error}")
        return
    print(f"\n{fitness_class.name} with {fitness_class.instructor}, "
          f"{fitness_class.day} at {fitness_class.start_time}")
    booked = fitness_class.booked_ids()
    print(f"Booked ({len(booked)} of {fitness_class.capacity}):")
    for member_id in booked:
        print(f"  {member_id}  {centre.members[member_id].name}")
    print("Waiting list:")
    waiting = fitness_class.waiting_ids()
    for position, member_id in enumerate(waiting, start=1):
        print(f"  {position}. {member_id}  {centre.members[member_id].name}")
    if not waiting:
        print("  (nobody waiting)")


def add_class(centre, store):
    print("\nAdd a class to the timetable")
    name = ask_text("Class name: ")
    instructor = ask_text("Instructor: ")
    day = ask_choice("Day", DAYS)
    start_time = ask_text("Start time (HH:MM, e.g. 18:30): ")
    while not FitnessClass.is_valid_time(start_time):
        print("  Please use the 24-hour HH:MM format, e.g. 07:30.")
        start_time = ask_text("Start time (HH:MM): ")
    capacity = ask_int(f"Capacity (1-{MAX_CAPACITY}): ", 1, MAX_CAPACITY)

    try:
        fitness_class = centre.create_class(name, instructor, day,
                                            start_time, capacity)
    except ValueError as error:
        print(f"  Not added: {error}")
    else:
        save_and_log(centre, store, f"Added class {fitness_class.class_id}"
                                    f" {fitness_class.name}")
        print(f"  Added {fitness_class.name} as {fitness_class.class_id}.")


def create_report(centre, store):
    today = date.today()
    report = centre.build_report(today)
    print("\n" + report)
    try:
        path = store.write_report(report, today)
        store.log(f"Report saved as {path.name}")
    except OSError as error:
        print(f"\nThe report could not be saved: {error}")
    else:
        print(f"\nSaved as {path.parent.name}/{path.name}")


def show_recent_activity(centre, store):
    print("\nRecent activity")
    lines = store.recent_activity()
    for line in lines:
        print("  " + line)
    if not lines:
        print("  Nothing has been logged yet.")


MENU = {
    "1": ("View timetable", show_timetable),
    "2": ("View members", show_members),
    "3": ("Register a new member", register_member),
    "4": ("Renew a membership", renew_membership),
    "5": ("Book a member onto a class", book_class),
    "6": ("Cancel a booking", cancel_booking),
    "7": ("View a class list and waiting list", show_class_list),
    "8": ("Add a class to the timetable", add_class),
    "9": ("Create a report", create_report),
    "10": ("View recent activity", show_recent_activity),
}


def run_menu(centre, store):
    while True:
        print(f"\n===== {centre.name} =====")
        for number, (label, _) in MENU.items():
            print(f"{number:>4}. {label}")
        print("   0. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "0":
            break
        if choice not in MENU:
            print("  Please choose one of the numbers above.")
            continue
        _, handler = MENU[choice]
        handler(centre, store)
