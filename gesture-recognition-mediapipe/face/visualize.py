# neutral_viewer.py
# Prosti viewer za neutral_landmarks.json – iscrta sve tačke na 2D grafiku.

import json
import os
import numpy as np
import matplotlib.pyplot as plt


JSON_PATH = "neutral_landmarks.json"  # promeni ako se fajl zove drugačije


def load_neutral_points(json_path: str):
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Nema fajla: {json_path}")

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    points = data.get("points", [])
    if not points:
        raise ValueError("Nema 'points' u JSON-u ili je lista prazna.")

    xs = [p["x"] for p in points]
    ys = [p["y"] for p in points]
    zs = [p.get("z", 0.0) for p in points]  # z nije bitan za 2D prikaz ali pokupimo ga

    xs = np.array(xs, dtype=np.float32)
    ys = np.array(ys, dtype=np.float32)
    zs = np.array(zs, dtype=np.float32)

    return xs, ys, zs, data


def show_face_2d(xs, ys, meta=None):
    """
    Prosti 2D prikaz:
    - x, y su normalizovane [0,1] koordinate iz MediaPipe-a
    - invertujemo y da izgleda kao na slici
    """
    plt.style.use("dark_background")

    fig, ax = plt.subplots(figsize=(5, 6))
    fig.patch.set_facecolor("#0A0A0A")
    ax.set_facecolor("#121212")

    # scatter svih tačaka
    ax.scatter(xs, ys, s=15, c="#00E5FF", edgecolors="#222222", linewidths=0.4)

    # označi recimo nos (index 1) i bradu (152) ako postoje
    if len(xs) > 152:
        ax.scatter([xs[1]], [ys[1]], s=40, c="#FFEB3B", label="nos (1)")
        ax.scatter([xs[152]], [ys[152]], s=40, c="#FF5252", label="brada (152)")
        ax.scatter([xs[61]], [ys[61]], s=40, c="#FF5252", label="brada (152)")
        ax.scatter([xs[291]], [ys[291]], s=40, c="#FF5252", label="brada (152)")
        ax.scatter([xs[13]], [ys[13]], s=40, c="#FF5252", label="brada (152)")
        ax.scatter([xs[14]], [ys[14]], s=40, c="#FF5252", label="brada (152)")

    ax.set_aspect("equal", adjustable="box")
    ax.invert_yaxis()  # da gore bude gore kao na slici

    ax.set_xticks([])
    ax.set_yticks([])

    title = "Neutral face landmarks"
    if meta is not None:
        uid = meta.get("user_id")
        if uid:
            title += f" — {uid}"
    ax.set_title(title, color="#FFFFFF", fontsize=11)

    ax.grid(alpha=0.15, color="#444444")

    ax.legend(loc="upper right", fontsize=8)

    plt.tight_layout()
    plt.show()


def main():
    xs, ys, zs, meta = load_neutral_points(JSON_PATH)
    print(f"[INFO] Učitao {len(xs)} tačaka iz {JSON_PATH}")
    show_face_2d(xs, ys, meta)


if __name__ == "__main__":
    main()
