
import cv2
import os
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FACES_DIR = os.path.join(BASE_DIR, "known_faces")
MODEL_FILE = os.path.join(BASE_DIR, "face_model.yml")
LABEL_FILE = os.path.join(BASE_DIR, "labels.txt")

recognizer = cv2.face.LBPHFaceRecognizer_create()
face_samples = []
labels = []
label_names = {}

label_id = 0

for student_name in sorted(os.listdir(FACES_DIR)):
    student_folder = os.path.join(FACES_DIR, student_name)

    if not os.path.isdir(student_folder):
        continue

    images_found = 0

    for filename in os.listdir(student_folder):
        if not filename.lower().endswith((".jpg", ".jpeg", ".png")):
            continue

        image_path = os.path.join(student_folder, filename)
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

        if image is None:
            print("Skipping unreadable image:", image_path)
            continue

        image = cv2.resize(image, (200, 200))
        face_samples.append(image)
        labels.append(label_id)
        images_found += 1

    if images_found > 0:
        label_names[label_id] = student_name
        print(student_name, ":", images_found, "photo(s)")
        label_id += 1

if not face_samples:
    print("No photos found inside known_faces.")
    raise SystemExit

recognizer.train(face_samples, np.array(labels, dtype=np.int32))
recognizer.save(MODEL_FILE)

with open(LABEL_FILE, "w", encoding="utf-8") as file:
    for number, name in label_names.items():
        file.write(f"{number}\t{name}\n")

print("\nTraining completed!")
print("Model saved to:", MODEL_FILE)
print("Student labels saved to:", LABEL_FILE)
