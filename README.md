# Campus Sports Centre Management System

## About the Project

I built this Python program to help a sports centre receptionist manage memberships and weekly fitness classes.

The main problem I wanted to solve was what happens when a full class has a waiting list. If someone cancels, the program gives the place to the first person in the queue and updates both booking records.

## Project Features

- Register members and renew student, staff and public memberships.
- Calculate membership fees and expiry dates.
- Add classes and view the weekly timetable by day and time.
- Book and cancel places, with checks for expired memberships and duplicate bookings.
- View the class list and see who is waiting for a place.
- Save members, classes and bookings in CSV files.
- Generate reports showing class occupancy, upcoming renewals and estimated monthly income.
- Review the ten most recent activity log entries.

## Requirements

- Python 3.9 or newer.
- A terminal, such as the one built into VS Code.

The project uses only the Python standard library.

## How to Run

1. Download and extract the project folder.
2. Open a terminal in the folder containing `main.py`.
3. Run `python main.py`.
4. Enter a menu number and press Enter. Choose `0` to exit.

On the first run, choose `3` to register a member and `8` to add a class. Keep the two IDs the program gives you. Choose `5` and enter those IDs to make your first booking.

To try the program with sample data, run `python main.py --demo`. On Windows, you can use `py` instead of `python`.

## Project Structure

- `main.py` – Starts the program in normal or demo mode.
- `sportscentre/` – Contains the menu, booking rules, membership calculations and file handling.
- `data/` – Stores the CSV files and activity log.
- `reports/` – Appears when you save your first report with option `9`.
- `test_sports_centre.py` – Contains the 20 automated tests.
- [Project report](SportsCentre-Report-Revised.docx) – Explains the design, code and test results.

## Notes

- The demo uses fictional members and clears its temporary files when you exit.
- In the demo, Ana has the only place in Spin. Use option `5` to book Ben (`M1002`) into Spin (`C101`) and answer `y` to join the waiting list. Then use option `6` to cancel Ana’s booking (`M1001`, `C101`). Option `7` should now show Ben as the only person booked.
- A membership month counts as 30 days. A class booking repeats weekly until cancelled.
- Run `python -m unittest -v` from the project folder to check all 20 tests.

## Student Information

Student Name: Iva Kviriashvili

Student ID: [GH1060255]

GitHub Repository: https://github.com/Iva-ui/Sport-center1


