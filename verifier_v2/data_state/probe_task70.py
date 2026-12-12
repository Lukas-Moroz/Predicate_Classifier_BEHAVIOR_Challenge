import json, numpy as np
from state_data import annotation, episodes, phases, raw_path, read_states
for ep in episodes(70, 2):
    _, objs, d = read_states(raw_path(70, ep), None)
    ann = annotation(ep)
    for n, o in objs.items():
        for f, v in o["values"].items():
            if f == "ToggledOn": continue
            t = v[:, 0]
            print(ep["episode_index"], n, o["asset"]["category"], f, "init", o["initial"][f], "min %.1f max %.1f first %.1f last %.1f" % (np.nanmin(t), np.nanmax(t), t[0], t[-1]),
                  "explicit_rows", int((o["source_row"] == np.arange(len(t))).sum()), "/", len(t))
