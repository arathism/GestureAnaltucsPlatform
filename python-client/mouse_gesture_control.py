import cv2
import mediapipe as mp
import pyautogui
import math
import time

pyautogui.FAILSAFE = False

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

screen_w, screen_h = pyautogui.size()

prev_x, prev_y = 0, 0
smooth = 7   # higher = smoother but slower

last_click_time = 0

def distance(p1, p2):
    return math.hypot(p1[0]-p2[0], p1[1]-p2[1])

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        hand_landmarks = result.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        # landmarks
        lm = hand_landmarks.landmark

        # Index finger tip (8), Thumb tip (4)
        ix, iy = int(lm[8].x * w), int(lm[8].y * h)
        tx, ty = int(lm[4].x * w), int(lm[4].y * h)

        # Map index finger tip to screen coordinates
        screen_x = int(lm[8].x * screen_w)
        screen_y = int(lm[8].y * screen_h)

        # Smooth movement
        curr_x = prev_x + (screen_x - prev_x) / smooth
        curr_y = prev_y + (screen_y - prev_y) / smooth

        # Move mouse using index finger
        pyautogui.moveTo(curr_x, curr_y)

        prev_x, prev_y = curr_x, curr_y

        # Pinch detection (thumb + index close)
        pinch_dist = distance((ix, iy), (tx, ty))

        cv2.circle(frame, (ix, iy), 10, (0, 255, 0), -1)
        cv2.circle(frame, (tx, ty), 10, (0, 0, 255), -1)
        cv2.putText(frame, f"PinchDist: {int(pinch_dist)}", (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

        # If pinch distance is small -> double click
        if pinch_dist < 35:
            now = time.time()
            # prevent multiple clicks continuously
            if now - last_click_time > 1:
                pyautogui.doubleClick()
                last_click_time = now
                cv2.putText(frame, "DOUBLE CLICK!", (10, 90),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)

        # Right/Left movement info (optional)
        if lm[8].x < 0.3:
            cv2.putText(frame, "LEFT", (10, 140),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 200, 255), 3)
        elif lm[8].x > 0.7:
            cv2.putText(frame, "RIGHT", (10, 140),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 200, 255), 3)

    cv2.imshow("Gesture Mouse Control (Press Q to Exit)", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
