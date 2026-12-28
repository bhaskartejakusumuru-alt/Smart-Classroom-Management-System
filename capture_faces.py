
import cv2
import os
import time
from camera_config import STREAM_URL

# Ask for the student's name
student_name = input("Enter student name: ").strip()

if not student_name:
    print("Student name cannot be empty.")
    input("Press Enter to close...")
    raise SystemExit

# Save images inside known_faces/student_name
save_folder = os.path.join("known_faces", student_name)
os.makedirs(save_folder, exist_ok=True)

# Load face detector
cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
face_detector = cv2.CascadeClassifier(cascade_path)

if face_detector.empty():
    print("ERROR: Face detector could not be loaded.")
    input("Press Enter to close...")
    raise SystemExit

# Connect to ESP32-CAM
print("Connecting to ESP32-CAM...")
print("Camera stream:", STREAM_URL)

camera = cv2.VideoCapture(STREAM_URL, cv2.CAP_FFMPEG)
camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)

if not camera.isOpened():
    print("ERROR: Cannot open camera stream.")
    print("Check camera_config.py and the camera connection.")
    input("Press Enter to close...")
    raise SystemExit

print("\nCamera connected.")
print("Move your face in front of the camera.")
print("Press C to save a face image.")
print("Press Q to quit.")

count = len([
    f for f in os.listdir(save_folder)
    if f.lower().endswith((".jpg", ".jpeg", ".png"))
])

last_saved = 0
window_name = "ESP32-CAM Face Registration"

try:
    while True:
        success, frame = camera.read()

        if not success or frame is None:
            print("Waiting for camera frame...")
            time.sleep(0.2)
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_detector.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(60, 60)
        )

        # Draw a box around each detected face
        for (x, y, w, h) in faces:
            cv2.rectangle(
                frame, (x, y), (x + w, y + h),
                (0, 255, 0), 2
            )

        # Display clear face detection status
        if len(faces) > 0:
            status = "FACE DETECTED - Press C to save"
            status_color = (0, 255, 0)
        else:
            status = "NO FACE DETECTED - Move into camera view"
            status_color = (0, 0, 255)

        cv2.putText(
            frame, status, (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6,
            status_color, 2
        )

        cv2.putText(
            frame, f"Student: {student_name}", (10, 60),
            cv2.FONT_HERSHEY_SIMPLEX, 0.65,
            (255, 255, 0), 2
        )

        cv2.putText(
            frame, f"Saved images: {count}", (10, 90),
            cv2.FONT_HERSHEY_SIMPLEX, 0.65,
            (255, 255, 0), 2
        )

        cv2.imshow(window_name, frame)

        # Read keyboard input
        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        if key == ord("c"):
            if len(faces) == 0:
                print("No face detected. Move into view and try again.")
                continue

            # Save the largest detected face
            x, y, w, h = max(
                faces, key=lambda face: face[2] * face[3]
            )

            face_image = gray[y:y + h, x:x + w]
            filename = os.path.join(
                save_folder, f"{student_name}_{count + 1:03d}.jpg"
            )

            if cv2.imwrite(filename, face_image):
                count += 1
                last_saved = time.time()
                print(f"Saved face {count}: {filename}")
            else:
                print("ERROR: Could not save image.")

finally:
    camera.release()
    cv2.destroyAllWindows()
    print(f"\nRegistration ended. Images saved: {count}")
    print("Folder:", os.path.abspath(save_folder))
    input("Press Enter to close this window...")
