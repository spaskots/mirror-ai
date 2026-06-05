# neutral_utils.py
import json
import csv
import math
import os

# Koliko frejmova skupljamo tokom kalibracije (30 fps ~ oko 5s)
CALIBRATION_FRAMES = 150
WINDOW_SIZE = 30  # veličina prozora za najmirniji segment (~1s)


def landmarks_to_list(face_landmarks):
    """Pretvori MediaPipe landmarke u listu [(x,y,z), ...]"""
    return [(lm.x, lm.y, lm.z) for lm in face_landmarks.landmark]


def compute_motion_between_frames(frame_a, frame_b):
    """
    Izračunaj prosečno pomeranje SVIH tačaka između dva frejma.
    frame_a, frame_b: lista (x,y,z) dužine 468
    Vraća: jedan broj (što manji, to mirnije)
    """
    n = min(len(frame_a), len(frame_b))
    if n == 0:
        return float("inf")

    total_dist = 0.0

    for i in range(n):
        x1, y1, z1 = frame_a[i]
        x2, y2, z2 = frame_b[i]
        dx = x2 - x1
        dy = y2 - y1
        dz = z2 - z1
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        total_dist += dist

    return total_dist / n


def find_best_neutral_window(frames):
    """
    Nađi prozor frejmova (dužine WINDOW_SIZE) sa najmanjim prosečnim motion-om.
    frames: lista frejmova, svaki frejm je lista (x,y,z)
    Vraća: (start_index, end_index)
    """
    if len(frames) < WINDOW_SIZE + 1:
        # premalo frejmova, uzmi sve
        return 0, len(frames)

    motions = []
    for i in range(1, len(frames)):
        m = compute_motion_between_frames(frames[i - 1], frames[i])
        motions.append(m)

    best_start = 0
    best_avg_motion = float("inf")

    for start in range(0, len(motions) - WINDOW_SIZE + 1):
        window = motions[start : start + WINDOW_SIZE]
        avg_m = sum(window) / len(window)
        if avg_m < best_avg_motion:
            best_avg_motion = avg_m
            best_start = start

    best_end = best_start + WINDOW_SIZE
    best_end = min(best_end, len(frames))

    return best_start, best_end


def compute_neutral_landmarks(frames, start_idx, end_idx):
    """
    Računa prosečne landmarke (x,y,z) kroz zadati opseg frejmova.
    frames: lista frejmova (svaki frejm: lista (x,y,z))
    start_idx, end_idx: uključen start, isključen end
    Vraća: lista dict-ova [{ "index": i, "x":..., "y":..., "z":... }, ...]
    """
    if start_idx >= end_idx or start_idx < 0 or end_idx > len(frames):
        raise ValueError("Neispravan opseg frejmova za neutral.")

    num_frames = end_idx - start_idx
    num_points = len(frames[0])

    sum_x = [0.0] * num_points
    sum_y = [0.0] * num_points
    sum_z = [0.0] * num_points

    for f_idx in range(start_idx, end_idx):
        frame = frames[f_idx]
        for i, (x, y, z) in enumerate(frame):
            sum_x[i] += x
            sum_y[i] += y
            sum_z[i] += z

    neutral = []
    for i in range(num_points):
        neutral.append(
            {
                "index": i,
                "x": sum_x[i] / num_frames,
                "y": sum_y[i] / num_frames,
                "z": sum_z[i] / num_frames,
            }
        )

    return neutral


def save_neutral_to_json(neutral_landmarks, filename="neutral_landmarks.json", user_id="user_1"):
    data = {
        "user_id": user_id,
        "num_points": len(neutral_landmarks),
        "points": neutral_landmarks,
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"[INFO] Neutralni landmarki sačuvani u {filename}")


def save_neutral_to_csv(neutral_landmarks, filename="neutral_landmarks.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["index", "x", "y", "z"])
        for p in neutral_landmarks:
            writer.writerow([p["index"], p["x"], p["y"], p["z"]])
    print(f"[INFO] Neutralni landmarki sačuvani u {filename}")

def load_neutral_from_json(filename="neutral_landmarks.json"):
    if not os.path.exists(filename):
        print(f"[WARN] {filename} ne postoji.")
        return None

    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    points = data.get("points", [])
    if not points:
        print("[WARN] U JSON-u nema 'points'.")
        return None

    print(f"[INFO] Učitano {len(points)} neutralnih landmarka iz {filename}")
    return points


def validate_neutral_landmarks(neutral_landmarks):
    if neutral_landmarks is None:
        print("[DEBUG] neutral_landmarks is None")
        return False
    if not isinstance(neutral_landmarks, list):
        print("[DEBUG] neutral_landmarks nije lista:", type(neutral_landmarks))
        return False
    if len(neutral_landmarks) == 0:
        print("[DEBUG] neutral_landmarks je prazna lista")
        return False

    idxs = {p.get("index") for p in neutral_landmarks if "index" in p}
    missing = [i for i in (0, 477) if i not in idxs]

    if missing:
        print(f"[DEBUG] neutral_landmarks ne sadrži index(e): {missing}")
        return False

    print(f"[DEBUG] neutral_landmarks OK, broj tačaka: {len(neutral_landmarks)}")
    return True