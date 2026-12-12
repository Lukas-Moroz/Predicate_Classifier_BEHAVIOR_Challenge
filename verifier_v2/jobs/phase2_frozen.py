"""Build Frozen labels using raw Temperature and the pinned default 0 °C threshold."""
import json

import numpy as np

import build_toggles as toggle
from crops import asset_corners, projected_crop
import state_data as state


def build(task, episode, split, instance, name):
    source = state.raw_path(task, episode)
    base, targets, details = state.read_states(source, [instance])
    (target_name, target), = targets.items()
    asset = target["asset"]
    assert "Temperature" in target["values"]
    # The audited rule uses the default unless a recording explicitly changes it.
    assert "freeze_temperature" not in json.dumps(asset), (source, target_name)
    temperature = target["values"]["Temperature"][:, 0]
    known = np.isfinite(temperature)
    values = np.full(len(temperature), -1, dtype=np.int64)
    values[known] = (temperature[known] <= 0.0).astype(int)
    changes = np.flatnonzero((values[1:] != values[:-1]) & known[1:] & known[:-1]) + 1
    media, video, video_start = state.media(task, episode)
    camera = state.cameras(media, episode)
    length = int(episode["length"])
    assert length - 2 <= len(base)
    phase = state.phases(state.annotation(episode), length)
    corners = asset_corners(asset)
    rows, extras = [], []
    for frame in toggle.sampled_frames(length, changes):
        raw = frame - 2
        projection = projected_crop(corners, target["pose"][raw], base[raw], camera[frame])
        if projection is None:
            continue
        crop, box, fraction = projection
        recent = values[max(0, raw - 1):raw + 2]
        flags = []
        if not known[raw]:
            flags.append("state_unknown")
        if box is None:
            flags.append("pose_unknown")
        elif fraction < .999:
            flags.append("crop_clipped")
        if len(set(recent[recent >= 0])) > 1:
            flags.append("offset_ambiguous")
        sample_id = f"frozen_{task:04d}_{episode['episode_index']:05d}_{frame:06d}_{target_name}"
        rows.append(dict(sample_id=sample_id, task_id=task, task_name=toggle.TASK_NAMES[task], scene=details["scene"],
                         episode_id=episode["episode_index"], frame=video_start + frame, camera="head",
                         video_path=str(video), crop_x0=crop[0], crop_y0=crop[1], crop_x1=crop[2], crop_y1=crop[3],
                         crop_source="sim_projected" if box is not None else "full_frame",
                         predicate="frozen", args=target_name, object_category=asset["category"],
                         query_text=f"the {name} is frozen", label=int(values[raw]), flags="|".join(flags),
                         t_seconds=frame / 30, phase_name=phase[frame], split=split))
        extras.append(dict(sample_id=sample_id, frame_in_episode=frame, raw_row=raw, label_state=int(values[raw]),
                           raw_episode_id=episode["raw_episode_id"], role="target",
                           temperature_c=float(temperature[raw]) if known[raw] else None, threshold_c=0.0,
                           state_source_row=int(target["source_row"][raw]), bddl_instance=instance))
    return rows, extras, dict(details, task=task, instance=instance, split=split, transition_rows=changes.tolist(),
                              raw_episode_id=episode["raw_episode_id"], threshold_c=0.0)
