# SEIGAI AR (WebXR Edition)

**Project Saigai** evolved. This branch contains the "Ultimate Edition" of the OS—a dual-stack spatial operating system utilizing **WebXR** for high-fidelity 3D rendering and a **WebSocket Actuator** for low-latency OS control.

## 🏗 Architecture
The system is decoupled to leverage the strengths of both environments:

* **Frontend (Browser):** Built with **Three.js** and **MediaPipe**. Handles real-time computer vision, hand skeleton mapping, and the 3D "Telekinetic Carousel" interface.
* **Transport:** A persistent **WebSocket** bridge (`ws://localhost:8765`) providing sub-100ms latency between the browser and the machine.
* **Backend (Python):** A headless actuator using `PyAutoGUI` that converts spatial intent into OS-level commands (typing, mouse movement, window snapping).

## 🚀 Key Features
* **Telekinetic Carousel:** Physics-based 3D keyboard with momentum scrolling.
* **Gesture Intelligence:** State-machine logic that switches between "Air Type" (Typing) and "Saigai OS" (Mouse Control) modes.
* **OS Macros:** Gesture-based shortcuts for `Win+Up`, `Win+Down`, and `Alt+F4`.
* **Visual UX:** Real-time reticles, hover states, and frosted-glass transparency.

## 🛠 Prerequisites
* **Python 3.x**
* **Dependencies:**
  ```bash
  pip install websockets pyautogui
