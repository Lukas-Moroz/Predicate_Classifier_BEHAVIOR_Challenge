"""Write encoders/so400m/ENCODER.json (same schema as verifier_v2/encoder/ENCODER.json, consumed by
model/common.load_encoder, which re-verifies every sha256 before loading). Adapted copy of
verifier_v2/encoder/make_encoder_json.py. Usage (host python3): python3 -I make_encoder_json_so400m.py
"""
import hashlib
import json
import os

ENC = os.path.dirname(os.path.abspath(__file__))
SPATIAL = os.path.dirname(ENC)
MODEL_ID = "google/siglip-so400m-patch14-384"
REVISION = "9fdffc58afc957d1a03a25b10dba0329ab15c2a3"
HF_CACHE = os.path.join(SPATIAL, "hf_cache")
SNAPSHOT = os.path.join(HF_CACHE, "hub", "models--google--siglip-so400m-patch14-384", "snapshots", REVISION)
DEPS = "/mnt/lustre/koa/scratch/lmoroz/og/pi05/openpi-comet-b1k/.venv/lib/python3.11/site-packages"
OVERLAY = "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/encoder/overlay_site"
# Upstream LFS sha256 (HfApi.model_info(files_metadata=True), see DOWNLOAD_so400m.log).
REMOTE_LFS = {
    "model.safetensors": "ea2abad2b7f8a9c1aa5e49a244d5d57ffa71c56f720c94bc5d240ef4d6e1d94a",
    "spiece.model": "1e5036bed065526c3c212dfbe288752391797c4bb1a284aa18c9a0b23fcaf8ec",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


hashes, sizes = {}, {}
for name in sorted(os.listdir(SNAPSHOT)):
    p = os.path.join(SNAPSHOT, name)
    hashes[name] = sha256(p)
    sizes[name] = os.path.getsize(p)
for name, want in REMOTE_LFS.items():
    assert hashes[name] == want, (name, hashes[name], want)

result = None
with open(os.path.join(ENC, "LOAD_CHECK_so400m.log")) as f:
    for line in f:
        if line.startswith("RESULT_JSON "):
            result = json.loads(line[len("RESULT_JSON "):])
ok = bool(result and result.get("ok") and result.get("finite"))
overlay = []
for pkg, ver in (("transformers", "4.53.2"), ("huggingface_hub", "0.34.4"), ("tokenizers", "0.21.1"), ("sentencepiece", "0.2.0")):
    src, dist = os.path.join(DEPS, pkg), os.path.join(DEPS, f"{pkg}-{ver}.dist-info")
    assert os.path.isdir(src) and os.path.isdir(dist), (src, dist)
    overlay.append({"package": pkg, "version": ver, "host_path": src, "dist_info": dist,
                    "container_path": f"/siglip-deps/{pkg}", "overlay_link": os.path.join(OVERLAY, pkg)})
doc = {
    "model_id": MODEL_ID, "revision": REVISION, "snapshot_path": SNAPSHOT, "hf_cache_root": HF_CACHE,
    "hf_hub_cache": os.path.join(HF_CACHE, "hub"), "sha256": hashes, "file_sizes": sizes,
    "upstream_lfs_sha256_matched": sorted(REMOTE_LFS),
    "image_size": result["image_size"] if result else 384,
    "embed_dim": result["embed_dim"] if result else None,
    "text_max_length": result.get("text_max_length") if result else None,
    "text_padding": "max_length (64); SigLIP was trained this way",
    "overlay_packages": overlay,
    "container": {"sif": "/mnt/lustre/koa/scratch/lmoroz/og/behavior.sif",
                  "python": "/opt/conda/envs/behavior/bin/python",
                  "env_sh": "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/encoder/env.sh",
                  "env_overlay": os.path.join(ENC, "env_so400m.sh")},
    "offline_load_verified": ok,
    "load_check": result,
}
os.makedirs(os.path.join(ENC, "so400m"), exist_ok=True)
with open(os.path.join(ENC, "so400m", "ENCODER.json"), "w") as f:
    json.dump(doc, f, indent=2, sort_keys=False)
    f.write("\n")
print(json.dumps({k: doc[k] for k in ("revision", "snapshot_path", "embed_dim", "offline_load_verified")}, indent=1))
print(json.dumps(hashes, indent=1))
