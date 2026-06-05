import numpy as np
import cv2 as cv


def analyze_torso_tilt_pnp(pose_results, image, debug_image, prev_angle=None, alpha=0.8):
    """
    Procena nagiba trupa napred/nazad koristeći pose_world_landmarks (pravi 3D),
    ali umesto centra ramena koristimo tačku nosa kao gornju referencu.
    Bez solvePnP.
    """

    if pose_results is None or pose_results.pose_world_landmarks is None:
        return debug_image, None, prev_angle

    img_h, img_w, _ = image.shape

    world = pose_results.pose_world_landmarks.landmark   # 3D (u "metrima")
    img_lm = pose_results.pose_landmarks.landmark        # 2D normalizovani [0..1]

    # --- WORLD prostor (3D) ---

    # kukovi (levi/desni) u world koordinatama
    lh_w = world[23]
    rh_w = world[24]

    # nos u world koordinatama
    nose_w = world[0]

    hip_center_w = np.array([
        (lh_w.x + rh_w.x) / 2.0,
        (lh_w.y + rh_w.y) / 2.0,
        (lh_w.z + rh_w.z) / 2.0,
    ], dtype=np.float32)

    # umesto shoulder_center_w koristimo nose kao gornju tačku
    nose_center_w = np.array([
        nose_w.x,
        nose_w.y,
        nose_w.z,
    ], dtype=np.float32)

    # vektor kuk -> nos u 3D
    v = nose_center_w - hip_center_w  # [vx, vy, vz]

    # Ako je v skoro nula, odustani
    norm = np.linalg.norm(v)
    if norm < 1e-4:
        return debug_image, None, prev_angle

    v = v / norm

    # Mediapipe world sistem (otprilike):
    # y – gore (+), z – prema/od kamere (obično - napred ka kameri)
    # Nagib napred: veca komponenta ka kameri (−z) u odnosu na gore (y)
    vy = v[1]
    vz = v[2]

    angle_rad = np.arctan2(-vz, vy)  # -vz jer "ka kameri" je negativan
    angle_deg = np.degrees(angle_rad)

    # smoothing
    if prev_angle is None:
        smooth_angle = angle_deg
    else:
        smooth_angle = alpha * prev_angle + (1 - alpha) * angle_deg

    # pragove ces kasnije fino da podesiš na realnim snimcima
    forward_thresh = 140.0   # stepeni
    backward_thresh = 160.0

    if smooth_angle < forward_thresh:
        label = "Torso leaning forward"
    elif smooth_angle > backward_thresh:
        label = "Torso leaning backward"
    else:
        label = "Torso upright"

    # --- 2D CRTANJE NA SLICI ---

    lh = img_lm[23]
    rh = img_lm[24]
    nose = img_lm[0]

    hip_center_2d = (
        int((lh.x + rh.x) / 2.0 * img_w),
        int((lh.y + rh.y) / 2.0 * img_h),
    )

    nose_2d = (
        int(nose.x * img_w),
        int(nose.y * img_h),
    )

    # linija kukovi - nos
    cv.line(debug_image, hip_center_2d, nose_2d, (0, 255, 0), 2)

    # mala strelica iz kukova, samo za vizuelizaciju pravca nagiba
    scale = 40
    p1 = hip_center_2d
    p2 = (hip_center_2d[0], int(hip_center_2d[1] - np.sign(smooth_angle) * scale))

    cv.arrowedLine(debug_image, p1, p2, (0, 255, 255), 3, tipLength=0.3)

    # Overlay tekst
    h, w, _ = debug_image.shape
    font = cv.FONT_HERSHEY_SIMPLEX
    font_scale = 0.6
    thickness = 1

    cv.putText(debug_image, f"{label}", (w - 350, 150), font, font_scale, (0, 255, 255), thickness)
    cv.putText(debug_image, f"angle: {smooth_angle:.2f}", (w - 350, 175), font, font_scale, (0, 255, 0), thickness)

    info = {
        "torso_label": label,
        "angle": float(smooth_angle),
    }

    return debug_image, info, smooth_angle



