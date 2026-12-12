#!/bin/bash
# CPU end-to-end verification of the spatial extraction on the dev node (no GPU, no Slurm). Runs exactly
# spatial_pipeline.sh with DEVICE=cpu SUBSET=40 (stratified over split x label) -- the path spatial.sbatch runs.
#   B_<ds>   base encoder on open_hard, inside_v2, toggled_v1: smoke -> extract -> DONE
#   S_<ds>   so400m on the same three subsets
#   P        parity: base `global` vs the v1/v2 GPU features (model/features/<sha16>/features.pt) for the same
#            sample_ids; load_spatial + concat_inputs + train.zero_shot on every dir; feature-dir names
#   R        resume: copy a dir to an archive, zero one chunk's rows in the memmaps and move its marker away, re-run
#            -> only that chunk is recomputed; compare against the archive
#   N        re-run on a complete dir -> no-op
#   M        so400m memory probe at the GPU batch (32) on CPU (peak RSS)
# Log: CPU_VERIFY.log (stdout of this script).
set -euo pipefail
S=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/spatial
M=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model
STAMP=$(date +%Y%m%d-%H%M%S)
R=${R:-$S/runs/cpu_verify_$STAMP}
mkdir -p "$R"
unset APPTAINER_BIND SINGULARITY_BIND   # as spatial.sbatch
export DEVICE=cpu THREADS=12 SUBSET=40
banner() { echo; echo "================ $* ($(date '+%F %T')) ================"; }
STAGES=" ${STAGES:-B S P R N M} "
want() { [[ $STAGES == *" $1 "* ]]; }
echo "host $(hostname) cpu$(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2) avx2_flags=$(grep -c avx2 /proc/cpuinfo) R=$R"

# Some KOA CPU nodes lack AVX2 and a run can die with 'Illegal instruction'; retry such a stage once.
pipeline() {  # $1 run name, $2 encoder, $3 dataset
    local out=$R/$1
    if ! RUN_DIR=$out bash "$S/spatial_pipeline.sh" "$2" "$3" > "$R/$1.stdout" 2>&1; then
        if grep -q "Illegal instruction" "$R/$1.stdout"; then
            echo "RETRY $1 after Illegal instruction"; mv "$out" "${out}_illegal_instruction"
            RUN_DIR=$out bash "$S/spatial_pipeline.sh" "$2" "$3" > "$R/$1.retry.stdout" 2>&1 || { tail -30 "$R/$1.retry.stdout"; return 1; }
        else
            tail -30 "$R/$1.stdout"; return 1
        fi
    fi
    grep -E "SMOKE PASSED|memory probe|rows=|chunk [0-9]+ saved|spatial embedding done|saved /|nothing to do|DONE|FEATURE_DIR" \
        "$R/$1.stdout" | cut -c1-600
}

for ds in open_hard inside_v2 toggled_v1; do
    want B && { banner "B_$ds: base, $ds, SUBSET=40"; pipeline "B_$ds" base "$ds"; }
done
for ds in open_hard inside_v2 toggled_v1; do
    want S && { banner "S_$ds: so400m, $ds, SUBSET=40"; pipeline "S_$ds" so400m "$ds"; }
done

source "$M/../encoder/env.sh"
pyrun() { apptainer exec --home "$R" --bind "/mnt/lustre/koa/scratch/lmoroz:/mnt/lustre/koa/scratch/lmoroz:ro" \
          --bind "$S/features:$S/features:rw" --bind "$R:$R:rw" "${ENCODER_APPTAINER_ARGS[@]}" \
          --env OMP_NUM_THREADS=12 --pwd "$S" "$ENCODER_SIF" "$ENCODER_PYTHON" -Bu "$@"; }

if want P; then banner "P: parity vs v1/v2 GPU features, loader, zero-shot, dir names"
pyrun - "$S" "$M" <<'EOF'
import sys, numpy as np, torch
S, M = sys.argv[1], sys.argv[2]
sys.path.insert(0, S); sys.path.insert(0, M)
from pathlib import Path
from load_spatial import load_spatial, align_to, concat_inputs
from common import load_samples
from train import zero_shot
V1 = {"9fef69e4b599e892": "open_hard", "c35f132610185082": "inside_v2", "6ef453ca33781003": "toggled_v1"}
for fd in sorted(Path(S, "features").glob("*_sub40")):
    feat = load_spatial(fd, verify=True)
    sha16 = fd.name.split("_")[1]
    n = len(feat["sample_id"]); g2, g4 = feat["grid2x2"], feat["grid4x4"]
    df = load_samples(Path(M).parent / "train_sets" / V1[sha16] / "samples.parquet")
    sub = df[df.sample_id.isin(feat["sample_id"])]
    rows = align_to(feat, sub)
    X2 = concat_inputs(feat, rows, "grid2x2"); X4 = concat_inputs(feat, rows, "grid4x4")
    pair, sig = zero_shot(feat)
    glob = np.load(fd / "global.npy", mmap_mode="r")
    print(f"{fd.name}: n={n} img_emb={tuple(feat['img_emb'].shape)} grid2x2={g2.shape} {g2.dtype} grid4x4={g4.shape} "
          f"concat2={tuple(X2.shape)} concat4={tuple(X4.shape)} sha256 verified; global.npy==img_emb "
          f"{np.array_equal(np.asarray(glob), feat['img_emb'].numpy())}; table order kept "
          f"{list(feat['sample_id']) == df[df.sample_id.isin(feat['sample_id'])].sample_id.tolist()}; "
          f"labels {dict(zip(*np.unique(feat['label'].numpy(), return_counts=True)))}; "
          f"zero-shot pair finite {int(np.isfinite(pair).sum())}/{n}, sigmoid finite {int(np.isfinite(sig).sum())}/{n}")
    print(f"   queries {feat['query_texts']}\n   counterpart(v1) {feat['counterpart_texts']}\n   counterpart_ext {feat['counterpart_ext_texts']}")
    print(f"   absmax {feat['absmax_this_invocation']}")
    if fd.name.startswith("siglip-base"):
        v1p = Path(M, "features", sha16, "features.pt")
        if not Path(M, "features", sha16, "DONE.json").exists():
            print(f"   parity: v1/v2 GPU features {v1p.parent.name} not complete -- skipped"); continue
        v1 = torch.load(v1p, map_location="cpu", weights_only=False)
        pos = {s: i for i, s in enumerate(v1["sample_id"])}
        a = feat["img_emb"]; b = v1["img_emb"][[pos[s] for s in feat["sample_id"]]]
        cos = torch.nn.functional.cosine_similarity(a, b, dim=1)
        print(f"   parity vs v1/v2 GPU fp32 {v1p.parent.name}: max|diff| {(a - b).abs().max():.3e} "
              f"(max|x| {b.abs().max():.2f}), min cosine {cos.min():.7f}; txt_emb max|diff| "
              f"{(feat['txt_emb'] - v1['txt_emb']).abs().max():.3e} (same queries {feat['query_texts'] == v1['query_texts']})")
EOF
fi

if want R; then banner "R: resume test on siglip-base-p16-384_9fef69e4b599e892_sub40"
FD=$S/features/siglip-base-p16-384_9fef69e4b599e892_sub40
ARCH=$R/R_resume_archive
cp -a "$FD" "$ARCH"
mkdir -p "$R/R_moved"
mv "$FD/DONE.json" "$FD/features.pt" "$FD/features.json" "$FD/chunks/chunk_0001.json" "$R/R_moved/"
pyrun - "$FD" "$ARCH" <<'EOF'
import json, sys, numpy as np
fd, arch = sys.argv[1], sys.argv[2]
mk = json.load(open(f"{arch}/chunks/chunk_0001.json"))
for name in ("global", "grid2x2", "grid4x4"):
    m = np.lib.format.open_memmap(f"{fd}/{name}.npy", mode="r+")
    m[mk["first_row"]] = 0; m[mk["last_row"]] = 0  # poison two rows of chunk 1 (resume must rewrite them)
    m.flush(); del m
print("poisoned rows", mk["first_row"], mk["last_row"], "of chunk 1 (n_rows", mk["n_rows"], ")")
EOF
pipeline R_resume base open_hard
grep -E "todo=|chunk [0-9]+ saved" "$R/R_resume.stdout"
pyrun - "$FD" "$ARCH" <<'EOF'
import sys, numpy as np, torch
fd, arch = sys.argv[1], sys.argv[2]
for name in ("global", "grid2x2", "grid4x4"):
    a = np.load(f"{arch}/{name}.npy"); b = np.load(f"{fd}/{name}.npy")
    print(f"resume check {name}: max|diff| vs original {np.abs(a.astype(np.float32) - b.astype(np.float32)).max():.3e}; bitwise {np.array_equal(a, b)}")
fa = torch.load(f"{arch}/features.pt", weights_only=False); fb = torch.load(f"{fd}/features.pt", weights_only=False)
print(f"resume check features.pt: same sample_id {fa['sample_id'] == fb['sample_id']}; txt_emb equal {torch.equal(fa['txt_emb'], fb['txt_emb'])}; resumed flag {fb['resumed_from_existing_chunks']}")
EOF
fi

if want N; then banner "N: re-run on a complete dir (expect no-op)"
RUN_DIR=$R/N_noop bash "$S/spatial_pipeline.sh" base toggled_v1 2>&1 | grep -E "nothing to do|FEATURE_DIR"
fi

if want M; then banner "M: so400m memory probe at batch 32 on CPU (smoke only)"
pyrun "$S/spatial_smoke.py" --samples "$M/../train_sets/toggled_v1/samples.parquet" \
    --encoder-json "$S/encoders/so400m/ENCODER.json" --out "$R/M_so400m_probe32" --device cpu --batch-size 32 \
    2>&1 | grep -E "memory probe|SMOKE" | cut -c1-300
fi
banner "SUMMARY"
echo "CPU_VERIFY_OK $R"
