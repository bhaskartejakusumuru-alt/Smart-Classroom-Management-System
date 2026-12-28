
import csv
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TIMETABLE_FILE = os.path.join(BASE_DIR, "timetable.csv")

if not os.path.exists(TIMETABLE_FILE):
    print("ERROR: timetable.csv not found.")
    raise SystemExit

# Enter the day and time to check
day = input("Enter day (e.g. Monday): ").strip().capitalize()
time_text = input("Enter time in 24-hour format (e.g. 10:30): ").strip()

try:
    requested_time = datetime.strptime(
        time_text, "%H:%M"
    ).time()
except ValueError:
    print("Invalid time. Use HH:MM, for example 10:30.")
    raise SystemExit

all_rooms = set()
occupied_rooms = set()
classes_now = {}

try:
    with open(
        TIMETABLE_FILE, "r",
        newline="", encoding="utf-8-sig"
    ) as file:
        reader = csv.DictReader(file)

        required = {"Day", "Start", "End", "Class", "Room"}

        if not reader.fieldnames or not required.issubset(
            set(reader.fieldnames)
        ):
            print("ERROR: Check the CSV column headings.")
            print("Required: Day, Start, End, Class, Room")
            raise SystemExit

        for row in reader:
            room = row["Room"].strip()
            row_day = row["Day"].strip().capitalize()

            if not room:
                continue

            all_rooms.add(room)

            if row_day != day:
                continue

            try:
                start = datetime.strptime(
                    row["Start"].strip(), "%H:%M"
                ).time()
                end = datetime.strptime(
                    row["End"].strip(), "%H:%M"
                ).time()
            except ValueError:
                print("Invalid timetable time in row:", row)
                raise SystemExit

            if start >= end:
                print("Start time must be before end time:", row)
                raise SystemExit

            if start <= requested_time < end:
                occupied_rooms.add(room)
                classes_now.setdefault(room, []).append(
                    row["Class"].strip()
                )

except OSError as error:
    print("Could not read timetable:", error)
    raise SystemExit

if not all_rooms:
    print("No rooms found. Check timetable.csv.")
    raise SystemExit

free_rooms = sorted(all_rooms - occupied_rooms)

print("\n========== CLASSROOM AVAILABILITY ==========")
print("Day:", day)
print("Time:", time_text)

print("\nROOMS WITH NO SCHEDULED CLASS:")
if free_rooms:
    for room in free_rooms:
        print("FREE:", room)
else:
    print("No rooms are free according to the timetable.")

print("\nROOMS WITH SCHEDULED CLASSES:")
if occupied_rooms:
    for room in sorted(occupied_rooms):
        print(
            "OCCUPIED:", room,
            "| Class:", ", ".join(classes_now[room])
        )
else:
    print("No scheduled classes at this time.")

print("\n============================================")
print("Note: Availability is based on the timetable.")
print("Actual room occupancy is not verified.")
input("\nPress Enter to close this window...")
