import cv2
import numpy as np
import requests
import time

API_URL = "http://localhost:5000/api/gestures"

def send_gesture(gesture, confidence=0.8):
    payload = {
        "gesture": gesture,
        "confidence": confidence,
        "source": "opencv",
        "userId": "student01"
    }
    try:
        r = requests.post(API_URL, json=payload, timeout=2)
        print("✅ Sent:", payload, "| Status:", r.status_code)
    except Exception as e:
        print("❌ API Error:", e)

cap = cv2.VideoCapture(0)
last_sent = ""
last_time = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    roi = frame[100:400, 100:400]
    cv2.rectangle(frame, (100, 100), (400, 400), (0, 255, 0), 2)

    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    lower_skin = np.array([0, 20, 70], dtype=np.uint8)
    upper_skin = np.array([20, 255, 255], dtype=np.uint8)

    mask = cv2.inRange(hsv, lower_skin, upper_skin)
    mask = cv2.GaussianBlur(mask, (5, 5), 0)

    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    gesture = "NONE"
    confidence = 0.0

    if contours:
        cnt = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(cnt)

        if area > 2000:
            hull = cv2.convexHull(cnt)
            hull_area = cv2.contourArea(hull)

            if hull_area > 0:
                ratio = area / hull_area

                # Simple logic
                if ratio < 0.75:
                    gesture = "OPEN_HAND"
                    confidence = 0.85
                else:
                    gesture = "FIST"
                    confidence = 0.75

            cv2.putText(frame, f"Gesture: {gesture}", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

    # Send every 2 seconds only if gesture changed
    now = time.time()
    if gesture != "NONE" and (gesture != last_sent) and (now - last_time > 2):
        send_gesture(gesture, confidence)
        last_sent = gesture
        last_time = now

    cv2.imshow("Gesture Analytics - OpenCV", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
