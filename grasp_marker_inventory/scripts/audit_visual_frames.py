"""Seek to selected replay frames in one published camera shard."""
import argparse
import io
import json
from pathlib import Path

from audit_alignment import get, open_range
from enrich_inventory import ANN_REV, DEMO
from presence_check import URL


def main():
    import av
    import fsspec
    import pyarrow.parquet as pq
    from PIL import Image, ImageDraw

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_episode_id", type=int)
    parser.add_argument("camera", choices=["left_realsense_link_camera_0", "right_realsense_link_camera_0", "zed_link_camera_0"])
    parser.add_argument("out", type=Path)
    parser.add_argument("frames", type=int, nargs="+")
    args = parser.parse_args()
    task = args.raw_episode_id // 10000
    key = f"observation.rgb.{args.camera}"
    cols = ["raw_episode_id", "length", *[f"videos/{key}/{field}" for field in ("chunk_index", "file_index", "from_timestamp")]]
    meta_path = f"meta/episodes/chunk-{task:03d}/file-000.parquet"
    source = URL.format(repo=DEMO, rev=ANN_REV, path=meta_path)
    metadata = pq.ParquetFile(io.BytesIO(get(source))).read(columns=cols, use_threads=False).to_pylist()
    entry = next(row for row in metadata if row["raw_episode_id"] == args.raw_episode_id)
    chunk, file, start = (entry[col] for col in cols[2:])
    shard = f"videos/{key}/chunk-{chunk:03d}/file-{file:03d}.mp4"
    fs = fsspec.filesystem("http", headers={"User-Agent": "dataset-inventory-script"})
    with open_range(fs, DEMO, ANN_REV, shard) as stream, av.open(stream) as container:
        video = container.streams.video[0]
        if video.average_rate != 30:
            raise ValueError(f"Expected a 30 fps camera stream, found {video.average_rate}")
        decoded = []
        times = []
        for frame in args.frames:
            if not 0 <= frame < entry["length"]:
                raise ValueError(f"Frame {frame} outside published episode")
            timestamp = start + frame / 30
            pts = round(timestamp / float(video.time_base))
            container.seek(pts, stream=video, backward=True)
            found = next(item for item in container.decode(video) if item.pts is not None and item.pts >= pts)
            if abs(float(found.time) - timestamp) > 1 / 60:
                raise ValueError(f"Seek missed frame {frame}: got timestamp {found.time}")
            decoded.append((frame, found.to_image()))
            times.append({"frame": frame, "pts": found.pts, "seconds": found.time})
    width, height = 360, 300
    sheet = Image.new("RGB", (width * min(3, len(decoded)), height * ((len(decoded) + 2) // 3)), "white")
    draw = ImageDraw.Draw(sheet)
    for index, (frame, img) in enumerate(decoded):
        img.thumbnail((width - 8, height - 30))
        x, y = width * (index % 3), height * (index // 3)
        sheet.paste(img, (x + 4, y))
        draw.text((x + 6, y + height - 26), f"Published frame {frame}", fill="black")
    sheet.save(args.out)
    print(json.dumps({"raw_episode_id": args.raw_episode_id, "video": shard, "episode_video_start_sec": start, "frames": times}))


if __name__ == "__main__":
    main()
