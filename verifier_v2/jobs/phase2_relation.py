"""Validate a per-episode replay request, then use the pinned contact replay and crop code."""
import hashlib
import json
from pathlib import Path
import sys

stage, manifest_file, work_dir, *options = sys.argv[1:]
manifest = json.loads(Path(manifest_file).read_text())
v = Path(__file__).resolve().parents[1]
root = Path(work_dir)
task = int(manifest["task"])
assert 0 <= task < 100 and task not in {11, 23, 52, 76, 79, 82, 83, 84, 85, 86, 87, 88, 89, 96}
spec = json.loads((v / "coverage/replay_specs.json").read_text())[str(task)]
pairs = [tuple(p) for p in manifest["pairs"]]
assert pairs and len(set(pairs)) == len(pairs)
assert set(map(tuple, spec["pairs"])) <= set(pairs)
wildcards = [tuple(p) for p in spec["wildcard_pairs"]]


def matches(pair, wildcard):
    return pair[0] == wildcard[0] and all(w == x or w.endswith("_*") and x.startswith(w[:-1])
                                         for x, w in zip(pair[1:], wildcard[1:]))


assert all(any(matches(pair, w) for w in wildcards) or list(pair) in spec["pairs"] for pair in pairs)
assert all(any(matches(pair, w) for pair in pairs) for w in wildcards)
if wildcards:
    assert manifest.get("wildcard_evidence") and Path(manifest["wildcard_evidence"]).is_file()
sys.path.insert(0, str(v / "data_relational"))
import replay_relations_task as replay

raw = Path(manifest["raw"]).resolve()
assert raw.name.startswith(f"episode_{task:04d}") and raw.name.endswith(".hdf5")
plan = replay.read_plan(raw, pairs)
# All requested predicates are direct callbacks, including any explicit touching pairs.
plan["additional_names"] = []
plan["task"] = task

if stage == "check":
    assets = Path("/mnt/lustre/koa/scratch/lmoroz/og/data/behavior-1k-assets")
    overrides = manifest.get("assets", {})
    lines = []
    for obj in plan["objects"].values():
        model, category = obj["model"], obj["category"]
        assert model and category and all(c.isalnum() or c == "_" for c in model + category)
        member = f"objects/{category}/{model}/usd/{model}.encrypted.usd"
        source = Path(overrides.get(model, assets / member))
        assert source.is_absolute() and source.is_file(), (model, source)
        expected = obj["expected_file_hash"]
        assert expected and hashlib.md5(source.read_bytes()).hexdigest() == expected, (model, expected, source)
        if model in overrides:
            assert all(char not in str(source) for char in ":,\n")
            lines.append(f"{source}:/behavior-data/behavior-1k-assets/{member}:ro")
    (root / "binds.txt").write_text("\n".join(sorted(set(lines))) + "\n" if lines else "")
    (root / "replay_plan.json").write_text(json.dumps(plan, indent=2) + "\n")
elif stage == "replay":
    dst = root / "results"
    with raw.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    header, prefix = replay.read_prefix(Path(options[0]), plan, digest, None) if options else (None, [])
    dst.mkdir()
    replay.replay(raw, dst, plan, digest, header, prefix, options[0] if options else None, spec["name"])
else:
    raise ValueError(stage)
