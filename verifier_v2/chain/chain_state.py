#!/usr/bin/env python3
"""Small stdlib-only state helper for the verifier_v2 chain (runs on the host or in the SIF).

  chain_state.py prev-verdict STATE_DIR ROUND            -> prints verdict of round ROUND-1 (or MISSING)
  chain_state.py next-env STATE_DIR ROUND                -> prints MODE=... and `export K=V` lines (whitelisted)
  chain_state.py render TEMPLATE key=value ...           -> prints the template with {{key}} replaced
  chain_state.py skip STATE_DIR ROUND REASON JOB         -> records a SKIPPED round
  chain_state.py finalize STATE_DIR ROUND MAX JOB RUN_DIR REVIEW_DIR RC MODE  -> validates VERDICT.json, writes state
"""
import json, os, shlex, sys, time

ALLOWED_ENV = {"EPOCHS", "BATCH", "WORKERS", "EXTRACT_ARGS", "FEATURE_DIR", "DETERMINISM", "BOOTSTRAP"}
MODES = {"train", "extract", "all"}
VERDICTS = {"SOLID", "REVISE", "FAILED", "NEEDS_HUMAN"}


def _load(p):
    with open(p) as f:
        return json.load(f)


def _dump(p, obj):
    tmp = p + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, p)


def _status(state_dir, line):
    with open(os.path.join(os.path.dirname(state_dir), "STATUS.md"), "a") as f:
        f.write(f"- {time.strftime('%F %T')} {line}\n")


def prev_verdict(state_dir, rnd):
    p = os.path.join(state_dir, f"round_{int(rnd) - 1}.json")
    print(_load(p).get("verdict", "MISSING") if os.path.exists(p) else "MISSING")


def next_env(state_dir, rnd):
    p = os.path.join(state_dir, f"next_round_{rnd}.json")
    nr = _load(p) if os.path.exists(p) else {}
    mode = nr.get("mode", "train")
    if mode not in MODES:
        mode = "train"
    print(f"MODE={mode}")
    for k, v in (nr.get("env") or {}).items():
        if k in ALLOWED_ENV:
            print(f"export {k}={shlex.quote(str(v))}")
        else:
            print(f"# ignored non-whitelisted env key {k!r}")


def render(tmpl, *kv):
    text = open(tmpl).read()
    for item in kv:
        k, _, v = item.partition("=")
        text = text.replace("{{" + k + "}}", v)
    print(text)


def skip(state_dir, rnd, reason, job):
    _dump(os.path.join(state_dir, f"round_{rnd}.json"),
          {"round": int(rnd), "job": job, "verdict": "SKIPPED", "reason": reason, "time": time.strftime("%F %T")})
    _status(state_dir, f"round {rnd} job {job}: SKIPPED ({reason})")
    print("SKIPPED")


def finalize(state_dir, rnd, max_rounds, job, run_dir, review_dir, rc, mode):
    rnd, max_rounds = int(rnd), int(max_rounds)
    vp = os.path.join(review_dir, "VERDICT.json")
    rec = {"round": rnd, "job": job, "run_dir": run_dir, "review_dir": review_dir, "pipeline_rc": int(rc),
           "mode": mode, "time": time.strftime("%F %T")}
    try:
        v = _load(vp)
        verdict = str(v.get("verdict", "")).upper()
        if verdict not in VERDICTS:
            raise ValueError(f"invalid verdict {verdict!r}")
    except Exception as e:  # missing or invalid -> the chain stops; a human looks
        rec.update(verdict="NO_REVIEW", reason=f"VERDICT.json missing/invalid: {e}")
        _dump(os.path.join(state_dir, f"round_{rnd}.json"), rec)
        _status(state_dir, f"round {rnd} job {job}: NO_REVIEW (rc={rc}) -> chain stops. {rec['reason']}")
        print("NO_REVIEW")
        return
    if verdict == "REVISE" and rnd >= max_rounds:
        verdict = "NEEDS_HUMAN"
        rec["note"] = "reviewer asked for REVISE in the final round"
    rec.update(verdict=verdict, summary=v.get("summary", ""), main_result=v.get("main_result"),
               changes=v.get("changes", []))
    _dump(os.path.join(state_dir, f"round_{rnd}.json"), rec)
    if verdict == "REVISE":
        nr = v.get("next_round") or {}
        _dump(os.path.join(state_dir, f"next_round_{rnd + 1}.json"),
              {"mode": nr.get("mode", "train"), "env": nr.get("env") or {}, "reason": nr.get("reason", "")})
    _status(state_dir, f"round {rnd} job {job}: {verdict} (rc={rc}) — {str(v.get('summary', ''))[:300]}")
    print(verdict)


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    {"prev-verdict": prev_verdict, "next-env": next_env, "render": render, "skip": skip,
     "finalize": finalize}[cmd](*args)
