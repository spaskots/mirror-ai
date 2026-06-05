import cv2 as cv
import numpy as np

INDEX_FINGER_TIP = 8
MOUTH_OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 308,
               324, 318, 402, 317, 14, 87, 178, 88]

def check_finger_on_mouth(image, left_hand_landmarks=None, right_hand_landmarks=None, face_landmarks=None, threshold=10):
    """
    image: frame iz OpenCV-a
    left_hand_landmarks: mediapipe objekat za levu ruku (ili None)
    right_hand_landmarks: mediapipe objekat za desnu ruku (ili None)
    face_landmarks: mediapipe objekat za lice (468 tačaka)
    threshold: koliko piksela toleriraš da prst bude blizu usta
    """

    if face_landmarks is None:
        return False, False  # nema lica, ne računaj ništa

    h, w = image.shape[:2]

    # --- Izvuci tačke usta ---
    mouth_pts = []
    for idx in MOUTH_OUTER:
        lm = face_landmarks.landmark[idx]
        mouth_pts.append([int(lm.x * w), int(lm.y * h)])
    mouth_pts = np.array(mouth_pts, dtype=np.int32)

    # Napravi hull za stabilniji poligon
    hull = cv.convexHull(mouth_pts)

    # Funkcija za proveru pozicije prsta
    def finger_near_mouth(hand_landmarks):
        if hand_landmarks is None:
            return False
        lm = hand_landmarks.landmark[INDEX_FINGER_TIP]
        fx, fy = int(lm.x * w), int(lm.y * h)
        result = cv.pointPolygonTest(hull, (fx, fy), True)
        return result >= 0 or abs(result) <= threshold

    # --- Provera leve i desne ruke ---
    left_on_mouth = finger_near_mouth(left_hand_landmarks)
    right_on_mouth = finger_near_mouth(right_hand_landmarks)

    return left_on_mouth, right_on_mouth

def hands_touching(image, hand_a_landmarks, hand_b_landmarks, threshold_px=None, threshold_ratio=0.06):
    if hand_a_landmarks is None or hand_b_landmarks is None:
        return False

    h, w = image.shape[:2]
    A = np.array([[lm.x * w, lm.y * h] for lm in hand_a_landmarks.landmark], dtype=np.float32)
    B = np.array([[lm.x * w, lm.y * h] for lm in hand_b_landmarks.landmark], dtype=np.float32)

    if threshold_px is None:
        def palm_width(P):
            return float(np.linalg.norm(P[5] - P[17])) or 1.0
        pw = (palm_width(A) + palm_width(B)) / 2.0
        threshold_px = threshold_ratio * pw

    dists = np.linalg.norm(A[:, None, :] - B[None, :, :], axis=2)
    min_dist = float(dists.min())

    return min_dist <= threshold_px

