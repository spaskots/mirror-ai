# pipeline/touches.py
from typing import Optional, Tuple

from hooks.draw import draw_info_on_image
from mymath.distance.mouth import check_finger_on_mouth, hands_touching


def detect_touches(debug_image, left_hand_lm, right_hand_lm, face_lm):
    last_touch = None

    if hands_touching(debug_image, left_hand_lm, right_hand_lm):
        debug_image = draw_info_on_image(debug_image, "Ruke se dodiruju!", step=1)
        last_touch = 0
    else:
        left_on_mouth, right_on_mouth = check_finger_on_mouth(
            debug_image,
            left_hand_landmarks=left_hand_lm,
            right_hand_landmarks=right_hand_lm,
            face_landmarks=face_lm,
            threshold=10,
        )
        if left_on_mouth:
            debug_image = draw_info_on_image(
                debug_image, "Kaziprst leve ruke je na ustima!", step=1
            )
            last_touch = 1
        if right_on_mouth:
            debug_image = draw_info_on_image(
                debug_image, "Kaziprst desne ruke je na ustima!", step=1
            )
            last_touch = 2

    return debug_image, last_touch
