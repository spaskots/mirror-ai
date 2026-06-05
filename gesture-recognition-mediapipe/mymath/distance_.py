import math
import mediapipe as mp

mp_pose  = mp.solutions.pose
mp_hands = mp.solutions.hands
mp_face  = mp.solutions.face_mesh

def _lm_from(results, src, key):
    """
    src: 'pose' | 'left_hand' | 'right_hand' | 'face'
    key: enum (npr. mp_pose.PoseLandmark.NOSE), string ('NOSE', 'INDEX_FINGER_TIP'), ili int (face 0..467)
    """
    def idx_from_key(enum_cls, k):
        if hasattr(k, "value"):
            return k.value
        if isinstance(k, str):
            return enum_cls[k].value
        return int(k)

    if src == 'pose':
        if not results.pose_landmarks: return None
        i = idx_from_key(mp_pose.PoseLandmark, key)
        return results.pose_landmarks.landmark[i]

    if src == 'left_hand':
        if not results.left_hand_landmarks: return None
        i = idx_from_key(mp_hands.HandLandmark, key)
        return results.left_hand_landmarks.landmark[i]

    if src == 'right_hand':
        if not results.right_hand_landmarks: return None
        i = idx_from_key(mp_hands.HandLandmark, key)
        return results.right_hand_landmarks.landmark[i]

    if src == 'face':
        if not results.face_landmarks: return None
        i = int(key)  # FaceMesh 0..467 (ili do 477 sa iris refine)
        return results.face_landmarks.landmark[i]
    
    if src == 'custom':
        # Dozvoli samo objekte sa .x, .y (i opc. .z, .visibility)
        if not hasattr(key, 'x') or not hasattr(key, 'y'):
            return None
        if getattr(key, 'visibility', 1.0) <= 0:
            return None
        # osiguraj .z i .visibility
        if not hasattr(key, 'z'):
            setattr(key, 'z', 0.0)
        if not hasattr(key, 'visibility'):
            setattr(key, 'visibility', 1.0)
        return key

    return None

def distance_between(results, A, B, image_shape=None, decimals=2):
    """
    Vraća (dx, dy, dist):
      - dx > 0: A desno od B;  dx < 0: A levo od B
      - dy > 0: A ispod  B;   dy < 0: A iznad B   (OpenCV Y osa ide nadole)
      - dist: euklidska udaljenost (px ako proslediš image.shape, inače 0–1)
    A, B: tuple ('pose'|'left_hand'|'right_hand'|'face', key)
         npr. ('right_hand','INDEX_FINGER_TIP'), ('pose','NOSE'), ('face', 1)
    """
    la = _lm_from(results, A[0], A[1])
    lb = _lm_from(results, B[0], B[1])
    if la is None or lb is None:
        return (None, None, None)

    if image_shape is not None:
        h, w = image_shape[:2]
        dx = (la.x - lb.x) * w
        dy = (la.y - lb.y) * h
    else:
        dx = (la.x - lb.x)
        dy = (la.y - lb.y)

    dist = math.hypot(dx, dy)
    return (round(dx, decimals), round(dy, decimals), round(float(dist), decimals))

def distance_between_norm3d(results, A, B, decimals=3):
    la = _lm_from(results, A[0], A[1]); lb = _lm_from(results, B[0], B[1])
    if la is None or lb is None:
        return (None, None, None, None)  # dx,dy,dz,dist3d
    dx = la.x - lb.x
    dy = la.y - lb.y
    dz = la.z - lb.z
    dist3d = math.sqrt(dx*dx + dy*dy + dz*dz)
    return (round(dx,decimals), round(dy,decimals), round(dz,decimals), round(dist3d,decimals))


