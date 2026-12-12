"""score_rollouts.py --head-callable for the so400m GC head (see README.md).
  --head-callable spatial_so400m/gc_head.py:score_pooled   thresholds = M2 pooled-OOF thresholds
  --head-callable spatial_so400m/gc_head.py:score_v2       thresholds = THRESHOLD_RULE_V2 on this config's LOTO OOF
Inputs rebuilt exactly as spatial_loto/splib.load_all: [build_inputs(feat), s_pos, s_neg] with counterpart_ext embeddings from
<feature dir>.ext_texts.pt (ext_texts.py)."""
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F

HERE = Path(__file__).resolve().parent
HEAD = HERE / "heads" / "so400m_GC_mlp64_do0.5_wd0.01_ep20_pool.pt"


def _fdir(feat):
    sel = feat["definition"]["selection"]
    tag = feat["data_sha256"][:16] + ("_all" if sel["include_not_visible"] else "_vis") + (f"_sub{sel['subset']}" if sel["subset"] else "")
    return Path(feat["config"]["feature_root"]) / tag


def gc_inputs(feat, ext):
    from train import build_inputs  # model/ is on sys.path (score_rollouts.py)

    assert list(ext["query_texts"]) == list(feat["query_texts"]), "ext_texts query order differs"
    a = build_inputs(feat)
    i = F.normalize(feat["img_emb"].float(), dim=-1)
    t = F.normalize(feat["txt_emb"].float(), dim=-1)[feat["query_index"]]
    c = F.normalize(ext["counterpart_ext_emb"].float(), dim=-1)[feat["query_index"]]
    s_pos = feat["logit_scale_exp"] * (i * t).sum(1) + feat["logit_bias"]
    s_neg = feat["logit_scale_exp"] * (i * c).sum(1) + feat["logit_bias"]
    e = torch.stack([s_pos, s_neg], 1)
    if not torch.isfinite(e).all():
        raise ValueError("non-finite zero-shot scalars (missing counterpart_ext template?)")
    return torch.cat([a, e], 1)


def _score(feat, df, key):
    from train import make_head, predict

    ck = torch.load(HEAD, map_location="cpu", weights_only=False)
    for k in ("model_id", "revision", "sha256"):
        if feat["encoder"][k] != ck["encoder"][k]:
            raise ValueError(f"feature encoder {k} differs from the head's training encoder")
    ext = torch.load(_fdir(feat).parent / f"{_fdir(feat).name}.ext_texts.pt", map_location="cpu", weights_only=False)
    x = gc_inputs(feat, ext)
    assert x.shape[1] == ck["d_in"], (x.shape, ck["d_in"])
    cfg = ck["config"]
    model = make_head("linear" if cfg["head"] == "linear" else "mlp", x.shape[1], {"hidden": cfg["hidden"], "dropout": cfg["dropout"]})
    model.load_state_dict(ck["state_dict"])
    return predict(model, x, "cpu").numpy().astype(float), dict(ck[key])


def score_pooled(feat, df):
    return _score(feat, df, "thresholds_logit")


def score_v2(feat, df):
    return _score(feat, df, "thresholds_logit_v2")
