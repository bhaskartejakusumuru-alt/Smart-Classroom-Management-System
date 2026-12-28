
import cv2

CAMERA_IP = "10.16.118.179"
STREAM_URL = f"http://{CAMERA_IP}:81/stream"

camera = cv2.VideoCapture(STREAM_URL)

if not camera.isOpened():
    print("Camera connection failed.")
    print("Check the IP address and stream URL.")
    raise SystemExit

print("Camera connected successfully!")
print("Press Q to close the video.")

while True:
    success, frame = camera.read()

    if not success:
        print("Failed to receive a camera frame.")
        break

    cv2.imshow("ESP32-CAM Live Video", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
