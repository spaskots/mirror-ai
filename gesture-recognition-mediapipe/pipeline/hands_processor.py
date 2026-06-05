# pipeline/hands_processor.py
from collections import Counter, deque
from typing import Deque, List, Optional, Tuple

import cv2 as cv

from model import KeyPointClassifier, PointHistoryClassifier
from hooks.draw import (
    draw_bounding_rect,
    draw_landmarks,
    draw_info_text,
    draw_point_history,
)
from .landmarks import (
    calc_bounding_rect,
    calc_landmark_list,
    pre_process_landmark,
    pre_process_point_history,
)


def process_hands(
    rgb_image,
    debug_image,
    hands,
    keypoint_classifier: KeyPointClassifier,
    point_history_classifier: PointHistoryClassifier,
    keypoint_labels: List[str],
    point_history_labels: List[str],
    point_history: Deque[List[int]],
    finger_gesture_history: Deque[int],
):
    results = hands.process(rgb_image)

    left_hand_landmarks = None
    right_hand_landmarks = None

    if results.multi_hand_landmarks:
        for hand_landmarks, handedness in zip(
            results.multi_hand_landmarks, results.multi_handedness
        ):
            brect = calc_bounding_rect(debug_image, hand_landmarks)
            landmark_list = calc_landmark_list(debug_image, hand_landmarks)

            pre_landmarks = pre_process_landmark(landmark_list)
            hand_sign_id = keypoint_classifier(pre_landmarks)

            # index tip history za dinamičke gestove
            if hand_sign_id == 2:
                point_history.append(landmark_list[8])
            else:
                point_history.append([0, 0])

            pre_history = pre_process_point_history(debug_image, point_history)

            finger_gesture_id = 0
            if pre_history and len(pre_history) == point_history.maxlen * 2:
                finger_gesture_id = point_history_classifier(pre_history)

            finger_gesture_history.append(finger_gesture_id)
            most_common_fg_id = (
                Counter(finger_gesture_history).most_common(1)[0][0]
                if finger_gesture_history
                else 0
            )

            debug_image = draw_bounding_rect(True, debug_image, brect)
            debug_image = draw_landmarks(debug_image, landmark_list)
            debug_image = draw_info_text(
                debug_image,
                brect,
                handedness,
                keypoint_labels[hand_sign_id],
                point_history_labels[most_common_fg_id],
            )

            label = handedness.classification[0].label  # "Left" / "Right"
            if label == "Left":
                left_hand_landmarks = hand_landmarks
            elif label == "Right":
                right_hand_landmarks = hand_landmarks
    else:
        point_history.append([0, 0])

    debug_image = draw_point_history(debug_image, point_history)

    return debug_image, left_hand_landmarks, right_hand_landmarks
