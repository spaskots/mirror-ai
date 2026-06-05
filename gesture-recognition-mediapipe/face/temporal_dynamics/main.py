# detect_micro_motion_live.py

import cv2
import numpy as np
import mediapipe as mp
import time

from micro_motion import (
    MicroMotionTracker,
    MicroMotionConfig,
    RegionConfig,
)

mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils
mp_styles = mp.solutions.drawing_styles


def landmarks_to_np(face_landmarks, image_shape):
    """
    Pretvara MediaPipe face_landmarks u np.array shape (N, 3) u pixel prostoru.
    """
    h, w, _ = image_shape
    pts = []
    for lm in face_landmarks.landmark:
        x = lm.x * w
        y = lm.y * h
        z = lm.z
        pts.append([x, y, z])
    return np.array(pts, dtype=np.float32)


def main():
    # -------------------- REGION USTA (FaceMesh standard indeksi) --------------------
    region_cfg = RegionConfig(
        mouth_left=61,
        mouth_right=291,
        mouth_up=13,
        mouth_down=14,
    )

    # -------------------- KONFIGURACIJA TRACKERA --------------------
    cfg = MicroMotionConfig(
        fps=30.0,
        baseline_alpha=0.97,

        # smoothing za brzinu
        vel_smooth_alpha=0.8,

        # deadzone da ukloni jitter
        delta_deadzone=1e-3,

        # pragovi za VISINU (height)
        mouth_height_hp_thresh=0.01,
        mouth_height_acc_thresh=5.0,

        # pragovi za ŠIRINU (width)
        mouth_width_hp_thresh=0.03,
        mouth_width_acc_thresh=5.0,

        refractory_ms=300,
    )

    tracker = MicroMotionTracker(region_cfg, cfg)

    # Indeksi za oči (spoljašnji uglovi)
    LEFT_EYE_IDX = 33
    RIGHT_EYE_IDX = 263

    # Kameru otvaramo
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[ERROR] Kamera se ne može otvoriti.")
        return

    # MediaPipe FaceMesh
    with mp_face_mesh.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        static_image_mode=False,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    ) as face_mesh:

        print("[INFO] Pokrenuto. Pritisni 'q' za izlaz.")
        prev_time = time.time()

        while True:
            ret, frame = cap.read()
            if not ret:
                print("[WARN] Frame nije pročitan.")
                break

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(frame_rgb)

            timestamp_s = time.time()

            events = {}
            debug = None

            if results.multi_face_landmarks:

                face_landmarks = results.multi_face_landmarks[0]

                # Crtanje FaceMesh-a (opciono)
                mp_drawing.draw_landmarks(
                    image=frame,
                    landmark_list=face_landmarks,
                    connections=mp_face_mesh.FACEMESH_TESSELATION,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=mp_styles.get_default_face_mesh_tesselation_style(),
                )

                # Pretvaranje landmarka u numpy niz
                lm_np = landmarks_to_np(face_landmarks, frame.shape)

                # Detekcija mikropokreta
                events, debug = tracker.update(
                    landmarks_xy=lm_np,
                    left_eye_idx=LEFT_EYE_IDX,
                    right_eye_idx=RIGHT_EYE_IDX,
                    timestamp_s=timestamp_s,
                )

                # -------------------- EVENT – VISINA --------------------
                if events.get("mouth_height_micro_move"):
                    cv2.putText(
                        frame,
                        "HEIGHT MICRO MOVE",
                        (30, 60),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 0, 255),
                        2,
                        cv2.LINE_AA,
                    )

                # -------------------- EVENT – SIRINA --------------------
                if events.get("mouth_width_micro_move"):
                    cv2.putText(
                        frame,
                        "WIDTH MICRO MOVE",
                        (30, 90),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (255, 0, 0),
                        2,
                        cv2.LINE_AA,
                    )

                # -------------------- DEBUG PRIKAZ --------------------
                if debug is not None:
                    f = debug["features"]
                    t = debug["temporal"]

                    w = f["mouth_width"]
                    h = f["mouth_height"]
                    hpw = t["hp"]["mouth_width"]
                    hph = t["hp"]["mouth_height"]
                    accw = t["acc"]["mouth_width"]
                    acch = t["acc"]["mouth_height"]

                    cv2.putText(
                        frame,
                        f"W={w:.3f}  HPW={hpw:.3f}  ACCW={accw:.1f}",
                        (30, 140),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        1,
                        cv2.LINE_AA,
                    )
                    cv2.putText(
                        frame,
                        f"H={h:.3f}  HPH={hph:.3f}  ACCH={acch:.1f}",
                        (30, 165),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        1,
                        cv2.LINE_AA,
                    )

            else:
                cv2.putText(
                    frame,
                    "NO FACE",
                    (30, 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.0,
                    (0, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

            # FPS
            now = time.time()
            fps = 1.0 / max(now - prev_time, 1e-6)
            prev_time = now

            cv2.putText(
                frame,
                f"FPS: {fps:.1f}",
                (30, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
                cv2.LINE_AA,
            )

            # Prikaz
            cv2.imshow("Micro Motion Detection", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
