# Gesture-particle-canvas
Real-time gesture-controlled particle canvas — paint atoms, flames &amp; neon lines in mid-air using Python, OpenCV &amp; MediaPipe.

> Paint atoms, flames, and glowing lines in mid-air — using only your hands.

A real-time, gesture-controlled particle effects system built with Python, OpenCV, and MediaPipe. Your webcam becomes a canvas. Your hand becomes the brush.
---
## ✨ Demo
| Gesture | Effect |
|---|---|
| ☝ **1 finger** — Index up | Spawn a glowing **atom** with animated orbiting electrons |
| ✌ **2 fingers** — Peace sign | Draw **neon lines** by moving your hand |
| ✊ **Fist** | Burst of **fire particles** from your palm |
| 🖐 **Open hand** — 4–5 fingers | **Clear** the canvas |
---

## 🛠 Tech Stack
- **Python 3.11**
- **OpenCV** — webcam capture & rendering
- **MediaPipe 0.10.14** — real-time hand landmark detection (21 points)
- **NumPy** — canvas compositing
---
## ⚙️ Installation
> ⚠️ Requires **Python 3.11** — MediaPipe does not support Python 3.12+
**1. Clone the repo**
```bash
git clone https://github.com/YOUR_USERNAME/gesture-particle-canvas.git
cd gesture-particle-canvas
```
**2. Install dependencies**
```bash
py -3.11 -m pip install opencv-python mediapipe==0.10.14 numpy
```
**3. Run**
```bash
py -3.11 gesture_particle_canvas.py
```
Press `Q` to quit.
---
## 🎮 How It Works
MediaPipe tracks **21 hand landmarks** per frame. The app reads which fingers are extended to classify one of four gestures in real time:
- **Atom mode** — a nucleus + tilted orbital rings + animated electron dots are spawned at your index fingertip, each in a randomised neon colour
- **Flame mode** — physics-based particles burst from your palm with simulated buoyancy, gravity, and colour fade (red → orange → yellow → white)
- **Line mode** — smooth glowing strokes are drawn as you move your hand; each stroke gets a multi-layer bloom effect and is committed to the canvas when you switch gestures
- **Clear mode** — detected instantly when your full hand is open
The camera feed is darkened to 30% opacity so particles appear to glow on top of it.
---
## 📁 Project Structure
---

## 🔧 Troubleshooting
| Problem | Fix |
|---|---|
| `module 'mediapipe' has no attribute 'solutions'` | Run `pip install mediapipe==0.10.14` |
| Webcam not opening | Check that no other app is using your camera |
| Gestures not detected | Ensure good lighting and keep your hand clearly in frame |
| Installation drops mid-download | Re-run the pip command or switch to a more stable network connection |
---

## 🚀 Built By
**Motsamai Mashaba**  
Founder of [Mash Enterprise](https://mashenterprise999.co.za) · Software Engineering Student @ Eduvos
---
## 📄 License
MIT License — free to use, modify, and share.
