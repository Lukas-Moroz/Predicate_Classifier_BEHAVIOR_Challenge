"""Old-vs-new threshold false-alarm / delay tables (markdown to stdout)."""
import json, sys
import numpy as np
A, B = "scores/oracle_v1_v3joint_real", "scores/oracle_v1_v3joint_real_thrv2"
o = json.load(open(f"{A}/per_episode_atom.json")); n = json.load(open(f"{B}/per_episode_atom.json"))
def grp(r):
    return "radio" if r["task_id"] == 0 else "trash" if r["task_id"] == 1 else "fridge" if r["predicate"] == "open" else "tupperware-fridge"
print("| group | atom-episodes | vis neg frames | FPR old | FPR new | FP frames old->new | longest FP run old->new (frames) | latch 3:0.5 FP-rate old->new | latch false completion old->new |")
print("|---|---|---|---|---|---|---|---|---|")
for g in ["radio", "trash", "fridge", "tupperware-fridge"]:
    for lab, flt in ([("(all-negative episodes only)", lambda r: r["n_pos"] == 0), ("(episodes with a positive frame)", lambda r: r["n_pos"] > 0)] if g == "radio" else [("", lambda r: True)]):
        idx = [i for i, r in enumerate(o) if grp(r) == g and flt(r)]
        if not idx: continue
        nn = sum(o[i]["n_neg"] for i in idx)
        f = lambda R, k: sum(R[i][k] for i in idx)
        lat = lambda R: np.mean([R[i]["latch"]["3:0.5"]["fp_frame_rate"] for i in idx])
        fc = lambda R: sum(R[i]["latch"]["3:0.5"]["false_completion"] for i in idx)
        print(f"| {g} {lab} | {len(idx)} | {nn} | {f(o,'n_fp')/nn:.3f} | {f(n,'n_fp')/nn:.3f} | {f(o,'n_fp')}->{f(n,'n_fp')} | {max(o[i]['max_fp_run_frames'] for i in idx)}->{max(n[i]['max_fp_run_frames'] for i in idx)} | {lat(o):.3f}->{lat(n):.3f} | {fc(o)}/{len(idx)}->{fc(n)}/{len(idx)} |")
print("\nRadio per episode (success episodes have 1 positive frame = terminating step)\n")
print("| episode | success | FPR old | FPR new | TPR new (1 frame) | pos-frame frac of negatives above | state before flip (new) | latch first-on step (new) / flip step |")
print("|---|---|---|---|---|---|---|---|")
for a, b in zip(o, n):
    if a["task_id"] != 0: continue
    tr = b["transitions_per_frame"]; lt = b["latch"]["3:0.5"]
    flip = tr[0]["step"] if tr else "-"
    print(f"| {a['run'].replace('turning_on_radio_','')}/{a['episode'].split('_')[-2]} | {a['episode_success']} | {a['fpr']:.3f} | {b['fpr']:.3f} | {b['tpr']:.0f} | " + (", ".join(f"{x:.2f}" for x in b.get('pos_frame_neg_exceed_frac', [])) or "n/a") + f" | {tr[0]['state_before_transition'] if tr else '-'} | {lt['first_on_step']} / {flip} |")
print("\nDetection delay (new thresholds), all truth transitions that exist\n")
print("| episode | atom | transition | per-frame | latch 3:0.5 |"); print("|---|---|---|---|---|")
for b in n:
    for tr, tl in zip(b["transitions_per_frame"], b["latch"]["3:0.5"]["transitions"]):
        fm = lambda q: "MISSED" if not q["detected"] else f"{q['delay_steps']} steps" + (" (already on before: not a detection)" if q["already_new_value_before"] else "")
        print(f"| {b['run'].replace('turning_on_radio_','')}/{b['episode'].split('_')[-2]} | {b['args']} | {tr['kind']} | {fm(tr)} | {fm(tl)} |")
