"""Question-row builder (PROTOCOL.md). Reads the three truth-labelled sets + their cached image features (read-only),
writes data/ with: rows.parquet (one line per pool crop), qrows.parquet (one line per (crop, question)),
texts.json + text_emb.pt (new SigLIP text embeddings, CPU), manifest.json.

No image is decoded or encoded. Held-out tasks and test_episode rows are dropped at load time and never written.
Run inside the encoder SIF:  bash run.sh build
"""
import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL_DIR = HERE.parents[1]
sys.path.insert(0, str(MODEL_DIR))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

V2 = MODEL_DIR.parent
FEAT = MODEL_DIR / "features"
SOURCES = {  # truth set -> (features dir, pre-truth table the features were extracted from)
    "open": (V2 / "train_sets/open_v2_truth", FEAT / "868c803f10b2c2c1", V2 / "train_sets/open_v2"),
    "inside": (V2 / "train_sets/inside_v2_truth", FEAT / "c35f132610185082", V2 / "train_sets/inside_v2"),
    "toggled_on": (V2 / "train_sets/toggled_v1", FEAT / "6ef453ca33781003", V2 / "train_sets/toggled_v1"),
}
PARSE = {"open": r"^the (?P<X>.+) is open$", "inside": r"^the (?P<A>.+) is inside the (?P<B>.+)$",
         "toggled_on": r"^the (?P<X>.+) is turned on$"}
ORIG = {"open": "the {X} is open", "inside": "the {A} is inside the {B}", "toggled_on": "the {X} is turned on"}
PARA = {"open": ["the {X} is currently open", "the {X} has been opened", "the {X} is not closed"],
        "inside": ["the {A} is in the {B}", "the {A} is contained in the {B}", "the {A} is within the {B}"],
        "toggled_on": ["the {X} is on", "the {X} is switched on", "the {X} is powered on"]}
COMP = {"open": ["the {X} is closed", "the {X} is shut", "the {X} is not open"],
        "inside": ["the {A} is not inside the {B}", "the {A} is outside the {B}", "the {A} is not in the {B}"],
        "toggled_on": ["the {X} is turned off", "the {X} is off", "the {X} is not turned on"]}
SUBJ = {"open": "{X}", "inside": "{A}", "toggled_on": "{X}"}
VIS_TEXT = "the {S} is visible"
VIS_VARIANT = {"inside": "the {A} is visible inside the {B}"}
DEGREE_OPEN = [("Q2a", 0.25, "the {X} is at least 25 percent open"), ("Q2b", 0.50, "the {X} is at least 50 percent open"),
               ("Q2c", 0.75, "the {X} is at least 75 percent open")]
DEPTH_INSIDE = [("Q2d", 0.02, "the {A} is at least 2 cm inside the {B}"), ("Q2e", 0.05, "the {A} is at least 5 cm inside the {B}")]
OCC_TEXT = "the {X} is occluded by something"
INCROP_TEXT = "most of the {S} is in the image"
MAX_TXT_DIFF = 1e-4


def log(*a):
    print(time.strftime("[%F %T]"), *a, flush=True)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


def has(flags, name):
    return flags.map(lambda f: name in f.split(",")).to_numpy()


def load_source(pred, truth_dir, feat_dir, pre_dir):
    import torch

    s = pd.read_parquet(truth_dir / "samples.parquet")
    ex = pd.read_parquet(truth_dir / "samples_extra.parquet")
    pre = pd.read_parquet(pre_dir / "samples.parquet")
    feat = torch.load(feat_dir / "features.pt", map_location="cpu", weights_only=False)
    fid = pd.Series(feat["sample_id"])
    assert not fid.duplicated().any() and set(fid) == set(s.sample_id) and len(fid) == len(s), "feature/table id mismatch"
    # crops of the truth table must be the crops the features were extracted from
    m = s.merge(pre, on="sample_id", suffixes=("", "_pre"), validate="one_to_one")
    for c in ("crop_x0", "crop_y0", "crop_x1", "crop_y1", "query_text", "split", "task_id", "episode_id", "frame", "args", "video_path"):
        assert (m[c] == m[c + "_pre"]).all(), f"{pred}: {c} differs from the table the features came from"
    assert (s.predicate == pred).all()
    assert (s.label >= 0).all(), f"{pred}: truth set has -1 labels"
    keep = ["sample_id"] + [c for c in ("role", "open_frac", "in_frac", "frac_near_any", "cavity_margin_m", "label_geometry", "visible") if c in ex.columns]
    s = s.merge(ex[keep], on="sample_id", how="left", validate="one_to_one")
    if "role" not in s.columns:
        assert s.groupby("task_id").args.nunique().max() == 1
        s["role"] = "target"
    s["flags"] = s["flags"].str.replace("|", ",", regex=False)
    s["feat_row"] = pd.Series(np.arange(len(fid)), index=fid).loc[s.sample_id].to_numpy()
    s["pred"] = pred
    held = sorted(int(t) for t in s.loc[s.split == "test_heldout_task", "task_id"].unique())
    n_before = len(s)
    s = s[s.split.isin(["train", "val"]) & ~s.task_id.isin(held)].reset_index(drop=True)   # held-out / test_episode dropped
    info = {"truth_set": str(truth_dir), "truth_samples_sha256": sha(truth_dir / "samples.parquet"),
            "extra_sha256": sha(truth_dir / "samples_extra.parquet"), "features": str(feat_dir / "features.pt"),
            "features_data_sha256": feat["data_sha256"], "heldout_tasks_dropped": held, "rows_total": n_before,
            "rows_pool": len(s), "encoder": {k: feat["encoder"].get(k) for k in ("model_id", "revision")} if "encoder" in feat else None,
            "cached_query_texts": feat["query_texts"], "cached_txt_emb": feat["txt_emb"]}
    return s, info


def nouns(s, pred):
    ex = s.query_text.str.extract(PARSE[pred])
    assert ex.notna().all().all(), f"{pred}: query_text does not match {PARSE[pred]}"
    for c in ex.columns:
        s[c] = ex[c]
    return s


def fill(t, row):
    return t.format(S=row.get("S"), **{k: row[k] for k in ("X", "A", "B") if k in row and isinstance(row[k], str)})


def build_rows(s, pred, gid):
    """Return list of DataFrames (row, text, group, label, train_ok) for one source (rows indexed by s.index)."""
    out = []
    flags = s["flags"]
    near_occ, not_vis, clipped = has(flags, "near_occluder"), has(flags, "not_visible"), has(flags, "crop_clipped")
    y0 = s.label.to_numpy().astype(np.int8)
    usable = ~near_occ & ~not_vis
    subj_col = "A" if pred == "inside" else "X"
    s["S"] = s[subj_col]

    def add(qtype, template, label, mask, train_ok):
        texts = [fill(template, r) for r in s.loc[mask, [c for c in ("X", "A", "B", "S") if c in s.columns]].to_dict("records")]
        out.append(pd.DataFrame({"row": np.flatnonzero(mask).astype(np.int32), "text": texts, "qtype": qtype, "pred": pred,
                                 "label": label[mask].astype(np.int8), "train_ok": train_ok[mask]}))

    allm = np.ones(len(s), bool)
    add("Q0", ORIG[pred], y0, allm, usable)      # original; rows for ALL pool crops, train/score filter as v3_joint (usable)
    for i, t in enumerate(PARA[pred]):
        add(f"Q5p{i}", t, y0, allm, usable)
    for i, t in enumerate(COMP[pred]):
        add(f"Q5c{i}", t, 1 - y0, allm, usable)
    if pred == "inside":
        vis = ~not_vis
        assert (s["visible"].to_numpy() == vis).all(), "sidecar visible != not_visible flag"
        add("Q1", VIS_TEXT.replace("{S}", "{A}"), vis.astype(np.int8), allm, allm)
        add("Q1v", VIS_VARIANT["inside"], vis.astype(np.int8), allm, allm)
        assert s.cavity_margin_m.notna().all() and ((s.cavity_margin_m > 0).astype(int) == s.label_geometry).all()
        assert (s.label_geometry == y0).all(), "inside truth label != label_geometry"
        for q, th, t in DEPTH_INSIDE:
            add(q, t, (s.cavity_margin_m.to_numpy() >= th).astype(np.int8), allm, usable)
    elif pred == "open":
        vis = ~near_occ
        assert ((s.frac_near_any > 0.5).to_numpy() == near_occ).all(), "near_occluder != frac_near_any>0.5"
        assert ((s.in_frac < 0.6).to_numpy() == clipped).all(), "crop_clipped != in_frac<0.6"
        add("Q1", VIS_TEXT.replace("{S}", "{X}"), vis.astype(np.int8), allm, allm)
        add("Q3", OCC_TEXT, near_occ.astype(np.int8), allm, allm)
        nn = s.open_frac.notna().to_numpy()
        assert nn.all(), f"open_frac missing on {int((~nn).sum())} rows"
        for q, th, t in DEGREE_OPEN:
            add(q, t, (s.open_frac.to_numpy() >= th).astype(np.int8), allm, usable)
    if pred in ("open", "toggled_on"):
        add("Q4", INCROP_TEXT, (~clipped).astype(np.int8), allm, allm)
    q = pd.concat(out, ignore_index=True)
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "data"))
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args()
    import torch

    from common import encode_texts, load_encoder

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows, qs, meta = [], [], {"sources": {}, "protocol": str(HERE / "PROTOCOL.md")}
    offset = 0
    cached_checks = {}
    for pred, (truth_dir, feat_dir, pre_dir) in SOURCES.items():
        s, info = load_source(pred, truth_dir, feat_dir, pre_dir)
        s = nouns(s, pred)
        q = build_rows(s, pred, None)
        q["row"] = q["row"] + offset
        s["row"] = np.arange(len(s)) + offset
        s["src"] = pred
        s["usable"] = ~has(s["flags"], "near_occluder") & ~has(s["flags"], "not_visible")
        rows.append(s)
        qs.append(q)
        cached_checks[pred] = (info.pop("cached_query_texts"), info.pop("cached_txt_emb"))
        meta["sources"][pred] = info
        log(f"{pred}: pool rows {len(s)}, question rows {len(q)}; per qtype {q.groupby('qtype').size().to_dict()}")
        offset += len(s)
    R = pd.concat(rows, ignore_index=True)
    Q = pd.concat(qs, ignore_index=True)
    texts = sorted(Q.text.unique())
    tid = {t: i for i, t in enumerate(texts)}
    Q["tid"] = Q.text.map(tid).astype(np.int32)
    Q["group"] = Q.qtype + "|" + Q.pred
    Q = Q.drop(columns=["text"])
    log(f"{len(R)} pool crops, {len(Q)} question rows, {len(texts)} distinct texts")
    # text embeddings: same pinned encoder, same function as extraction
    model, _, tok, ident = load_encoder(device=a.device)
    emb = encode_texts(model, tok, texts, a.device)
    worst = {}
    for pred, (cq, ce) in cached_checks.items():
        mine = encode_texts(model, tok, list(cq), a.device)
        worst[pred] = float((mine - ce).abs().max())
        log(f"cached-vs-recomputed original text embedding, {pred}: max abs diff {worst[pred]:.2e}")
        assert worst[pred] < MAX_TXT_DIFF, f"text embedding mismatch for {pred}"
    keep = [c for c in ("row", "sample_id", "src", "feat_row", "task_id", "task_name", "episode_id", "args", "frame", "split",
                        "role", "label", "flags", "t_seconds", "phase_name", "usable", "query_text", "open_frac",
                        "cavity_margin_m", "label_geometry") if c in R.columns]
    R[keep].to_parquet(out / "rows.parquet", index=False)
    Q.to_parquet(out / "qrows.parquet", index=False)
    (out / "texts.json").write_text(json.dumps(texts, indent=0))
    torch.save({"texts": texts, "emb": emb, "encoder": {k: ident.get(k) for k in ("model_id", "revision")}}, out / "text_emb.pt")
    lab = Q.groupby(["group"]).label.agg(["size", "sum"]).rename(columns={"sum": "pos"})
    meta.update({"n_rows": len(R), "n_qrows": len(Q), "n_texts": len(texts), "text_check_max_abs_diff": worst,
                 "label_counts_by_group": lab.to_dict("index"),
                 "outputs_sha256": {f: sha(out / f) for f in ("rows.parquet", "qrows.parquet", "texts.json", "text_emb.pt")},
                 "built": time.strftime("%FT%T")})
    (out / "manifest.json").write_text(json.dumps(meta, indent=1, default=str))
    print(lab.to_string())


if __name__ == "__main__":
    main()
