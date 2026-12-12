"""CPU check: seek-based decode_frames() returns bitwise the same RGB as the pilot's sequential decode
(enumerate index asserted equal to PTS-derived index, as in siglip_open_v1/dataset.py::decode)."""
import argparse
from fractions import Fraction

import av
import numpy as np

from common import decode_frames, load_samples


def sequential(video, wanted):
    wanted = set(wanted)
    out = {}
    with av.open(str(video)) as c:
        s = c.streams.video[0]
        s.thread_type = "AUTO"
        fps = Fraction(s.average_rate)
        for i, f in enumerate(c.decode(s)):
            assert Fraction(f.pts) * s.time_base * fps == i, (i, f.pts)
            if i in wanted:
                out[i] = f.to_ndarray(format="rgb24")
            if i >= max(wanted):
                break
    return out


def main(a):
    df = load_samples(a.samples)
    video = df.video_path.iloc[0]
    frames = df[(df.video_path == video) & (df.decode_frame < a.max_frame)].decode_frame.drop_duplicates()
    rng = np.random.default_rng(0)
    pick = sorted(rng.choice(frames.to_numpy(), size=min(a.n, len(frames)), replace=False).tolist())
    # include adjacent and same-GOP frames to exercise the no-seek path
    pick = sorted(set(pick + [pick[0] + 1, pick[0] + 2, pick[0] + 3]))
    ref = sequential(video, pick)
    got = dict(decode_frames(video, pick))
    assert sorted(got) == sorted(ref) == pick, (sorted(got)[:5], pick[:5])
    for k in pick:
        assert ref[k].shape == got[k].shape and np.array_equal(ref[k], got[k]), k
    print(f"decode check OK: {len(pick)} frames (max {max(pick)}) from {video}: seek decode == sequential decode "
          f"bitwise; shape {ref[pick[0]].shape}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--samples", required=True)
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--max-frame", type=int, default=25000)
    main(ap.parse_args())
