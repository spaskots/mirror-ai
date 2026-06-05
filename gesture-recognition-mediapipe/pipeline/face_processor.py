# pipeline/face_processor.py
from typing import Optional, Tuple

import cv2 as cv
import numpy as np

from model import FaceKeyPointClassifier
from hooks.draw import (
    draw_face_emotion_landmarks,
    draw_bounding_rect,
    draw_face_info_text,
)
from .landmarks import calc_bounding_rect, calc_face_landmark_list, preprocess_face_subset_xy


def process_face(
    rgb_image,
    debug_image,
    face_mesh,
    face_keypoint_classifier: FaceKeyPointClassifier,
    face_labels,
):
    face_results = face_mesh.process(rgb_image)
    face_sign_id = None
    face_landmarks_raw = None

    if not face_results.multi_face_landmarks:
        return debug_image, face_sign_id, face_landmarks_raw

    face_landmarks_raw = face_results.multi_face_landmarks[0]

    brect = calc_bounding_rect(debug_image, face_landmarks_raw)
    face_pts = calc_face_landmark_list(debug_image, face_landmarks_raw)

    face_kp = preprocess_face_subset_xy(face_pts)
    face_sign_id = face_keypoint_classifier(face_kp)

    debug_image = draw_face_emotion_landmarks(debug_image, face_pts)
    debug_image = draw_bounding_rect(True, debug_image, brect)
    debug_image = draw_face_info_text(
        debug_image,
        brect,
        "Face",
        face_labels[face_sign_id],
        "",
    )

    debug_image = draw_head_pose(rgb_image, debug_image, face_results)

    return debug_image, face_sign_id, face_landmarks_raw


def draw_head_pose(rgb_image, debug_image, face_results):
    img_h, img_w, _ = rgb_image.shape

    face_3d = []
    face_2d = []
    nose_2d = None
    nose_3d = None

    face_landmarks = face_results.multi_face_landmarks[0]

    for idx, lm in enumerate(face_landmarks.landmark):
        if idx in (33, 263, 1, 61, 291, 199):
            x, y = int(lm.x * img_w), int(lm.y * img_h)

            if idx == 1:
                nose_2d = (x, y)
                nose_3d = (x, y, lm.z * 3000)

            face_2d.append([x, y])
            face_3d.append([x, y, lm.z])

    face_2d = np.array(face_2d, dtype=np.float64)
    face_3d = np.array(face_3d, dtype=np.float64)

    focal_length = 1 * img_w
    cam_matrix = np.array(
        [
            [focal_length, 0, img_h / 2],
            [0, focal_length, img_w / 2],
            [0, 0, 1],
        ]
    )
    dist_matrix = np.zeros((4, 1), dtype=np.float64)

    success, rot_vec, trans_vec = cv.solvePnP(
        face_3d, face_2d, cam_matrix, dist_matrix
    )
    if not success:
        return debug_image

    rmat, _ = cv.Rodrigues(rot_vec)
    angles, _, _, _, _, _ = cv.RQDecomp3x3(rmat)

    x = angles[0] * 360
    y = angles[1] * 360
    z = angles[2] * 360

    if y < -10:
        text = "Looking left"
    elif y > 10:
        text = "Looking right"
    elif x < -10:
        text = "Looking down"
    elif x > 10:
        text = "Looking up"
    else:
        text = "Looking forward"

    nose_3d = np.array([nose_3d], dtype=np.float64)
    nose_3d_proj, _ = cv.projectPoints(
        nose_3d, rot_vec, trans_vec, cam_matrix, dist_matrix
    )

    p1 = (int(nose_2d[0]), int(nose_2d[1]))
    p2 = (int(nose_2d[0] + y * 10), int(nose_2d[1] - x * 10))

    cv.arrowedLine(debug_image, p1, p2, (255, 0, 0), 3, tipLength=0.3)

    h, w, _ = debug_image.shape
    font = cv.FONT_HERSHEY_SIMPLEX
    font_scale = 0.7
    thickness = 1

    cv.putText(debug_image, text, (w - 250, 40), font, font_scale, (0, 255, 0), thickness)
    cv.putText(
        debug_image,
        f"x: {np.round(x, 2)}",
        (w - 250, 65),
        font,
        font_scale,
        (0, 0, 255),
        thickness,
    )
    cv.putText(
        debug_image,
        f"y: {np.round(y, 2)}",
        (w - 250, 90),
        font,
        font_scale,
        (0, 0, 255),
        thickness,
    )
    cv.putText(
        debug_image,
        f"z: {np.round(z, 2)}",
        (w - 250, 115),
        font,
        font_scale,
        (0, 0, 255),
        thickness,
    )

    return debug_image
