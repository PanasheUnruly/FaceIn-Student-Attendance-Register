import cv2

# Replace with your phone camera URL
camera_url = "http://10.45.74.208:4747/video"

cap = cv2.VideoCapture(camera_url)

while True:
    ret, frame = cap.read()

    if not ret:
        print("Failed to grab frame")
        break

    cv2.imshow("Phone Camera Feed", frame)

    # Press ESC to exit
    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()