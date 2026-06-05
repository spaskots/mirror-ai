import cv2 as cv
# skup dozvoljenih tacaka (samo njih crtamo)
POSE_ALLOWED = {0, *range(11, 19), 23, 24}

# parovi koje spajamo linijama (samo ako su obe tacke u POSE_ALLOWED)
POSE_CONNECTIONS_SUBSET = [
    # rameni pojas i ruke
    (11, 12),
    (11, 13), (13, 15),      # leva: rame -> lakat -> zglob
    (12, 14), (14, 16),      # desna: rame -> lakat -> zglob

    # šaka — samo zglob do prvog prsta (bez prstiju 19–22)
    (15, 17),
    (16, 18),

    # kukovi
    (23, 24),
    (11, 23),
    (12, 24),
]

def draw_landmarks(image, landmark_point):
    if len(landmark_point) > 0:
        # Thumb
        cv.line(image, tuple(landmark_point[2]), tuple(landmark_point[3]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[2]), tuple(landmark_point[3]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[3]), tuple(landmark_point[4]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[3]), tuple(landmark_point[4]),
                (255, 255, 255), 2)

        # Index finger
        cv.line(image, tuple(landmark_point[5]), tuple(landmark_point[6]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[5]), tuple(landmark_point[6]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[6]), tuple(landmark_point[7]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[6]), tuple(landmark_point[7]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[7]), tuple(landmark_point[8]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[7]), tuple(landmark_point[8]),
                (255, 255, 255), 2)

        # Middle finger
        cv.line(image, tuple(landmark_point[9]), tuple(landmark_point[10]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[9]), tuple(landmark_point[10]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[10]), tuple(landmark_point[11]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[10]), tuple(landmark_point[11]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[11]), tuple(landmark_point[12]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[11]), tuple(landmark_point[12]),
                (255, 255, 255), 2)

        # Ring finger
        cv.line(image, tuple(landmark_point[13]), tuple(landmark_point[14]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[13]), tuple(landmark_point[14]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[14]), tuple(landmark_point[15]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[14]), tuple(landmark_point[15]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[15]), tuple(landmark_point[16]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[15]), tuple(landmark_point[16]),
                (255, 255, 255), 2)

        # Little finger
        cv.line(image, tuple(landmark_point[17]), tuple(landmark_point[18]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[17]), tuple(landmark_point[18]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[18]), tuple(landmark_point[19]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[18]), tuple(landmark_point[19]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[19]), tuple(landmark_point[20]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[19]), tuple(landmark_point[20]),
                (255, 255, 255), 2)

        # Palm
        cv.line(image, tuple(landmark_point[0]), tuple(landmark_point[1]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[0]), tuple(landmark_point[1]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[1]), tuple(landmark_point[2]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[1]), tuple(landmark_point[2]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[2]), tuple(landmark_point[5]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[2]), tuple(landmark_point[5]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[5]), tuple(landmark_point[9]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[5]), tuple(landmark_point[9]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[9]), tuple(landmark_point[13]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[9]), tuple(landmark_point[13]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[13]), tuple(landmark_point[17]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[13]), tuple(landmark_point[17]),
                (255, 255, 255), 2)
        cv.line(image, tuple(landmark_point[17]), tuple(landmark_point[0]),
                (0, 0, 0), 6)
        cv.line(image, tuple(landmark_point[17]), tuple(landmark_point[0]),
                (255, 255, 255), 2)

    # Key Points
    for index, landmark in enumerate(landmark_point):
        if index == 0:  # 手首1
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 1:  # 手首2
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 2:  # 親指：付け根
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 3:  # 親指：第1関節
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 4:  # 親指：指先
            cv.circle(image, (landmark[0], landmark[1]), 8, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 8, (0, 0, 0), 1)
        if index == 5:  # 人差指：付け根
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 6:  # 人差指：第2関節
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 7:  # 人差指：第1関節
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 8:  # 人差指：指先
            cv.circle(image, (landmark[0], landmark[1]), 8, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 8, (0, 0, 0), 1)
        if index == 9:  # 中指：付け根
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 10:  # 中指：第2関節
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 11:  # 中指：第1関節
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 12:  # 中指：指先
            cv.circle(image, (landmark[0], landmark[1]), 8, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 8, (0, 0, 0), 1)
        if index == 13:  # 薬指：付け根
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 14:  # 薬指：第2関節
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 15:  # 薬指：第1関節
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 16:  # 薬指：指先
            cv.circle(image, (landmark[0], landmark[1]), 8, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 8, (0, 0, 0), 1)
        if index == 17:  # 小指：付け根
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 18:  # 小指：第2関節
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 19:  # 小指：第1関節
            cv.circle(image, (landmark[0], landmark[1]), 5, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 5, (0, 0, 0), 1)
        if index == 20:  # 小指：指先
            cv.circle(image, (landmark[0], landmark[1]), 8, (255, 255, 255),
                      -1)
            cv.circle(image, (landmark[0], landmark[1]), 8, (0, 0, 0), 1)

    return image

def draw_pose_landmarks(image, pose_points):
    """
    pose_points: lista duzine >= 23, gde je svaka stavka [x,y] u pikselima (MP Pose 33 tacaka).
    Crta SAMO tacke: 0, 7, 8, 9, 10 i 11-22, sa stilom kao za ruku.
    """
    # --- LINIJE (dvoprolazno: crna pa bela) ---
    for a, b in POSE_CONNECTIONS_SUBSET:
        if a in POSE_ALLOWED and b in POSE_ALLOWED:
            pa = tuple(pose_points[a])
            pb = tuple(pose_points[b])
            # crna, deblja
            cv.line(image, pa, pb, (0, 0, 0), 6)
            # bela, tanja
            cv.line(image, pa, pb, (255, 255, 255), 2)

    # --- TACKE (isti stil kao za ruku) ---
    for idx, (x, y) in enumerate(pose_points):
        if idx not in POSE_ALLOWED:
            continue

        # vece tacke za "krajeve" ruke: zglobovi i prsti (15-22)
        if idx in {15,16,17,18,19,20,21,22}:
            r = 8
        else:
            r = 5

        cv.circle(image, (x, y), r, (255, 255, 255), -1)  # bela punjena
        cv.circle(image, (x, y), r, (0, 0, 0), 1)         # crna ivica

    return image


def draw_bounding_rect(use_brect, image, brect):
    if use_brect:
        # Outer rectangle
        cv.rectangle(image, (brect[0], brect[1]), (brect[2], brect[3]),
                     (0, 0, 0), 1)

    return image


def draw_info_text(image, brect, handedness, hand_sign_text,
                   finger_gesture_text):
    cv.rectangle(image, (brect[0], brect[1]), (brect[2], brect[1] - 22),
                 (0, 0, 0), -1)

    info_text = handedness.classification[0].label[0:]
    if hand_sign_text != "":
        info_text = info_text + ':' + hand_sign_text
    cv.putText(image, info_text, (brect[0] + 5, brect[1] - 4),
               cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv.LINE_AA)

    if finger_gesture_text != "":
        cv.putText(image, "Finger Gesture:" + finger_gesture_text, (10, 60),
                   cv.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 4, cv.LINE_AA)
        cv.putText(image, "Finger Gesture:" + finger_gesture_text, (10, 60),
                   cv.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2,
                   cv.LINE_AA)

    return image

def draw_face_info_text(image, brect, handedness, hand_sign_text,
                   finger_gesture_text):
    cv.rectangle(image, (brect[0], brect[1]), (brect[2], brect[1] - 22),
                 (0, 0, 0), -1)

    info_text = handedness
    if hand_sign_text != "":
        info_text = info_text + ':' + hand_sign_text
    cv.putText(image, info_text, (brect[0] + 5, brect[1] - 4),
               cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv.LINE_AA)

    if finger_gesture_text != "":
        cv.putText(image, "Face Gesture:" + finger_gesture_text, (10, 60),
                   cv.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 4, cv.LINE_AA)
        cv.putText(image, "Face Gesture:" + finger_gesture_text, (10, 60),
                   cv.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2,
                   cv.LINE_AA)

    return image

def draw_point_history(image, point_history):
    for index, point in enumerate(point_history):
        if point[0] != 0 and point[1] != 0:
            cv.circle(image, (point[0], point[1]), 1 + int(index / 2),
                      (152, 251, 152), 2)

    return image

# globalna promenljiva da pamtimo poslednji aktivni mod
last_mode = None
def draw_info(image, fps, mode, number):
    global last_mode

    # FPS
    cv.putText(image, "FPS:" + str(fps), (10, 30), cv.FONT_HERSHEY_SIMPLEX,
               1.0, (0, 0, 0), 4, cv.LINE_AA)
    cv.putText(image, "FPS:" + str(fps), (10, 30), cv.FONT_HERSHEY_SIMPLEX,
               1.0, (255, 255, 255), 2, cv.LINE_AA)

    # Definiši imena modova
    mode_string = {
        0: 'Idle',
        1: 'Logging Key Point',
        2: 'Logging Point History',
        3: 'Pose Classification',
        4: 'Gesture Mode',
        5: 'Face Classification',
        6: 'Face History Mode'
    }

    # Ako smo u modovima koji imaju naziv — ispiši
    if mode in mode_string:
        text = f"MODE: {mode_string[mode]}"
        cv.putText(image, text, (10, 90),
                   cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1,
                   cv.LINE_AA)

        # ispis broja ako postoji
        if 0 <= number <= 9:
            cv.putText(image, f"NUM: {number}", (10, 110),
                       cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1,
                       cv.LINE_AA)
    text = f"MODE: {mode_string[mode]}"
    # 🆕 ispis kada se mod promeni
    if last_mode != mode:
        print(f"[INFO] Ušao si u MOD {mode}: {mode_string.get(mode, 'Nepoznat')}")
        last_mode = mode

    return image


def draw_info_on_image(image, pose_gesture_text, step=0):
    y = 160 + step*20
    if step == 0:
        text = "Pose Gesture: " + pose_gesture_text
    else:
        text =  pose_gesture_text
    # prvo nacrtaj “ivicu” crno
    cv.putText(image, text, (10, y), cv.FONT_HERSHEY_SIMPLEX,
               0.6,
               (0, 0, 0),      # crna boja
               4,              # deblja linija za ivicu
               cv.LINE_AA)

    # pa preko nje beli tekst
    cv.putText(image, text, (10, y), cv.FONT_HERSHEY_SIMPLEX,
               0.6,
               (255, 255, 255),  # bela boja
               2,
               cv.LINE_AA)

    return image



# ─── Odabrani Mediapipe FaceMesh indeksi (emocije) ─────────────────────────
EYEBROW_L = [70, 63, 105, 66, 107]
EYEBROW_R = [336, 296, 334, 293, 300]

EYE_L = [33, 160, 158, 133, 153, 144]      # spoljni prsten (subset)
EYE_R = [362, 385, 387, 263, 373, 380]

MOUTH_OUT = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 308]
MOUTH_IN  = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415]
MOUTH_CORNERS = {61, 291}

NOSE_MAIN = [1, 2, 98, 327]   # vrh + baza
NOSTRILS  = [49, 279]         # leve/desne nozdrve

CHIN = [152]
JAW  = [172, 397]             # uglovi vilice (po jedan sa strane)

# Sve tačke koje crtamo
FACE_ALLOWED = set(
    EYEBROW_L + EYEBROW_R +
    EYE_L + EYE_R +
    MOUTH_OUT + MOUTH_IN +
    NOSE_MAIN + NOSTRILS +
    CHIN + JAW
)

LEFT_EYE_OUTER  = 33
RIGHT_EYE_OUTER = 263



# Boje po regionima (BGR)
COLOR_EYEBROW = (0, 255, 255)   # žuta
COLOR_EYE     = (255, 0, 0)     # plava
COLOR_MOUTH   = (0, 0, 255)     # crvena
COLOR_NOSE    = (0, 165, 255)   # narandžasta
COLOR_JAW     = (255, 0, 255)   # ljubičasta

def draw_face_emotion_landmarks(image, face_points):
    def pt(i):
        if i < 0 or i >= len(face_points): return None
        x, y = face_points[i]
        return (int(x), int(y))

    def polyline(indices, color, closed=False):
        for i in range(len(indices)-1 + int(closed)):
            a = pt(indices[i])
            b = pt(indices[(i+1) % len(indices)])
            if a is None or b is None:
                continue
            cv.line(image, a, b, (0,0,0), 2)    # tanja crna ivica
            cv.line(image, a, b, color, 1)     # vrlo tanka obojena linija

    # linije po regijama
    polyline(EYEBROW_L, COLOR_EYEBROW)
    polyline(EYEBROW_R, COLOR_EYEBROW)
    polyline(EYE_L, COLOR_EYE, closed=True)
    polyline(EYE_R, COLOR_EYE, closed=True)
    polyline(MOUTH_OUT, COLOR_MOUTH, closed=True)
    polyline(MOUTH_IN, COLOR_MOUTH, closed=True)
    polyline(NOSE_MAIN, COLOR_NOSE)
    polyline(NOSTRILS, COLOR_NOSE)
    polyline(CHIN, COLOR_JAW)
    polyline(JAW, COLOR_JAW)

    def region_color(idx):
        if idx in EYEBROW_L or idx in EYEBROW_R:
            return COLOR_EYEBROW
        elif idx in EYE_L or idx in EYE_R:
            return COLOR_EYE
        elif idx in MOUTH_OUT or idx in MOUTH_IN:
            return COLOR_MOUTH
        elif idx in NOSE_MAIN or idx in NOSTRILS:
            return COLOR_NOSE
        elif idx in CHIN or idx in JAW:
            return COLOR_JAW
        return (200, 200, 200)

    for idx in FACE_ALLOWED:
        p = pt(idx)
        if p is None:
            continue
        r = 3  # i tačke su malo manje
        color = region_color(idx)
        cv.circle(image, p, r, color, -1)
        cv.circle(image, p, r, (0,0,0), 1)

    return image