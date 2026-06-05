# pipeline/app.py
import csv
import copy
from collections import deque

import cv2 as cv
import mediapipe as mp

from utils import CvFpsCalc
from model import (
    KeyPointClassifier,
    PointHistoryClassifier,
    PoseKeyPointClassifier,
    FaceKeyPointClassifier,
)
from hooks.draw import draw_info

from .config import get_args
from .hands_processor import process_hands
from .pose_processor import process_pose
from .face_processor import process_face
from .touches import detect_touches


def load_labels(path):
    with open(path, encoding="utf-8-sig") as f:
        return [row[0] for row in csv.reader(f)]


def run():
    args = get_args()

    cap = cv.VideoCapture(args.device)
    cap.set(cv.CAP_PROP_FRAME_WIDTH, args.width)
    cap.set(cv.CAP_PROP_FRAME_HEIGHT, args.height)

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=args.use_static_image_mode,
        max_num_hands=2,
        min_detection_confidence=args.min_detection_confidence,
        min_tracking_confidence=args.min_tracking_confidence,
    )

    mp_pose = mp.solutions.pose
    pose = mp_pose.Pose(
        static_image_mode=args.use_static_image_mode,
        model_complexity=1,
        enable_segmentation=False,
        min_detection_confidence=args.min_detection_confidence,
        min_tracking_confidence=args.min_tracking_confidence,
    )

    mp_face = mp.solutions.face_mesh
    face_mesh = mp_face.FaceMesh(
        static_image_mode=args.use_static_image_mode,
        max_num_faces=1,
        refine_landmarks=False,
        min_detection_confidence=args.min_detection_confidence,
        min_tracking_confidence=args.min_tracking_confidence,
    )

    keypoint_classifier = KeyPointClassifier()
    point_history_classifier = PointHistoryClassifier()
    pose_keypoint_classifier = PoseKeyPointClassifier()
    face_keypoint_classifier = FaceKeyPointClassifier()

    keypoint_labels = load_labels(
        "model/keypoint_classifier/keypoint_classifier_label.csv"
    )
    point_history_labels = load_labels(
        "model/point_history_classifier/point_history_classifier_label.csv"
    )
    pose_labels = load_labels(
        "model/pose_keypoint_classifier/keypoint_classifier_label.csv"
    )
    face_labels = load_labels(
        "model/face_keypoint_classifier/keypoint_classifier_label.csv"
    )

    cvFpsCalc = CvFpsCalc(buffer_len=10)

    history_length = 16
    point_history = deque(maxlen=history_length)
    finger_gesture_history = deque(maxlen=history_length)

    prev_torso_angle = None
    mode = 0      # samo za draw_info, nema logike modova
    number = -1

    while True:
        fps = cvFpsCalc.get()

        key = cv.waitKey(10)
        if key == 27:  # ESC
            break

        ret, frame = cap.read()
        if not ret:
            break

        frame = cv.flip(frame, 1)
        debug_image = copy.deepcopy(frame)

        rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
        rgb.flags.writeable = False

        # HANDS
        debug_image, left_hand_lm, right_hand_lm = process_hands(
            rgb,
            debug_image,
            hands,
            keypoint_classifier,
            point_history_classifier,
            keypoint_labels,
            point_history_labels,
            point_history,
            finger_gesture_history,
        )

        # POSE
        debug_image, pose_sign_id, prev_torso_angle = process_pose(
            rgb,
            debug_image,
            pose,
            pose_keypoint_classifier,
            pose_labels,
            prev_torso_angle,
        )

        # FACE
        debug_image, face_sign_id, face_lm = process_face(
            rgb,
            debug_image,
            face_mesh,
            face_keypoint_classifier,
            face_labels,
        )

        # DODIRI
        debug_image, last_touch = detect_touches(
            debug_image,
            left_hand_lm,
            right_hand_lm,
            face_lm,
        )

        debug_image = draw_info(debug_image, fps, mode, number)

        cv.imshow("Pose/Hand/Face Gesture Recognition", debug_image)

    cap.release()
    cv.destroyAllWindows()
