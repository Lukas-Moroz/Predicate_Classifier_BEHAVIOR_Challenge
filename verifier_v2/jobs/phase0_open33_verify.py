"""Extend OPEN evidence only after confirming matching recording hashes and joint semantics."""
import json
from pathlib import Path
import sys

import numpy as np

root, expected = Path(sys.argv[1]), sys.argv[2]
archive = json.loads((root / "proof/archive.json").read_text())["gjrero"]
installed = json.loads((root / "proof/installed.json").read_text())["gjrero"]
assert archive["encrypted_md5"] == expected
assert not archive["openable_both_sides"]
for field in ("openable_joint_ids", "openable_both_sides"):
    assert archive[field] == installed[field], field
fields = ("name", "type", "physics:lowerLimit", "physics:upperLimit")
assert archive["joints"] and len(archive["joints"]) == len(installed["joints"])
for old_joint, new_joint in zip(archive["joints"], installed["joints"], strict=True):
    assert old_joint["type"] in {"PhysicsRevoluteJoint", "PhysicsPrismaticJoint"}
    assert tuple(old_joint[k] for k in fields) == tuple(new_joint[k] for k in fields)
    if old_joint["type"] == "PhysicsPrismaticJoint":
        for field in ("physics:axis", "physics:localRot0", "body0_xform"):
            assert old_joint.get(field) == new_joint.get(field), field
states = sorted((root / "states").glob("0033*.npz"))
assert states
for state in states:
    with np.load(state, allow_pickle=False) as data:
        metadata = json.loads(str(data["meta"]))
        objects = [obj for obj in metadata["objects"] if metadata["init_info"][obj]["model"] == "gjrero"]
        assert objects, state
        for name in objects:
            assert metadata["init_info"][name]["expected_file_hash"] == expected, (state, name)
            joints = data[f"joint_pos/{name}"]
            assert joints.shape[1] == len(archive["joints"]) and np.isfinite(joints).all(), (state, name)


def extend(file, evidence):
    data = json.loads(file.read_text())
    if "gjrero" in data:
        assert data["gjrero"] == evidence
        return
    data["gjrero"] = evidence
    temporary = file.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n")
    temporary.replace(file)


extend(root / "evidence/usd_open_meta_new_3.7.2rc1.json", archive)
extend(root / "evidence/usd_open_meta_new_local3.9.0.json", installed)
extend(root / "evidence/usd_axes_prismatic_local3.9.0.json", installed)
print(f"Verified recording hash and joint layout for {len(states)} task-33 recordings.")
