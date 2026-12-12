"""Encode counterpart_ext texts (experiments/spatial/extract_spatial.counterpart_ext, imported) for every query of a
so400m rollout features.pt -> <features dir>/../<tag>.ext_texts.pt. CPU ok (text tower only, a few dozen texts).
  bash ../pyrun.sh spatial_so400m/ext_texts.py --features spatial_so400m/features/<tag>"""
import argparse
import sys
from pathlib import Path

import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
V2 = HERE.parent.parent
SP = V2 / "model/experiments/spatial"
sys.path.insert(0, str(V2 / "model")); sys.path.insert(0, str(SP))
import common as mc  # noqa: E402
from extract_spatial import counterpart_ext  # noqa: E402

ENC = SP / "encoders/so400m/ENCODER.json"


def out_path(fdir):
    fdir = Path(fdir)
    return fdir.parent / f"{fdir.name}.ext_texts.pt"


def main(a):
    o = out_path(a.features)
    if o.exists():
        print("exists, kept:", o); return
    feat = torch.load(Path(a.features) / "features.pt", map_location="cpu", weights_only=False)
    if feat["encoder"]["model_id"] != "google/siglip-so400m-patch14-384":
        raise SystemExit(f"features are not so400m: {feat['encoder']['model_id']}")
    tab = pd.read_parquet(feat["data_path"], columns=["query_text", "predicate"]).drop_duplicates("query_text")
    pred_of = tab.set_index("query_text").predicate
    queries = feat["query_texts"]
    texts = [counterpart_ext(q, pred_of[q]) for q in queries]
    torch.set_num_threads(a.threads)
    model, proc, tok, ident = mc.load_encoder(ENC, False, "cpu")
    for k in ("model_id", "revision", "sha256"):
        assert ident[k] == feat["encoder"][k], k
    emb = torch.full((len(queries), feat["txt_emb"].shape[1]), float("nan"))
    have = [i for i, t in enumerate(texts) if t is not None]
    if have:
        emb[torch.tensor(have)] = mc.encode_texts(model, tok, [texts[i] for i in have], "cpu").float()
    # parity: re-encoding the query texts must reproduce the stored txt_emb
    re = mc.encode_texts(model, tok, list(queries), "cpu").float()
    d = float((re - feat["txt_emb"].float()).abs().max())
    print(f"query re-encode max|diff| {d:.2e}; queries {len(queries)}; missing counterpart_ext: "
          f"{[q for q, t in zip(queries, texts) if t is None]}")
    assert d < 1e-3, d
    torch.save({"query_texts": list(queries), "counterpart_ext_texts": texts, "counterpart_ext_emb": emb,
                "encoder": {k: ident[k] for k in ("model_id", "revision", "sha256")}, "features": str(a.features),
                "query_reencode_maxdiff": d}, o)
    print("saved", o)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--features", required=True)
    ap.add_argument("--threads", type=int, default=4)
    main(ap.parse_args())
