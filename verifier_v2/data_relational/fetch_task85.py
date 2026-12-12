"""Fetch four Task 85 episodes, using the shared raw/demos revision pins."""
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
RAW = "2026-challenge-rawdata/resolve/f9d2901112993d75684223820eec70722806c2c4"
DEMOS = "2026-challenge-demos/resolve/4f50b44796641a4d526a19d9aeadc8aa51e2f2c2"


def main():
    headers = {"Authorization": "Bearer " + (Path.home() / ".cache/huggingface/token").read_text().strip()}

    def fetch(repo, name, group):
        out = HERE / "raw" / group / name
        if out.is_file() and out.stat().st_size:
            return out
        out.parent.mkdir(parents=True, exist_ok=True)
        pending = out.with_suffix(out.suffix + ".part")
        with requests.get(f"https://huggingface.co/datasets/behavior-1k/{repo}/{name}",
                          headers=headers, stream=True, timeout=(15, 120)) as response:
            response.raise_for_status()
            with pending.open("wb") as stream:
                for chunk in response.iter_content(chunk_size=2**20):
                    stream.write(chunk)
        pending.rename(out)
        print(f"{group}/{name} {out.stat().st_size} bytes", flush=True)
        return out

    index = fetch(DEMOS, "meta/episodes/chunk-085/file-000.parquet", "demos")
    selected = pd.read_parquet(index).sort_values("episode_index").head(4)
    for ep in selected.itertuples():
        fetch(RAW, f"task-0085/episode_{int(ep.raw_episode_id):08d}.hdf5", "rawdata")
        fetch(DEMOS, ep.annotation_path, "demos")
    for key in ("data", "videos/observation.rgb.zed_link_camera_0", "videos/observation.depth_linear.zed_link_camera_0"):
        for file_id in sorted(set(selected[f"{key}/file_index"])):
            suffix = "parquet" if key == "data" else "mp4"
            fetch(DEMOS, f"{key}/chunk-085/file-{int(file_id):03d}.{suffix}", "demos")


if __name__ == "__main__":
    main()
