"""Read-only: keys of cached features, counterpart availability per source."""
import torch, json
F = "/mnt/lustre/koa/scratch/lmoroz/BEHAVIOR-1K-lukas-testing/predicate_classifier/verifier_v2/model/features"
for h in ["9fef69e4b599e892", "4c5b40e8eda69624", "6ef453ca33781003"]:
    f = torch.load(f"{F}/{h}/features.pt", map_location="cpu", weights_only=False)
    print(h, {k: (tuple(v.shape) if hasattr(v, "shape") else type(v).__name__) for k, v in f.items()})
    print("  texts:", f.get("texts", f.get("query_texts"))[:6] if isinstance(f.get("texts", f.get("query_texts")), list) else None)
    print("  counterpart_texts:", f.get("counterpart_texts")[:6] if isinstance(f.get("counterpart_texts"), list) else f.get("counterpart_texts"))
    print("  counterpart finite:", torch.isfinite(f["counterpart_emb"]).all(1).float().mean().item())
