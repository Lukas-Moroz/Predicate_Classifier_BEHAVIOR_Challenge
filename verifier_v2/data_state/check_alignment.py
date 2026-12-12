"""Measure RGB/state offset from ego motion, plus crop color evidence at toggle events."""
import argparse
import json

import cv2
import numpy as np

from crops import asset_corners, decode_frames, projected_crop
from state_data import TARGETS, cameras, episodes, known_changes, media, quat2mat, raw_path, read_states

OFFSETS = range(-5, 6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tasks", nargs="+", type=int)
    parser.add_argument("--episode", type=int, default=0, help="zero-based rank in published order")
    args = parser.parse_args()
    for task in args.tasks:
        ep = episodes(task, args.episode + 1)[args.episode]
        base, targets, info = read_states(raw_path(task, ep), [TARGETS[task][0]])
        (name, target), = targets.items()
        data, video, start = media(task, ep)
        camera = cameras(data, ep)
        limit = min(len(camera), len(base))
        values = target["values"]["ToggledOn"][:, 0]
        transitions = known_changes(values)
        frames = set(range(min(1200, limit)))
        for transition in transitions:
            frames.update(range(max(0, transition - 100), min(limit, transition + 100)))
        corners = asset_corners(target["asset"])
        image_motion, colors = {}, []
        previous, prev_frame = None, -2
        for global_frame, image in decode_frames(video, (start + f for f in frames)):
            f = global_frame - start
            grey = cv2.resize(cv2.cvtColor(image, cv2.COLOR_RGB2GRAY), (120, 120),
                              interpolation=cv2.INTER_AREA).astype(np.int16)
            if prev_frame + 1 == f:
                image_motion[f] = float(np.abs(grey - previous).mean())
            previous, prev_frame = grey, f
            if len(transitions) and min(abs(transitions + 2 - f)) <= 8:
                r = f - 2
                crop = projected_crop(corners, target["pose"][r], base[r], camera[f])
                if crop is None:
                    continue
                (x0, y0, x1, y1), _, _ = crop
                pixels = image[y0:y1, x0:x1].astype(np.int16)
                red, green, blue = pixels.transpose(2, 0, 1)
                is_green = (green > 90) & (green > red + 45) & (green > blue + 45)
                is_red = (red > 90) & (red > green + 45) & (red > blue + 45)
                colors.append({"frame_in_episode": f, "raw_row_f_minus_2": r, "label": int(values[r]),
                               "green_pixels": int(is_green.sum()), "red_pixels": int(is_red.sum())})
        rotation = np.array([quat2mat(q) for q in base[:, 3:]])
        yaw = np.arctan2(rotation[:, 1, 0], rotation[:, 0, 0])
        motion = np.linalg.norm(np.diff(base[:, :2], axis=0), axis=1)
        motion += np.abs(np.angle(np.exp(1j * np.diff(yaw))))
        f = np.array([f for f in image_motion if 6 <= f < len(base) - 5])
        d = np.array([image_motion[n] for n in f])
        corr = {k: float(np.corrcoef(d, motion[f + k - 1])[0, 1]) for k in OFFSETS}
        print(json.dumps({"task": task, "episode": ep["episode_index"], "target": name,
                          "n_pairs": len(f), "best_offset": max(corr, key=corr.get), "corr": corr,
                          "toggle_raw_rows": transitions.tolist(), "crop_color_counts": colors, **info}),
              flush=True)


if __name__ == "__main__":
    main()
