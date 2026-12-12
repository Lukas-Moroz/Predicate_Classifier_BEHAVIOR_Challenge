"""CPU check: extract_features_jpeg.crop_pixel_values + so400m get_image_features reproduce the cached so400m SPATIAL pooled
embedding (experiments/spatial/features/siglip-so400m-p14-384_6ef453ca33781003, toggled_v1, mp4 path) for a few rows;
also the cosine after re-saving the same frame as JPEG q90 (rollout frame format)."""
import io
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

HERE = Path(__file__).resolve().parent
RE = HERE.parent
V2 = RE.parent
sys.path.insert(0, str(RE)); sys.path.insert(0, str(V2 / "model"))
import common as mc  # noqa: E402
from extract_features_jpeg import crop_pixel_values  # noqa: E402

SP = V2 / "model/experiments/spatial"
ENC = SP / "encoders/so400m/ENCODER.json"
FD = SP / "features/siglip-so400m-p14-384_6ef453ca33781003"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3
torch.set_num_threads(4)
feat = torch.load(FD / "features.pt", map_location="cpu", weights_only=False)
df = mc.load_samples(V2 / "train_sets/toggled_v1/samples.parquet").set_index("sample_id").loc[feat["sample_id"]].reset_index()
sel = df[df.crop_source == "sim_projected"].sample(N, random_state=1)
model, proc, tok, ident = mc.load_encoder(ENC, False, "cpu")
assert ident["model_id"] == "google/siglip-so400m-patch14-384", ident["model_id"]
res = []
for r in sel.itertuples():
    (idx, rgb), = list(mc.decode_frames(r.video_path, [int(r.decode_frame)]))
    box = (r.crop_x0, r.crop_y0, r.crop_x1, r.crop_y1)
    with torch.no_grad():
        e = model.get_image_features(pixel_values=crop_pixel_values(rgb, box, proc)[None]).float()[0]
        po = model.vision_model(pixel_values=crop_pixel_values(rgb, box, proc)[None]).pooler_output.float()[0]
    ref = feat["img_emb"][int(np.flatnonzero(df.sample_id.to_numpy() == r.sample_id)[0])].float()
    buf = io.BytesIO(); Image.fromarray(rgb).save(buf, "JPEG", quality=90); rgbj = np.asarray(Image.open(buf).convert("RGB"))
    with torch.no_grad():
        ej = model.get_image_features(pixel_values=crop_pixel_values(rgbj, box, proc)[None]).float()[0]
    cos = lambda a, b: float(torch.nn.functional.cosine_similarity(a, b, dim=0))  # noqa: E731
    res.append((float((e - ref).abs().max()), cos(e, ref), cos(ej, ref), float((e - po).abs().max())))
    print(r.sample_id, "max|diff| vs cached %.3e  cos %.7f  cos(jpeg q90) %.5f  |get_image_features - pooler_output| %.1e" % res[-1],
          flush=True)
print("PARITY max abs diff %.3e, min cos %.7f, min jpeg cos %.5f" % (max(x[0] for x in res), min(x[1] for x in res),
                                                                    min(x[2] for x in res)))
