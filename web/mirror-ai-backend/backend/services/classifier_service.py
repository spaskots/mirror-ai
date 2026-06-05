# services/classifier_service.py
from __future__ import annotations
from typing import List, Tuple
from collections import deque
import numpy as np

from utils.model_registry import (
    get_face_labels, get_pose_labels, get_hand_labels,
    face_input_spec, pose_input_spec, hand_input_spec,
    run_logits,
)

def _softmax(x: np.ndarray) -> np.ndarray:
    x = x - np.max(x)
    e = np.exp(x)
    return e / (np.sum(e) + 1e-8)

class EMA:
    """Eksponencijalno zaglađivanje (opc.)."""
    def __init__(self, alpha: float = 0.5, keep: int = 8):
        self.alpha = alpha
        self.last: np.ndarray | None = None
        self.hist = deque(maxlen=keep)

    def apply(self, probs: np.ndarray) -> np.ndarray:
        if self.last is None:
            self.last = probs
        else:
            self.last = self.alpha * probs + (1.0 - self.alpha) * self.last
        self.hist.append(self.last)
        return self.last


class ClassifierService:
    def __init__(self):
        # odvojeni EMA po tipu (isključi tako što nećeš zvati _smooth)
        self._ema_face = EMA(alpha=0.4)
        self._ema_pose = EMA(alpha=0.4)
        self._ema_hand_l = EMA(alpha=0.4)  # ako želiš razdvajanje levo/desno
        self._ema_hand_r = EMA(alpha=0.4)

        # očekivane dužine ulaza (korisno za brzu validaciju)
        self._L_face, _, _ = face_input_spec()
        self._L_pose, _, _ = pose_input_spec()
        self._L_hand, _, _ = hand_input_spec()

        self._labels_face = get_face_labels()
        self._labels_pose = get_pose_labels()
        self._labels_hand = get_hand_labels()

    # ---- FACE ----
    def classify_face(self, vec: List[float]) -> Tuple[int, str, float]:
        x = np.asarray(vec, dtype=np.float32)
        if x.ndim != 1 or x.size != self._L_face:
            raise ValueError(f"Face vector length mismatch: got {x.size}, expected {self._L_face}")
        x = x.reshape(1, -1)

        logits = run_logits("face", x).squeeze().astype(np.float32)
        probs = _softmax(logits)
        probs = self._smooth(self._ema_face, probs)

        cid = int(np.argmax(probs))
        label = self._safe_label(self._labels_face, cid)
        score = float(probs[cid])
        return cid, label, score

    # ---- POSE ----
    def classify_pose(self, vec: List[float]) -> Tuple[int, str, float]:
        x = np.asarray(vec, dtype=np.float32)
        if x.ndim != 1 or x.size != self._L_pose:
            raise ValueError(f"Pose vector length mismatch: got {x.size}, expected {self._L_pose}")
        x = x.reshape(1, -1)

        logits = run_logits("pose", x).squeeze().astype(np.float32)
        probs = _softmax(logits)
        probs = self._smooth(self._ema_pose, probs)

        cid = int(np.argmax(probs))
        label = self._safe_label(self._labels_pose, cid)
        score = float(probs[cid])
        return cid, label, score

    # ---- HAND (koristi isti model za levo/desno) ----
    def classify_hand(self, vec: List[float], side: str | None = None) -> Tuple[int, str, float]:
        x = np.asarray(vec, dtype=np.float32)
        if x.ndim != 1 or x.size != self._L_hand:
            raise ValueError(f"Hand vector length mismatch: got {x.size}, expected {self._L_hand}")
        x = x.reshape(1, -1)

        logits = run_logits("hand", x).squeeze().astype(np.float32)
        probs = _softmax(logits)

        # poseban EMA po strani (opciono)
        ema = self._ema_hand_l if side == "left" else (self._ema_hand_r if side == "right" else self._ema_hand_l)
        probs = self._smooth(ema, probs)

        cid = int(np.argmax(probs))
        label = self._safe_label(self._labels_hand, cid)
        score = float(probs[cid])
        return cid, label, score

    @staticmethod
    def _smooth(ema: EMA, probs: np.ndarray) -> np.ndarray:
        return ema.apply(probs)

    @staticmethod
    def _safe_label(labels: list[str], idx: int) -> str:
        return labels[idx] if 0 <= idx < len(labels) else f"class_{idx}"
