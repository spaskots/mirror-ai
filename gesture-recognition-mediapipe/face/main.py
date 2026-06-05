# detect_smirk_live.py
import cv2
import mediapipe as mp

from utils.neutral_face import landmarks_to_list
from utils.mouth import compute_mouth_distances  # čista metrika

mp_face_mesh = mp.solutions.face_mesh


def main():
    cap = cv2.VideoCapture(0)

    # EMA parametri i pragovi
    alpha = 0.95             # koliko sporo se menja AVG (bliže 1 = sporije)
    JUMP_THRESHOLD = 0.06    # veliki skok = verovatno pomeranje glave
    left_margin = 0.02       # prag za "left_smile" (šetaćeš ga posle)

    running_avg_L = None
    prev_dist_L = None

    with mp_face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    ) as face_mesh:

        print("[INFO] Detekcija smeška spremna. Pritisni 'q' za izlaz.")

        while True:
            ret, frame = cap.read()
            if not ret:
                print("[ERROR] Nema frejma sa kamere.")
                break

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_rgb.flags.writeable = False
            results = face_mesh.process(frame_rgb)
            frame_rgb.flags.writeable = True

            h, w, _ = frame.shape
            frame_landmarks = None

            if results.multi_face_landmarks:
                face_landmarks = results.multi_face_landmarks[0]
                frame_landmarks = landmarks_to_list(face_landmarks)

                # (opciono) iscrtaj landmarke da vidiš šta hvata
                for lm in face_landmarks.landmark:
                    x = int(lm.x * w)
                    y = int(lm.y * h)
                    cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)

            label = "neutral"
            dist_L = 0.0
            delta_L = 0.0
            jump_L = 0.0

            if frame_landmarks is not None:
                metrics = compute_mouth_distances(frame_landmarks)
                dist_L = metrics["dist_left_norm"]   # samo levo

                # 1) JUMP detection = ogromna promena u jednom frame-u
                if prev_dist_L is None:
                    prev_dist_L = dist_L
                    jump_L = 0.0
                else:
                    jump_L = dist_L - prev_dist_L
                    prev_dist_L = dist_L

                # 2) ako je OGROMAN skok -> tretiraj kao pomeranje glave, ne kao mimiku
                if abs(jump_L) > JUMP_THRESHOLD:
                    label = "smiri_glavu"
                    # ne diramo running_avg_L, delta ostaje 0
                else:
                    # 3) update running average (EMA) za LEVU stranu
                    if running_avg_L is None:
                        running_avg_L = dist_L
                        delta_L = 0.0
                    else:
                        running_avg_L = alpha * running_avg_L + (1 - alpha) * dist_L
                        # 4) kolika je promena naspram baseline-a
                        delta_L = dist_L - running_avg_L

                    # 5) odluka
                    if delta_L > left_margin:
                        label = "left_smile"
                    else:
                        label = "neutral"

                # 6) overlay na ekran
                y0 = 60
                dy = 20

                cv2.putText(frame, f"label: {label}", (10, y0),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,0), 2)

                cv2.putText(frame, f"AVG_L: {running_avg_L if running_avg_L is not None else 0.0:.4f}", (10, y0 + dy),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,0), 2)

                cv2.putText(frame, f"D_L: {dist_L:.4f}", (10, y0 + 2*dy),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,0), 2)

                cv2.putText(frame, f"delta_L: {delta_L:.4f}", (10, y0 + 3*dy),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,0), 2)

                cv2.putText(frame, f"jump_L: {jump_L:.4f}", (10, y0 + 4*dy),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)

            cv2.putText(
                frame,
                "q = exit",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2,
            )

            cv2.imshow("Smirk Detection", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
