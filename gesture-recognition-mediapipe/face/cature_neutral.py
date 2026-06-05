# capture_neutral.py
import time
import cv2
import mediapipe as mp

from utils.neutral_face import (
    CALIBRATION_FRAMES,
    landmarks_to_list,
    find_best_neutral_window,
    compute_neutral_landmarks,
    save_neutral_to_json,
    save_neutral_to_csv,
)

mp_face_mesh = mp.solutions.face_mesh


def main():
    cap = cv2.VideoCapture(0)

    with mp_face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    ) as face_mesh:

        calibrating = False
        collected_frames = []
        collected_count = 0

        print("[INFO] Pritisni 'c' da pokrenes kalibraciju neutralnog lica, 'q' za izlaz.")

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

                for lm in face_landmarks.landmark:
                    x = int(lm.x * w)
                    y = int(lm.y * h)
                    cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)

            if calibrating:
                cv2.putText(
                    frame,
                    f"CALIBRACIJA... ({collected_count}/{CALIBRATION_FRAMES})",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2,
                )

                if frame_landmarks is not None:
                    collected_frames.append(frame_landmarks)
                    collected_count += 1

                if collected_count >= CALIBRATION_FRAMES:
                    print("[INFO] Zavrseno skupljanje frejmova. Racunam neutral...")
                    calibrating = False

                    if len(collected_frames) == 0:
                        print("[WARN] Nije detektovano lice u toku kalibracije.")
                    else:
                        start_idx, end_idx = find_best_neutral_window(collected_frames)
                        print(f"[INFO] Najmirniji prozor: frejmovi {start_idx} do {end_idx}.")

                        neutral_landmarks = compute_neutral_landmarks(
                            collected_frames, start_idx, end_idx
                        )

                        save_neutral_to_json(
                            neutral_landmarks,
                            "neutral_landmarks.json",
                            user_id="user_2",
                        )
                        save_neutral_to_csv(neutral_landmarks, "neutral_landmarks.csv")

                        print("[INFO] Kalibracija zavrsena. neutral_landmarks.json je sacuvan.")

                    collected_frames = []
                    collected_count = 0

            else:
                cv2.putText(
                    frame,
                    "Pritisni 'c' za kalibraciju, 'q' za izlaz.",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2,
                )

            cv2.imshow("Neutral Face Calibration", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("c") and not calibrating:
                print(
                    "[INFO] Pokrecem kalibraciju... Gledaj pravo, opusti lice, ne mrdaj ~5 sekundi."
                )
                calibrating = True
                collected_frames = []
                collected_count = 0
                time.sleep(0.5)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
