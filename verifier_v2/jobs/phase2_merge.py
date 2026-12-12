"""Materialize a development-only joint table from proof-backed component tables."""
import csv
import hashlib
import json
from pathlib import Path
import sys

import pandas as pd

v = Path(__file__).resolve().parents[1]
root, manifest = map(Path, sys.argv[1:])
reserved = {11, 23, 52, 76, 79, 82, 83, 84, 85, 86, 87, 88, 89, 96}
assert not (root / "READY").exists()
components = []
frames, sides = [], []
with manifest.open() as handle:
    for row in csv.DictReader(handle, delimiter="\t"):
        sample, extra, proof = (Path(row[column]) for column in ("samples", "sidecar", "proof"))
        assert all(path.is_absolute() and path.is_file() for path in (sample, extra, proof))
        assert proof.suffix.lower() in {".png", ".jpg"} and proof.stat().st_size > 0
        frames.append(pd.read_parquet(sample, filters=[("task_id", "not in", sorted(reserved)),
                                                      ("split", "!=", "test_heldout_task")]))
        # Sidecars have no task column. Join only IDs admitted by the main table.
        truth_column = row["truth_column"]
        available = pd.read_parquet(extra, columns=["sample_id", "frame_in_episode", "raw_row", truth_column, "role"])
        sides.append(frames[-1][["sample_id"]].merge(available, how="left", on="sample_id",
                                                   validate="one_to_one").rename(columns={truth_column: "label_raw"}))
        assert len(frames[-1]) and sides[-1].role.notna().all(), sample
        assert frames[-1].label.eq(sides[-1].label_raw.fillna(-1)).all(), sample
        aligned = sides[-1].frame_in_episode.ge(2)
        frames[-1] = frames[-1].loc[aligned].reset_index(drop=True)
        sides[-1] = sides[-1].loc[aligned].reset_index(drop=True)
        assert sides[-1].raw_row.eq(sides[-1].frame_in_episode - 2).all(), sample
        components.append({"component": row["component"], "samples": str(sample), "sidecar": str(extra),
                           "proof": str(proof), "rows": len(frames[-1]),
                           "sample_sha256": hashlib.file_digest(sample.open("rb"), "sha256").hexdigest()})

samples = pd.concat(frames, ignore_index=True)
sidecar = pd.concat(sides, ignore_index=True)
assert samples.sample_id.is_unique and samples.sample_id.equals(sidecar.sample_id)
assert samples.groupby(["task_id", "episode_id"]).split.nunique().eq(1).all()
# Existing episode splits are immutable across predicates.
for directory in ("train_sets/open_v2", "train_sets/inside_v2", "train_sets/toggled_v1", "data_relational/ontop_v2",
                  "data_state", "data", "data_relational"):
    known = pd.read_parquet(v / directory / "samples.parquet", columns=["task_id", "episode_id", "split"],
                           filters=[("task_id", "not in", sorted(reserved))]).drop_duplicates()
    overlap = samples[["task_id", "episode_id", "split"]].drop_duplicates().merge(
        known, on=["task_id", "episode_id"], validate="one_to_one", suffixes=("_new", "_known"))
    assert overlap.split_new.eq(overlap.split_known).all(), directory
assert {"open", "toggled_on", "inside", "ontop", "nextto", "under", "touching", "frozen"} <= set(samples.predicate)
assert not samples.task_id.isin(reserved).any() and not samples.split.eq("test_heldout_task").any()
assert samples.groupby("predicate").label.nunique().ge(2).all()
counts = samples.groupby(["task_id", "predicate", "split"]).size().rename("rows").reset_index()
print(counts.to_string(index=False))
root.mkdir(parents=True, exist_ok=True)
for target, dataframe in (("samples.parquet", samples), ("samples_extra.parquet", sidecar), ("coverage.parquet", counts)):
    pending = root / (target + ".tmp")
    dataframe.to_parquet(pending, index=False)
    pending.replace(root / target)
(root / "components.json").write_text(json.dumps(components, indent=2) + "\n")
(root / "READY").touch()
