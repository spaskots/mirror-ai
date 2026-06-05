# pipeline/pose_processor.py
from typing import List, Optional, Tuple

from model import PoseKeyPointClassifier
from hooks.draw import draw_pose_landmarks, draw_info_on_image
from mymath.torzo import analyze_torso_tilt_pnp

from .landmarks import (
    calc_pose_landmark_list,
    preprocess_pose_subset_xy,
    get_pose_subset_xy,
)


def process_pose(
    rgb_image,
    debug_image,
    pose,
    pose_keypoint_classifier: PoseKeyPointClassifier,
    pose_labels,
    prev_torso_angle: Optional[float],
):
    pose_results = pose.process(rgb_image)
    pose_sign_id = None

    if pose_results.pose_landmarks is not None:
        pose_lm_list = calc_pose_landmark_list(debug_image, pose_results.pose_landmarks)

        # nagib torza
        debug_image, torso_info, prev_torso_angle = analyze_torso_tilt_pnp(
            pose_results,
            rgb_image,
            debug_image,
            prev_angle=prev_torso_angle,
        )

        subset_xy = get_pose_subset_xy(pose_lm_list)
        pre_pose_kp = preprocess_pose_subset_xy(subset_xy, pose_lm_list)

        pose_sign_id = pose_keypoint_classifier(pre_pose_kp)

        debug_image = draw_info_on_image(debug_image, pose_labels[pose_sign_id])
        debug_image = draw_pose_landmarks(debug_image, pose_lm_list)

    return debug_image, pose_sign_id, prev_torso_angle
