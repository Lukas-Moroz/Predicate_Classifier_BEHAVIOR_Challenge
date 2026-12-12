"""Q6 'held at/above the opening' rows (PROTOCOL.md Addendum 2). Writes data/q6_rows.parquet, q6_text_emb.pt, held_rows.parquet,
q6_manifest.json; existing data/ files are not touched. Run: bash run.sh build_q6"""
import hashlib, json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import numpy as np, pandas as pd, torch
V2 = HERE.parents[2]
HELD = V2 / "data_relational/held_replay/held_state.parquet"
HELD_SHA = "705fea459122524294cd03fdd76dedec65066c8c39b61beda615cb54c4048b5a"
TEXT = "the {A} is being held above or at the opening of the {B}"
MARGIN = 0.05
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    from common import encode_texts, load_encoder
    d = HERE / "data"
    assert sha(HELD) == HELD_SHA, "held_state.parquet changed"
    R = pd.read_parquet(d / "rows.parquet")
    base_texts = json.loads((d / "texts.json").read_text())
    I = R[R.src == "inside"].merge(pd.read_parquet(HELD), on="sample_id", how="left", validate="one_to_one")
    assert I.item_held.notna().all() and I.robot_in_row.all(), "held state missing/unknown on pool rows"
    assert (I.label_geometry == I.label).all() and ((I.cavity_margin_m > 0).astype(int) == I.label_geometry).all()
    label = (I.item_held.astype(bool) & (I.cavity_margin_m >= -MARGIN) & (I.cavity_margin_m <= 0) & (I.label_geometry == 0)).astype(np.int8)
    ex = I.query_text.str.extract(r"^the (?P<A>.+) is inside the (?P<B>.+)$")
    assert ex.notna().all().all()
    texts = [TEXT.format(A=a, B=b) for a, b in zip(ex.A, ex.B)]
    uniq = sorted(set(texts))
    model, _, tok, ident = load_encoder(device="cpu")
    emb = encode_texts(model, tok, uniq, "cpu")
    tid = np.array([len(base_texts) + uniq.index(t) for t in texts], np.int32)
    q = pd.DataFrame({"row": I.row.to_numpy().astype(np.int32), "qtype": "Q6", "pred": "inside", "label": label.to_numpy(),
                      "train_ok": I.usable.to_numpy(), "tid": tid, "group": "Q6|inside"})
    q.to_parquet(d / "q6_rows.parquet", index=False)
    torch.save({"texts": uniq, "emb": emb, "offset": len(base_texts)}, d / "q6_text_emb.pt")
    I[["row", "sample_id", "item_held", "container_held", "any_held"]].to_parquet(d / "held_rows.parquet", index=False)
    man = {"held_state": str(HELD), "held_sha256": HELD_SHA, "rule": "item_held & -0.05<=cavity_margin_m<=0 & label_geometry==0",
           "text": TEXT, "n_rows": len(q), "n_pos": int(label.sum()), "n_pos_usable": int((label.astype(bool) & I.usable).sum()),
           "pos_usable_by_task": {int(k): int(v) for k, v in I[label.astype(bool) & I.usable].groupby("task_id").size().items()},
           "texts": uniq, "outputs_sha256": {f: sha(d / f) for f in ("q6_rows.parquet", "q6_text_emb.pt", "held_rows.parquet")},
           "built": time.strftime("%FT%T")}
    (d / "q6_manifest.json").write_text(json.dumps(man, indent=1))
    print(json.dumps({k: man[k] for k in ("n_rows", "n_pos", "n_pos_usable", "pos_usable_by_task")}))


if __name__ == "__main__":
    main()
