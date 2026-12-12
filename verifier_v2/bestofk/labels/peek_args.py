import json, sys, glob, h5py
for t, objs in [(12, ["packing_box.n.02_1", "half__apple.n.01_1"]), (1, ["ashcan.n.01_1", "can__of__soda.n.01_1"]), (7, ["toy_box.n.01_1"]), (81, ["sack.n.01_1"])]:
    f = sorted(glob.glob(f"/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/labels/raw/rawdata/task-{t:04d}/*.hdf5"))[0]
    with h5py.File(f) as h:
        s = json.loads(h["data"].attrs["scene_file"])
    scope = s["metadata"]["task"]["inst_to_name"]
    reg = s["state"]["registry"]["object_registry"]
    for o in objs:
        n = scope[o]; a = s["objects_info"]["init_info"][n]["args"]
        print(t, o, n, "class", s["objects_info"]["init_info"][n].get("class_name"), "| args:", sorted(a.keys()))
        print("    fixed-ish:", {k: v for k, v in a.items() if "fix" in k.lower() or "kinematic" in k.lower()}, "| registry keys:", sorted(reg.get(n, {}).keys())[:8])
