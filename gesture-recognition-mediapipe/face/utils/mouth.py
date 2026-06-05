# utils/mouth.py
import math

NOSE_IDX = 1
LEFT_CORNER_IDX = 61
RIGHT_CORNER_IDX = 291
LEFT_HEAD_IDX = 234
RIGHT_HEAD_IDX = 454

def _get_xy(frame_landmarks, idx):
    x, y, *rest = frame_landmarks[idx]
    return float(x), float(y)

def compute_mouth_distances(frame_landmarks):
    if not frame_landmarks:
        return {
            "dist_left_norm": 0.0,
            "dist_right_norm": 0.0,
            "dist_avg_norm": 0.0,
        }

    hx_l, hy_l = _get_xy(frame_landmarks, LEFT_HEAD_IDX)
    hx_r, hy_r = _get_xy(frame_landmarks, RIGHT_HEAD_IDX)
    head_width = math.hypot(hx_r - hx_l, hy_r - hy_l)
    if head_width < 1e-6:
        head_width = 1e-6

    nx, ny = _get_xy(frame_landmarks, NOSE_IDX)
    lx, ly = _get_xy(frame_landmarks, LEFT_CORNER_IDX)
    rx, ry = _get_xy(frame_landmarks, RIGHT_CORNER_IDX)

    dist_left = math.hypot(lx - nx, ly - ny) / head_width
    dist_right = math.hypot(rx - nx, ry - ny) / head_width
    dist_avg = 0.5 * (dist_left + dist_right)

    return {
        "dist_left_norm": float(dist_left),
        "dist_right_norm": float(dist_right),
        "dist_avg_norm": float(dist_avg),
    }
