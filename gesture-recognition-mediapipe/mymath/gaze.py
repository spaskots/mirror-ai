# --- HEAD-POSE preko nosa (stabilno, bez zenica) --------------------
import numpy as np
import cv2 as cv

# koristimo: nos(1), brada(152), spoljašnji uglovi očiju (33,263), uglovi usana (61,291)
_HEADPOSE_MODEL_3D = np.array([
    [  0.0,   0.0,    0.0],   # nose tip ~ id=1 (uzimamo ga kao (0,0,0))
    [  0.0, -63.6, -12.5],    # chin 152
    [-43.3,  32.7, -26.0],    # left_eye_outer 263
    [ 43.3,  32.7, -26.0],    # right_eye_outer 33
    [-28.9, -28.9, -24.1],    # left_mouth 61
    [ 28.9, -28.9, -24.1],    # right_mouth 291
], dtype=np.float32)

_HEADPOSE_IDXS = [1, 152, 263, 33, 61, 291]  # redosled MORA da prati _HEADPOSE_MODEL_3D

def _collect_face_2d(face_landmarks, img_w, img_h):
    face_2d = []
    nose_2d = None
    for i, lm in enumerate(face_landmarks.landmark):
        if i in _HEADPOSE_IDXS:
            x, y = lm.x * img_w, lm.y * img_h
            face_2d.append([x, y])
            if i == 1:
                nose_2d = (x, y)
    return np.array(face_2d, dtype=np.float32), nose_2d

def _solve_headpose_from_facemesh(debug_image, face_landmarks, focal_scale=1.2):
    h, w = debug_image.shape[:2]
    camK = np.array([[focal_scale*w, 0, w/2.0],
                     [0, focal_scale*w, h/2.0],
                     [0, 0, 1]], dtype=np.float32)
    dist = np.zeros((4,1), dtype=np.float32)
    face_2d, nose_2d = _collect_face_2d(face_landmarks, w, h)
    if face_2d.shape[0] != len(_HEADPOSE_MODEL_3D):
        return None
    ok, rvec, tvec = cv.solvePnP(_HEADPOSE_MODEL_3D, face_2d, camK, dist, flags=cv.SOLVEPNP_ITERATIVE)
    if not ok:
        return None
    # projektuj "napred" 5cm od nosa da dobiješ 2D smer
    pts3d = np.array([[0,0,0],[0,0,50]], dtype=np.float32)
    pts2d, _ = cv.projectPoints(pts3d, rvec, tvec, camK, dist)
    nose_xy  = pts2d.reshape(-1,2)[0]
    forward  = pts2d.reshape(-1,2)[1]
    v2d = forward - nose_xy
    v2d = v2d / (np.linalg.norm(v2d) + 1e-6)
    return {"nose_xy": nose_xy, "v2d": v2d, "rvec": rvec, "tvec": tvec}
