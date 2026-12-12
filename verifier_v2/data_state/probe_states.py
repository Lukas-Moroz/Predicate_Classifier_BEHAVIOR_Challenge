"""Report evidence for toggle and thermal fields in selected raw recordings."""
import argparse
import json

import numpy as np

from state_data import TARGETS, annotation, episodes, known_changes, phases, raw_path, read_states


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tasks", nargs="+", type=int)
    parser.add_argument("--episodes", type=int, default=1)
    args = parser.parse_args()
    for task in args.tasks:
        for ep in episodes(task, args.episodes):
            instances = [TARGETS[task][0]] if task in TARGETS else None
            _, objs, details = read_states(raw_path(task, ep), instances)
            ann = annotation(ep)
            phase = phases(ann, ep["length"])
            for name, obj in objs.items():
                src = obj["source_row"]
                fields = {}
                for field, values in obj["values"].items():
                    label = values[:, 0]
                    if field != "ToggledOn":
                        known = np.isfinite(label)
                        threshold = label >= 70 if field == "MaxTemperature" else label <= 0
                        label = np.where(known, threshold, np.nan)
                    event = known_changes(label)
                    fields[field] = {
                        "initial_snapshot": obj["initial"][field], "first_raw": values[0].tolist(),
                        "last_carried": values[-1].tolist(), "min": float(np.nanmin(values[:, 0])),
                        "max": float(np.nanmax(values[:, 0])),
                        "changes": [{"raw_row": int(row), "from": values[row-1].tolist(),
                                     "to": values[row].tolist(),
                                     "phase_at_f_plus_2": phase[row+2] if row+2 < len(phase) else ""}
                                    for row in event],
                    }
                print(json.dumps({
                    **details, "task": task, "episode_id": ep["episode_index"], "length": ep["length"],
                    "instance": obj["instance"], "object": name, "model": obj["asset"]["model"],
                    "raw_rows": len(src), "explicit_rows": int(np.sum(src == np.arange(len(src)))),
                    "unknown_rows": int(np.sum(src < 0)), "rejected_hits": obj["rejected_hits"],
                    "ambiguous_rows": obj["ambiguous"], "terminal_entry_count": int(obj["terminal_entry_count"]),
                    "fields": fields,
                }), flush=True)


if __name__ == "__main__":
    main()
