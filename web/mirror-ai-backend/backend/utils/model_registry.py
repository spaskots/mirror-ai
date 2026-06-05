# utils/model_registry.py
from __future__ import annotations
import threading
from pathlib import Path
import numpy as np
import tensorflow as tf
from utils.labels import load_labels

# BASE: backend/utils/model_registry.py -> BASE_DIR = backend/
BASE_DIR = Path(__file__).resolve().parent.parent

# ---- FACE ----
_FACE_DIR = BASE_DIR / "model" / "face_keypoint_classifier"
_FACE_MODEL_PATH = _FACE_DIR / "keypoint_classifier.tflite"
_FACE_LABELS_PATH = _FACE_DIR / "keypoint_classifier_label.csv"

# ---- POSE ----
_POSE_DIR = BASE_DIR / "model" / "pose_keypoint_classifier"
_POSE_MODEL_PATH = _POSE_DIR / "keypoint_classifier.tflite"
_POSE_LABELS_PATH = _POSE_DIR / "keypoint_classifier_label.csv"

# ---- HAND (oba dlana isti model) ----
_HAND_DIR = BASE_DIR / "model" / "keypoint_classifier"
_HAND_MODEL_PATH = _HAND_DIR / "keypoint_classifier.tflite"
_HAND_LABELS_PATH = _HAND_DIR / "keypoint_classifier_label.csv"

# Lazy init + infer lock (TFLite nije thread-safe)
_lock_init = threading.Lock()
_infer_lock = threading.Lock()

_face_interpreter = None
_face_io = None
_face_labels = None

_pose_interpreter = None
_pose_io = None
_pose_labels = None

_hand_interpreter = None
_hand_io = None
_hand_labels = None


def _init_face():
    global _face_interpreter, _face_io, _face_labels
    if _face_interpreter is None:
        with _lock_init:
            if _face_interpreter is None:
                interp = tf.lite.Interpreter(model_path=str(_FACE_MODEL_PATH), num_threads=1)
                interp.allocate_tensors()
                _face_interpreter = interp
                _face_io = (interp.get_input_details(), interp.get_output_details())
                _face_labels = load_labels(str(_FACE_LABELS_PATH))


def _init_pose():
    global _pose_interpreter, _pose_io, _pose_labels
    if _pose_interpreter is None:
        with _lock_init:
            if _pose_interpreter is None:
                interp = tf.lite.Interpreter(model_path=str(_POSE_MODEL_PATH), num_threads=1)
                interp.allocate_tensors()
                _pose_interpreter = interp
                _pose_io = (interp.get_input_details(), interp.get_output_details())
                _pose_labels = load_labels(str(_POSE_LABELS_PATH))


def _init_hand():
    global _hand_interpreter, _hand_io, _hand_labels
    if _hand_interpreter is None:
        with _lock_init:
            if _hand_interpreter is None:
                interp = tf.lite.Interpreter(model_path=str(_HAND_MODEL_PATH), num_threads=1)
                interp.allocate_tensors()
                _hand_interpreter = interp
                _hand_io = (interp.get_input_details(), interp.get_output_details())
                _hand_labels = load_labels(str(_HAND_LABELS_PATH))


# ------------ Public getters ------------
def get_face_interpreter(): _init_face(); return _face_interpreter
def get_face_io():          _init_face(); return _face_io
def get_face_labels():      _init_face(); return _face_labels

def get_pose_interpreter(): _init_pose(); return _pose_interpreter
def get_pose_io():          _init_pose(); return _pose_io
def get_pose_labels():      _init_pose(); return _pose_labels

def get_hand_interpreter(): _init_hand(); return _hand_interpreter
def get_hand_io():          _init_hand(); return _hand_io
def get_hand_labels():      _init_hand(); return _hand_labels


# ------------ Specs (korisno za validaciju na startu/FE handshake) ------------
def _input_spec(io) -> tuple[int, np.dtype, tuple[float, int]]:
    inp = io[0][0]
    shape = inp["shape"]             # (1, L) ili (1, H, W, C) → očekujemo (1, L)
    dtype = inp["dtype"]
    quant = inp.get("quantization", (0.0, 0))
    length = int(np.prod(shape[1:]))
    return length, dtype, quant

def face_input_spec(): return _input_spec(get_face_io())
def pose_input_spec(): return _input_spec(get_pose_io())
def hand_input_spec(): return _input_spec(get_hand_io())


# ------------ Generic safe inference (poštuje kvantizaciju I/O) ------------
def run_logits(kind: str, vec: np.ndarray) -> np.ndarray:
    """
    kind: 'face' | 'pose' | 'hand'
    vec:  np.ndarray oblika (1, L) – već spreman (pretproces FE).
    """
    if kind == "face":
        interp = get_face_interpreter()
        input_details, output_details = get_face_io()
    elif kind == "pose":
        interp = get_pose_interpreter()
        input_details, output_details = get_pose_io()
    elif kind == "hand":
        interp = get_hand_interpreter()
        input_details, output_details = get_hand_io()
    else:
        raise ValueError(f"Unknown kind: {kind}")

    inp = input_details[0]
    out = output_details[0]

    x = vec.astype(inp["dtype"], copy=False)

    # Kvantizovan ulaz? primeni skalu/zero-point
    scale, zero = inp.get("quantization", (0.0, 0))
    if scale and scale > 0.0 and np.issubdtype(inp["dtype"], np.integer):
        x = np.round(vec / scale + zero).astype(inp["dtype"], copy=False)

    with _infer_lock:
        interp.set_tensor(inp["index"], x)
        interp.invoke()
        logits = interp.get_tensor(out["index"])

    # Kvantizovan izlaz? de-kvantizuj
    o_scale, o_zero = out.get("quantization", (0.0, 0))
    if o_scale and o_scale > 0.0 and np.issubdtype(logits.dtype, np.integer):
        logits = (logits.astype(np.float32) - o_zero) * o_scale

    return logits
