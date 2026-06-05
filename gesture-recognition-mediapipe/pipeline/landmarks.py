# pipeline/landmarks.py
import copy
import itertools
from typing import List, Tuple

import cv2 as cv
import numpy as np

from hooks.draw import FACE_ALLOWED, LEFT_EYE_OUTER, RIGHT_EYE_OUTER, POSE_ALLOWED


def calc_bounding_rect(image, landmarks):
    image_width, image_height = image.shape[1], image.shape[0]

    landmark_array = np.empty((0, 2), int)
    for landmark in landmarks.landmark:
        x = min(int(landmark.x * image_width), image_width - 1)
        y = min(int(landmark.y * image_height), image_height - 1)
        landmark_array = np.append(landmark_array, [[x, y]], axis=0)

    x, y, w, h = cv.boundingRect(landmark_array)
    return [x, y, x + w, y + h]


def calc_landmark_list(image, landmarks) -> List[List[int]]:
    image_width, image_height = image.shape[1], image.shape[0]
    points = []
    for lm in landmarks.landmark:
        x = min(int(lm.x * image_width), image_width - 1)
        y = min(int(lm.y * image_height), image_height - 1)
        points.append([x, y])
    return points


def calc_pose_landmark_list(image, pose_landmarks) -> List[List[int]]:
    h, w = image.shape[0], image.shape[1]
    pts = []
    for lm in pose_landmarks.landmark:
        x = min(int(lm.x * w), w - 1)
        y = min(int(lm.y * h), h - 1)
        pts.append([x, y])
    return pts


def calc_face_landmark_list(image, face_landmarks) -> List[List[float]]:
    """Vrati listu od 468 tačaka u pikselima (float)."""
    h, w = image.shape[:2]
    pts = []
    for lm in face_landmarks.landmark:
        x = lm.x * w
        y = lm.y * h
        pts.append([x, y])
    return pts


def pre_process_landmark(landmark_list: List[List[int]]) -> List[float]:
    temp = copy.deepcopy(landmark_list)

    base_x, base_y = temp[0][0], temp[0][1]
    for i, (x, y) in enumerate(temp):
        temp[i][0] = x - base_x
        temp[i][1] = y - base_y

    flat = [v for pt in temp for v in pt]
    max_value = max(map(abs, flat)) or 1.0
    return [n / max_value for n in flat]


def preprocess_pose_subset_xy(subset_xy: List[List[int]], all_xy: List[List[int]]) -> List[float]:
    # baza = sredina ramena
    lx, ly = all_xy[11]
    rx, ry = all_xy[12]
    cx, cy = (lx + rx) / 2.0, (ly + ry) / 2.0

    scale = ((rx - lx) ** 2 + (ry - ly) ** 2) ** 0.5 or 1.0

    flat = []
    for x, y in subset_xy:
        flat.extend([(x - cx) / scale, (y - cy) / scale])
    return flat


def preprocess_face_subset_xy(face_points: List[List[float]]) -> List[float]:
    """
    Preproces za emocije:
     - centar = sredina spoljnih uglova očiju (33, 263)
     - skala  = rastojanje tih uglova
     - vraća flat vektor samo za FACE_ALLOWED (fiksan redosled).
    """
    lx, ly = face_points[LEFT_EYE_OUTER]
    rx, ry = face_points[RIGHT_EYE_OUTER]
    cx, cy = (lx + rx) / 2.0, (ly + ry) / 2.0
    scale = ((rx - lx) ** 2 + (ry - ly) ** 2) ** 0.5 or 1.0

    flat = []
    for idx in FACE_ALLOWED:
        x, y = face_points[idx]
        x = (x - cx) / scale
        y = (y - cy) / scale
        flat.extend([x, y])
    return flat


def pre_process_point_history(image, point_history) -> List[float]:
    image_width, image_height = image.shape[1], image.shape[0]

    temp = copy.deepcopy(point_history)
    if not temp:
        return []

    base_x, base_y = temp[0][0], temp[0][1]
    for i, (x, y) in enumerate(temp):
        temp[i][0] = (x - base_x) / image_width
        temp[i][1] = (y - base_y) / image_height

    return [v for pt in temp for v in pt]


def get_pose_subset_xy(pose_lm_list: List[List[int]]) -> List[List[int]]:
    return [pose_lm_list[i] for i in sorted(POSE_ALLOWED)]
