# micro_motion.py

import numpy as np
import time
from dataclasses import dataclass


@dataclass
class RegionConfig:
    mouth_left: int
    mouth_right: int
    mouth_up: int
    mouth_down: int
    # Po potrebi kasnije dodaj i druge regione


@dataclass
class MicroMotionConfig:
    fps: float = 30.0

    # EMA za spori baseline (shape usta kroz vreme)
    baseline_alpha: float = 0.97

    # EMA za brzinu (za smirivanje acc)
    vel_smooth_alpha: float = 0.8  # 0.7–0.9 tipično

    # Deadzone za promenu feature-a pre izračuna brzine
    # Sve ispod ovoga tretiramo kao šum
    delta_deadzone: float = 1e-3   # probaj i 5e-4, 2e-3, zavisi od snimka

    # Pragovi za mikro pokret po VISINI (otvorenost usta)
    mouth_height_hp_thresh: float = 0.02
    mouth_height_acc_thresh: float = 5.0

    # Pragovi za mikro pokret po ŠIRINI (razvlačenje usta)
    mouth_width_hp_thresh: float = 0.02
    mouth_width_acc_thresh: float = 5.0

    # Minimalni razmak između eventova u ms
    refractory_ms: int = 300


class MicroMotionTracker:
    def __init__(self, region_cfg: RegionConfig, cfg: MicroMotionConfig):
        self.region_cfg = region_cfg
        self.cfg = cfg

        self.prev_features: dict | None = None
        self.prev_velocities: dict | None = None  # čuvamo *uglađene* brzine
        self.baseline: dict | None = None

        # vreme koristimo samo za now_ms (ne za dt)
        # dt je uvek 1/fps radi stabilnosti
        self.last_event_time = {
            "mouth_height_micro_move": -1e9,
            "mouth_width_micro_move": -1e9,
        }

    # ---------- 1) NORMALIZACIJA LICA ----------
    def normalize_landmarks(self, lm: np.ndarray,
                            left_eye_idx: int,
                            right_eye_idx: int) -> np.ndarray:
        """
        lm: np.array shape (N, 2) ili (N, 3) -> koristimo samo X,Y
        Vraća normalizovane tačke:
          - lice centrirano na sredinu očiju
          - rotirano tako da su oči horizontalno
          - skalirano tako da je rastojanje očiju == 1
        """
        pts = lm[:, :2].astype(np.float32)

        L = pts[left_eye_idx]
        R = pts[right_eye_idx]

        center = (L + R) / 2.0
        pts -= center  # translacija

        v = R - L
        angle = -np.arctan2(v[1], v[0])
        c, s = np.cos(angle), np.sin(angle)
        R_mat = np.array([[c, -s], [s, c]], dtype=np.float32)

        pts = pts @ R_mat.T  # rotacija

        eye_dist = np.linalg.norm(pts[right_eye_idx] - pts[left_eye_idx])
        if eye_dist > 1e-6:
            pts /= eye_dist  # skaliranje

        return pts

    # ---------- 2) FEATURE-I ZA USTA ----------
    def compute_features(self, norm_lm: np.ndarray) -> dict:
        r = self.region_cfg

        LM = norm_lm[r.mouth_left]
        RM = norm_lm[r.mouth_right]
        UM = norm_lm[r.mouth_up]
        BM = norm_lm[r.mouth_down]

        width = float(np.linalg.norm(LM - RM))
        height = float(np.linalg.norm(UM - BM))
        asymY = float(LM[1] - RM[1])

        features = {
            "mouth_width": width,
            "mouth_height": height,
            "mouth_asymY": asymY,
        }

        return features

    # ---------- 3) TEMPORALNA DINAMIKA ----------
    def _update_temporal(self, features: dict, dt: float):
        cfg = self.cfg

        if self.prev_features is None:
            # inicijalizacija
            self.prev_features = features.copy()
            self.prev_velocities = {k: 0.0 for k in features}
            self.baseline = features.copy()
            return {
                "hp": {k: 0.0 for k in features},
                "vel": {k: 0.0 for k in features},
                "acc": {k: 0.0 for k in features},
            }

        hp = {}
        vel = {}
        acc = {}

        for k, v in features.items():
            # 1) Baseline (spori signal)
            b_prev = self.baseline.get(k, v)
            b_new = cfg.baseline_alpha * b_prev + (1.0 - cfg.baseline_alpha) * v
            self.baseline[k] = b_new

            hp[k] = v - b_new

            # 2) Delta sa deadzone
            v_prev_feature = self.prev_features[k]
            delta = v - v_prev_feature
            if abs(delta) < cfg.delta_deadzone:
                delta = 0.0

            # 3) Sirova brzina
            velocity_raw = delta / dt

            # 4) EMA zaglađena brzina
            v_prev_smooth = self.prev_velocities.get(k, 0.0)
            velocity_smooth = (
                cfg.vel_smooth_alpha * v_prev_smooth
                + (1.0 - cfg.vel_smooth_alpha) * velocity_raw
            )
            vel[k] = velocity_smooth

            # 5) Ubrzanje iz glatke brzine
            acceleration = (velocity_smooth - v_prev_smooth) / dt
            acc[k] = acceleration

        # update starih vrednosti
        self.prev_features = features.copy()
        self.prev_velocities = vel.copy()

        return {"hp": hp, "vel": vel, "acc": acc}

    # ---------- 4) DETEKCIJA EVENTA ----------
    def _detect_events(self, temporal: dict, now_ms: float) -> dict:
        events = {
            "mouth_height_micro_move": False,
            "mouth_width_micro_move": False,
        }

        hp = temporal["hp"]
        acc = temporal["acc"]
        cfg = self.cfg

        # --- VISINA (otvorenost) ---
        last_h = self.last_event_time["mouth_height_micro_move"]
        if (abs(hp["mouth_height"]) > cfg.mouth_height_hp_thresh and
            abs(acc["mouth_height"]) > cfg.mouth_height_acc_thresh and
            (now_ms - last_h) > cfg.refractory_ms):
            events["mouth_height_micro_move"] = True
            self.last_event_time["mouth_height_micro_move"] = now_ms

        # --- ŠIRINA (razvlačenje) ---
        last_w = self.last_event_time["mouth_width_micro_move"]
        if (abs(hp["mouth_width"]) > cfg.mouth_width_hp_thresh and
            abs(acc["mouth_width"]) > cfg.mouth_width_acc_thresh and
            (now_ms - last_w) > cfg.refractory_ms):
            events["mouth_width_micro_move"] = True
            self.last_event_time["mouth_width_micro_move"] = now_ms

        return events

    # ---------- 5) JAVNI API ----------
    def update(self, landmarks_xy: np.ndarray,
               left_eye_idx: int,
               right_eye_idx: int,
               timestamp_s: float | None = None):
        """
        landmarks_xy: np.array (N,2) ili (N,3)
        left_eye_idx, right_eye_idx: indeksi za oči iz MediaPipe FaceMesh-a
        timestamp_s: vreme u sekundama (koristimo samo za now_ms, ne za dt)
        """
        if timestamp_s is None:
            timestamp_s = time.time()

        # dt nije iz vremena, nego fiksni – stabilan
        dt = 1.0 / self.cfg.fps
        now_ms = timestamp_s * 1000.0

        norm_lm = self.normalize_landmarks(
            landmarks_xy, left_eye_idx, right_eye_idx
        )
        features = self.compute_features(norm_lm)
        temporal = self._update_temporal(features, dt)
        events = self._detect_events(temporal, now_ms)

        debug = {
            "features": features,
            "temporal": temporal,
            "dt": dt,
        }

        return events, debug
