"""
✦ GESTURE PARTICLE CANVAS ✦
────────────────────────────
Requirements:
    pip install opencv-python mediapipe numpy

Hand Gestures:
  ☝  1 finger  (index only)       → ATOM   — appear at fingertip
  ✌  2 fingers (index + middle)   → LINE   — draw by moving hand
  ✊  Fist                         → FLAME  — burst at palm
  🖐  Open hand (4-5 fingers up)   → CLEAR  — wipe everything
"""

import cv2
import mediapipe as mp
import numpy as np
import math, random, time

# ─── Canvas / Window ───────────────────────────────────────────────────────────
W, H = 1280, 720

# ─── Colour Palettes (BGR) ─────────────────────────────────────────────────────
ATOM_COLORS  = [(255,245,0),(255,47,123),(172,60,255),(59,230,0),(0,109,255),(0,235,255)]
FLAME_COLORS = [(23,23,220),(0,109,255),(0,180,255),(59,235,255),(200,249,255),(255,255,255)]
LINE_COLORS  = [(255,245,0),(224,64,240),(118,230,0),(0,180,255),(255,60,172),(100,255,200)]

# ─── Particle Stores ───────────────────────────────────────────────────────────
atoms        = []
flames       = []
lines        = []
current_line = []
line_color   = (255, 245, 0)

mode          = "none"
atom_cooldown = 0

# ─── MediaPipe Setup ───────────────────────────────────────────────────────────
mp_hands   = mp.solutions.hands
hands_mdl  = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.72,
    min_tracking_confidence=0.72,
)

# ─── Gesture Detection ─────────────────────────────────────────────────────────
def fingers_up(lm, hand_label):
    """Return (count, [index,middle,ring,pinky], thumb_up)."""
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    states = [lm[t].y < lm[p].y for t, p in zip(tips, pips)]
    count  = sum(states)
    # Thumb: compare x positions
    thumb  = lm[4].x < lm[3].x if hand_label == "Right" else lm[4].x > lm[3].x
    return count, states, thumb

def detect_mode(count, states, thumb):
    idx, mid, rng, pnk = states
    fist = count == 0 and not thumb
    if fist:                                    return "flame"
    if count == 1 and idx:                      return "atom"
    if count == 2 and idx and mid:              return "line"
    if count >= 4:                              return "clear"
    return "none"

# ─── Helpers ───────────────────────────────────────────────────────────────────
def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

def clamp(v, lo, hi): return max(lo, min(hi, v))

def draw_glow_circle(canvas, cx, cy, r, color, layers=4):
    cx, cy, r = int(cx), int(cy), int(r)
    for i in range(layers, 0, -1):
        rr = r + i * 4
        c  = lerp(color, (0, 0, 10), i / (layers + 1))
        cv2.circle(canvas, (cx, cy), rr, c, -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), r, color, -1, cv2.LINE_AA)

def draw_glow_line(canvas, p1, p2, color, width=3, layers=4):
    for i in range(layers, 0, -1):
        c = lerp(color, (0, 0, 10), i * 0.22)
        cv2.line(canvas, p1, p2, c, width + i * 2, cv2.LINE_AA)
    cv2.line(canvas, p1, p2, color, width, cv2.LINE_AA)

# ─── Factories ─────────────────────────────────────────────────────────────────
def make_atom(x, y):
    col   = random.choice(ATOM_COLORS)
    num_e = random.randint(2, 5)
    electrons = []
    for _ in range(num_e):
        dist = random.randint(24, 54)
        electrons.append({
            "angle": random.uniform(0, 2*math.pi),
            "speed": random.uniform(0.025, 0.075) * random.choice([-1, 1]),
            "dist":  dist,
            "color": random.choice(ATOM_COLORS),
            "size":  random.randint(3, 7),
            "tilt":  random.uniform(0.25, 0.95),
        })
    atoms.append({"x": x, "y": y, "r": random.randint(8, 14),
                  "color": col, "electrons": electrons})

def spawn_flames(x, y, burst=15):
    for _ in range(burst):
        angle = random.uniform(-math.pi, math.pi)
        speed = random.uniform(0.5, 3.2)
        life  = random.randint(22, 50)
        flames.append({
            "x": x + random.gauss(0, 6),
            "y": y + random.gauss(0, 6),
            "vx": math.cos(angle) * speed * 0.4,
            "vy": math.sin(angle) * speed - random.uniform(1.2, 3.5),
            "life": life, "max_life": life,
            "size": random.uniform(3, 10),
            "color": random.choice(FLAME_COLORS),
        })

# ─── Update Physics ────────────────────────────────────────────────────────────
def update_particles():
    global atom_cooldown
    atom_cooldown = max(0, atom_cooldown - 1)
    for a in atoms:
        for e in a["electrons"]:
            e["angle"] += e["speed"]
    for f in flames[:]:
        f["x"]  += f["vx"]
        f["y"]  += f["vy"]
        f["vy"] -= 0.09
        f["vx"] += random.uniform(-0.12, 0.12)
        f["life"] -= 1
        if f["life"] <= 0:
            flames.remove(f)

# ─── Draw Particles ────────────────────────────────────────────────────────────
def draw_particles(canvas):
    # ── Flames ──
    for f in flames:
        ratio = f["life"] / f["max_life"]
        c  = lerp(f["color"], (255, 255, 255), 1 - ratio)
        s  = max(1, int(f["size"] * ratio))
        cx = clamp(int(f["x"]), 0, W - 1)
        cy = clamp(int(f["y"]), 0, H - 1)
        draw_glow_circle(canvas, cx, cy, s, c, layers=3)

    # ── Committed lines ──
    for ln in lines:
        pts = ln["points"]
        for i in range(1, len(pts)):
            draw_glow_line(canvas, pts[i-1], pts[i], ln["color"], width=3)

    # ── Active line ──
    if len(current_line) >= 2:
        for i in range(1, len(current_line)):
            draw_glow_line(canvas, current_line[i-1], current_line[i],
                           line_color, width=3)

    # ── Atoms ──
    for a in atoms:
        ax, ay = int(a["x"]), int(a["y"])
        # Orbit ellipses
        for e in a["electrons"]:
            rx = int(e["dist"])
            ry = max(5, int(e["dist"] * e["tilt"]))
            ring_c = lerp(a["color"], (0, 0, 20), 0.68)
            cv2.ellipse(canvas, (ax, ay), (rx, ry), 0, 0, 360, ring_c, 1)
        # Nucleus
        draw_glow_circle(canvas, ax, ay, a["r"], a["color"], layers=4)
        # Electrons
        for e in a["electrons"]:
            ex = int(ax + math.cos(e["angle"]) * e["dist"])
            ey = int(ay + math.sin(e["angle"]) * e["dist"] * e["tilt"])
            draw_glow_circle(canvas, ex, ey, e["size"], e["color"], layers=2)

# ─── HUD Overlay ───────────────────────────────────────────────────────────────
GESTURE_ICONS = {
    "atom":  ("☝  1 FINGER",  (0, 235, 255)),
    "flame": ("✊  FIST",      (0, 109, 255)),
    "line":  ("✌  2 FINGERS", (224, 64, 240)),
    "clear": ("🖐  OPEN HAND", (80, 220, 80)),
    "none":  ("—  NONE",      (100, 100, 100)),
}

def draw_hud(canvas, current_mode, finger_tip_pos):
    label, color = GESTURE_ICONS.get(current_mode, GESTURE_ICONS["none"])

    # Mode pill background
    cv2.rectangle(canvas, (12, 12), (320, 60), (10, 10, 20), -1)
    cv2.rectangle(canvas, (12, 12), (320, 60), color, 1)
    cv2.putText(canvas, f"MODE: {label}", (22, 46),
                cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 1, cv2.LINE_AA)

    # Legend
    legend = [
        ("☝ 1 finger  ATOM",        (0, 235, 255)),
        ("✌ 2 fingers LINE",         (224, 64, 240)),
        ("✊ Fist      FLAME",        (0, 150, 255)),
        ("🖐 5 fingers CLEAR",        (80, 220, 80)),
        ("Q  quit",                  (160, 160, 160)),
    ]
    bx, by = 12, H - 10 - len(legend) * 22
    cv2.rectangle(canvas, (8, by - 8), (240, H - 8), (10, 10, 20), -1)
    for i, (txt, c) in enumerate(legend):
        cv2.putText(canvas, txt, (bx, by + i * 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.48, c, 1, cv2.LINE_AA)

    # Fingertip crosshair
    if finger_tip_pos:
        fx, fy = finger_tip_pos
        _, c = GESTURE_ICONS.get(current_mode, GESTURE_ICONS["none"])
        cv2.circle(canvas, (fx, fy), 12, c, 1, cv2.LINE_AA)
        cv2.circle(canvas, (fx, fy),  3, c, -1, cv2.LINE_AA)
        cv2.line(canvas, (fx - 18, fy), (fx - 8, fy), c, 1)
        cv2.line(canvas, (fx + 8, fy), (fx + 18, fy), c, 1)
        cv2.line(canvas, (fx, fy - 18), (fx, fy - 8), c, 1)
        cv2.line(canvas, (fx, fy + 8), (fx, fy + 18), c, 1)

# ─── Main Loop ─────────────────────────────────────────────────────────────────
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, W)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, H)

# Persistent canvas (particles live here)
particle_canvas = np.zeros((H, W, 3), dtype=np.uint8)
prev_mode = "none"

print("✦ Gesture Particle Canvas started — press Q to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠  Could not read from webcam.")
        break

    frame = cv2.flip(frame, 1)                          # mirror
    frame = cv2.resize(frame, (W, H))

    # Darken camera feed so particles pop
    dark_frame = cv2.addWeighted(frame, 0.30, np.zeros_like(frame), 0.70, 0)

    # ── Hand Detection ──────────────────────────────────────────────────────
    rgb    = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands_mdl.process(rgb)

    tip_pos      = None
    current_mode = "none"

    if result.multi_hand_landmarks and result.multi_handedness:
        for hlm, hhand in zip(result.multi_hand_landmarks,
                               result.multi_handedness):
            lm     = hlm.landmark
            label  = hhand.classification[0].label

            count, states, thumb = fingers_up(lm, label)
            current_mode = detect_mode(count, states, thumb)

            # Landmark coords
            ix = int(lm[8].x * W)   # index tip
            iy = int(lm[8].y * H)
            px = int(lm[9].x * W)   # palm centre
            py = int(lm[9].y * H)
            tip_pos = (ix, iy)

            # ── Actions ────────────────────────────────────────────────────
            if current_mode == "clear":
                atoms.clear(); flames.clear(); lines.clear()
                current_line.clear()
                particle_canvas[:] = 0

            elif current_mode == "atom":
                if atom_cooldown <= 0:
                    make_atom(ix, iy)
                    atom_cooldown = 14

            elif current_mode == "flame":
                spawn_flames(px, py, burst=12)

            elif current_mode == "line":
                pt = (ix, iy)
                if (not current_line or
                        abs(ix - current_line[-1][0]) > 3 or
                        abs(iy - current_line[-1][1]) > 3):
                    current_line.append(pt)

            # Finish line when switching away from line mode
            if prev_mode == "line" and current_mode != "line":
                if len(current_line) >= 2:
                    lines.append({"points": list(current_line),
                                  "color": random.choice(LINE_COLORS)})
                current_line.clear()

            # Draw faint skeleton
            for conn in mp_hands.HAND_CONNECTIONS:
                x1 = int(lm[conn[0]].x * W); y1 = int(lm[conn[0]].y * H)
                x2 = int(lm[conn[1]].x * W); y2 = int(lm[conn[1]].y * H)
                cv2.line(dark_frame, (x1, y1), (x2, y2), (60, 60, 80), 1)

    else:
        # No hand → finish any open line
        if prev_mode == "line" and len(current_line) >= 2:
            lines.append({"points": list(current_line),
                          "color": random.choice(LINE_COLORS)})
        if current_line:
            current_line.clear()

    prev_mode = current_mode

    # ── Physics & Drawing ───────────────────────────────────────────────────
    update_particles()
    particle_canvas[:] = 0
    draw_particles(particle_canvas)

    # ── Compose: darkened camera + particles ────────────────────────────────
    output = cv2.add(dark_frame, particle_canvas)

    # ── HUD ─────────────────────────────────────────────────────────────────
    draw_hud(output, current_mode, tip_pos)

    cv2.imshow("✦ Gesture Particle Canvas", output)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()