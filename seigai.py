import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import pyautogui
import time
import keyboard  # NEW: For global hotkeys

# --- Setup ---
screen_width, screen_height = pyautogui.size()
pyautogui.FAILSAFE = False

# --- SAIGAI SETTINGS ---
SHOW_WINDOW = True         # Set to False to run completely invisibly in the background!
mouse_sensitivity = 1.5    # Trackpad speed multiplier
macro_cooldown = 2.0       # Seconds between window commands

base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.7,
    min_hand_presence_confidence=0.7,
    min_tracking_confidence=0.7
)

landmarker = vision.HandLandmarker.create_from_options(options)
cap = cv2.VideoCapture(0)

# State Variables
is_dragging = False 
last_macro_time = 0
prev_hand_x = None
prev_hand_y = None

# NEW: Pause State
is_paused = False

print("==================================================")
print("🚀 Project Saigai: Ultimate Edition is RUNNING!")
print("🛑 Press 'Ctrl + Alt + P' to Pause/Unpause the AI")
print("❌ Press 'Ctrl + Alt + Q' to completely Quit")
print("==================================================")

while cap.isOpened():
    # --- GLOBAL HOTKEYS ---
    # We check these no matter what, even if the window is hidden
    if keyboard.is_pressed('ctrl+alt+q'):
        print("Quitting Project Saigai...")
        break
        
    if keyboard.is_pressed('ctrl+alt+p'):
        is_paused = not is_paused
        state = "PAUSED" if is_paused else "ACTIVE"
        print(f"Project Saigai is now {state}")
        time.sleep(0.5) # Quick delay so it doesn't trigger 10 times rapidly

    success, frame = cap.read()
    if not success:
        continue

    frame = cv2.flip(frame, 1)
    
    # If paused, we skip all the heavy AI math and just loop the camera
    if is_paused:
        if SHOW_WINDOW:
            cv2.putText(frame, "PAUSED (Ctrl+Alt+P to resume)", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.imshow('Project Saigai', frame)
            cv2.waitKey(5)
        continue

    # --- NORMAL AI PROCESSING ---
    frame_height, frame_width, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    frame_timestamp_ms = int(time.time() * 1000)
    result = landmarker.detect_for_video(mp_image, frame_timestamp_ms)

    if result.hand_landmarks:
        for hand_landmarks in result.hand_landmarks:
            
            index_tip = hand_landmarks[8]
            index_pip = hand_landmarks[6]
            middle_tip = hand_landmarks[12]
            middle_pip = hand_landmarks[10]
            ring_tip = hand_landmarks[16]
            ring_pip = hand_landmarks[14]
            pinky_tip = hand_landmarks[20]
            pinky_pip = hand_landmarks[18]
            knuckle = hand_landmarks[9]

            # --- TRACKPAD ENGINE ---
            current_hand_x = knuckle.x
            current_hand_y = knuckle.y

            if prev_hand_x is None or prev_hand_y is None:
                prev_hand_x = current_hand_x
                prev_hand_y = current_hand_y
            else:
                delta_x = current_hand_x - prev_hand_x
                delta_y = current_hand_y - prev_hand_y

                move_x = int(delta_x * screen_width * mouse_sensitivity)
                move_y = int(delta_y * screen_height * mouse_sensitivity)

                curr_mouse_x, curr_mouse_y = pyautogui.position()
                pyautogui.moveTo(curr_mouse_x + move_x, curr_mouse_y + move_y)

                prev_hand_x = current_hand_x
                prev_hand_y = current_hand_y

            # --- FINGER STATES ---
            fingers_up = {
                "index": index_tip.y < index_pip.y,
                "middle": middle_tip.y < middle_pip.y,
                "ring": ring_tip.y < ring_pip.y,
                "pinky": pinky_tip.y < pinky_pip.y
            }

            # --- MACROS & DRAG AND DROP ---
            is_fist = not fingers_up["index"] and not fingers_up["middle"] and not fingers_up["ring"] and not fingers_up["pinky"]
            is_peace = fingers_up["index"] and fingers_up["middle"] and not fingers_up["ring"] and not fingers_up["pinky"]
            is_three = fingers_up["index"] and fingers_up["middle"] and fingers_up["ring"] and not fingers_up["pinky"]
            is_rock_on = fingers_up["index"] and not fingers_up["middle"] and not fingers_up["ring"] and fingers_up["pinky"]

            current_time = time.time()

            if (current_time - last_macro_time) > macro_cooldown:
                if is_peace:
                    pyautogui.hotkey('win', 'up')
                    last_macro_time = current_time
                elif is_three:
                    pyautogui.hotkey('win', 'down')
                    last_macro_time = current_time
                elif is_rock_on:
                    pyautogui.hotkey('alt', 'f4')
                    last_macro_time = current_time

            if is_fist:
                if not is_dragging:
                    pyautogui.mouseDown()
                    is_dragging = True
                if SHOW_WINDOW:
                    cv2.circle(frame, (int(knuckle.x * frame_width), int(knuckle.y * frame_height)), 15, (0, 0, 255), cv2.FILLED)
            else:
                if is_dragging:
                    pyautogui.mouseUp()
                    is_dragging = False
                if SHOW_WINDOW:
                    cv2.circle(frame, (int(knuckle.x * frame_width), int(knuckle.y * frame_height)), 10, (255, 0, 255), cv2.FILLED)
    else:
        prev_hand_x = None
        prev_hand_y = None

    # --- UI RENDERING ---
    if SHOW_WINDOW:
        cv2.imshow('Project Saigai', frame)
        # We still keep waitKey so OpenCV doesn't crash, but it doesn't control quitting anymore
        cv2.waitKey(5) 

# Clean up safely
if is_dragging:
    pyautogui.mouseUp()
cap.release()
cv2.destroyAllWindows()