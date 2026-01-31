import cv2
import mediapipe as mp
import pyautogui
import time
import math

pyautogui.FAILSAFE = False

# ----- Mediapipe hand setup -----
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,   # <-- lower if detection misses
    min_tracking_confidence=0.5      # <-- lower if tracking is lost
)
mp_draw = mp.solutions.drawing_utils

# ----- Camera setup -----
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

if not cap.isOpened():
    print("❌ Camera not opened. Try changing index 0/1")
    exit()

# ----- Gesture settings -----
last_action_time = 0
cooldown = 0.5  # seconds between actions

# Swipe detection
movement_history = []
history_length = 5        # <-- number of frames to average for stable detection
swipe_threshold = 0.04    # <-- change lower= easier swipe, higher= harder swipe

# Pinch zoom
pinch_close = 0.045       # <-- distance to consider pinch closed
pinch_open = 0.09         # <-- distance to consider pinch open
pinch_state = "OPEN"

def dist_norm(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)

def can_trigger():
    global last_action_time
    now = time.time()
    if now - last_action_time > cooldown:
        last_action_time = now
        return True
    return False

print("\n✅ Universal Hand Control Started")
print("➡️ Move hand RIGHT  = NEXT")
print("⬅️ Move hand LEFT   = PREVIOUS")
print("🤏 Pinch close       = ZOOM IN")
print("🤏 Pinch open        = ZOOM OUT")
print("Press Q to exit\n")

# ----- Main loop -----
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    action_text = "✋ Show your FULL hand"
    direction_text = ""
    dx_total = 0

    if result.multi_hand_landmarks:
        hand_landmarks = result.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        lm = hand_landmarks.landmark

        wrist_x = lm[0].x      # use wrist for stable horizontal movement
        pinch_distance = dist_norm(lm[4], lm[8])

        # ----- Track movement history for swipe -----
        movement_history.append(wrist_x)
        if len(movement_history) > history_length:
            movement_history.pop(0)

        if len(movement_history) == history_length:
            dx_total = movement_history[-1] - movement_history[0]

            # ----- Swipe detection -----
            if dx_total > swipe_threshold and can_trigger():
                pyautogui.press("right")  # universal NEXT
                action_text = "➡️ NEXT"
                direction_text = "➡️ Moving RIGHT"
                movement_history = []

            elif dx_total < -swipe_threshold and can_trigger():
                pyautogui.press("left")   # universal PREVIOUS
                action_text = "⬅️ PREVIOUS"
                direction_text = "⬅️ Moving LEFT"
                movement_history = []

        # ----- Pinch Zoom -----
        if pinch_distance < pinch_close and pinch_state != "CLOSED" and can_trigger():
            pyautogui.hotkey("ctrl", "+")
            pinch_state = "CLOSED"
            action_text = "🔍 ZOOM IN"

        elif pinch_distance > pinch_open and pinch_state != "OPEN" and can_trigger():
            pyautogui.hotkey("ctrl", "-")
            pinch_state = "OPEN"
            action_text = "🔎 ZOOM OUT"

    # ----- UI Overlay -----
    cv2.rectangle(frame, (0, 0), (frame.shape[1], 200), (0, 0, 0), -1)
    cv2.putText(frame, "Universal Hand Control", (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
    cv2.putText(frame, "Swipe LEFT = PREVIOUS | RIGHT = NEXT", (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)
    cv2.putText(frame, "Pinch Close = Zoom In | Pinch Open = Zoom Out", (10, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 0.70, (255, 255, 255), 2)
    cv2.putText(frame, direction_text, (10, 130),
                cv2.FONT_HERSHEY_SIMPLEX, 0.80, (0, 255, 0), 2)
    cv2.putText(frame, action_text, (10, 160),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 0), 2)
    cv2.putText(frame, f"dx_total={dx_total:.3f}", (10, 190),  # debug dx
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (200, 200, 200), 2)

    cv2.imshow("Hand Gesture Control (Press Q to exit)", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
