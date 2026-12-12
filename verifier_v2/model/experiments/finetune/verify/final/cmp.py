import json, numpy as np
b = "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/experiments/finetune/verify/final/"
worst = 0.0
for e in range(4):
    x = np.load(b + f"runs_resumed/last4_lr3e-5/fold0/logits_ep{e}.npy"); y = np.load(b + f"runs_ref/last4_lr3e-5/fold0/logits_ep{e}.npy")
    d = float(np.abs(x - y).max()); worst = max(worst, d); print(f"epoch {e}: max|resumed - uninterrupted| = {d:.3e}")
dn = json.load(open(b + "runs_resumed/last4_lr3e-5/fold0/DONE.json")); print("resumed_at_least_once:", dn["resumed_at_least_once"], "invocations:", dn["invocations"])
e0 = np.load(b + "runs_ref/last4_lr3e-5/fold0/logits_ep0.npy"); e3 = np.load(b + "runs_ref/last4_lr3e-5/fold0/logits_ep3.npy")
print("training moved the logits: max|ep3-ep0| =", float(np.abs(e3 - e0).max()))
assert worst < 1e-3 and dn["resumed_at_least_once"] and np.abs(e3 - e0).max() > 1e-4
