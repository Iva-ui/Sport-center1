# Campus Sports Centre Management System

## About the Project

I made this python program to help run a sports centre. It keeps track of memberships and weekly classes. The main thing I wanted to fix was what happens with waiting lists when a class fills up. If someone cancels the system moves the first person from the queue and updates the records.

It can register members and handle student or staff or public types. Fees get calculated along with expiry dates. Classes can be added and the timetable shows by day. Booking has checks for expired memberships or duplicates. You can see the list and who is waiting. Everything saves to csv files. There are reports for occupancy and renewals and monthly income. The last ten log entries can be reviewed.

Python 3.9 is needed along with a terminal. Only standard library stuff is used. To start you download the folder and open main.py in the terminal. Type a menu number and press enter. Zero exits. First time around you register someone with option three and add a class with eight. Keep the ids it gives. Then option five lets you book using those.

There is also a demo mode with python main.py --demo. Sample data loads and cleans up after. The project folder has main.py at the top. The sportscentre part holds the menu and rules and file stuff. Data holds the csvs and log. Reports folder shows up later. Tests are in another file. I think the design notes explain most of it but maybe not every part.

A month counts as thirty days for memberships. Classes repeat each week until cancelled. Running the tests checks everything. Some parts feel a bit messy when you look at the waiting list logic.


## testing APP 

I made this file to test out my Sports Centre Management System and see if the different parts were working right. I went with Python's unittest module and ended up with 18 tests in total. They cover things like membership sign ups and renewals along with class capacity checks. Bookings and cancellations are included too as well as waiting lists and file stuff. 

Temporary directories came in handy so nothing would mess with the real saved data. I think the main idea was to spot errors early and keep the system stable after any code changes. It seems like it might help with future updates but I am not totally sure how far it goes with edge cases. Some parts felt a bit repetitive when I was putting it together.

## Student Information

Student Name: Iva Kviriashvili

Student ID: [GH1060255]

GitHub Repository: https://github.com/Iva-ui/Sport-center1


