"""Static audit of the concrete objects behind the inside / ontop / nextto / open goal atoms.

For each of the 100 BEHAVIOR challenge tasks this script:

1. compiles ``problem0.bddl`` through the official ``bddl.activity`` path (the same path BehaviorTask uses,
   so goal clauses dropped by ``parse_problem`` are dropped here too), and walks the compiled tree to list
   every grounded predicate leaf with its polarity;
2. maps each BDDL instance to the simulator object that the 2026 challenge task template binds it to
   (``metadata.task.inst_to_name`` -> ``objects_info.init_info``: category, model, scale, fixed_base);
3. joins each object model with static asset metadata:
   - ``bddl3/bddl/generated_data/object_inventory.json`` -> meta-link types per model
     (``fillable`` / ``openfillable`` are the volumes the Inside state tests against);
   - ``<assets>/objects/<category>/<model>/misc/metadata.json`` -> ``openable_joint_ids``,
     ``openable_both_sides`` (the annotations the Open state reads) and ``bbox_size``.

It writes one CSV row per grounded atom of the four predicates and a JSON summary.

It does NOT import omnigibson, launch Isaac Sim, decrypt USD assets, or need a GPU. Quantities that would
need the USD (joint limits, exact collision geometry, per-link meshes) are not computed; ``bbox_size`` x
``scale`` is the object's canonical (un-rotated) bounding box and is only an approximation of the
world-frame AABB that NextTo uses.
"""

from __future__ import annotations

import argparse
import collections
import contextlib
import csv
import hashlib
import io
import json
import os
import platform
import re
import statistics
import sys

from bddl.activity import Conditions, get_goal_conditions, get_object_scope
from bddl.condition_evaluation import Implication, Negation
from bddl.predicates import Predicate

DEFINITION_INDEX = 0
DOMAIN = "behavior-1k"
FOUR = ("inside", "ontop", "nextto", "open")
CONTAINER_META_LINK_TYPES = ("fillable", "openfillable")  # omnigibson/object_states/contains.py


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


WILDCARD_RE = re.compile(r"(\S+)_\*")


def expand_wildcards_from_template(raw, inst_to_name):
    """Replace ``synset_*`` wildcard instances by the concrete instances the task template bound.

    BDDL wildcards ("as many objects of this type as are in the room") only appear in :objects and :init
    (bddl/wildcard.py asserts they never appear in goals); goals reach them through quantifiers. OmniGibson
    expands them per scene before compiling. Here the expansion is read back from the template's
    inst_to_name: every instance of the wildcard synset that the raw file does not declare explicitly.
    Returns (expanded_text, {synset: [expanded instances]}).
    """
    synsets = sorted(set(WILDCARD_RE.findall(raw)))
    if not synsets:
        return raw, {}
    explicit = set(re.findall(r"[^\s()?]+\.n\.\d+_\d+", raw))
    expansion = {}
    for s in synsets:
        expansion[s] = sorted(
            (k for k in inst_to_name if re.fullmatch(re.escape(s) + r"_\d+", k) and k not in explicit),
            key=lambda k: int(k.rsplit("_", 1)[1]),
        )
    out = []
    for line in raw.splitlines(keepends=True):
        found = [s for s in synsets if f"{s}_*" in line]
        if not found:
            out.append(line)
        elif " - " in line:  # object-scope line: substitute in place
            for s in found:
                line = line.replace(f"{s}_*", " ".join(expansion[s]))
            out.append(line)
        else:  # init line referencing the wildcard: one copy per expanded instance
            for s in found:
                for inst in expansion[s]:
                    out.append(line.replace(f"{s}_*", inst))
    return "".join(out), expansion


def compile_leaves(task_id, problem_str=None):
    """Grounded predicate leaves of the compiled goal: list of (pred, inputs tuple, polarity)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        conds = Conditions(task_id, DEFINITION_INDEX, DOMAIN, predefined_problem=problem_str)
        scope = get_object_scope(conds)
        heads = get_goal_conditions(conds, scope, generate_ground_options=False) or []
    leaves = []

    def walk(node, neg):
        if isinstance(node, Predicate):
            leaves.append((node.STATE_NAME, tuple(node.inputs), "-" if neg else "+"))
            return
        if isinstance(node, Implication):
            walk(node.children[0], not neg)
            walk(node.children[1], neg)
            return
        flip = isinstance(node, Negation)
        for child in node.children:
            for c in child if isinstance(child, list) else [child]:  # ForPairs children are a matrix
                walk(c, neg ^ flip)

    for h in heads:
        walk(h, False)
    return leaves


def load_template(instances_root, scene, task_id):
    path = os.path.join(instances_root, "scenes", scene, "json", f"{scene}_task_{task_id}_0_0_template.json")
    with open(path) as f:
        d = json.load(f)
    return path, d["metadata"]["task"]["inst_to_name"], d["objects_info"]["init_info"]


class AssetIndex:
    def __init__(self, assets_root, inventory_path):
        self.assets_root = assets_root
        with open(inventory_path) as f:
            self.meta_links = json.load(f)["meta_links"]
        self._md_cache = {}

    def metadata(self, category, model):
        key = (category, model)
        if key not in self._md_cache:
            p = os.path.join(self.assets_root, "objects", category, model, "misc", "metadata.json")
            try:
                with open(p) as f:
                    self._md_cache[key] = json.load(f)
            except FileNotFoundError:
                self._md_cache[key] = None
        return self._md_cache[key]

    def describe(self, name, init_info):
        """Static description of one scene object by its OmniGibson name."""
        if name is None:
            return {"name": None}
        info = init_info.get(name)
        if info is None:
            return {"name": name, "missing_in_template": True}
        args = info["args"]
        cat, model = args.get("category"), args.get("model")
        scale = args.get("scale") or [1.0, 1.0, 1.0]
        md = self.metadata(cat, model) if model else None
        ml = self.meta_links.get(f"{cat}-{model}")
        bbox = None
        if md and md.get("bbox_size"):
            bbox = [round(float(b) * float(s), 4) for b, s in zip(md["bbox_size"], scale)]
        openable_ids = (md or {}).get("openable_joint_ids") or []
        if isinstance(openable_ids, dict):
            openable_ids = list(openable_ids.items())
        return {
            "name": name,
            "class": info.get("class_name"),
            "category": cat,
            "model": model,
            "fixed_base": bool(args.get("fixed_base", False)),
            "visual_only": bool(args.get("visual_only", False)),
            "meta_links": ml,
            "bbox_m": bbox,
            "openable_joint_ids": openable_ids,
            "openable_both_sides": bool((md or {}).get("openable_both_sides", False)),
            "n_openable_link_tags": sum("openable" in v for v in ((md or {}).get("link_tags") or {}).values()),
            "n_links_in_metadata": len((md or {}).get("link_tags") or {}),
        }


def container_volume_type(desc):
    ml = desc.get("meta_links") or []
    kinds = [t for t in CONTAINER_META_LINK_TYPES if t in ml]
    return "+".join(kinds) if kinds else "none"


def kinematic_estimate(desc):
    """Approximates usd_utils.compute_kinematic_only: fixed_base and no articulated joints.

    The 'joint' meta-link tag in object_inventory is used as the proxy for 'has articulated joints'; the real
    rule also checks scale/fixed-joints/attachments, which needs the USD.
    """
    if desc.get("name") is None or desc.get("missing_in_template"):
        return None
    return bool(desc["fixed_base"] and "joint" not in (desc.get("meta_links") or []))


def nextto_threshold(a, b):
    """NextTo distance threshold = mean_xyz(dimA + dimB) / 6, from canonical bbox (approximation)."""
    if not a.get("bbox_m") or not b.get("bbox_m"):
        return None
    return round(sum(a["bbox_m"]) + sum(b["bbox_m"]), 6) / 18.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", required=True)
    ap.add_argument("--instances-root", required=True, help="2026-challenge-task-instances directory")
    ap.add_argument("--assets-root", required=True, help="behavior-1k-assets directory")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--git-commit", default="unknown")
    args = ap.parse_args()

    task_data_path = os.path.join(args.repo_root, "docs/challenge/task_data.json")
    inventory_path = os.path.join(args.repo_root, "bddl3/bddl/generated_data/object_inventory.json")
    with open(task_data_path) as f:
        tasks = list(json.load(f).values())[0]
    assets = AssetIndex(args.assets_root, inventory_path)

    rows = []
    task_summ = []
    template_hashes = {}
    for t in tasks:
        tid, scene = t["id"], t["scene_model"]
        tpath, inst_to_name, init_info = load_template(args.instances_root, scene, tid)
        template_hashes[os.path.relpath(tpath, args.instances_root)] = sha256(tpath)
        bddl_path = os.path.join(args.repo_root, "bddl3/bddl/activity_definitions", tid, "problem0.bddl")
        with open(bddl_path) as f:
            raw = f.read()
        expanded, expansion = expand_wildcards_from_template(raw, inst_to_name)
        leaves = compile_leaves(tid, expanded if expansion else None)
        types = sorted({p for p, _, _ in leaves})
        covered = set(types) <= set(FOUR)
        task_summ.append(
            {
                "task_id": tid,
                "scene": scene,
                "predicate_types": types,
                "fully_covered_by_4": covered,
                "wildcard_expansion": expansion,
            }
        )
        for pred, inputs, pol in leaves:
            if pred not in FOUR:
                continue
            descs = [assets.describe(inst_to_name.get(i), init_info) for i in inputs]
            row = {
                "task_id": tid,
                "scene": scene,
                "fully_covered_by_4": covered,
                "predicate": pred,
                "polarity": pol,
                "atom": f"({pred} {' '.join(inputs)})",
            }
            for k, (inst, d) in enumerate(zip(inputs, descs), start=1):
                row[f"arg{k}_inst"] = inst
                row[f"arg{k}_name"] = d.get("name")
                row[f"arg{k}_category"] = d.get("category")
                row[f"arg{k}_model"] = d.get("model")
                row[f"arg{k}_fixed_base"] = d.get("fixed_base")
                row[f"arg{k}_kinematic_est"] = kinematic_estimate(d)
                row[f"arg{k}_meta_links"] = ";".join(d.get("meta_links") or []) if d.get("meta_links") else ""
                row[f"arg{k}_bbox_m"] = "x".join(f"{v:.3f}" for v in d["bbox_m"]) if d.get("bbox_m") else ""
            if pred == "inside":
                row["container_volume"] = container_volume_type(descs[1])
                row["container_has_joint_meta"] = "joint" in (descs[1].get("meta_links") or [])
                row["container_openable_annotated"] = bool(descs[1].get("openable_joint_ids"))
            if pred == "open":
                row["open_annotated_joints"] = len(descs[0].get("openable_joint_ids") or [])
                row["open_both_sides"] = descs[0].get("openable_both_sides")
                row["open_has_joint_meta"] = "joint" in (descs[0].get("meta_links") or [])
                row["open_n_openable_link_tags"] = descs[0].get("n_openable_link_tags")
            if pred == "nextto":
                thr = nextto_threshold(descs[0], descs[1])
                row["nextto_threshold_m_est"] = round(thr, 4) if thr is not None else ""
            if pred == "ontop":
                k1, k2 = kinematic_estimate(descs[0]), kinematic_estimate(descs[1])
                row["ontop_both_kinematic_est"] = bool(k1 and k2) if None not in (k1, k2) else ""
            rows.append(row)

    # bddl expands quantifiers by iterating sets, so leaf order depends on PYTHONHASHSEED. Sort rows (keeping the
    # task_data.json task order) so outputs are byte-identical across runs.
    task_order = {t["id"]: i for i, t in enumerate(tasks)}
    rows.sort(key=lambda r: (task_order[r["task_id"]], FOUR.index(r["predicate"]), r["atom"], r["polarity"]))

    os.makedirs(args.out_dir, exist_ok=True)
    cols = []
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    with open(os.path.join(args.out_dir, "goal_atoms_four_predicates.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow(r)

    # ------------------------------------------------------------------ summary
    covered_ids = sorted(t["task_id"] for t in task_summ if t["fully_covered_by_4"])
    summ = {
        "n_tasks": len(task_summ),
        "n_fully_covered_by_4": len(covered_ids),
        "fully_covered_task_ids": covered_ids,
        "wildcard_expansions": {t["task_id"]: t["wildcard_expansion"] for t in task_summ if t["wildcard_expansion"]},
    }

    def dist(values):
        values = [v for v in values if v not in (None, "")]
        if not values:
            return None
        return {
            "n": len(values),
            "min": round(min(values), 4),
            "p25": round(statistics.quantiles(values, n=4)[0], 4) if len(values) > 1 else round(values[0], 4),
            "median": round(statistics.median(values), 4),
            "p75": round(statistics.quantiles(values, n=4)[2], 4) if len(values) > 1 else round(values[0], 4),
            "max": round(max(values), 4),
        }

    for scope_name, sel in (("all_100_tasks", lambda r: True), ("fully_covered_tasks", lambda r: r["fully_covered_by_4"])):
        s = {}
        for pred in FOUR:
            rs = [r for r in rows if r["predicate"] == pred and sel(r)]
            e = {
                "grounded_atoms": len(rs),
                "positive": sum(r["polarity"] == "+" for r in rs),
                "negative": sum(r["polarity"] == "-" for r in rs),
                "tasks": len({r["task_id"] for r in rs}),
                "unbound_or_missing_objects": sum(
                    any(r.get(f"arg{k}_name") in (None, "") for k in (1, 2) if f"arg{k}_inst" in r) for r in rs
                ),
                "arg1_categories": collections.Counter(r["arg1_category"] for r in rs).most_common(),
            }
            if pred in ("inside", "ontop", "nextto"):
                e["arg2_categories"] = collections.Counter(r.get("arg2_category") for r in rs).most_common()
            if pred == "inside":
                e["container_volume_by_atom"] = dict(collections.Counter(r["container_volume"] for r in rs))
                distinct = {(r["arg2_category"], r["arg2_model"]): r for r in rs}
                e["container_volume_by_distinct_model"] = dict(
                    collections.Counter(r["container_volume"] for r in distinct.values())
                )
                e["containers_without_volume"] = sorted(
                    {f"{r['arg2_category']}-{r['arg2_model']}" for r in rs if r["container_volume"] == "none"}
                )
                e["openfillable_containers"] = sorted(
                    {f"{r['arg2_category']}-{r['arg2_model']}" for r in rs if "openfillable" in r["container_volume"]}
                )
                e["atoms_with_articulated_container"] = sum(bool(r["container_has_joint_meta"]) for r in rs)
                # containers that are also targets of a (not (open X)) goal in the same task -> contents hidden at goal
                closed_targets = {
                    (r2["task_id"], r2["arg1_inst"])
                    for r2 in rows
                    if r2["predicate"] == "open" and r2["polarity"] == "-" and sel(r2)
                }
                e["atoms_container_must_end_closed"] = sum((r["task_id"], r["arg2_inst"]) in closed_targets for r in rs)
                e["tasks_container_must_end_closed"] = sorted(
                    {r["task_id"] for r in rs if (r["task_id"], r["arg2_inst"]) in closed_targets}
                )
            if pred == "open":
                distinct = {(r["arg1_category"], r["arg1_model"]): r for r in rs}
                e["distinct_models"] = len(distinct)
                e["models_with_openable_joint_ids"] = sum(r["open_annotated_joints"] > 0 for r in distinct.values())
                e["models_without_annotation"] = sorted(
                    f"{c}-{m}" for (c, m), r in distinct.items() if r["open_annotated_joints"] == 0
                )
                e["models_both_sides"] = sorted(f"{c}-{m}" for (c, m), r in distinct.items() if r["open_both_sides"])
                e["annotated_joint_count_distribution"] = dict(
                    collections.Counter(r["open_annotated_joints"] for r in distinct.values())
                )
            if pred == "nextto":
                e["threshold_m_est"] = dist([r["nextto_threshold_m_est"] for r in rs])
            if pred == "ontop":
                e["atoms_both_kinematic_est"] = sum(r["ontop_both_kinematic_est"] is True for r in rs)
                e["atoms_target_kinematic_est"] = sum(r["arg2_kinematic_est"] is True for r in rs)
            s[pred] = e
        summ[scope_name] = s

    summ["provenance"] = {
        "git_commit": args.git_commit,
        "python": platform.python_version(),
        "script_sha256": sha256(os.path.abspath(__file__)),
        "task_data_sha256": sha256(task_data_path),
        "object_inventory_sha256": sha256(inventory_path),
        "n_templates": len(template_hashes),
        "templates_sha256_of_sorted_list": hashlib.sha256(
            json.dumps(sorted(template_hashes.items())).encode()
        ).hexdigest(),
        "assets_version": open(os.path.join(args.assets_root, "VERSION")).read().strip()
        if os.path.exists(os.path.join(args.assets_root, "VERSION"))
        else None,
    }
    with open(os.path.join(args.out_dir, "goal_object_summary.json"), "w") as f:
        json.dump(summ, f, indent=1, sort_keys=False)
    print(f"wrote {len(rows)} atom rows for {len(task_summ)} tasks; fully covered by 4 = {len(covered_ids)}")


if __name__ == "__main__":
    sys.exit(main())
