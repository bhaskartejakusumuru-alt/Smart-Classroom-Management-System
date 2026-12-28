
import cv2

CAMERA_IP = "10.16.118.179"
STREAM_URL = f"http://{CAMERA_IP}:81/stream"

face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

if face_detector.empty():
    print("Face detection model could not be loaded.")
    raise SystemExit

camera = cv2.VideoCapture(STREAM_URL)

if not camera.isOpened():
    print("Could not connect to ESP32-CAM.")
    raise SystemExit

print("Camera connected.")
print("Face detection started. Press Q to exit.")

while True:
    success, frame = camera.read()

    if not success:
        print("Could not receive camera frame.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(40, 40)
    )

    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(
            frame,
            "Face detected",
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

    cv2.putText(
        frame,
        f"Faces detected: {len(faces)}",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2
    )

    cv2.imshow("ESP32-CAM Face Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
