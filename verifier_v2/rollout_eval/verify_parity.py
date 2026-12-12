"""CPU check that extract_features_jpeg's preprocessing+encoder reproduce the cached TRAINING features (mp4 path) for rows
of train_sets/toggled_v1: decode the mp4 frame with model/common.decode_frames, crop+embed via crop_pixel_values -> compare to
features/6ef453ca33781003/features.pt img_emb. Also: the same frame re-saved as JPEG q90 (what rollouts store) -> cosine."""
import sys, io
from pathlib import Path
import numpy as np, pandas as pd, torch
from PIL import Image
HERE = Path(__file__).resolve().parent; V2 = HERE.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(V2 / "model"))
import common as mc
from extract_features_jpeg import crop_pixel_values
torch.set_num_threads(4)
feat = torch.load(V2 / "model/features/6ef453ca33781003/features.pt", map_location="cpu", weights_only=False)
df = mc.load_samples(V2 / "train_sets/toggled_v1/samples.parquet").set_index("sample_id").loc[feat["sample_id"]].reset_index()
sel = df[(df.crop_source == "sim_projected")].sample(5, random_state=1)
model, proc, tok, ident = mc.load_encoder(None, False, "cpu")
res = []
for r in sel.itertuples():
    (idx, rgb), = list(mc.decode_frames(r.video_path, [int(r.decode_frame)]))
    box = (r.crop_x0, r.crop_y0, r.crop_x1, r.crop_y1)
    pv = crop_pixel_values(rgb, box, proc)[None]
    with torch.no_grad():
        e = model.get_image_features(pixel_values=pv).float()[0]
    ref = feat["img_emb"][df.index[df.sample_id == r.sample_id][0]]
    buf = io.BytesIO(); Image.fromarray(rgb).save(buf, "JPEG", quality=90); rgbj = np.asarray(Image.open(buf).convert("RGB"))
    with torch.no_grad():
        ej = model.get_image_features(pixel_values=crop_pixel_values(rgbj, box, proc)[None]).float()[0]
    cos = lambda a, b: float(torch.nn.functional.cosine_similarity(a, b, dim=0))
    res.append((float((e - ref).abs().max()), cos(e, ref), cos(ej, ref)))
    print(r.sample_id, "max|diff| vs cached %.3e  cos %.7f  cos(jpeg q90 of same frame) %.5f" % res[-1], flush=True)
print("MAX abs diff over rows: %.3e (cached features were extracted with the same code on possibly different hardware)" % max(x[0] for x in res))
