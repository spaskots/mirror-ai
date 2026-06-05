#!/usr/bin/env python
# -*- coding: utf-8 -*-
import csv
import copy
import argparse
import itertools
from collections import Counter
from collections import deque

import cv2 as cv
import numpy as np
import mediapipe as mp

from utils import CvFpsCalc
from model import KeyPointClassifier
from model import PointHistoryClassifier
from model import PoseKeyPointClassifier
from model import PosePointHistoryClassifier
from model import FaceKeyPointClassifier

from hooks.draw import draw_pose_landmarks, draw_landmarks, draw_info, draw_bounding_rect, draw_info_text, draw_point_history, draw_info_on_image, draw_face_emotion_landmarks, draw_face_info_text #f-ja za iscrtavanje
from hooks.draw import EYEBROW_L, EYEBROW_R, EYE_L, EYE_R, MOUTH_OUT, MOUTH_IN, NOSE_MAIN, NOSTRILS, CHIN, JAW, FACE_ALLOWED,LEFT_EYE_OUTER, RIGHT_EYE_OUTER


from hooks.draw import POSE_ALLOWED

from mymath.distance.mouth import check_finger_on_mouth, hands_touching
import time
from mymath.torzo import analyze_torso_tilt_pnp








def get_args():
    parser = argparse.ArgumentParser()

    parser.add_argument("--device", type=int, default=0)
    parser.add_argument("--width", help='cap width', type=int, default=960) #960
    parser.add_argument("--height", help='cap height', type=int, default=540) #540

    parser.add_argument('--use_static_image_mode', action='store_true')
    parser.add_argument("--min_detection_confidence",
                        help='min_detection_confidence',
                        type=float,
                        default=0.7)
    parser.add_argument("--min_tracking_confidence",
                        help='min_tracking_confidence',
                        type=float,
                        default=0.5)

    args = parser.parse_args()

    return args


def main():
    # Argument parsing #################################################################
    args = get_args()

    cap_device = args.device
    cap_width = args.width
    cap_height = args.height

    use_static_image_mode = args.use_static_image_mode
    min_detection_confidence = args.min_detection_confidence
    min_tracking_confidence = args.min_tracking_confidence

    use_brect = True

    # Camera preparation ###############################################################
    cap = cv.VideoCapture(cap_device)
    cap.set(cv.CAP_PROP_FRAME_WIDTH, cap_width)
    cap.set(cv.CAP_PROP_FRAME_HEIGHT, cap_height)

    # Model load #############################################################
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=use_static_image_mode,
        max_num_hands=2,
        min_detection_confidence=min_detection_confidence,
        min_tracking_confidence=min_tracking_confidence,
    )

    mp_pose = mp.solutions.pose
    pose = mp_pose.Pose(
        static_image_mode=use_static_image_mode,
        model_complexity=1,
        enable_segmentation=False,
        min_detection_confidence=min_detection_confidence,
        min_tracking_confidence=min_tracking_confidence,
    )

    mp_face = mp.solutions.face_mesh
    face = mp_face.FaceMesh(
        static_image_mode=use_static_image_mode,
        max_num_faces=1,
        refine_landmarks=False,           # stavi True ako hoćeš detalje oko očiju/usta
        min_detection_confidence=min_detection_confidence,
        min_tracking_confidence=min_tracking_confidence,
    )


    keypoint_classifier = KeyPointClassifier()
    pose_keypoint_classifier = PoseKeyPointClassifier()
    face_keypoint_classifier = FaceKeyPointClassifier()

    point_history_classifier = PointHistoryClassifier()

    # Read labels ########################################################### # Citanje labela - da ne bude samo class 0/1 nego 
    with open('model/keypoint_classifier/keypoint_classifier_label.csv',
              encoding='utf-8-sig') as f:
        keypoint_classifier_labels = csv.reader(f)
        keypoint_classifier_labels = [
            row[0] for row in keypoint_classifier_labels
        ]
    with open(
            'model/point_history_classifier/point_history_classifier_label.csv',
            encoding='utf-8-sig') as f:
        point_history_classifier_labels = csv.reader(f)
        point_history_classifier_labels = [
            row[0] for row in point_history_classifier_labels
        ]
    with open('model/pose_keypoint_classifier/keypoint_classifier_label.csv',
              encoding='utf-8-sig') as f:
        pose_keypoint_classifier_labels = csv.reader(f)
        pose_keypoint_classifier_labels = [
            row[0] for row in pose_keypoint_classifier_labels
        ]
    with open(
            'model/pose_point_history_classifier/point_history_classifier_label.csv',
            encoding='utf-8-sig') as f:
        pose_point_history_classifier_labels = csv.reader(f)
        pose_point_history_classifier_labels = [
            row[0] for row in pose_point_history_classifier_labels
        ]

    with open('model/face_keypoint_classifier/keypoint_classifier_label.csv',
              encoding='utf-8-sig') as f:
        face_keypoint_classifier_labels = csv.reader(f)
        face_keypoint_classifier_labels = [
            row[0] for row in face_keypoint_classifier_labels
        ]
    with open(
            'model/face_point_history_classifier/point_history_classifier_label.csv',
            encoding='utf-8-sig') as f:
        face_point_history_classifier_labels = csv.reader(f)
        face_point_history_classifier_labels = [
            row[0] for row in face_point_history_classifier_labels
        ]

    # FPS Measurement ########################################################
    cvFpsCalc = CvFpsCalc(buffer_len=10)

    # Coordinate history #################################################################
    history_length = 16
    point_history = deque(maxlen=history_length)

    # Finger gesture history ################################################
    finger_gesture_history = deque(maxlen=history_length)
    pose_history = deque(maxlen=history_length)
    face_history = deque(maxlen=history_length)

    #  ########################################################################
    mode = 0
    ### model == 3, za automatsko kliktanje 
    CUSTOM_NUMBER = 5 #
    last_auto_click_time = 0
    auto_click_interval = 0.15
    first_click_delay = 3.0   # koliko da čeka pre prvog klika
    first_click_done = False  

    # inicijalizacija promenljivih na početku petlje
    

    
    pose_sign_id = None
    face_sign_id = None
    frame_id = 0


    #torso angle position
    prev_torso_angle = None


    while True:
        frame_id += 1
        fps = cvFpsCalc.get()

        # Process Key (ESC: end) #################################################
        key = cv.waitKey(10)
        if key == 27:  # ESC
            break
        number, mode = select_mode(key, mode)

        # if mode == 3:
        #     if ord('0') <= key <= ord('9'):
        #         CUSTOM_NUMBER = int(chr(key))
        #         first_click_done = False  # reset ako promeniš broj

        #     if CUSTOM_NUMBER is not None:
        #         now = time.time()
        #         wait_time = first_click_delay if not first_click_done else auto_click_interval

        #         if now - last_auto_click_time >= wait_time:
        #             number = CUSTOM_NUMBER
        #             last_auto_click_time = now
        #             first_click_done = True
        # else:
        #     first_click_done = False

        # Camera capture #####################################################
        ret, image = cap.read()
        if not ret:
            break
        image = cv.flip(image, 1)  # Mirror display
        debug_image = copy.deepcopy(image)

        # Detection implementation #############################################################
        image = cv.cvtColor(image, cv.COLOR_BGR2RGB)

        image.flags.writeable = False
        results = hands.process(image)
        image.flags.writeable = True

        #  ####################################################################
        right_sign_id = None
        left_sign_id = None
        left_hand_landmarks = None
        right_hand_landmarks = None
        if results.multi_hand_landmarks is not None :
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks,
                                                  results.multi_handedness):
                # Bounding box calculation
                brect = calc_bounding_rect(debug_image, hand_landmarks)
                # Landmark calculation
                landmark_list = calc_landmark_list(debug_image, hand_landmarks)

                # Conversion to relative coordinates / normalized coordinates
                pre_processed_landmark_list = pre_process_landmark(
                    landmark_list)
                pre_processed_point_history_list = pre_process_point_history(
                    debug_image, point_history)
                # Write to the dataset file
                if mode in (1, 2):
                    logging_csv(number, mode, pre_processed_landmark_list, pre_processed_point_history_list)

                # Hand sign classification
                
                hand_sign_id = keypoint_classifier(pre_processed_landmark_list)
                if hand_sign_id == 2:  # Point gesture
                    point_history.append(landmark_list[8])
                else:
                    point_history.append([0, 0])

                # Finger gesture classification
                finger_gesture_id = 0
                point_history_len = len(pre_processed_point_history_list)
                if point_history_len == (history_length * 2):
                    finger_gesture_id = point_history_classifier(
                        pre_processed_point_history_list)

                # Calculates the gesture IDs in the latest detection
                finger_gesture_history.append(finger_gesture_id)
                most_common_fg_id = Counter(
                    finger_gesture_history).most_common()

                # Drawing part
                debug_image = draw_bounding_rect(use_brect, debug_image, brect)
                debug_image = draw_landmarks(debug_image, landmark_list)
                debug_image = draw_info_text(
                    debug_image,
                    brect,
                    handedness,
                    keypoint_classifier_labels[hand_sign_id],
                    point_history_classifier_labels[most_common_fg_id[0][0]],
                )

                label = handedness.classification[0].label  # "Left" ili "Right"
                if label == "Left":
                    left_hand_landmarks = hand_landmarks
                    left_sign_id = hand_sign_id
                elif label == "Right":
                    right_hand_landmarks = hand_landmarks
                    right_sign_id = hand_sign_id

        else:
            point_history.append([0, 0])
            
            

        debug_image = draw_point_history(debug_image, point_history)
        debug_image = draw_info(debug_image, fps, mode, number)

        # POSE ####################################################################
        pose_results = pose.process(image)
        if pose_results.pose_landmarks is not None:
            pose_lm_list = calc_pose_landmark_list(debug_image, pose_results.pose_landmarks)
            # === OVO JE MESTO GDE POZIVAŠ ANALIZU TORZA ===
            debug_image, torso_info, prev_torso_angle = analyze_torso_tilt_pnp(
                pose_results,
                image,
                debug_image,
                prev_angle=prev_torso_angle,
            )
            

            # (opciono) history samo ako ti treba za mode 4
            pre_pose_hist = pre_process_point_history(debug_image, pose_history)

            subset_xy = [pose_lm_list[i] for i in sorted(POSE_ALLOWED)]
            pre_pose_kp = preprocess_pose_subset_xy(subset_xy, pose_lm_list)

            if frame_id % 1 == 0 or pose_sign_id is None:
                pose_sign_id = pose_keypoint_classifier(pre_pose_kp)
        
            if mode in (3, 4):
                logging_csv(number, mode, pre_pose_kp, pre_pose_hist)

            debug_image = draw_info_on_image(debug_image, pose_keypoint_classifier_labels[pose_sign_id])
            debug_image = draw_pose_landmarks(debug_image, pose_lm_list)

        else:
            # ako ne koristiš history, ovo izbaci
            pose_history.append([0, 0])
            pose_sign_id = None

        # FACE ─────────────────────────────────────────────────────────────
        face_results = face.process(image)  # image je RGB (kao i za hands/pose)
        f_lm = None

        if face_results.multi_face_landmarks:
            # ako želiš više lica, iteriraj; ovde uzimamo prvo
            f_lm = face_results.multi_face_landmarks[0]

            # 1) bounding box iz FACE landmarka (NE iz ruke!)
            brect = calc_bounding_rect(debug_image, f_lm)
            # uzmi prvi face
            f_lm = face_results.multi_face_landmarks[0]
            face_pts = calc_face_landmark_list(debug_image, f_lm)

            # pripremi feature-e (subset, centriranje na oči, skala po očima)
            face_kp = preprocess_face_subset_xy(face_pts)
            if frame_id % 1 == 0 or face_sign_id is None:
                face_sign_id = face_keypoint_classifier(face_kp)

            if mode in (5, 6):
                logging_csv(number, mode, face_kp, face_history)


            # crtanje subseta
            debug_image = draw_face_emotion_landmarks(debug_image, face_pts)
            debug_image = draw_bounding_rect(use_brect, debug_image, brect)
            debug_image = draw_face_info_text(
                debug_image,
                brect,
                "Face",  # ili handedness-like string; može i None
                face_keypoint_classifier_labels[face_sign_id],
                ""  # nema point-history za lice; ostavi prazno
            )
            ###gaze
            img_h, img_w, img_c = image.shape
            face_3d = []
            face_2d = []
            for face_landmarks in face_results.multi_face_landmarks:
                for idx, lm in enumerate(face_landmarks.landmark):
                    if idx == 33 or idx == 263 or idx == 1 or  idx == 61 or idx == 291 or idx == 199:
                        if idx == 1:
                            nose_2d = (lm.x * img_w, lm.y *  img_h)
                            nose_3d = (lm.x * img_w,  lm.y * img_h, lm.z *  3000)
                        
                        x,y = int(lm.x * img_w), int(lm.y * img_h)
                        
                        #Get the 2d coordinates
                        face_2d.append([x,y])

                        #Get the 3d coordinates 
                        face_3d.append([x,y,lm.z])
                    
                #Get the 2d coordinates
                face_2d = np.array(face_2d, dtype=np.float64)

                #Get the 3d coordinates 
                face_3d = np.array(face_3d, dtype=np.float64)

                focal_length = 1 * img_w
                #Convert it to NumPy array
                cam_matrix = np.array([ [focal_length, 0, img_h / 2],
                                        [0, focal_length, img_w / 2],
                                        [0, 0, 1]])
                #the distortion parametars
                dist_matrix = np.zeros((4,1), dtype=np.float64)

                #Solve PnP
                success, rot_vec, trans_vec = cv.solvePnP(face_3d, face_2d, cam_matrix, dist_matrix)

                # get rational matrix
                rmat, jac = cv.Rodrigues(rot_vec)

                #Get angles
                angles, mtxR, mtxQ, Qx, Qy, Qz = cv.RQDecomp3x3(rmat)


                #Get the y rotation degree
                x = angles[0] * 360
                y = angles[1] * 360
                z  = angles[2] * 360

                #See where the user's head tilting
                if y < -10:
                    text = 'Looking left'
                elif y > 10:
                    text = 'Looking Right'
                elif x < -10:
                    text = 'Looking Down'
                elif x > 10:
                    text = 'Looking Up'
                else:
                    text = 'Looking Forward'
                #See where the  nose direction
                nose_3d_projection, jacobian = cv.projectPoints(nose_3d, rot_vec, trans_vec, cam_matrix, dist_matrix)
                
                p1 = (int(nose_2d[0]), int(nose_2d[1]))
                p2 = (int(nose_2d[0] + y * 10), int(nose_2d[1] - x * 10))

                # Draw direction arrow
                cv.arrowedLine(debug_image, p1, p2, (255, 0, 0), 3, tipLength=0.3)

                # Draw overlay text (top-right corner)
                h, w, _ = debug_image.shape
                font = cv.FONT_HERSHEY_SIMPLEX
                font_scale = 0.7
                thickness = 1
                color = (0, 255, 0)

                cv.putText(debug_image, text, (w - 250, 40), font, font_scale, color, thickness)
                cv.putText(debug_image, f"x: {np.round(x, 2)}", (w - 250, 65), font, font_scale, (0, 0, 255), thickness)
                cv.putText(debug_image, f"y: {np.round(y, 2)}", (w - 250, 90), font, font_scale, (0, 0, 255), thickness)
                cv.putText(debug_image, f"z: {np.round(z, 2)}", (w - 250, 115), font, font_scale, (0, 0, 255), thickness)

                #head shake
                #TODO
                
        else:
            # ako ne koristiš history, ovo izbaci
            face_history.append([0, 0])
            face_sign_id = None

        
        ########################### DISTANCE
        last_touch = None
        
        if hands_touching(debug_image, left_hand_landmarks, right_hand_landmarks):
            debug_image = draw_info_on_image(debug_image, "Ruke se dodiruju!", step=1)
            last_touch = 0 #hands
        else:
            left_on_mouth, right_on_mouth = check_finger_on_mouth(
                debug_image,
                left_hand_landmarks=left_hand_landmarks,
                right_hand_landmarks=right_hand_landmarks,
                face_landmarks=f_lm,  # f_lm = face_results.multi_face_landmarks[0]
                threshold=10
            )

            if left_on_mouth:
                debug_image = draw_info_on_image(debug_image, "Kaziprst leve ruke je na ustima!", step=1)
                last_touch = 1 # left mouth
            if right_on_mouth:
                debug_image = draw_info_on_image(debug_image, "Kaziprst desne ruke je na ustima!", step=1)
                last_touch = 2 # right mouth
            

        # Screen reflection #############################################################
        #left_sign_id, right_sign_id
        #print(pose_sign_id, face_sign_id, left_sign_id, right_sign_id, last_touch)
        
        ## POSE Calc Final

        # Ruka iza glave - 
        # if pose_keypoint_classifier_labels[pose_sign_id] is not None and  pose_keypoint_classifier_labels[pose_sign_id] == 'Flex Left' and  left_sign_id == None:
        #     debug_image = draw_info_on_image(debug_image, " Leva Ruka iza glave!", step=2)
        
        cv.imshow('Pose/Hand/Face Gesture Recognition', debug_image)
        
        

    cap.release()
    cv.destroyAllWindows()


def select_mode(key, mode):
    number = -1
    if 48 <= key <= 57:  # 0 ~ 9
        number = key - 48
    if key == 110:  # n
        mode = 0
    if key == 107:  # k
        mode = 1
    if key == 104:  # h
        mode = 2
    if key == ord('p'):  # pose keypoints
        mode = 3
    if key == ord('o'):  # pose history
        mode = 4
    if key == ord('f'):  # face keypoints (emocije)
        mode = 5
    if key == ord('g'):  # face history (ako želiš temporalne featur-e)
        mode = 6
    return number, mode


def calc_bounding_rect(image, landmarks):
    image_width, image_height = image.shape[1], image.shape[0]

    landmark_array = np.empty((0, 2), int)

    for _, landmark in enumerate(landmarks.landmark):
        landmark_x = min(int(landmark.x * image_width), image_width - 1)
        landmark_y = min(int(landmark.y * image_height), image_height - 1)

        landmark_point = [np.array((landmark_x, landmark_y))]

        landmark_array = np.append(landmark_array, landmark_point, axis=0)

    x, y, w, h = cv.boundingRect(landmark_array)

    return [x, y, x + w, y + h]


def calc_landmark_list(image, landmarks):
    image_width, image_height = image.shape[1], image.shape[0]

    landmark_point = []

    # Keypoint
    for _, landmark in enumerate(landmarks.landmark):
        landmark_x = min(int(landmark.x * image_width), image_width - 1)
        landmark_y = min(int(landmark.y * image_height), image_height - 1)
        # landmark_z = landmark.z

        landmark_point.append([landmark_x, landmark_y])

    return landmark_point

def calc_pose_landmark_list(image, pose_landmarks):
    h, w = image.shape[0], image.shape[1]
    pts = []
    for lm in pose_landmarks.landmark:
        x = min(int(lm.x * w), w - 1)
        y = min(int(lm.y * h), h - 1)
        pts.append([x, y])
    return pts

def calc_face_landmark_list(image, face_landmarks):
    """Vrati listu od 468 tačaka u pikselima (float), bez int cast-a (bitna preciznost)."""
    h, w = image.shape[:2]
    pts = []
    for lm in face_landmarks.landmark:
        x = lm.x * w
        y = lm.y * h
        pts.append([x, y])
    return pts


def pre_process_landmark(landmark_list):
    temp_landmark_list = copy.deepcopy(landmark_list)

    # Convert to relative coordinates
    base_x, base_y = 0, 0
    for index, landmark_point in enumerate(temp_landmark_list):
        if index == 0:
            base_x, base_y = landmark_point[0], landmark_point[1]

        temp_landmark_list[index][0] = temp_landmark_list[index][0] - base_x
        temp_landmark_list[index][1] = temp_landmark_list[index][1] - base_y

    # Convert to a one-dimensional list
    temp_landmark_list = list(
        itertools.chain.from_iterable(temp_landmark_list))

    # Normalization
    max_value = max(list(map(abs, temp_landmark_list)))

    def normalize_(n):
        return n / max_value

    temp_landmark_list = list(map(normalize_, temp_landmark_list))

    return temp_landmark_list

def preprocess_pose_subset_xy(subset_xy, all_xy):
    # baza = sredina ramena
    lx, ly = all_xy[11]
    rx, ry = all_xy[12]
    cx, cy = (lx + rx) / 2.0, (ly + ry) / 2.0
    # skala = rastojanje ramena (stabilnije od max(|v|))
    scale = ((rx - lx)**2 + (ry - ly)**2) ** 0.5 or 1.0

    flat = []
    for x, y in subset_xy:
        flat.extend([(x - cx) / scale, (y - cy) / scale])
    return flat

def preprocess_face_subset_xy(face_points):
    """
    Preproces za emocije:
     - centar = sredina spoljnih uglova očiju (33, 263)
     - skala  = rastojanje tih uglova
     - (opciono) rotacijsko poravnanje po pravcu očiju (komentarisano dole)
     - vraća flat vektor samo za FACE_ALLOWED u TAČNOM redosledu
    """
    # ankeri
    lx, ly = face_points[LEFT_EYE_OUTER]
    rx, ry = face_points[RIGHT_EYE_OUTER]
    cx, cy = (lx + rx) / 2.0, (ly + ry) / 2.0
    scale = ((rx - lx)**2 + (ry - ly)**2) ** 0.5 or 1.0

    # (opciono) rotacija: poravnaj oči na horizontalu
    # angle = math.atan2(ry - ly, rx - lx)
    # cos_a, sin_a = math.cos(-angle), math.sin(-angle)

    # TAČAN (fiksni) redosled koji koristiš i za trening!

    flat = []
    for idx in FACE_ALLOWED:
        x, y = face_points[idx]
        x = (x - cx) / scale
        y = (y - cy) / scale
        # ako koristiš rotaciju, odkomentariši:
        # xr = x * cos_a - y * sin_a
        # yr = x * sin_a + y * cos_a
        # flat.extend([xr, yr])
        flat.extend([x, y])
    return flat


def pre_process_point_history(image, point_history):
    image_width, image_height = image.shape[1], image.shape[0]

    temp_point_history = copy.deepcopy(point_history)

    # Convert to relative coordinates
    base_x, base_y = 0, 0
    for index, point in enumerate(temp_point_history):
        if index == 0:
            base_x, base_y = point[0], point[1]

        temp_point_history[index][0] = (temp_point_history[index][0] -
                                        base_x) / image_width
        temp_point_history[index][1] = (temp_point_history[index][1] -
                                        base_y) / image_height

    # Convert to a one-dimensional list
    temp_point_history = list(
        itertools.chain.from_iterable(temp_point_history))

    return temp_point_history


def logging_csv(number, mode, landmark_list, point_history_list):
    if 0 <= number <= 9:
        if mode == 1:
            with open('model/keypoint_classifier/keypoint.csv', 'a', newline="") as f:
                writer = csv.writer(f)
                writer.writerow([number, *landmark_list])

        if mode == 2:
            with open('model/point_history_classifier/point_history.csv', 'a', newline="") as f:
                writer = csv.writer(f)
                writer.writerow([number, *point_history_list])

        if mode == 3:
            with open('model/pose_keypoint_classifier/keypoint.csv', 'a', newline="") as f:
                writer = csv.writer(f)
                writer.writerow([number, *landmark_list])

        if mode == 4:
            with open('model/pose_point_history_classifier/point_history.csv', 'a', newline="") as f:
                writer = csv.writer(f)
                writer.writerow([number, *point_history_list])

        if mode == 5:
            with open('model/face_keypoint_classifier/keypoint.csv', 'a', newline="") as f:
                writer = csv.writer(f)
                writer.writerow([number, *landmark_list])

        if mode == 6:
            with open('model/face_point_history_classifier/point_history.csv', 'a', newline="") as f:
                writer = csv.writer(f)
                writer.writerow([number, *point_history_list])



if __name__ == '__main__':
    main()
