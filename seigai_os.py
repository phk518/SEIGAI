import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import pyautogui
import time
import math

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

screen_width, screen_height = pyautogui.size()

BASE_OPTIONS = python.BaseOptions(model_asset_path="hand_landmarker.task")
OPTIONS = vision.HandLandmarkerOptions(
    base_options=BASE_OPTIONS,
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.7,
    min_hand_presence_confidence=0.7,
    min_tracking_confidence=0.7,
)
landmarker = vision.HandLandmarker.create_from_options(OPTIONS)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

window_name = "Project Seigai: Unified OS"
cv2.namedWindow(window_name)
cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)

keyboard_keys = [
    ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
    ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";"],
    ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/"],
]

class Button:
    def __init__(self, pos, text, size=(60, 60)):
        self.pos = pos
        self.size = size
        self.text = text

button_list = []
for i, row in enumerate(keyboard_keys):
    for j, key in enumerate(row):
        button_list.append(Button([60 * j + 20, 60 * i + 60], key))
button_list.append(Button([20, 300], "CAPS", size=(140, 60)))
button_list.append(Button([180, 300], "SPACE", size=(260, 60)))
button_list.append(Button([460, 300], "BACKSPACE", size=(160, 60)))

current_mode = "MOUSE"
last_mode_switch = 0.0
mode_cooldown = 1.5

caps_lock = True
last_type_time = 0.0
type_cooldown = 0.4

is_dragging = False
last_macro_time = 0.0
macro_cooldown = 2.0

prev_hand_x = None
prev_hand_y = None
mouse_sensitivity = 1.5
smooth_x = 0.0
smooth_y = 0.0
mouse_alpha = 0.25

last_timestamp = 0

print("==================================================")
print("🚀 Project Seigai OS: Premium UI Edition is RUNNING!")
print("☝️ Raise ONLY your Index Finger to switch modes.")
print("==================================================")

try:
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            continue

        frame = cv2.flip(frame, 1)
        frame_height, frame_width, _ = frame.shape

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        current_timestamp = int(time.time() * 1000)
        if current_timestamp <= last_timestamp:
            current_timestamp = last_timestamp + 1
        last_timestamp = current_timestamp

        result = landmarker.detect_for_video(mp_image, current_timestamp)
        current_time = time.time()

        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame_width, 45), (20, 20, 20), cv2.FILLED)

        hovered_button = None
        clicked_button = None
        pointer_x, pointer_y = 0, 0

        if result.hand_landmarks:
            hand_landmarks = result.hand_landmarks[0]

            index_tip, index_pip = hand_landmarks[8], hand_landmarks[6]
            middle_tip, middle_pip = hand_landmarks[12], hand_landmarks[10]
            ring_tip, ring_pip = hand_landmarks[16], hand_landmarks[14]
            pinky_tip, pinky_pip = hand_landmarks[20], hand_landmarks[18]
            thumb_tip = hand_landmarks[4]
            knuckle = hand_landmarks[9]

            fingers_up = {
                "index": index_tip.y < index_pip.y,
                "middle": middle_tip.y < middle_pip.y,
                "ring": ring_tip.y < ring_pip.y,
                "pinky": pinky_tip.y < pinky_pip.y,
            }

            is_index_only = (
                fingers_up["index"]
                and not fingers_up["middle"]
                and not fingers_up["ring"]
                and not fingers_up["pinky"]
            )

            if is_index_only and (current_time - last_mode_switch) > mode_cooldown:
                current_mode = "KEYBOARD" if current_mode == "MOUSE" else "MOUSE"
                last_mode_switch = current_time
                prev_hand_x = None
                prev_hand_y = None
                smooth_x = 0.0
                smooth_y = 0.0

            if current_mode == "MOUSE":
                current_hand_x, current_hand_y = knuckle.x, knuckle.y

                if prev_hand_x is None or prev_hand_y is None:
                    prev_hand_x, prev_hand_y = current_hand_x, current_hand_y
                else:
                    delta_x = current_hand_x - prev_hand_x
                    delta_y = current_hand_y - prev_hand_y

                    smooth_x = (mouse_alpha * delta_x) + ((1.0 - mouse_alpha) * smooth_x)
                    smooth_y = (mouse_alpha * delta_y) + ((1.0 - mouse_alpha) * smooth_y)

                    if abs(smooth_x) > 0.001 or abs(smooth_y) > 0.001:
                        move_x = int(smooth_x * screen_width * mouse_sensitivity)
                        move_y = int(smooth_y * screen_height * mouse_sensitivity)

                        curr_mouse_x, curr_mouse_y = pyautogui.position()
                        pyautogui.moveTo(curr_mouse_x + move_x, curr_mouse_y + move_y, duration=0)

                    prev_hand_x, prev_hand_y = current_hand_x, current_hand_y

                is_fist = not any(fingers_up.values())
                is_peace = fingers_up["index"] and fingers_up["middle"] and not fingers_up["ring"] and not fingers_up["pinky"]
                is_three = fingers_up["index"] and fingers_up["middle"] and fingers_up["ring"] and not fingers_up["pinky"]
                is_rock_on = fingers_up["index"] and not fingers_up["middle"] and not fingers_up["ring"] and fingers_up["pinky"]

                if (current_time - last_macro_time) > macro_cooldown:
                    if is_peace:
                        pyautogui.hotkey("win", "up")
                        last_macro_time = current_time
                    elif is_three:
                        pyautogui.hotkey("win", "down")
                        last_macro_time = current_time
                    elif is_rock_on and not is_index_only:
                        pyautogui.hotkey("alt", "f4")
                        last_macro_time = current_time

                cursor_px = int(knuckle.x * frame_width)
                cursor_py = int(knuckle.y * frame_height)

                if is_fist:
                    if not is_dragging:
                        pyautogui.mouseDown()
                        is_dragging = True
                    cv2.circle(frame, (cursor_px, cursor_py), 15, (0, 165, 255), 2)
                    cv2.circle(frame, (cursor_px, cursor_py), 5, (0, 165, 255), cv2.FILLED)
                else:
                    if is_dragging:
                        pyautogui.mouseUp()
                        is_dragging = False
                    cv2.circle(frame, (cursor_px, cursor_py), 12, (255, 255, 255), 2)
                    cv2.circle(frame, (cursor_px, cursor_py), 3, (255, 255, 255), cv2.FILLED)

            elif current_mode == "KEYBOARD":
                pointer_x = int(middle_tip.x * frame_width)
                pointer_y = int(middle_tip.y * frame_height)
                thumb_x = int(thumb_tip.x * frame_width)
                thumb_y = int(thumb_tip.y * frame_height)

                for button in button_list:
                    x, y = button.pos
                    w, h = button.size

                    if x < pointer_x < x + w and y < pointer_y < y + h:
                        hovered_button = button
                        distance = math.hypot(pointer_x - thumb_x, pointer_y - thumb_y)

                        if distance < 50 and (current_time - last_type_time) > type_cooldown:
                            clicked_button = button

                            if button.text == "SPACE":
                                pyautogui.press("space")
                            elif button.text == "BACKSPACE":
                                pyautogui.press("backspace")
                            elif button.text == "CAPS":
                                caps_lock = not caps_lock
                            else:
                                write_text = button.text.upper() if caps_lock else button.text.lower()
                                pyautogui.write(write_text)

                            last_type_time = current_time

        else:
            prev_hand_x = None
            prev_hand_y = None
            smooth_x = 0.0
            smooth_y = 0.0
            if is_dragging:
                pyautogui.mouseUp()
                is_dragging = False

        if current_mode == "KEYBOARD":
            for button in button_list:
                x, y = button.pos
                w, h = button.size

                if button == clicked_button:
                    cv2.rectangle(overlay, (x, y), (x + w, y + h), (255, 255, 0), cv2.FILLED)
                elif button == hovered_button:
                    cv2.rectangle(overlay, (x, y), (x + w, y + h), (120, 120, 120), cv2.FILLED)
                else:
                    cv2.rectangle(overlay, (x, y), (x + w, y + h), (40, 40, 40), cv2.FILLED)

        alpha = 0.65
        frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

        if current_mode == "MOUSE":
            cv2.putText(frame, "TRACKPAD ACTIVE", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        else:
            cv2.putText(frame, "AIR TYPE ACTIVE", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        if (current_time - last_mode_switch) < mode_cooldown:
            cv2.putText(frame, "SWITCHING...", (frame_width - 220, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        if current_mode == "KEYBOARD":
            for button in button_list:
                x, y = button.pos
                w, h = button.size
                cv2.rectangle(frame, (x, y), (x + w, y + h), (200, 200, 200), 1)

                display_text = button.text
                if len(display_text) == 1 and display_text.isalpha():
                    display_text = display_text.upper() if caps_lock else display_text.lower()

                font_scale = 1.2 if len(button.text) > 1 else 2
                font_thickness = 2
                font = cv2.FONT_HERSHEY_DUPLEX

                text_size = cv2.getTextSize(display_text, font, font_scale, font_thickness)[0]
                text_x = x + (w - text_size[0]) // 2
                text_y = y + (h + text_size[1]) // 2

                cv2.putText(frame, display_text, (text_x, text_y), font, font_scale, (255, 255, 255), font_thickness)

            if result.hand_landmarks:
                cv2.circle(frame, (pointer_x, pointer_y), 15, (255, 255, 0), 2)
                cv2.circle(frame, (pointer_x, pointer_y), 3, (255, 255, 0), cv2.FILLED)

        cv2.imshow(window_name, frame)

        if cv2.waitKey(5) & 0xFF == ord("q"):
            break

finally:
    if is_dragging:
        pyautogui.mouseUp()
    cap.release()
    cv2.destroyAllWindows()