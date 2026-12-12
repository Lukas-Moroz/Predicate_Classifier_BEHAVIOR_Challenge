#!/usr/bin/env python
"""Static coverage analysis of BDDL goal predicates for the BEHAVIOR challenge tasks.

Question: what is the smallest set of BDDL predicate *types* whose classifiers
are enough to verify the complete goals of >= 20 challenge tasks?

For every task in ``docs/challenge/task_data.json`` this script parses
``problem0.bddl`` with ``bddl.parsing.parse_problem`` (the same parser
OmniGibson uses), walks the nested goal expression, and compiles the goal with
the official ``bddl.activity`` path to count grounded atoms. No simulator, no
GPU, no rollouts.

Terminology
-----------
predicate type    A BDDL predicate name, e.g. ``inside``.
template          One atomic formula node in the lifted goal tree, e.g.
                  ``(inside ?can__of__soda.n.01 ?ashcan.n.01_1)`` inside a forall.
grounded atom     A predicate leaf of the compiled goal after the evaluator expands
                  quantifiers over the declared ``:objects`` (what a classifier
                  would be queried on at evaluation time).
polarity          ``-`` if the atom sits under an odd number of negations
                  (``not``, or the antecedent of ``imply``), else ``+``.
syntactic cover   Every predicate type appearing anywhere in the goal is in S.
                  With classifiers for S the goal can be evaluated exactly.
logical cover     Some *minimal alternative* of the goal uses only types in S.
                  An alternative is a set of predicate types from which a sound
                  sufficient condition for the goal can be built (computed in
                  negation normal form, see ``alternatives``). A verifier built
                  from S then never accepts a failed episode, but may reject a
                  success reached through a branch that needs other predicates.

Outputs (in --out-dir; never overwritten without --overwrite):
  predicate_frequency.csv, task_predicate_matrix.csv, task_details.json,
  best_combinations.csv, parse_errors.csv, all_combinations.csv,
  proposed_set_evaluation.json, summary.txt, run_metadata.json
"""

from __future__ import annotations

import argparse
import collections
import contextlib
import csv
import datetime
import hashlib
import io
import itertools
import json
import os
import platform
import statistics
import sys

import bddl
from bddl.activity import Conditions, get_goal_conditions, get_object_scope
from bddl.condition_evaluation import Implication, Negation
from bddl.config import get_definition_filename, get_domain_filename
from bddl.parsing import parse_domain, parse_problem, scan_tokens
from bddl.predicates import Predicate

DOMAIN = "behavior-1k"
DEFINITION_INDEX = 0  # OmniGibson's BehaviorTask / challenge evaluator default

CONNECTIVES = ("and", "or", "not", "imply")
QUANTIFIERS = ("forall", "exists", "forn", "forpairs", "fornpairs")
OPERATORS = CONNECTIVES + QUANTIFIERS

# Hand annotation, used only for grouping in reports. It never changes a coverage number.
PREDICATE_KIND = {
    "inside": "spatial",
    "ontop": "spatial",
    "nextto": "spatial",
    "under": "spatial",
    "touching": "spatial",
    "overlaid": "deformable_placement",
    "draped": "deformable_placement",
    "attached": "attachment",
    "open": "articulation",
    "toggled_on": "device_state",
    "broken": "object_state",
    "folded": "deformable_state",
    "unfolded": "deformable_state",
    "cooked": "thermal",
    "frozen": "thermal",
    "hot": "thermal",
    "on_fire": "thermal",
    "covered": "substance",
    "filled": "substance",
    "contains": "substance",
    "saturated": "substance",
    "insource": "substance",
    "real": "existence",
    "future": "existence",
    "inroom": "scene_membership",
    "grasped": "agent",
}
SPATIAL = {p for p, k in PREDICATE_KIND.items() if k == "spatial"}

# Heuristic single-label task family from the goal's predicate types (first match wins).
FAMILY_RULES = (
    ("transformation", {"real", "future"}),
    ("thermal", {"cooked", "frozen", "hot", "on_fire"}),
    ("substance_or_cleaning", {"covered", "filled", "contains", "saturated", "insource"}),
    ("device_toggle", {"toggled_on"}),
    ("attachment_or_deformable", {"attached", "draped", "overlaid", "folded", "unfolded"}),
)

OUTPUT_FILES = (
    "predicate_frequency.csv",
    "task_predicate_matrix.csv",
    "task_details.json",
    "best_combinations.csv",
    "parse_errors.csv",
    "all_combinations.csv",
    "proposed_set_evaluation.json",
    "summary.txt",
    "run_metadata.json",
)


class GoalStructureError(Exception):
    """The parsed goal does not have the shape the BDDL evaluator expects."""


# --------------------------------------------------------------------------- helpers


def sexpr(expr):
    return expr if isinstance(expr, str) else "(" + " ".join(sexpr(e) for e in expr) + ")"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def strip_instance_suffix(name):
    """'cabinet.n.01_1' -> 'cabinet.n.01' (fallback when a term is not declared)."""
    head, sep, tail = name.rpartition("_")
    return head if sep and tail.isdigit() else name


def fmt_set(s):
    return "+".join(sorted(s)) if s else "(none)"


def pct(num, den):
    return round(100.0 * num / den, 2) if den else 0.0


def ranked(counter, n=None):
    """Counter -> dict sorted by count desc, then key (deterministic, unlike most_common on ties)."""
    return dict(sorted(counter.items(), key=lambda kv: (-kv[1], str(kv[0])))[:n])


def write_csv(path, rows, fieldnames):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (";".join(v) if isinstance(v, (list, tuple)) else v) for k, v in r.items()})


def quantifier_parts(expr):
    """Return (N or None, [(var, category), ...], body) for a quantifier node.

    Shapes (from parsing.py / condition_evaluation.py):
      (forall    (?x - c) body)            (exists (?x - c) body)
      (forn      (N) (?x - c) body)
      (forpairs  (?x - c1) (?y - c2) body)
      (fornpairs (N) (?x - c1) (?y - c2) body)
    """
    op, args = expr[0], expr[1:]

    def decl(d):
        if not (isinstance(d, list) and len(d) == 3 and d[1] == "-" and all(isinstance(x, str) for x in d)):
            raise GoalStructureError(f"malformed variable declaration in {op}: {sexpr(d)}")
        return d[0].strip("?"), d[2]

    def count(c):
        if not (isinstance(c, list) and len(c) == 1 and isinstance(c[0], str) and c[0].isdigit()):
            raise GoalStructureError(f"malformed count in {op}: {sexpr(c)}")
        return int(c[0])

    shapes = {"forall": (2, False, 1), "exists": (2, False, 1), "forn": (3, True, 1),
              "forpairs": (3, False, 2), "fornpairs": (4, True, 2)}
    n_args, has_n, n_vars = shapes[op]
    if len(args) != n_args:
        raise GoalStructureError(f"{op} expects {n_args} arguments, got {len(args)}: {sexpr(expr)}")
    n = count(args[0]) if has_n else None
    decls = [decl(d) for d in args[int(has_n): int(has_n) + n_vars]]
    body = args[-1]
    if not isinstance(body, list) or not body:
        raise GoalStructureError(f"{op} body is not an expression: {sexpr(expr)}")
    return n, decls, body


# --------------------------------------------------------------------------- lifted goal walk


class GoalWalker:
    """Walk the lifted goal tree; record templates, operators and validation issues."""

    def __init__(self, objects, domain_predicates):
        self.instance_cat = {inst: cat for cat, insts in objects.items() for inst in insts}
        self.cat_sizes = {cat: len(insts) for cat, insts in objects.items()}
        self.domain_predicates = domain_predicates
        self.templates = []
        self.operators = collections.Counter()
        self.max_depth = 0
        self.max_quantifier_nesting = 0
        self.issues = []  # (severity, message)
        self.args_without_qmark = []

    def walk(self, expr, neg=False, depth=1, bound=None, path=(), qdepth=0):
        bound = bound or {}
        if not isinstance(expr, list) or not expr or not isinstance(expr[0], str):
            raise GoalStructureError(f"expected an expression, got {sexpr(expr) if expr else expr!r}")
        self.max_depth = max(self.max_depth, depth)
        head = expr[0]
        if head not in OPERATORS:
            self._atom(expr, neg, depth, bound, path)
            return
        self.operators[head] += 1
        if head in ("and", "or"):
            for child in expr[1:]:
                self.walk(child, neg, depth + 1, bound, path + (head,), qdepth)
        elif head == "not":
            if len(expr) != 2:
                raise GoalStructureError(f"not expects 1 argument: {sexpr(expr)}")
            self.walk(expr[1], not neg, depth + 1, bound, path + ("not",), qdepth)
        elif head == "imply":
            if len(expr) != 3:
                raise GoalStructureError(f"imply expects 2 arguments: {sexpr(expr)}")
            self.walk(expr[1], not neg, depth + 1, bound, path + ("imply:antecedent",), qdepth)
            self.walk(expr[2], neg, depth + 1, bound, path + ("imply:consequent",), qdepth)
        else:
            n, decls, body = quantifier_parts(expr)
            new_bound = dict(bound)
            for var, cat in decls:
                if cat not in self.cat_sizes:
                    self.issues.append(("error", f"{head} ranges over '{cat}', which is not declared in :objects "
                                                 f"(evaluator would raise KeyError)"))
                elif self.cat_sizes[cat] == 0:
                    self.issues.append(("warning", f"{head} ranges over empty category '{cat}'"))
                new_bound[var] = cat
            if head == "forn" and n > self.cat_sizes.get(decls[0][1], 0):
                self.issues.append(("error", f"forn ({n}) over '{decls[0][1]}' with only "
                                             f"{self.cat_sizes.get(decls[0][1], 0)} instances (unsatisfiable)"))
            self.max_quantifier_nesting = max(self.max_quantifier_nesting, qdepth + 1)
            self.walk(body, neg, depth + 1, new_bound, path + (head,), qdepth + 1)

    def _atom(self, expr, neg, depth, bound, path):
        pred, args = expr[0], expr[1:]
        if any(not isinstance(a, str) for a in args):
            raise GoalStructureError(f"atom has a nested argument: {sexpr(expr)}")
        if pred not in self.domain_predicates:
            self.issues.append(("error", f"unknown predicate '{pred}' in {sexpr(expr)}"))
        elif len(args) != len(self.domain_predicates[pred]):
            self.issues.append(("error", f"arity mismatch: '{pred}' takes {len(self.domain_predicates[pred])} "
                                         f"args, got {len(args)} in {sexpr(expr)}"))
        arg_info = []
        for a in args:
            name = a.strip("?")  # Predicate.__init__ resolves arguments with strip("?")
            if not a.startswith("?"):
                self.args_without_qmark.append(a)
            if name in bound:
                arg_info.append({"term": a, "kind": "bound_variable", "category": bound[name]})
            elif name in self.instance_cat:
                arg_info.append({"term": a, "kind": "instance", "category": self.instance_cat[name]})
            else:
                self.issues.append(("error", f"unresolved term '{a}' in {sexpr(expr)}"))
                arg_info.append({"term": a, "kind": "unresolved", "category": strip_instance_suffix(name)})
        self.templates.append({
            "predicate": pred,
            "arity": len(args),
            "polarity": "-" if neg else "+",
            "atom": sexpr(expr),
            "args": arg_info,
            "path": ">".join(path) if path else "(top)",
            "depth": depth,
            "under_disjunction": any(p in ("or", "exists", "imply:antecedent", "imply:consequent") for p in path),
            "under_forn": "forn" in path,
        })


# --------------------------------------------------------------------------- logical alternatives


def minimize(sets):
    sets = set(sets)
    return {s for s in sets if not any(o < s for o in sets)}


def product(a, b):
    return minimize({x | y for x in a for y in b})


def alternatives(expr, pos, cat_sizes, forn_exact=True):
    """Minimal predicate-type sets sufficient to certify ``expr`` (pos) or ``not expr`` (not pos).

    Negation is pushed inward (NNF). Conjunction -> product of the children's
    alternatives, disjunction -> union. An atom needs its own type in either
    polarity (a binary classifier decides P and not-P). Quantifier semantics
    follow bddl.condition_evaluation exactly:
      forall / exists      : all / any instance (empty category handled)
      forn (N)             : *exactly* N instances satisfy the body, so when the
                             category has more than N instances the remaining ones
                             must be certified false -> needs body and not-body.
                             (forn_exact=False gives the looser "at least N" reading.)
      forpairs / fornpairs : monotone matching / at-least-N-pairs conditions.
    Returns a set of frozensets; the empty set means "unsatisfiable".
    """
    head = expr[0]

    def rec(e, p):
        return alternatives(e, p, cat_sizes, forn_exact)

    if head in ("and", "or"):
        kids = [rec(c, pos) for c in expr[1:]]
        if (head == "and") == pos:  # conjunction in NNF
            out = {frozenset()}
            for k in kids:
                out = product(out, k)
            return out
        return minimize(set().union(*kids)) if kids else set()
    if head == "not":
        return rec(expr[1], not pos)
    if head == "imply":
        ante, cons = expr[1], expr[2]
        if pos:
            return minimize(rec(ante, False) | rec(cons, True))
        return product(rec(ante, True), rec(cons, False))
    if head in QUANTIFIERS:
        n, decls, body = quantifier_parts(expr)
        size = cat_sizes.get(decls[0][1], 0)
        if head == "forall":
            return ({frozenset()} if pos else set()) if size == 0 else rec(body, pos)
        if head == "exists":
            return (set() if pos else {frozenset()}) if size == 0 else rec(body, pos)
        if head == "forn":
            if forn_exact:
                if pos:  # count == n
                    if size < n:
                        return set()
                    out = {frozenset()}
                    if n > 0:
                        out = product(out, rec(body, True))
                    if size > n:
                        out = product(out, rec(body, False))
                    return out
                if size < n:  # count != n is always true
                    return {frozenset()}
                out = set()
                if n > 0:
                    out |= rec(body, False)  # fewer than n
                if size > n:
                    out |= rec(body, True)  # more than n
                return minimize(out)
            if pos:  # count >= n
                return set() if size < n else ({frozenset()} if n == 0 else rec(body, True))
            return {frozenset()} if size < n else (set() if n == 0 else rec(body, False))
        if head == "fornpairs" and n == 0:
            return {frozenset()} if pos else set()
        return rec(body, pos)  # forpairs / fornpairs: monotone in the body
    return {frozenset([head])}


# --------------------------------------------------------------------------- grounded compile


def compile_grounded(task_id):
    """Compile the goal through the official bddl.activity path; count grounded atoms by (pred, polarity)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        conds = Conditions(task_id, DEFINITION_INDEX, DOMAIN)
        scope = get_object_scope(conds)
        heads = get_goal_conditions(conds, scope, generate_ground_options=False) or []
    counts = collections.Counter()
    distinct = set()

    def walk(node, neg):
        if isinstance(node, Predicate):
            counts[(node.STATE_NAME, "-" if neg else "+")] += 1
            distinct.add((node.STATE_NAME, *node.inputs))
            return
        if isinstance(node, Implication):
            walk(node.children[0], not neg)
            walk(node.children[1], neg)
            return
        flip = isinstance(node, Negation)
        for child in node.children:
            for c in (child if isinstance(child, list) else [child]):  # ForPairs children are a matrix
                walk(c, neg ^ flip)

    for h in heads:
        walk(h, False)
    return counts, len(distinct), len(heads), buf.getvalue()


# --------------------------------------------------------------------------- per-task analysis


def family_of(types):
    for name, preds in FAMILY_RULES:
        if types & preds:
            return name
    spatial = types & SPATIAL
    if "open" in types:
        return "rearrangement_with_articulation" if spatial else "articulation_only"
    if types and types <= SPATIAL:
        return "rearrangement"
    return "other"


def analyze_task(meta, repo_root, domain_predicates, issues):
    tid = meta["id"]
    rec = {
        "task_id": tid,
        "name": meta.get("name"),
        "instruction": meta.get("instruction"),
        "rooms": meta.get("rooms", []),
        "scene_model": meta.get("scene_model"),
        "duration": meta.get("duration"),
        "parse_ok": False,
    }

    def issue(stage, severity, message):
        issues.append({"task_id": tid, "stage": stage, "severity": severity, "message": message})

    path = get_definition_filename(tid, DEFINITION_INDEX)
    rec["bddl_file"] = os.path.relpath(path, repo_root)
    if not os.path.isfile(path):
        issue("locate", "error", f"problem file not found: {rec['bddl_file']}")
        return rec
    rec["bddl_sha256"] = sha256_file(path)

    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            problem_name, objects, _init, goal = parse_problem(tid, DEFINITION_INDEX, DOMAIN)
    except Exception as e:  # noqa: BLE001 - record every parser failure
        issue("parse_problem", "error", f"{type(e).__name__}: {e}")
        return rec
    if buf.getvalue().strip():
        issue("parse_problem", "warning", "parser output: " + buf.getvalue().strip().replace("\n", " | "))
    rec["problem_name"] = problem_name
    rec["n_declared_objects"] = sum(len(v) for v in objects.values())
    rec["n_declared_categories"] = len(objects)
    if not goal or not goal[0]:
        issue("parse_problem", "error", "empty goal")
        return rec

    # parse_problem strips the outer (and ...) of :goal and returns its conjuncts.
    walker = GoalWalker(objects, domain_predicates)
    try:
        for conjunct in goal:
            walker.walk(conjunct)
    except GoalStructureError as e:
        issue("goal_structure", "error", str(e))
        return rec
    for severity, message in walker.issues:
        issue("validation", severity, message)
    if walker.args_without_qmark:
        terms = sorted(set(walker.args_without_qmark))
        issue("validation", "warning", f"{len(walker.args_without_qmark)} goal argument(s) lack the '?' prefix: "
                                       f"{', '.join(terms)} (harmless: Predicate strips '?')")

    # parse_problem keeps only group[1] of (:goal ...). Anything after it is silently dropped,
    # so re-scan the raw tokens to find clauses the evaluator never sees.
    raw_goal_groups = [g for g in scan_tokens(filename=path)[1:] if isinstance(g, list) and g and g[0] == ":goal"]
    dropped = [e for g in raw_goal_groups for e in g[2:]]
    if len(raw_goal_groups) != 1:
        issue("goal_truncation", "warning", f"{len(raw_goal_groups)} (:goal ...) sections in the file")
    dropped_types = set()
    if dropped:
        dw = GoalWalker(objects, domain_predicates)
        try:
            for e in dropped:
                dw.walk(e)
            dropped_types = {t["predicate"] for t in dw.templates}
        except GoalStructureError as e:
            dropped_types = {f"<unparseable: {e}>"}
        issue("goal_truncation", "error",
              f"(:goal ...) has {1 + len(dropped)} top-level expressions; parse_problem keeps only the first, "
              f"so the evaluator silently ignores: {' '.join(sexpr(e) for e in dropped)} "
              f"(dropped predicate types: {', '.join(sorted(dropped_types))}). Task analysed as the evaluator sees it.")

    goal_expr = ["and"] + goal
    alts = alternatives(goal_expr, True, walker.cat_sizes, forn_exact=True)
    alts_relaxed = alternatives(goal_expr, True, walker.cat_sizes, forn_exact=False)

    try:
        grounded, n_distinct_grounded, n_heads, out = compile_grounded(tid)
        rec["compile_ok"] = True
        if n_heads != len(goal):
            issue("compile", "warning", f"compiled {n_heads} goal heads but parsed {len(goal)} conjuncts")
    except Exception as e:  # noqa: BLE001
        issue("compile", "error", f"{type(e).__name__}: {e}")
        grounded, n_distinct_grounded, rec["compile_ok"] = collections.Counter(), 0, False

    templates = walker.templates
    types = frozenset(t["predicate"] for t in templates)
    tmpl = collections.Counter((t["predicate"], t["polarity"]) for t in templates)
    per_pred = {}
    for p in sorted(types):
        per_pred[p] = {
            "arity": len(domain_predicates.get(p, {})) if p in domain_predicates else None,
            "kind": PREDICATE_KIND.get(p, "unknown"),
            "templates": tmpl[(p, "+")] + tmpl[(p, "-")],
            "positive_templates": tmpl[(p, "+")],
            "negative_templates": tmpl[(p, "-")],
            "grounded_atoms": grounded[(p, "+")] + grounded[(p, "-")],
            "grounded_positive": grounded[(p, "+")],
            "grounded_negative": grounded[(p, "-")],
            "required_in_every_alternative": bool(alts) and all(p in a for a in alts),
        }
        if rec["compile_ok"] and per_pred[p]["grounded_atoms"] == 0:
            issue("compile", "warning", f"predicate '{p}' has templates but 0 grounded atoms (empty quantifier?)")
    for (p, _pol), _n in grounded.items():
        if p not in types:
            issue("compile", "error", f"compiled goal contains '{p}' which the lifted walk did not see")

    flags = []
    if len(alts) > 1:
        flags.append("type_level_disjunction")
    elif walker.operators["or"] or walker.operators["exists"]:
        flags.append("object_level_disjunction_only")
    if alts and len(alts) == 1 and next(iter(alts)) != types:
        flags.append("logical_alternative_smaller_than_syntactic")
    if not alts:
        flags.append("unsatisfiable_goal")
    if walker.operators["forn"]:
        flags.append("forn_exact_count")
    if alts != alts_relaxed:
        flags.append("forn_semantics_change_coverage")
    if walker.operators["forpairs"] or walker.operators["fornpairs"]:
        flags.append("pairwise_matching")
    if walker.operators["imply"]:
        flags.append("implication")
    if any(t["polarity"] == "-" for t in templates):
        flags.append("negation")
    if types & {"real", "future"}:
        flags.append("existence_predicate")
    if dropped:
        flags.append("goal_clause_dropped_by_parser")
    if walker.max_quantifier_nesting >= 2:
        flags.append("nested_quantifiers")

    polarity_sig = []
    for p in sorted(types):
        pol = ("+" if tmpl[(p, "+")] else "") + ("-" if tmpl[(p, "-")] else "")
        polarity_sig.append(f"{p}{pol}")

    rec.update({
        "parse_ok": True,
        "n_top_level_conjuncts": len(goal),
        "predicate_types": sorted(types),
        "n_predicate_types": len(types),
        "predicate_arities": {p: per_pred[p]["arity"] for p in sorted(types)},
        "per_predicate": per_pred,
        "n_templates": len(templates),
        "n_distinct_templates": len({t["atom"] for t in templates}),
        "n_positive_templates": sum(t["polarity"] == "+" for t in templates),
        "n_negative_templates": sum(t["polarity"] == "-" for t in templates),
        "n_grounded_atoms": sum(grounded.values()),
        "n_distinct_grounded_atoms": n_distinct_grounded,
        "operators": {op: walker.operators[op] for op in OPERATORS},
        "operators_used": sorted(op for op in OPERATORS if walker.operators[op]),
        "max_goal_depth": walker.max_depth,
        "max_quantifier_nesting": walker.max_quantifier_nesting,
        "logical_alternatives": sorted(sorted(a) for a in alts),
        "logical_alternatives_forn_at_least": sorted(sorted(a) for a in alts_relaxed),
        "complexity_flags": flags,
        "family": family_of(types),
        "polarity_signature": " ".join(polarity_sig),
        "goal_object_categories": sorted({a["category"] for t in templates for a in t["args"]}),
        "goal_conjuncts": [sexpr(c) for c in goal],
        "dropped_goal_expressions": [sexpr(e) for e in dropped],
        "predicate_types_including_dropped": sorted(types | dropped_types),
        "templates": templates,
    })
    return rec


# --------------------------------------------------------------------------- coverage


def coverage(S, tasks, totals):
    S = frozenset(S)
    full_syn, full_log, partial = [], [], []
    tmpl_cov = ground_cov = 0
    per_task_frac = []
    for t in tasks:
        types = t["_types"]
        if types <= S:
            full_syn.append(t["task_id"])
        elif types & S:
            partial.append(t["task_id"])
        if any(a <= S for a in t["_alts"]):
            full_log.append(t["task_id"])
        n_in = sum(t["per_predicate"][p]["templates"] for p in types & S)
        tmpl_cov += n_in
        ground_cov += sum(t["per_predicate"][p]["grounded_atoms"] for p in types & S)
        per_task_frac.append(n_in / t["n_templates"] if t["n_templates"] else 1.0)
    return {
        "predicates": sorted(S),
        "k": len(S),
        "n_full_syntactic": len(full_syn),
        "n_full_logical": len(full_log),
        "n_partial": len(partial),
        "n_untouched": len(tasks) - len(full_syn) - len(partial),
        "template_coverage_pct": pct(tmpl_cov, totals["templates"]),
        "mean_task_template_coverage_pct": round(100.0 * statistics.fmean(per_task_frac), 2) if tasks else 0.0,
        "grounded_atom_coverage_pct": pct(ground_cov, totals["grounded"]),
        "full_syntactic_task_ids": sorted(full_syn),
        "logical_only_task_ids": sorted(set(full_log) - set(full_syn)),
        "partial_task_ids": sorted(partial),
    }


def rank_key(r, by):
    primary = ("n_full_syntactic", "n_full_logical") if by == "syntactic" else ("n_full_logical", "n_full_syntactic")
    return (-r[primary[0]], -r[primary[1]], -r["template_coverage_pct"], "+".join(r["predicates"]))


def diversity(task_ids, by_id):
    recs = [by_id[i] for i in task_ids]
    if not recs:
        return {"n_tasks": 0}
    receptacles_by_task = collections.Counter()
    manipulated_by_task = collections.Counter()
    all_cats = set()
    for r in recs:
        rcp, man = set(), set()
        for t in r["templates"]:
            cats = [a["category"] for a in t["args"]]
            all_cats.update(cats)
            if t["predicate"] in SPATIAL and len(cats) == 2:
                man.add(cats[0])
                rcp.add(cats[1])
        receptacles_by_task.update(rcp)
        manipulated_by_task.update(man)
    durations = [r["duration"] for r in recs if isinstance(r.get("duration"), (int, float))]
    return {
        "n_tasks": len(recs),
        "n_scene_models": len({r["scene_model"] for r in recs}),
        "scene_models": ranked(collections.Counter(r["scene_model"] for r in recs)),
        "n_room_types": len({room for r in recs for room in r["rooms"]}),
        "room_types": ranked(collections.Counter(room for r in recs for room in r["rooms"])),
        "families": ranked(collections.Counter(r["family"] for r in recs)),
        "n_goal_object_categories": len(all_cats),
        "n_manipulated_categories": len(manipulated_by_task),
        "n_receptacle_categories": len(receptacles_by_task),
        "top_receptacles_by_task_count": ranked(receptacles_by_task, 12),
        "median_templates_per_task": statistics.median(r["n_templates"] for r in recs),
        "median_grounded_atoms_per_task": statistics.median(r["n_grounded_atoms"] for r in recs),
        "median_demo_duration": statistics.median(durations) if durations else None,
        "max_demo_duration": max(durations) if durations else None,
    }


def evaluate_set(S, ok, by_id, totals, universe, all_rows_by_k):
    """Detailed evaluation of one predicate set (used for the proposed set and its rivals)."""
    S = frozenset(S)
    cov = coverage(S, ok, totals)
    full = set(cov["full_syntactic_task_ids"])
    out = {"set": sorted(S), "coverage": cov}
    out["polarity_of_members"] = {
        p: {
            "n_tasks": sum(p in t["_types"] for t in ok),
            "positive_templates": sum(t["per_predicate"][p]["positive_templates"] for t in ok if p in t["_types"]),
            "negative_templates": sum(t["per_predicate"][p]["negative_templates"] for t in ok if p in t["_types"]),
            "n_tasks_negative_only": sum(
                p in t["_types"] and t["per_predicate"][p]["positive_templates"] == 0 for t in ok),
        }
        for p in sorted(S)
    }
    out["unique_contribution"] = {}
    for p in sorted(S):
        rest = coverage(S - {p}, ok, totals)
        out["unique_contribution"][p] = {
            "tasks_lost_if_removed_syntactic": cov["n_full_syntactic"] - rest["n_full_syntactic"],
            "tasks_lost_if_removed_logical": cov["n_full_logical"] - rest["n_full_logical"],
            "tasks_lost_ids": sorted(full - set(rest["full_syntactic_task_ids"])),
        }
    adds = []
    for p in sorted(universe - S):
        c = coverage(S | {p}, ok, totals)
        adds.append({
            "add": p,
            "gain_syntactic": c["n_full_syntactic"] - cov["n_full_syntactic"],
            "gain_logical": c["n_full_logical"] - cov["n_full_logical"],
            "new_task_ids": sorted(set(c["full_syntactic_task_ids"]) - full),
        })
    out["marginal_additions"] = sorted(adds, key=lambda a: (-a["gain_syntactic"], -a["gain_logical"], a["add"]))
    swaps = []
    for drop in sorted(S):
        for add in sorted(universe - S):
            c = coverage((S - {drop}) | {add}, ok, totals)
            swaps.append({"drop": drop, "add": add, "n_full_syntactic": c["n_full_syntactic"],
                          "n_full_logical": c["n_full_logical"]})
    out["best_single_swaps"] = sorted(swaps, key=lambda s: (-s["n_full_syntactic"], -s["n_full_logical"],
                                                            s["drop"], s["add"]))[:8]
    blockers = collections.Counter()
    partial_detail = []
    for tid in cov["partial_task_ids"]:
        missing = sorted(by_id[tid]["_types"] - S)
        blockers.update(missing)
        partial_detail.append({"task_id": tid, "missing": missing, "has": sorted(by_id[tid]["_types"] & S)})
    out["partial_tasks_missing_predicates"] = partial_detail
    out["missing_predicate_frequency_among_partial"] = ranked(blockers)
    out["partial_tasks_missing_exactly_one"] = ranked(
        collections.Counter(d["missing"][0] for d in partial_detail if len(d["missing"]) == 1))
    k_rows = all_rows_by_k.get(len(S), [])
    if k_rows:
        better = sum(r["n_full_syntactic"] > cov["n_full_syntactic"] for r in k_rows)
        tied = sum(r["n_full_syntactic"] == cov["n_full_syntactic"] for r in k_rows)
        out["rank_among_same_size_sets"] = {"n_sets": len(k_rows), "n_strictly_better_syntactic": better,
                                            "n_tied_syntactic_incl_self": tied}
    out["diversity_of_fully_covered"] = diversity(sorted(full), by_id)
    return out


# --------------------------------------------------------------------------- main


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo-root", default=os.path.abspath(os.path.join(here, "..", "..")))
    ap.add_argument("--task-data", default=None, help="default: <repo>/docs/challenge/task_data.json")
    ap.add_argument("--out-dir", default=os.path.join(here, "results"))
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--max-k", type=int, default=6)
    ap.add_argument("--min-tasks", type=int, default=20)
    ap.add_argument("--top-n", type=int, default=15, help="rows per (ranking, k) in best_combinations.csv")
    ap.add_argument("--proposed", default="inside,ontop,nextto,open")
    ap.add_argument("--git-commit", default="unknown")
    ap.add_argument("--git-dirty", default="unknown")
    args = ap.parse_args()

    repo_root = os.path.abspath(args.repo_root)
    task_data_path = args.task_data or os.path.join(repo_root, "docs", "challenge", "task_data.json")
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    existing = [f for f in OUTPUT_FILES if os.path.exists(os.path.join(out_dir, f))]
    if existing and not args.overwrite:
        sys.exit(f"Refusing to overwrite {existing} in {out_dir}. Use --overwrite or --out-dir.")

    bddl_dir = os.path.dirname(os.path.abspath(bddl.__file__))
    if not bddl_dir.startswith(os.path.join(repo_root, "bddl3")):
        print(f"WARNING: bddl imported from {bddl_dir}, not from {repo_root}/bddl3", file=sys.stderr)

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        domain_name, _req, _types, _actions, domain_predicates = parse_domain(DOMAIN)
    with open(task_data_path) as f:
        task_list = json.load(f)["tasks"]

    issues = []
    if buf.getvalue().strip():
        issues.append({"task_id": "(domain)", "stage": "parse_domain", "severity": "warning",
                       "message": buf.getvalue().strip().replace("\n", " | ")})
    ids = [t["id"] for t in task_list]
    for dup in sorted(i for i, c in collections.Counter(ids).items() if c > 1):
        issues.append({"task_id": dup, "stage": "task_data", "severity": "error", "message": "duplicate task id"})

    records = [analyze_task(meta, repo_root, domain_predicates, issues) for meta in task_list]
    ok = [r for r in records if r["parse_ok"]]
    for r in ok:
        r["_types"] = frozenset(r["predicate_types"])
        r["_alts"] = [frozenset(a) for a in r["logical_alternatives"]]
    by_id = {r["task_id"]: r for r in ok}
    totals = {"templates": sum(r["n_templates"] for r in ok), "grounded": sum(r["n_grounded_atoms"] for r in ok)}

    # ---------------- predicate frequency (all domain predicates, nothing excluded)
    freq_rows = []
    for p, params in domain_predicates.items():
        users = [r for r in ok if p in r["_types"]]
        pp = [r["per_predicate"][p] for r in users]
        freq_rows.append({
            "predicate": p,
            "arity": len(params),
            "kind": PREDICATE_KIND.get(p, "unknown"),
            "n_tasks": len(users),
            "pct_tasks": pct(len(users), len(ok)),
            "positive_templates": sum(x["positive_templates"] for x in pp),
            "negative_templates": sum(x["negative_templates"] for x in pp),
            "total_templates": sum(x["templates"] for x in pp),
            "n_tasks_with_positive": sum(x["positive_templates"] > 0 for x in pp),
            "n_tasks_with_negative": sum(x["negative_templates"] > 0 for x in pp),
            "n_tasks_negative_only": sum(x["positive_templates"] == 0 for x in pp),
            "n_tasks_required_in_every_alternative": sum(x["required_in_every_alternative"] for x in pp),
            "n_tasks_sole_goal_predicate": sum(r["_types"] == {p} for r in users),
            "grounded_positive": sum(x["grounded_positive"] for x in pp),
            "grounded_negative": sum(x["grounded_negative"] for x in pp),
            "grounded_total": sum(x["grounded_atoms"] for x in pp),
            "task_ids": sorted(r["task_id"] for r in users),
        })
    freq_rows.sort(key=lambda r: (-r["n_tasks"], -r["positive_templates"], -r["negative_templates"],
                                  r["arity"], r["predicate"]))
    for i, r in enumerate(freq_rows, 1):
        r["rank"] = i
    freq_fields = ["rank", "predicate", "arity", "kind", "n_tasks", "pct_tasks", "positive_templates",
                   "negative_templates", "total_templates", "n_tasks_with_positive", "n_tasks_with_negative",
                   "n_tasks_negative_only", "n_tasks_required_in_every_alternative", "n_tasks_sole_goal_predicate",
                   "grounded_positive", "grounded_negative", "grounded_total", "task_ids"]
    write_csv(os.path.join(out_dir, "predicate_frequency.csv"), freq_rows, freq_fields)
    pred_order = [r["predicate"] for r in freq_rows]
    universe = frozenset(r["predicate"] for r in freq_rows if r["n_tasks"] > 0)

    # ---------------- task x predicate matrix (cell = number of lifted templates of that type)
    matrix_rows = []
    for r in records:
        row = {"task_id": r["task_id"], "name": r["name"], "parse_ok": int(r["parse_ok"]),
               "scene_model": r["scene_model"], "family": r.get("family", ""),
               "n_predicate_types": r.get("n_predicate_types", ""), "n_templates": r.get("n_templates", ""),
               "n_grounded_atoms": r.get("n_grounded_atoms", ""),
               "type_level_disjunction": int("type_level_disjunction" in r.get("complexity_flags", [])),
               "polarity_signature": r.get("polarity_signature", "")}
        for p in pred_order:
            row[p] = r["per_predicate"][p]["templates"] if r["parse_ok"] and p in r["per_predicate"] else 0
        matrix_rows.append(row)
    matrix_fields = ["task_id", "name", "parse_ok", "scene_model", "family", "n_predicate_types", "n_templates",
                     "n_grounded_atoms", "type_level_disjunction", "polarity_signature"] + pred_order
    write_csv(os.path.join(out_dir, "task_predicate_matrix.csv"), matrix_rows, matrix_fields)

    # ---------------- exhaustive combinations of size 1..max_k over goal-used predicates
    universe_sorted = [p for p in pred_order if p in universe]
    all_rows_by_k = {}
    for k in range(1, min(args.max_k, len(universe_sorted)) + 1):
        all_rows_by_k[k] = [coverage(c, ok, totals) for c in itertools.combinations(universe_sorted, k)]
    all_fields = ["k", "predicates", "n_full_syntactic", "n_full_logical", "n_partial", "n_untouched",
                  "template_coverage_pct", "mean_task_template_coverage_pct", "grounded_atom_coverage_pct"]
    write_csv(os.path.join(out_dir, "all_combinations.csv"),
              [{f: ("+".join(r[f]) if f == "predicates" else r[f]) for f in all_fields}
               for k in sorted(all_rows_by_k) for r in sorted(all_rows_by_k[k], key=lambda x: rank_key(x, "syntactic"))],
              all_fields)

    smallest = {}
    for by, field in (("syntactic", "n_full_syntactic"), ("logical", "n_full_logical")):
        smallest[by] = next((k for k in sorted(all_rows_by_k)
                             if max(r[field] for r in all_rows_by_k[k]) >= args.min_tasks), None)

    best_rows, seen = [], set()
    proposed = frozenset(p.strip() for p in args.proposed.split(",") if p.strip())
    for by, field in (("syntactic", "n_full_syntactic"), ("logical", "n_full_logical")):
        for k in sorted(all_rows_by_k):
            ranked = sorted(all_rows_by_k[k], key=lambda r: rank_key(r, by))
            keep = ranked[: args.top_n]
            if k == smallest[by]:  # list every set that reaches the threshold at the smallest size
                keep = ranked[: max(args.top_n, sum(r[field] >= args.min_tasks for r in ranked))]
            top_val = ranked[0][field]
            for i, r in enumerate(keep, 1):
                best_rows.append({"ranking": by, "k": k, "rank": i, **r, "predicates": "+".join(r["predicates"]),
                                  "n_sets_tied_at_max": sum(x[field] == top_val for x in ranked),
                                  "meets_min_tasks": int(r[field] >= args.min_tasks),
                                  "smallest_k_meeting_min_tasks": int(k == smallest[by] and r[field] >= args.min_tasks)})
                seen.add((by, frozenset(r["predicates"])))
    pc = coverage(proposed, ok, totals)
    best_rows.append({"ranking": "proposed", "k": len(proposed), "rank": "", **pc,
                      "predicates": "+".join(pc["predicates"]), "n_sets_tied_at_max": "",
                      "meets_min_tasks": int(pc["n_full_syntactic"] >= args.min_tasks),
                      "smallest_k_meeting_min_tasks": ""})
    best_fields = ["ranking", "k", "rank", "predicates", "n_full_syntactic", "n_full_logical", "n_partial",
                   "n_untouched", "template_coverage_pct", "mean_task_template_coverage_pct",
                   "grounded_atom_coverage_pct", "n_sets_tied_at_max", "meets_min_tasks",
                   "smallest_k_meeting_min_tasks", "full_syntactic_task_ids", "logical_only_task_ids",
                   "partial_task_ids"]
    write_csv(os.path.join(out_dir, "best_combinations.csv"), best_rows, best_fields)

    # ---------------- proposed-set evaluation vs. best same-size alternatives
    proposed_eval = evaluate_set(proposed, ok, by_id, totals, universe, all_rows_by_k)
    rivals = []
    for r in sorted(all_rows_by_k.get(len(proposed), []), key=lambda x: rank_key(x, "syntactic"))[:5]:
        if frozenset(r["predicates"]) == proposed:
            continue
        rivals.append({"set": r["predicates"], "n_full_syntactic": r["n_full_syntactic"],
                       "n_full_logical": r["n_full_logical"], "n_partial": r["n_partial"],
                       "template_coverage_pct": r["template_coverage_pct"],
                       "full_syntactic_task_ids": r["full_syntactic_task_ids"],
                       "diversity_of_fully_covered": diversity(r["full_syntactic_task_ids"], by_id)})
    proposed_eval["best_same_size_alternatives"] = rivals
    for by in ("syntactic", "logical"):
        k = smallest[by]
        if k:
            field = "n_full_" + by
            top = sorted(all_rows_by_k[k], key=lambda r: rank_key(r, by))[0]
            proposed_eval[f"smallest_set_meeting_{args.min_tasks}_{by}"] = {
                "k": k, "best_set": top["predicates"], field: top[field],
                "n_sets_meeting": sum(r[field] >= args.min_tasks for r in all_rows_by_k[k]),
                "diversity_of_fully_covered": diversity(
                    top["full_syntactic_task_ids"] if by == "syntactic"
                    else sorted(top["full_syntactic_task_ids"] + top["logical_only_task_ids"]), by_id)}
    with open(os.path.join(out_dir, "proposed_set_evaluation.json"), "w") as f:
        json.dump(proposed_eval, f, indent=2)

    # ---------------- task details
    details = {
        "domain": domain_name,
        "definition_index": DEFINITION_INDEX,
        "task_data": os.path.relpath(task_data_path, repo_root),
        "notes": {
            "templates": "atomic formula nodes in the lifted goal tree (quantifiers not expanded)",
            "grounded_atoms": "Predicate leaves of the goal compiled via bddl.activity.get_goal_conditions"
                              "(generate_ground_options=False); quantifiers expanded over declared :objects",
            "polarity": "'-' = under an odd number of negations (not / imply antecedent)",
            "operators": "counted inside the goal; the implicit top-level (and ...) stripped by "
                         "parse_problem is not counted",
            "logical_alternatives": "minimal predicate-type sets sufficient for a sound verifier "
                                    "(evaluator semantics: forn = exactly N)",
            "logical_alternatives_forn_at_least": "same, reading forn as 'at least N'",
            "family": "heuristic single label from goal predicate types (see FAMILY_RULES in the script)",
        },
        "tasks": [{k: v for k, v in r.items() if not k.startswith("_")} for r in records],
    }
    with open(os.path.join(out_dir, "task_details.json"), "w") as f:
        json.dump(details, f, indent=2)

    # ---------------- parse errors / warnings (header always written)
    write_csv(os.path.join(out_dir, "parse_errors.csv"),
              sorted(issues, key=lambda i: (i["severity"] != "error", i["task_id"], i["stage"], i["message"])),
              ["task_id", "stage", "severity", "message"])

    # ---------------- summary
    n_err_tasks = len({i["task_id"] for i in issues if i["severity"] == "error" and i["stage"] != "goal_truncation"})
    truncated = [r for r in ok if r["dropped_goal_expressions"]]
    n_warn = sum(i["severity"] == "warning" for i in issues)
    L = []
    L.append(f"BDDL goal-predicate coverage | {len(task_list)} challenge tasks | problem{DEFINITION_INDEX}.bddl | "
             f"domain {domain_name}")
    L.append(f"Parsed OK: {len(ok)}/{len(task_list)} | tasks with other errors: {n_err_tasks} | "
             f"silent goal truncations: {len(truncated)} | warnings: {n_warn} (see parse_errors.csv)")
    for r in truncated:
        L.append(f"  TRUNCATED {r['task_id']}: evaluator ignores {' '.join(r['dropped_goal_expressions'])} "
                 f"-> evaluator needs {fmt_set(r['predicate_types'])}, "
                 f"full file needs {fmt_set(r['predicate_types_including_dropped'])}")
    L.append(f"Goal predicate types used: {len(universe)} of {len(domain_predicates)} domain predicates | "
             f"templates: {totals['templates']} | grounded atom leaves: {totals['grounded']} "
             f"({sum(r['n_distinct_grounded_atoms'] for r in ok)} distinct)")
    op_tasks = {op: sum(r["operators"][op] > 0 for r in ok) for op in OPERATORS}
    L.append("Operators (tasks using): " + ", ".join(f"{op} {n}" for op, n in op_tasks.items()))
    flag_counts = collections.Counter(f for r in ok for f in r["complexity_flags"])
    L.append("Complexity flags (tasks): " + ", ".join(f"{f} {n}" for f, n in sorted(flag_counts.items())))
    L.append("")
    L.append("Predicate frequency (tasks | +templates/-templates | arity):")
    for r in freq_rows:
        if r["n_tasks"]:
            L.append(f"  {r['rank']:>2}. {r['predicate']:<11} {r['n_tasks']:>3} tasks | "
                     f"+{r['positive_templates']:<3} -{r['negative_templates']:<3} | arity {r['arity']}"
                     f"{'  (negative-only in ' + str(r['n_tasks_negative_only']) + ' tasks)' if r['n_tasks_negative_only'] else ''}")
    L.append(f"  Unused in challenge goals: {', '.join(sorted(r['predicate'] for r in freq_rows if not r['n_tasks']))}")
    L.append("")
    L.append("Best k-sets (full syntactic | full logical | partial | template coverage):")
    for k in sorted(all_rows_by_k):
        top = sorted(all_rows_by_k[k], key=lambda r: rank_key(r, "syntactic"))[0]
        n_tie = sum(r["n_full_syntactic"] == top["n_full_syntactic"] for r in all_rows_by_k[k])
        topl = sorted(all_rows_by_k[k], key=lambda r: rank_key(r, "logical"))[0]
        L.append(f"  k={k}: {fmt_set(top['predicates']):<52} {top['n_full_syntactic']:>3} | "
                 f"{top['n_full_logical']:>3} | {top['n_partial']:>3} | {top['template_coverage_pct']:>5}%"
                 f"{'  (' + str(n_tie) + ' sets tied)' if n_tie > 1 else ''}")
        if frozenset(topl["predicates"]) != frozenset(top["predicates"]):
            L.append(f"        best by logical: {fmt_set(topl['predicates'])} -> {topl['n_full_logical']} logical")
    for by in ("syntactic", "logical"):
        k = smallest[by]
        if k is None:
            L.append(f"No set of size <= {args.max_k} covers >= {args.min_tasks} tasks ({by}).")
            continue
        field = "n_full_" + by
        meeting = sorted((r for r in all_rows_by_k[k] if r[field] >= args.min_tasks), key=lambda r: rank_key(r, by))
        L.append(f"Smallest set with >= {args.min_tasks} fully covered tasks ({by}): k={k}, "
                 f"{len(meeting)} set(s): " + "; ".join(f"{fmt_set(r['predicates'])} ({r[field]})" for r in meeting[:6])
                 + (" ..." if len(meeting) > 6 else ""))
    L.append("")
    pcov = proposed_eval["coverage"]
    L.append(f"Proposed {fmt_set(proposed)}: full syntactic {pcov['n_full_syntactic']}, full logical "
             f"{pcov['n_full_logical']}, partial {pcov['n_partial']}, untouched {pcov['n_untouched']}, "
             f"template coverage {pcov['template_coverage_pct']}%")
    rk = proposed_eval.get("rank_among_same_size_sets")
    if rk:
        L.append(f"  Rank among {rk['n_sets']} {len(proposed)}-sets: {rk['n_strictly_better_syntactic']} strictly better, "
                 f"{rk['n_tied_syntactic_incl_self']} tied (syntactic)")
    L.append("  Unique contribution (tasks lost if removed, syntactic/logical): " + ", ".join(
        f"{p} {v['tasks_lost_if_removed_syntactic']}/{v['tasks_lost_if_removed_logical']}"
        for p, v in proposed_eval["unique_contribution"].items()))
    L.append("  Member polarity (+templates/-templates, negative-only tasks): " + ", ".join(
        f"{p} +{v['positive_templates']}/-{v['negative_templates']} ({v['n_tasks_negative_only']})"
        for p, v in proposed_eval["polarity_of_members"].items()))
    L.append("  Best additions (gain syntactic/logical): " + ", ".join(
        f"{a['add']} +{a['gain_syntactic']}/+{a['gain_logical']}" for a in proposed_eval["marginal_additions"][:5]))
    L.append("  Best single swaps: " + ", ".join(
        f"-{s['drop']} +{s['add']} -> {s['n_full_syntactic']}" for s in proposed_eval["best_single_swaps"][:4]))
    d = proposed_eval["diversity_of_fully_covered"]
    if d.get("n_tasks"):
        L.append(f"  Fully covered tasks: {d['n_scene_models']} scenes, {d['n_room_types']} room types, "
                 f"{d['n_goal_object_categories']} goal object categories, {d['n_receptacle_categories']} receptacle "
                 f"categories, median {d['median_templates_per_task']} templates/task")
        L.append(f"  IDs: {', '.join(pcov['full_syntactic_task_ids'])}")
        if pcov["logical_only_task_ids"]:
            L.append(f"  Logical-only (sound verifier via one branch): {', '.join(pcov['logical_only_task_ids'])}")
    if truncated:
        L.append("")
        L.append("Sensitivity to dropped goal clauses (full syntactic: evaluator view -> including dropped clauses):")
        checks = [proposed] + [frozenset(sorted(all_rows_by_k[k], key=lambda r: rank_key(r, "syntactic"))[0]
                                         ["predicates"]) for k in sorted(all_rows_by_k)]
        for S in dict.fromkeys(checks):
            a = sum(r["_types"] <= S for r in ok)
            b = sum(frozenset(r["predicate_types_including_dropped"]) <= S for r in ok)
            L.append(f"  {fmt_set(S):<52} {a} -> {b}")
    summary = "\n".join(L)
    print(summary)
    with open(os.path.join(out_dir, "summary.txt"), "w") as f:
        f.write(summary + "\n")

    meta = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "git_commit": args.git_commit,
        "git_tracked_changes": args.git_dirty,
        "python": sys.version,
        "platform": platform.platform(),
        "bddl_module_dir": bddl_dir,
        "domain_file": os.path.relpath(get_domain_filename(DOMAIN), repo_root),
        "domain_file_sha256": sha256_file(get_domain_filename(DOMAIN)),
        "task_data": os.path.relpath(task_data_path, repo_root),
        "task_data_sha256": sha256_file(task_data_path),
        "script_sha256": sha256_file(os.path.abspath(__file__)),
        "args": vars(args),
        "n_combinations_evaluated": sum(len(v) for v in all_rows_by_k.values()),
        "combination_universe": universe_sorted,
    }
    with open(os.path.join(out_dir, "run_metadata.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"\nWrote {len(OUTPUT_FILES)} files to {out_dir}")


if __name__ == "__main__":
    main()
