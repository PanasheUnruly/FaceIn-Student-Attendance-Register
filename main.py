import cv2
from datetime import datetime
import pickle
import os
from db import mark_attendance

# Load labels
path = os.path.join(os.path.dirname(__file__), "labels.pkl")
with open(path, "rb") as f:
    labels = pickle.load(f)

# Load model
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("trainer.yml")

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

camera_url = "http://172.20.10.3:4747/video"
cap = cv2.VideoCapture(camera_url)

marked = set()
while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    # 🎯 SCAN ZONE (CENTER CIRCLE)
    height, width = frame.shape[:2]
    center = (width // 2, height // 2)
    radius = 120

    # default UI state
    scan_color = (255, 255, 255)  # WHITE = idle
    status_global = "WAITING..."

    # draw scan circle
    cv2.circle(frame, center, radius, scan_color, 3)

    for (x, y, w, h) in faces:

        # face center
        cx = x + w // 2
        cy = y + h // 2

        # distance from scan center
        distance = ((cx - center[0])**2 + (cy - center[1])**2) ** 0.5

        face = gray[y:y+h, x:x+w]

        try:
            face = cv2.resize(face, (200, 200))
        except:
            continue

        id_, confidence = recognizer.predict(face)

        print("DEBUG -> ID:", id_, "Confidence:", confidence)

        name = "UNKNOWN"
        status = "ERROR"

        # =========================
        # VALID RECOGNITION LOGIC
        # =========================
        if confidence < 80 and id_ in labels and distance < radius:

            name = labels[id_]

            if name not in marked:
                marked.add(name)
                status = "PROCEED"
                scan_color = (0, 255, 0)  # GREEN
                status_global = "SUCCESS"

                mark_attendance(name)

            else:
                status = "ALREADY ENTERED"
                scan_color = (255, 255, 255)  # WHITE

        else:
            status = "ERROR - TRY AGAIN"
            scan_color = (0, 0, 255)  # RED
            status_global = "FAILED"

        # draw bounding box
        cv2.rectangle(frame, (x, y), (x+w, y+h), scan_color, 3)

        cv2.putText(frame, f"{name} {status}",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    scan_color, 2)

    # =========================
    # SCAN CIRCLE ALWAYS UPDATE
    # =========================
    cv2.circle(frame, center, radius, scan_color, 3)

    # =========================
    # UI STATUS TEXT
    # =========================
    cv2.putText(frame, f"Students Present: {len(marked)}",
                (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 255), 2)

    cv2.putText(frame, status_global,
                (10, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                scan_color, 2)

    cv2.imshow("Attendance System", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()