#!/bin/bash
# Detector variant (no simulator poses in crops or frame choice) for sorting_vegetables + collecting_childrens_toys, as
# one ece605 job: per task (in parallel, one GPU each) build_det_frames -> OWLv2 (run_detector_bok.sh) -> select at the
# PRIMARY tau 0.01 + SECONDARY sweep 0.1/0.2/0.3 (detsweep) -> GPU features for so400m and base. Same scripts as the
# earlier detector runs (det_frames_20261207, det_frames_b2_20261207, det_frames_toysnew_20261208). Scoring is done in
# the final pipeline. usage: sbatch det_chain_ece605.sbatch
#SBATCH --account=ece605
#SBATCH --partition=ece605
#SBATCH --gres=gpu:NV-RTX-A4000:2
#SBATCH --cpus-per-task=32
#SBATCH --mem=180G
#SBATCH --time=22:00:00
#SBATCH --job-name=bok_detchain
set -uo pipefail
S=/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/bestofk/score
echo "[$(date -u '+%F %T')] det chain host=$(hostname) job=$SLURM_JOB_ID"
one() {  # $1 = short name, $2 = ONLY substring, $3 = GPU index
  local N=det_frames_$1_20261209 L=$S/logs/detchain_${SLURM_JOB_ID}_$1.log
  {
    [ -e $S/tables/$N ] || TABLE=$N ONLY="$2" bash $S/build_det_frames.sbatch || return 1
    CUDA_VISIBLE_DEVICES=$3 RUN_DIR=$S/logs/runs/detect_${SLURM_JOB_ID}_$1 DEVICE=cuda TABLE=$S/tables/$N \
      bash $S/run_detector_bok.sh || return 1
    SRC=tables/detector_$N OUT=tables/detsel_$1_20261209 bash $S/detsel.sbatch || return 1
    NAME=$N TAUS="0.1 0.2 0.3" bash $S/detsweep.sbatch || return 1
    for t in "" _tau0.1 _tau0.2 _tau0.3; do for e in so400m base; do
      CUDA_VISIBLE_DEVICES=$3 ENC=$e DEVICE=cuda TABLE=tables/detsel_$1_20261209$t bash $S/extract.sbatch || return 1
    done; done
    echo "[$(date -u '+%F %T')] $1 chain done"
  } > $L 2>&1
}
one sorting "sorting_vegetables_att" 0 & p1=$!
one collecting "collecting_childrens_toys_att" 1 & p2=$!
wait $p1; r1=$?; wait $p2; r2=$?
echo "[$(date -u '+%F %T')] sorting rc=$r1 collecting rc=$r2"
exit $(( r1 || r2 ))
