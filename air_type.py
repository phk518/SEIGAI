import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import pyautogui
import time
import math

# --- AI Setup ---
pyautogui.FAILSAFE = False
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

# --- Camera Setup ---
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# --- Force Window to Stay on Top ---
window_name = 'Project Saigai: Air Type'
cv2.namedWindow(window_name)
cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)

# --- Virtual Keyboard Setup ---
# ADDED: The Number Row at the top!
keyboard_keys = [
    ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
    ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";"],
    ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/"]
]

class Button():
    def __init__(self, pos, text, size=[60, 60]):
        self.pos = pos
        self.size = size
        self.text = text

buttonList = []
# 1. Generate the standard alphabet and number keys
for i in range(len(keyboard_keys)):
    for j, key in enumerate(keyboard_keys[i]):
        buttonList.append(Button([60 * j + 20, 60 * i + 50], key))

# 2. Add the custom wide keys at the bottom (Y=290 to sit below the letters)
buttonList.append(Button([20, 290], "CAPS", size=[140, 60]))
buttonList.append(Button([180, 290], "SPACE", size=[260, 60]))
buttonList.append(Button([460, 290], "BACKSPACE", size=[160, 60]))

# --- State Variables ---
last_click_time = 0
click_cooldown = 0.4
last_timestamp = 0 
caps_lock = True  # NEW: Tracks if we are typing in uppercase or lowercase

print("Starting Air Type... Ready for passwords and sentences!")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        continue

    frame = cv2.flip(frame, 1)
    frame_height, frame_width, _ = frame.shape

    # Process AI
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
    
    current_timestamp = int(time.time() * 1000)
    if current_timestamp <= last_timestamp:
        current_timestamp = last_timestamp + 1
    last_timestamp = current_timestamp

    result = landmarker.detect_for_video(mp_image, current_timestamp)

    # --- DRAW THE KEYBOARD ---
    for button in buttonList:
        x, y = button.pos
        w, h = button.size
        
        # DYNAMIC TEXT: Change visual letters based on Caps Lock state
        display_text = button.text
        if len(display_text) == 1 and display_text.isalpha():
            display_text = display_text.upper() if caps_lock else display_text.lower()
            
        # UI Styling depending on text length
        font_scale = 1.5 if len(button.text) > 1 else 3
        text_x = x + 10 if len(button.text) > 1 else x + 15
        text_y = y + 40 if len(button.text) > 1 else y + 45
        
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 255), 2)
        cv2.putText(frame, display_text, (text_x, text_y),
                    cv2.FONT_HERSHEY_PLAIN, font_scale, (255, 255, 255), 3)

    # --- CALCULATE COLLISIONS AND CLICKING ---
    if result.hand_landmarks:
        for hand_landmarks in result.hand_landmarks:
            
            # TRACKING THE MIDDLE FINGER (Landmark 12)
            middle_tip = hand_landmarks[12]
            thumb_tip = hand_landmarks[4]

            pointer_x, pointer_y = int(middle_tip.x * frame_width), int(middle_tip.y * frame_height)
            thumb_x, thumb_y = int(thumb_tip.x * frame_width), int(thumb_tip.y * frame_height)

            # Draw cursor on the middle finger
            cv2.circle(frame, (pointer_x, pointer_y), 15, (0, 255, 0), cv2.FILLED)

            for button in buttonList:
                x, y = button.pos
                w, h = button.size
                
                # Check Hover with the Middle Finger
                if x < pointer_x < x + w and y < pointer_y < y + h:
                    
                    # Determine text to show during hover/click
                    display_text = button.text
                    if len(display_text) == 1 and display_text.isalpha():
                        display_text = display_text.upper() if caps_lock else display_text.lower()

                    font_scale = 1.5 if len(button.text) > 1 else 3
                    text_x = x + 10 if len(button.text) > 1 else x + 15
                    text_y = y + 40 if len(button.text) > 1 else y + 45

                    # Hover Visuals
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (175, 0, 175), cv2.FILLED)
                    cv2.putText(frame, display_text, (text_x, text_y),
                                cv2.FONT_HERSHEY_PLAIN, font_scale, (255, 255, 255), 3)

                    # Calculate distance between Thumb and Middle Finger
                    distance = math.hypot(pointer_x - thumb_x, pointer_y - thumb_y)
                    current_time = time.time()

                    # Check Pinch (Click)
                    if distance < 50 and (current_time - last_click_time) > click_cooldown:
                        # Click Visuals
                        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), cv2.FILLED)
                        cv2.putText(frame, display_text, (text_x, text_y),
                                    cv2.FONT_HERSHEY_PLAIN, font_scale, (255, 255, 255), 3)
                        
                        # --- SYSTEM COMMANDS ---
                        if button.text == "SPACE":
                            pyautogui.press('space')
                        elif button.text == "BACKSPACE":
                            pyautogui.press('backspace')
                        elif button.text == "CAPS":
                            caps_lock = not caps_lock # Toggle the state!
                        else:
                            # Send the exact case to the computer
                            pyautogui.write(display_text)
                            
                        last_click_time = current_time

    cv2.imshow(window_name, frame)

    if cv2.waitKey(5) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()