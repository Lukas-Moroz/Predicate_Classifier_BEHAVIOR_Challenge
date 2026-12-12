"""Measure visual lag of the toggle indicator: first frame whose crop shows new green pixels vs the raw toggle row.
For each episode: crop = projected object box (same as samples), frames toggle_row+2-15 .. +2+60, every frame.
Output jsonl: per episode, toggle_raw_row, first_green_row (raw-row units = frame-2), lag_rows."""
import json, sys
import numpy as np
from crops import asset_corners, decode_frames, projected_crop
from state_data import TARGETS, cameras, episodes, known_changes, media, raw_path, read_states

tasks = [int(t) for t in sys.argv[1:]] or list(TARGETS)
for task in tasks:
    for ep in episodes(task, 6):
        base, targets, _ = read_states(raw_path(task, ep), [TARGETS[task][0]])
        (name, tg), = targets.items()
        vals = tg["values"]["ToggledOn"][:, 0]
        tr = int(known_changes(vals)[0])
        data, video, v0 = media(task, ep)
        cam = cameras(data, ep)
        corners = asset_corners(tg["asset"])
        fr = list(range(tr + 2 - 20, min(ep["length"], tr + 2 + 90)))
        green = {}
        for gf, img in decode_frames(video, [v0 + f for f in fr]):
            f = gf - v0
            r = f - 2
            p = projected_crop(corners, tg["pose"][r], base[r], cam[f])
            if p is None:
                continue
            (x0, y0, x1, y1) = p[0]
            px = img[y0:y1, x0:x1].astype(np.int16)
            R, G, B = px.transpose(2, 0, 1)
            green[r] = int(((G > 90) & (G > R + 45) & (G > B + 45)).sum())
        pre = [v for k, v in green.items() if k < tr]
        base_g = max(pre) if pre else 0
        thr = base_g + 3
        first = next((k for k in sorted(green) if k >= tr - 5 and green[k] > thr), None)
        print(json.dumps({"task": task, "episode_id": ep["episode_index"], "toggle_row": tr, "baseline_green": base_g,
                          "first_green_row": first, "lag_rows": None if first is None else first - tr,
                          "green_at_end": green[max(green)], "n_frames": len(green)}), flush=True)
