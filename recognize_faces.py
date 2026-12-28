
import cv2
import os
from datetime import datetime
from openpyxl import Workbook, load_workbook
from camera_config import STREAM_URL

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE = os.path.join(BASE_DIR, "face_model.yml")
LABEL_FILE = os.path.join(BASE_DIR, "labels.txt")
EXCEL_FILE = os.path.join(BASE_DIR, "attendance.xlsx")

# Load trained model
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(MODEL_FILE)

# Load student labels
labels = {}

with open(LABEL_FILE, "r", encoding="utf-8") as file:
    for line in file:
        label_id, student_name = line.strip().split("\t", 1)
        labels[int(label_id)] = student_name

# Face detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

# Create Excel file if needed
if not os.path.exists(EXCEL_FILE):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Attendance"
    sheet.append(["Student Name", "Date", "Time"])
    workbook.save(EXCEL_FILE)
    workbook.close()
    print("Created Excel file:", EXCEL_FILE)

# Read attendance already marked today
today = datetime.now().strftime("%Y-%m-%d")
marked_today = set()

workbook = load_workbook(EXCEL_FILE)
sheet = workbook["Attendance"]

for row in sheet.iter_rows(min_row=2, values_only=True):
    if not row or row[0] is None or row[1] is None:
        continue

    student_name = str(row[0]).strip()
    saved_date = row[1]

    if isinstance(saved_date, datetime):
        saved_date = saved_date.strftime("%Y-%m-%d")
    else:
        saved_date = str(saved_date)[:10]

    if saved_date == today:
        marked_today.add(student_name)

workbook.close()

print("Excel file location:", EXCEL_FILE)
print("Students already marked today:", marked_today)

# Connect camera
cap = cv2.VideoCapture(STREAM_URL, cv2.CAP_FFMPEG)

if not cap.isOpened():
    print("ERROR: Cannot connect to ESP32-CAM.")
    raise SystemExit

print("Recognition started. Press Q to quit.")

try:
    while True:
        ret, frame = cap.read()

        if not ret or frame is None:
            print("Camera frame unavailable.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(80, 80)
        )

        for (x, y, w, h) in faces:
            face = gray[y:y+h, x:x+w]
            face = cv2.resize(face, (200, 200))

            label_id, confidence = recognizer.predict(face)

            if label_id in labels and confidence < 65:
                name = labels[label_id]
                color = (0, 255, 0)
            else:
                name = "Unknown"
                color = (0, 0, 255)

            cv2.rectangle(
                frame, (x, y), (x+w, y+h), color, 2
            )

            cv2.putText(
                frame, name, (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2
            )

            if name != "Unknown":
                if name not in marked_today:
                    now = datetime.now()
                    date_text = now.strftime("%Y-%m-%d")
                    time_text = now.strftime("%H:%M:%S")

                    try:
                        workbook = load_workbook(EXCEL_FILE)
                        sheet = workbook["Attendance"]

                        sheet.append([name, date_text, time_text])
                        workbook.save(EXCEL_FILE)
                        workbook.close()

                        marked_today.add(name)

                        print("\nATTENDANCE SAVED SUCCESSFULLY")
                        print("Student:", name)
                        print("Date:", date_text)
                        print("Time:", time_text)
                        print("Excel:", EXCEL_FILE)

                    except PermissionError:
                        print(
                            "ERROR: Close attendance.xlsx in Excel "
                            "and run the program again."
                        )
                    except Exception as error:
                        print("ERROR saving attendance:", error)

                # Display attendance status
                status = (
                    "Attendance Marked"
                    if name in marked_today
                    else "Not Saved - Check CMD"
                )

                cv2.putText(
                    frame, status, (x, y+h+25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                    (0, 255, 0), 2
                )

        cv2.imshow("Student Attendance System", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()

print("\nRecognition stopped.")
print("Open this file to view attendance:")
print(EXCEL_FILE)
