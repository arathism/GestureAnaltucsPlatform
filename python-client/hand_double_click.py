import cv2
import mediapipe as mp
import pyautogui
import time
import math

pyautogui.FAILSAFE = False

# ---------------- MediaPipe Setup ----------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

# ---------------- Camera Setup ----------------
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    cap = cv2.VideoCapture(1)

if not cap.isOpened():
    print("❌ Camera not opened. Try changing index 0/1")
    exit()

# ---------------- SETTINGS ----------------
last_action_time = 0
click_cooldown = 1.2        # slower actions
tap_window = 0.35           # max time gap for double tap
tap_move_threshold = 0.015  # smaller = stricter tap detection

# Pinch sensitivity (EASIER)
pinch_close = 0.060
pinch_open = 0.085
pinch_state = "OPEN"

tap_history = []  # [(time, side)]
prev_index_y = None


def dist_norm(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def can_trigger():
    global last_action_time
    now = time.time()
    if now - last_action_time > click_cooldown:
        last_action_time = now
        return True
    return False


def zoom_in():
    # Ctrl + Mouse Scroll Up (works in most apps)
    pyautogui.keyDown("ctrl")
    pyautogui.scroll(400)
    pyautogui.keyUp("ctrl")


def zoom_out():
    # Ctrl + Mouse Scroll Down (works in most apps)
    pyautogui.keyDown("ctrl")
    pyautogui.scroll(-400)
    pyautogui.keyUp("ctrl")


print("\n✅ HAND DOUBLE TAP + ZOOM CONTROL STARTED")
print("🟦 Double tap on RIGHT side  = NEXT (Right Arrow)")
print("🟥 Double tap on LEFT side   = PREVIOUS (Left Arrow)")
print("🤏 Pinch close = ZOOM IN (Ctrl + Scroll Up)")
print("🤏 Pinch open  = ZOOM OUT (Ctrl + Scroll Down)")
print("Press Q to exit\n")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    action_text = "✋ Show FULL hand"
    debug_text = ""

    # Draw split line
    cv2.line(frame, (w // 2, 0), (w // 2, h), (255, 255, 255), 2)
    cv2.putText(frame, "LEFT SIDE = PREV", (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 255), 2)
    cv2.putText(frame, "RIGHT SIDE = NEXT", (w // 2 + 20, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 255), 2)

    if result.multi_hand_landmarks:
        hand_landmarks = result.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        lm = hand_landmarks.landmark

        # Index tip = 8
        index_tip = lm[8]
        index_x = index_tip.x
        index_y = index_tip.y

        # Pinch thumb tip(4) + index tip(8)
        pinch_distance = dist_norm(lm[4], lm[8])

        # ---------------- DOUBLE TAP LEFT/RIGHT ----------------
        if prev_index_y is not None:
            dy = abs(index_y - prev_index_y)

            if dy < tap_move_threshold:
                side = "LEFT" if index_x < 0.5 else "RIGHT"

                now = time.time()
                tap_history = [(t, s) for (t, s) in tap_history if now - t < tap_window]
                tap_history.append((now, side))

                same_side_taps = [t for (t, s) in tap_history if s == side]

                if len(same_side_taps) >= 2 and can_trigger():
                    if side == "RIGHT":
                        pyautogui.press("right")
                        action_text = "➡️ NEXT PAGE (Right Arrow)"
                    else:
                        pyautogui.press("left")
                        action_text = "⬅️ PREVIOUS PAGE (Left Arrow)"

                    tap_history.clear()

            debug_text = f"dy={dy:.3f} | pinch={pinch_distance:.3f}"

        prev_index_y = index_y

        # ---------------- PINCH ZOOM ----------------
        if pinch_distance < pinch_close and pinch_state != "CLOSED" and can_trigger():
            zoom_in()
            pinch_state = "CLOSED"
            action_text = "🔍 ZOOM IN (Ctrl + Scroll Up)"

        elif pinch_distance > pinch_open and pinch_state != "OPEN" and can_trigger():
            zoom_out()
            pinch_state = "OPEN"
            action_text = "🔎 ZOOM OUT (Ctrl + Scroll Down)"

    # ---------------- UI ----------------
    cv2.rectangle(frame, (0, h - 80), (w, h), (0, 0, 0), -1)
    cv2.putText(frame, action_text, (10, h - 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.85, (0, 255, 255), 2)
    cv2.putText(frame, debug_text, (10, h - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 180, 180), 2)

    cv2.imshow("Hand Double Tap + Zoom (Press Q to exit)", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
