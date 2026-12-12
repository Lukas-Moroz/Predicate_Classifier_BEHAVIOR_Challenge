"""Device smoke test for the detection job: load the detector offline on DEVICE, run one real decoded frame, and
(when DEVICE=cuda) compare with a CPU fp32 run of the same frame. Exits non-zero on any failure.

Usage: smoke.py SNAPSHOT SAMPLES_PARQUET DEVICE OUT_JSON
"""
import json
import sys
import time

import gcommon
from gcommon import model_common
import detector as det


def main():
    snap, samples, device, out = sys.argv[1:5]
    import torch
    info = {"device": device, "torch": torch.__version__, "cuda_available": torch.cuda.is_available()}
    if device == "cuda":
        assert torch.cuda.is_available(), "CUDA requested but not available"
        info["gpu"] = torch.cuda.get_device_name(0)
        x = torch.randn(256, 256, device="cuda")
        info["matmul_ok"] = bool(torch.isfinite(x @ x).all())
    df = model_common.load_samples(samples)
    prompts = gcommon.dataset_prompts(df)
    r = df.iloc[0]
    frame = next(model_common.decode_frames(r.video_path, [int(r.decode_frame)]))[1]
    t0 = time.time()
    m = det.Detector(snap, device=device)
    info["load_s"] = time.time() - t0
    m.detect([frame], prompts)
    t0 = time.time()
    res = m.detect([frame, frame], prompts)
    info["s_per_frame_batch2"] = (time.time() - t0) / 2
    assert res[0] == res[1] or device == "cuda", "batch items differ on CPU"
    info["prompts"] = prompts
    info["top1"] = {p: (v[0] if v else None) for p, v in res[0].items()}
    if device == "cuda":
        del m
        torch.cuda.empty_cache()
        c = det.Detector(snap, device="cpu").detect([frame], prompts)[0]
        diffs = []
        for p in prompts:
            if res[0][p] and c[p]:
                diffs.append(max(abs(a - b) for a, b in zip(res[0][p][0], c[p][0])))
        info["cpu_top1"] = {p: (v[0] if v else None) for p, v in c.items()}
        info["max_abs_diff_top1_vs_cpu"] = max(diffs) if diffs else None
    print(json.dumps(info, indent=1, default=str), flush=True)
    with open(out, "w") as f:
        json.dump(info, f, indent=1, default=str)


if __name__ == "__main__":
    main()
