"""Reuse the OPEN projector and shared model's PTS-checked native video decoding."""
import importlib.util

import numpy as np

from state_data import VERIFIER
from common import W_HEAD, bbox_local_corners, crop_from_raw, obj_meta, project_box, to_camera

spec = importlib.util.spec_from_file_location("verifier_model_common", VERIFIER / "model/common.py")
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)
decode_frames = model.decode_frames


def asset_corners(asset):
    metadata = obj_meta(asset["category"], asset["model"])
    return bbox_local_corners(metadata, np.asarray(asset["scale"]))


def projected_crop(corners, pose, base, camera):
    if not np.isfinite(pose).all():
        return (0, 0, W_HEAD, W_HEAD), None, 0.0
    points = to_camera(corners, pose, base, camera)
    raw = project_box(points)
    if raw is None:
        return None
    clipped = np.clip(raw, 0, W_HEAD)
    extent = clipped[2:] - clipped[:2]
    in_view = float(np.prod(extent) / np.prod(raw[2:] - raw[:2]))
    if min(extent) < 12 or not 0.2 < points.mean(axis=0)[2] < 8:
        return None
    return tuple(map(int, crop_from_raw(raw))), tuple(map(float, raw)), in_view
