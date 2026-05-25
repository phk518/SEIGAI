import asyncio
import websockets
import pyautogui
import json

pyautogui.FAILSAFE = False
screen_width, screen_height = pyautogui.size()

# Trackpad State Variables
prev_x, prev_y = None, None
mouse_sensitivity = 1.5
is_dragging = False

async def execute_command(websocket):
    global prev_x, prev_y, is_dragging
    print("\n🟢 Seigai WebXR Connected! Actuator online.")
    try:
        async for message in websocket:
            data = json.loads(message)
            cmd = data.get("type")
            val = data.get("value")

            if cmd == "write":
                pyautogui.write(val)
                
            elif cmd == "press":
                pyautogui.press(val)
                
            elif cmd == "hotkey":
                pyautogui.hotkey(*val)
                print(f"⚡ Macro Executed: {val}")
                
            elif cmd == "mouse_move":
                curr_x, curr_y = val['x'], val['y']
                
                # Delta math (just like your original seigai.py)
                if prev_x is None or prev_y is None:
                    prev_x, prev_y = curr_x, curr_y
                else:
                    dx = curr_x - prev_x
                    dy = curr_y - prev_y
                    move_x = int(dx * screen_width * mouse_sensitivity)
                    move_y = int(dy * screen_height * mouse_sensitivity)
                    
                    mx, my = pyautogui.position()
                    pyautogui.moveTo(mx + move_x, my + move_y)
                    prev_x, prev_y = curr_x, curr_y
                    
            elif cmd == "mouse_down":
                if not is_dragging:
                    pyautogui.mouseDown()
                    is_dragging = True
                    print("🤏 Drag Initiated")
                    
            elif cmd == "mouse_up":
                if is_dragging:
                    pyautogui.mouseUp()
                    is_dragging = False
                    print("🖐 Drag Released")
                    
            elif cmd == "mouse_click":
                pyautogui.click()
                
            elif cmd == "mode_switch":
                print(f"🔄 Engine Switched to: {val}")
                prev_x, prev_y = None, None # Reset trackpad anchor

    except websockets.exceptions.ConnectionClosed:
        print("\n🔴 Seigai WebXR Disconnected.")

async def main():
    print("==================================================")
    print("🚀 Project Seigai: Ultimate OS Actuator RUNNING!")
    print("📡 Listening for WebXR commands on ws://localhost:8765")
    print("==================================================")
    async with websockets.serve(execute_command, "localhost", 8765):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())