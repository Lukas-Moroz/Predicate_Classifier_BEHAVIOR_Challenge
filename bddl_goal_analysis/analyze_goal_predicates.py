#!/usr/bin/env python
"""Static BDDL goal-predicate analysis for the BEHAVIOR challenge tasks.

Parses the goal of every task in ``docs/challenge/task_data.json`` with
``bddl.parsing.parse_problem``, walks the nested goal expression (quantifiers,
connectives, negation), and asks: which small set of BDDL predicate *types*
is enough to express complete task goals?

Outputs (written to ``--out-dir``; existing files are never overwritten unless
``--overwrite`` is given):

  predicate_frequency.csv       predicate-level frequency ranking (all domain predicates)
  task_predicate_matrix.csv     task x predicate matrix (cell = number of goal templates)
  task_details.json             full per-task inventory
  best_combinations.csv         top predicate-type combinations of size 1..max_k
  all_combinations.csv          every combination of size 1..max_k (counts only)
  proposed_set_evaluation.json  evaluation of the proposed predicate set (--proposed)
  parse_errors.csv              parse failures and validation warnings
  summary.txt                   the terminal summary
  run_metadata.json             provenance (commit, file hashes, versions)

Static analysis only: no OmniGibson, no simulator, no GPU.

Terminology
-----------
predicate type      a BDDL predicate name, e.g. ``inside``.
predicate template  one atomic formula in the *lifted* goal, e.g.
                    ``(inside ?can__of__soda.n.01 ?ashcan.n.01_1)`` under a forall.
grounded atom       a predicate applied to concrete object instances after
                    expanding quantifiers over the declared ``:objects``, e.g.
                    ``(inside can__of__soda.n.01_2 ashcan.n.01_1)``.
syntactic coverage  every predicate type that appears anywhere in the goal is
                    in the set (the goal can be evaluated exactly).
logical coverage    at least one minimal disjunctive branch of the goal (after
                    pushing negations inward) uses only predicate types in the
                    set (a sufficient condition for success can be checked).
"""

from __future__ import annotations

import argparse
import collections
import contextlib
import copy
import csv
import datetime
import glob
import hashlib
import itertools
import json
import os
import platform
import signal
import statistics
import sys

import bddl
from bddl.condition_evaluation import compile_state
from bddl.config import get_definition_filename, get_domain_filename
from bddl.object_taxonomy import ObjectTaxonomy
from bddl.parsing import parse_domain, parse_problem

DOMAIN = "behavior-1k"
DEFINITION_INDEX = 0

CONNECTIVES = ("and", "or", "not", "imply")
QUANTIFIERS = ("forall", "exists", "forn", "forpairs", "fornpairs")
OPERATORS = CONNECTIVES + QUANTIFIERS

# Hand annotation used only for grouping and reporting. It does not change any
# coverage number.
PREDICATE_KIND = {
    "inside": "spatial_relation",
    "ontop": "spatial_relation",
    "nextto": "spatial_relation",
    "under": "spatial_relation",
    "touching": "spatial_relation",
    "overlaid": "spatial_relation",
    "draped": "spatial_relation",
    "attached": "attachment",
    "open": "articulation",
    "toggled_on": "device_state",
    "broken": "object_state",
    "folded": "deformable_state",
    "unfolded": "deformable_state",
    "cooked": "thermal_state",
    "frozen": "thermal_state",
    "hot": "thermal_state",
    "on_fire": "thermal_state",
    "covered": "substance_relation",
    "filled": "substance_relation",
    "contains": "substance_relation",
    "saturated": "substance_relation",
    "insource": "substance_relation",
    "real": "existence",
    "future": "existence",
    "inroom": "scene_membership",
    "grasped": "agent_relation",
}
SPATIAL = {p for p, k in PREDICATE_KIND.items() if k == "spatial_relation"}
SUBSTANCE_PREDICATES = {"filled", "contains", "saturated", "insource"}
THERMAL = {"cooked", "frozen", "hot", "on_fire"}
EXISTENCE = {"real", "future"}

DEFAULT_PROPOSED = ("inside", "ontop", "nextto", "open")

OUTPUT_FILES = (
    "predicate_frequency.csv",
    "task_predicate_matrix.csv",
    "task_details.json",
    "best_combinations.csv",
    "all_combinations.csv",
    "proposed_set_evaluation.json",
    "parse_errors.csv",
    "summary.txt",
    "run_metadata.json",
)


class GoalStructureError(Exception):
    """The parsed goal does not have the shape BDDL's evaluator expects."""


class Timeout(Exception):
    pass


@contextlib.contextmanager
def time_limit(seconds):
    def handler(signum, frame):
        raise Timeout(f"exceeded {seconds}s")

    old = signal.signal(signal.SIGALRM, handler)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)


def sexpr(expr):
    if isinstance(expr, list):
        return "(" + " ".join(sexpr(e) for e in expr) + ")"
    return str(expr)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fmt_set(s):
    return "+".join(sorted(s))


# ---------------------------------------------------------------------------
# Predicate-type requirement alternatives (a DNF over predicate types)
# ---------------------------------------------------------------------------


def minimize(sets):
    """Deduplicate and drop any set that strictly contains another."""
    uniq = {frozenset(s) for s in sets}
    minimal = [s for s in uniq if not any(o < s for o in uniq)]
    return sorted(minimal, key=lambda s: (len(s), sorted(s)))


def product_union(alt_lists):
    """Conjunction: choose one alternative from every child and take the union."""
    result = [frozenset()]
    for alts in alt_lists:
        result = minimize(a | b for a in result for b in alts)
    return result


def quantifier_parts(expr):
    """Return ``([(var_label, category), ...], body, count)`` for a quantifier node.

    Layouts produced by the parser (and consumed by bddl.condition_evaluation):
      (forall    (?x - C) body)
      (exists    (?x - C) body)
      (forn      (N) (?x - C) body)
      (forpairs  (?x - C1) (?y - C2) body)
      (fornpairs (N) (?x - C1) (?y - C2) body)
    """
    op = expr[0]
    count = None
    expected_len = {"forall": 3, "exists": 3, "forn": 4, "forpairs": 4, "fornpairs": 5}[op]
    if len(expr) != expected_len:
        raise GoalStructureError(f"{op} expects {expected_len - 1} arguments: {sexpr(expr)}")
    if op in ("forall", "exists"):
        bindings, body = [expr[1]], expr[2]
    elif op == "forn":
        count, bindings, body = expr[1], [expr[2]], expr[3]
    elif op == "forpairs":
        bindings, body = [expr[1], expr[2]], expr[3]
    else:
        count, bindings, body = expr[1], [expr[2], expr[3]], expr[4]
    if count is not None:
        if not (isinstance(count, list) and len(count) == 1 and str(count[0]).isdigit()):
            raise GoalStructureError(f"{op} has a malformed count {sexpr(count)}")
        count = int(count[0])
    parsed = []
    for b in bindings:
        if not (isinstance(b, list) and len(b) == 3 and b[1] == "-" and isinstance(b[0], str) and b[0].startswith("?")):
            raise GoalStructureError(f"{op} has a malformed binding {sexpr(b)}")
        parsed.append((b[0].strip("?"), b[2]))
    if not (isinstance(body, list) and body and isinstance(body[0], str)):
        raise GoalStructureError(f"{op} has a malformed body {sexpr(body)}")
    return parsed, body, count


def type_alternatives(expr, positive=True):
    """Minimal sets of predicate types, any one of which suffices to express the goal.

    Negations are pushed inward (De Morgan), so ``not (or A B)`` needs both A and B,
    while ``or A B`` needs only one. Quantifiers do not change which predicate types
    are needed: choosing the same branch for every bound object is always sufficient,
    and mixed choices only add types.
    """
    op = expr[0]
    if op == "not":
        return type_alternatives(expr[1], not positive)
    if op in ("and", "or"):
        child_alts = [type_alternatives(c, positive) for c in expr[1:]]
        if (op == "and") == positive:
            return product_union(child_alts)
        return minimize(itertools.chain.from_iterable(child_alts))
    if op == "imply":  # (imply A B) == (or (not A) B)
        a, b = expr[1], expr[2]
        if positive:
            return minimize(itertools.chain(type_alternatives(a, False), type_alternatives(b, True)))
        return product_union([type_alternatives(a, True), type_alternatives(b, False)])
    if op in QUANTIFIERS:
        _, body, _ = quantifier_parts(expr)
        return type_alternatives(body, positive)
    return [frozenset([op])]


def syntactic_types(expr):
    """All predicate types appearing anywhere below ``expr``."""
    op = expr[0]
    if op in ("not", "and", "or", "imply"):
        return set().union(*[syntactic_types(c) for c in expr[1:]]) if len(expr) > 1 else set()
    if op in QUANTIFIERS:
        return syntactic_types(quantifier_parts(expr)[1])
    return {op}


# ---------------------------------------------------------------------------
# Goal walker
# ---------------------------------------------------------------------------


def make_synset_kind(taxonomy):
    cache = {}

    def kind(category):
        if category is None:
            return "unresolved"
        if category not in cache:
            if not taxonomy.is_valid_synset(category):
                cache[category] = "unknown_synset"
            elif taxonomy.has_ability(category, "substance"):
                cache[category] = "substance"
            elif taxonomy.has_ability(category, "sceneObject"):
                cache[category] = "scene_object"
            else:
                cache[category] = "object"
        return cache[category]

    return kind


class TaskGoalWalker:
    """Walks one task's parsed goal and records templates, operators and groundings."""

    def __init__(self, task_id, objects, domain_predicates, synset_kind, issues):
        self.task_id = task_id
        self.objects = objects
        self.inst2cat = {inst: cat for cat, insts in objects.items() for inst in insts}
        self.domain_predicates = domain_predicates
        self.synset_kind = synset_kind
        self.issues = issues
        self.templates = []
        self.operator_counts = collections.Counter()
        self.ground_atoms = collections.defaultdict(set)
        self.disjunctions = []
        self.flags = set()
        self.max_depth = 0
        self.max_quantifier_depth = 0

    def issue(self, severity, code, message, detail=""):
        self.issues.append(
            dict(task_id=self.task_id, severity=severity, stage="validate", code=code, message=message, detail=detail)
        )

    def walk(self, expr, conjunct, negated=False, path=(), bindings=None, depth=0, qdepth=0, in_disj=False, in_count=False):
        bindings = bindings or {}
        self.max_depth = max(self.max_depth, depth)
        self.max_quantifier_depth = max(self.max_quantifier_depth, qdepth)
        if not (isinstance(expr, list) and expr and isinstance(expr[0], str)):
            raise GoalStructureError(f"expected '(head ...)', got {sexpr(expr)}")
        op = expr[0]
        rec = dict(conjunct=conjunct, path=path, bindings=bindings, depth=depth + 1, qdepth=qdepth)
        if op not in OPERATORS:
            self._atom(expr, conjunct, negated, path, bindings, in_disj, in_count)
            return
        self.operator_counts[op] += 1
        if op == "not":
            if len(expr) != 2:
                raise GoalStructureError(f"'not' expects one argument: {sexpr(expr)}")
            if expr[1] and expr[1][0] in OPERATORS:
                self.flags.add("negated_compound_expression")
            self.walk(expr[1], negated=not negated, path=path + ("not",), in_disj=in_disj, in_count=in_count, **_sub(rec))
        elif op in ("and", "or"):
            effective_or = (op == "or") != negated
            if effective_or and len(expr) > 2:
                branch_types = [sorted(syntactic_types(c)) for c in expr[1:]]
                heterogeneous = len({tuple(b) for b in branch_types}) > 1
                self.disjunctions.append(
                    dict(
                        conjunct=conjunct,
                        operator=op,
                        effective_operator="or",
                        n_branches=len(expr) - 1,
                        branch_predicate_types=branch_types,
                        predicate_heterogeneous=heterogeneous,
                        expression=sexpr(["not", expr] if negated else expr),
                    )
                )
                self.flags.add("disjunction_" + ("predicate_heterogeneous" if heterogeneous else "predicate_homogeneous"))
            for c in expr[1:]:
                self.walk(
                    c,
                    negated=negated,
                    path=path + (op,),
                    in_disj=in_disj or (effective_or and len(expr) > 2),
                    in_count=in_count,
                    **_sub(rec),
                )
        elif op == "imply":
            if len(expr) != 3:
                raise GoalStructureError(f"'imply' expects two arguments: {sexpr(expr)}")
            self.flags.add("implication")
            self.disjunctions.append(
                dict(
                    conjunct=conjunct,
                    operator="imply",
                    effective_operator="or" if not negated else "and",
                    n_branches=2,
                    branch_predicate_types=[sorted(syntactic_types(expr[1])), sorted(syntactic_types(expr[2]))],
                    predicate_heterogeneous=syntactic_types(expr[1]) != syntactic_types(expr[2]),
                    expression=sexpr(expr),
                )
            )
            disj = in_disj or not negated  # (imply A B) == (or (not A) B); negated it is a conjunction
            self.walk(expr[1], negated=not negated, path=path + ("imply",), in_disj=disj, in_count=in_count, **_sub(rec))
            self.walk(expr[2], negated=negated, path=path + ("imply",), in_disj=disj, in_count=in_count, **_sub(rec))
        else:
            variables, body, count = quantifier_parts(expr)
            new_bindings = dict(bindings)
            for var, cat in variables:
                if cat not in self.objects:
                    self.issue(
                        "error",
                        "quantified_category_not_declared",
                        f"{op} quantifies over '{cat}', which has no declared instances",
                        sexpr(expr),
                    )
                elif not self.objects[cat]:
                    self.issue("warning", "quantified_category_empty", f"{op} over '{cat}' is vacuous", sexpr(expr))
                new_bindings[var] = cat
            if qdepth >= 1:
                self.flags.add("nested_quantifiers")
            if op == "exists" and not negated:
                self.flags.add("existential_object_choice")
            if op in ("forn", "fornpairs"):
                self.flags.add("exact_count_quantifier")
                n_candidates = 1
                for _, cat in variables:
                    n_candidates *= len(self.objects.get(cat, []))
                if count is not None and count > n_candidates:
                    self.issue("warning", "count_exceeds_candidates", f"{op} N={count} > {n_candidates} candidates", sexpr(expr))
            if op in ("forpairs", "fornpairs"):
                self.flags.add("pairwise_matching_quantifier")
            self.walk(
                body,
                conjunct,
                negated=negated,
                path=path + (op,),
                bindings=new_bindings,
                depth=depth + 1,
                qdepth=qdepth + 1,
                in_disj=in_disj,
                in_count=in_count or op in ("forn", "fornpairs"),
            )

    def _atom(self, expr, conjunct, negated, path, bindings, in_disj, in_count):
        pred, args = expr[0], expr[1:]
        arity = None
        if pred not in self.domain_predicates:
            self.issue("error", "unknown_predicate", f"'{pred}' is not declared in domain {DOMAIN}", sexpr(expr))
        else:
            arity = len(self.domain_predicates[pred])
            if len(args) != arity:
                self.issue("error", "arity_mismatch", f"'{pred}' has {len(args)} args, domain arity {arity}", sexpr(expr))
        roles, cats, kinds, choices = [], [], [], []
        for a in args:
            if not isinstance(a, str):
                raise GoalStructureError(f"nested expression used as an argument: {sexpr(expr)}")
            name = a.strip("?")
            if name in bindings:  # quantifier-bound variable (innermost binding wins, as in BDDL)
                cat = bindings[name]
                roles.append("bound_variable")
                choices.append(list(self.objects.get(cat, [])))
            elif name in self.inst2cat:
                cat = self.inst2cat[name]
                roles.append("instance")
                choices.append([name])
            else:
                cat = None
                roles.append("unresolved")
                choices.append([])
                self.issue("error", "unresolved_argument", f"argument '{a}' is neither bound nor declared", sexpr(expr))
            cats.append(cat)
            kinds.append(self.synset_kind(cat))
        # Like BDDL, self-pairs are kept: (forall (?log - log) (touching ?log log_1)) grounds touching(log_1, log_1).
        ground = set(itertools.product(*choices))
        if any(len(set(g)) < len(g) for g in ground):
            self.flags.add("self_referential_grounding")
        self.ground_atoms[pred].update(ground)
        if pred in EXISTENCE:
            self.flags.add("existence_predicate")
        if "substance" in kinds:
            self.flags.add("substance_argument")
        if negated:
            self.flags.add("negative_goal_atoms")
        self.templates.append(
            dict(
                conjunct=conjunct,
                template=sexpr(expr),
                predicate=pred,
                arity=arity,
                polarity="negative" if negated else "positive",
                directly_negated=bool(path) and path[-1] == "not",
                arg_roles=roles,
                arg_categories=cats,
                arg_kinds=kinds,
                operator_context=list(path),
                under_disjunction=in_disj,
                under_exact_count=in_count,
                n_grounded_atoms=len(ground),
            )
        )


def _sub(rec):
    """Keyword arguments shared by recursive walk calls."""
    return dict(conjunct=rec["conjunct"], bindings=rec["bindings"], depth=rec["depth"], qdepth=rec["qdepth"])


# ---------------------------------------------------------------------------
# Cross-check against bddl.condition_evaluation's own grounding
# ---------------------------------------------------------------------------


def bddl_crosscheck(goal, objects, timeout_s):
    """Compile the goal with BDDL and project its ground options onto predicate types."""
    scope = {inst: inst for insts in objects.values() for inst in insts}
    with time_limit(timeout_s):
        heads = compile_state(copy.deepcopy(goal), scope=scope, object_map=objects, generate_ground_options=True)
        per_head = []
        atoms = set()
        n_options = []
        for head in heads:
            options = head.flattened_condition_options
            n_options.append(len(options))
            type_sets = set()
            for option in options:
                types = set()
                for lit in option:
                    atom = lit[1] if lit[0] == "not" else lit
                    types.add(atom[0])
                    atoms.add(tuple(atom))
                type_sets.add(frozenset(types))
            per_head.append(minimize(type_sets))
    return product_union(per_head), atoms, n_options


# ---------------------------------------------------------------------------
# Per-task analysis
# ---------------------------------------------------------------------------


def family_of(types, polarity_by_pred):
    """Heuristic task family from the predicate types used (documented in README)."""
    t = set(types)
    if t & EXISTENCE:
        return "object_transformation"
    if t & THERMAL:
        return "thermal_state_change"
    if "covered" in t:
        return "cleaning" if polarity_by_pred["covered"] == {"negative"} else "applying_substance"
    if t & SUBSTANCE_PREDICATES:
        return "substance_containment"
    if "attached" in t:
        return "attachment"
    if "toggled_on" in t:
        return "device_toggling"
    if t & {"folded", "unfolded"}:
        return "deformable_manipulation"
    if "open" in t:
        return "pick_place_with_articulation" if t & SPATIAL else "articulation_only"
    if "inside" in t:
        return "containment_pick_place"
    if "ontop" in t:
        return "surface_placement"
    if t <= SPATIAL:
        return "spatial_arrangement"
    return "other"


def analyze_task(task, repo_root, domain_predicates, synset_kind, issues, timeout_s):
    tid = task["id"]
    rec = dict(
        task_id=tid,
        task_name=task.get("name"),
        instruction=task.get("instruction"),
        scene_model=task.get("scene_model"),
        rooms=task.get("rooms", []),
        parse_ok=False,
    )
    path = get_definition_filename(tid, DEFINITION_INDEX)
    rec["problem_file"] = os.path.relpath(path, repo_root)
    rec["n_problem_definitions"] = len(glob.glob(os.path.join(os.path.dirname(path), "problem*.bddl")))
    if not os.path.exists(path):
        issues.append(dict(task_id=tid, severity="error", stage="load", code="missing_problem_file", message=path, detail=""))
        return rec
    rec["problem_sha256"] = sha256_file(path)
    try:
        problem_name, objects, _init, goal = parse_problem(tid, DEFINITION_INDEX, DOMAIN)
    except Exception as e:  # record every parser failure and keep going
        issues.append(dict(task_id=tid, severity="error", stage="parse", code=type(e).__name__, message=str(e), detail=""))
        return rec
    rec["problem_name"] = problem_name
    rec["n_object_instances"] = sum(len(v) for v in objects.values())
    rec["object_categories"] = {cat: len(insts) for cat, insts in sorted(objects.items())}
    if not goal:
        issues.append(dict(task_id=tid, severity="error", stage="parse", code="empty_goal", message="", detail=""))
        return rec

    walker = TaskGoalWalker(tid, objects, domain_predicates, synset_kind, issues)
    try:
        for i, conj in enumerate(goal):
            walker.walk(conj, i)
        alternatives = product_union([type_alternatives(c, True) for c in goal])
    except GoalStructureError as e:
        issues.append(dict(task_id=tid, severity="error", stage="validate", code="malformed_goal", message=str(e), detail=""))
        return rec

    templates = walker.templates
    types = sorted({t["predicate"] for t in templates})
    per_pred = {}
    polarity_by_pred = collections.defaultdict(set)
    for p in types:
        tp = [t for t in templates if t["predicate"] == p]
        pols = {t["polarity"] for t in tp}
        polarity_by_pred[p] = pols
        per_pred[p] = dict(
            arity=len(domain_predicates.get(p, {})) if p in domain_predicates else None,
            kind=PREDICATE_KIND.get(p, "unannotated"),
            n_templates=len(tp),
            n_positive_templates=sum(t["polarity"] == "positive" for t in tp),
            n_negative_templates=sum(t["polarity"] == "negative" for t in tp),
            n_grounded_atoms=len(walker.ground_atoms[p]),
            only_under_disjunction=all(t["under_disjunction"] for t in tp),
            arg_category_signatures=sorted({" , ".join(str(c) for c in t["arg_categories"]) for t in tp}),
            arg_kind_signatures=sorted({"-".join(t["arg_kinds"]) for t in tp}),
        )
    syntactic = frozenset(types)
    rec.update(
        parse_ok=True,
        n_top_level_conjuncts=len(goal),
        goal_sexpr=[sexpr(c) for c in goal],
        predicate_types=types,
        n_predicate_types=len(types),
        predicates=per_pred,
        n_template_occurrences=len(templates),
        n_unique_templates=len({(t["polarity"], t["template"]) for t in templates}),
        n_positive_templates=sum(t["polarity"] == "positive" for t in templates),
        n_negative_templates=sum(t["polarity"] == "negative" for t in templates),
        n_grounded_atoms=sum(len(v) for v in walker.ground_atoms.values()),
        operator_counts=dict(sorted(walker.operator_counts.items())),
        quantifiers_used=sorted(op for op in walker.operator_counts if op in QUANTIFIERS),
        connectives_used=sorted(op for op in walker.operator_counts if op in CONNECTIVES),
        max_nesting_depth=walker.max_depth,
        max_quantifier_depth=walker.max_quantifier_depth,
        requirement_alternatives=[sorted(a) for a in alternatives],
        syntactic_equals_logical=alternatives == [syntactic],
        disjunctions=walker.disjunctions,
        flags=sorted(walker.flags),
        family=family_of(types, polarity_by_pred),
        templates=templates,
    )

    # Independent cross-check with BDDL's own compiler/grounder.
    try:
        bddl_alts, bddl_atoms, n_options = bddl_crosscheck(goal, objects, timeout_s)
        own_atoms = {(p,) + g for p, gs in walker.ground_atoms.items() for g in gs}
        rec["bddl_crosscheck"] = dict(
            ok=True,
            n_ground_options_per_conjunct=n_options,
            requirement_alternatives=[sorted(a) for a in bddl_alts],
            alternatives_match=bddl_alts == alternatives,
            n_ground_atoms=len(bddl_atoms),
            ground_atoms_match=bddl_atoms == own_atoms,
        )
        if bddl_alts != alternatives:
            issues.append(
                dict(
                    task_id=tid,
                    severity="warning",
                    stage="crosscheck",
                    code="alternatives_mismatch",
                    message=f"lifted={[sorted(a) for a in alternatives]} bddl={[sorted(a) for a in bddl_alts]}",
                    detail="",
                )
            )
        if bddl_atoms != own_atoms:
            issues.append(
                dict(
                    task_id=tid,
                    severity="warning",
                    stage="crosscheck",
                    code="ground_atoms_mismatch",
                    message=f"own={len(own_atoms)} bddl={len(bddl_atoms)}",
                    detail=f"only_own={sorted(own_atoms - bddl_atoms)[:5]} only_bddl={sorted(bddl_atoms - own_atoms)[:5]}",
                )
            )
    except (Timeout, MemoryError, Exception) as e:  # cross-check is advisory; never fatal
        rec["bddl_crosscheck"] = dict(ok=False, error=f"{type(e).__name__}: {e}")
        issues.append(dict(task_id=tid, severity="warning", stage="crosscheck", code=type(e).__name__, message=str(e), detail=""))
    return rec


# ---------------------------------------------------------------------------
# Coverage
# ---------------------------------------------------------------------------


def coverage(pred_set, tasks, totals):
    s = frozenset(pred_set)
    full_syn, full_log, part_syn, part_log = [], [], [], []
    tmpl = ground = 0
    for t in tasks:
        types = t["_types"]
        inter = types & s
        if types <= s:
            full_syn.append(t["task_id"])
        elif inter:
            part_syn.append(t["task_id"])
        if any(a <= s for a in t["_alts"]):
            full_log.append(t["task_id"])
        elif inter:
            part_log.append(t["task_id"])
        tmpl += sum(t["_tmpl"][p] for p in inter)
        ground += sum(t["_ground"][p] for p in inter)
    n = len(tasks)
    return dict(
        predicates=fmt_set(s),
        k=len(s),
        n_full_logical=len(full_log),
        n_full_syntactic=len(full_syn),
        n_partial_logical=len(part_log),
        n_partial_syntactic=len(part_syn),
        n_untouched=n - len(full_log) - len(part_log),
        pct_templates_covered=round(100.0 * tmpl / totals["templates"], 2),
        pct_grounded_atoms_covered=round(100.0 * ground / totals["ground"], 2),
        _full_logical=full_log,
        _full_syntactic=full_syn,
        _partial_logical=part_log,
    )


def key_logical(r):
    return (-r["n_full_logical"], -r["n_full_syntactic"], -r["pct_templates_covered"], -r["pct_grounded_atoms_covered"], r["predicates"])


def key_syntactic(r):
    return (-r["n_full_syntactic"], -r["n_full_logical"], -r["pct_templates_covered"], -r["pct_grounded_atoms_covered"], r["predicates"])


RANKINGS = {"logical": (key_logical, "n_full_logical"), "syntactic": (key_syntactic, "n_full_syntactic")}


def diversity(task_ids, pred_set, by_id):
    """Object/environment diversity of the goal templates restricted to ``pred_set``."""
    tasks = [by_id[i] for i in task_ids]
    per_pred = {}
    all_cats = set()
    for p in sorted(pred_set):
        tp = [tm for t in tasks for tm in t["templates"] if tm["predicate"] == p]
        arg1 = collections.Counter(tm["arg_categories"][0] for tm in tp if tm["arg_categories"])
        arg2 = collections.Counter(tm["arg_categories"][1] for tm in tp if len(tm["arg_categories"]) > 1)
        pairs = {tuple(tm["arg_categories"]) for tm in tp}
        for tm in tp:
            all_cats.update(c for c in tm["arg_categories"] if c)
        per_pred[p] = dict(
            n_tasks=len({t["task_id"] for t in tasks if p in t["_types"]}),
            n_templates=len(tp),
            n_positive_templates=sum(tm["polarity"] == "positive" for tm in tp),
            n_negative_templates=sum(tm["polarity"] == "negative" for tm in tp),
            n_grounded_atoms=sum(t["_ground"][p] for t in tasks),
            n_distinct_arg1_categories=len(arg1),
            n_distinct_arg2_categories=len(arg2),
            n_distinct_category_tuples=len(pairs),
            arg_kinds=dict(collections.Counter("-".join(tm["arg_kinds"]) for tm in tp)),
            top_arg1_categories=arg1.most_common(8),
            top_arg2_categories=arg2.most_common(8),
        )
    ground_counts = [sum(t["_ground"][p] for p in pred_set) for t in tasks]
    return dict(
        n_tasks=len(tasks),
        n_scenes=len({t["scene_model"] for t in tasks}),
        scenes=dict(collections.Counter(t["scene_model"] for t in tasks).most_common()),
        rooms=dict(collections.Counter(r for t in tasks for r in t["rooms"]).most_common()),
        n_distinct_object_categories=len(all_cats),
        families=dict(collections.Counter(t["family"] for t in tasks).most_common()),
        grounded_atoms_per_task=dict(
            min=min(ground_counts) if ground_counts else 0,
            median=statistics.median(ground_counts) if ground_counts else 0,
            max=max(ground_counts) if ground_counts else 0,
        ),
        n_tasks_with_multiple_predicate_types=sum(len(t["_types"]) > 1 for t in tasks),
        per_predicate=per_pred,
    )


def closest_missing(t, s):
    """Smallest set of predicate types that must be added to ``s`` to cover task ``t`` logically."""
    missing = minimize(a - s for a in t["_alts"])
    return missing


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------


def write_csv(path, rows, fieldnames):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def read_git_commit(repo_root):
    try:
        head = open(os.path.join(repo_root, ".git", "HEAD")).read().strip()
        if not head.startswith("ref:"):
            return head
        ref = head.split(None, 1)[1]
        ref_path = os.path.join(repo_root, ".git", ref)
        if os.path.exists(ref_path):
            return open(ref_path).read().strip()
        for line in open(os.path.join(repo_root, ".git", "packed-refs")):
            if line.strip().endswith(ref):
                return line.split()[0]
    except OSError:
        pass
    return "unknown"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo-root", default=os.path.abspath(os.path.join(here, "..", "..")))
    ap.add_argument("--task-data", default=None, help="default: <repo>/docs/challenge/task_data.json")
    ap.add_argument("--out-dir", default=os.path.join(here, "results"))
    ap.add_argument("--max-k", type=int, default=6)
    ap.add_argument("--top-n", type=int, default=10, help="combinations kept per size and ranking")
    ap.add_argument("--threshold", type=int, default=20, help="full-coverage target (tasks)")
    ap.add_argument("--proposed", default=",".join(DEFAULT_PROPOSED))
    ap.add_argument("--crosscheck-timeout", type=int, default=120, help="seconds per task for the BDDL cross-check")
    ap.add_argument("--git-commit", default=None)
    ap.add_argument("--git-dirty", default=None, help="'yes'/'no' from the wrapper (tracked files only)")
    ap.add_argument("--overwrite", action="store_true", help="replace existing output files")
    args = ap.parse_args()

    repo_root = os.path.abspath(args.repo_root)
    task_data_path = args.task_data or os.path.join(repo_root, "docs", "challenge", "task_data.json")
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    existing = [f for f in OUTPUT_FILES if os.path.exists(os.path.join(out_dir, f))]
    if existing and not args.overwrite:
        sys.exit(f"Refusing to overwrite existing outputs in {out_dir}: {existing}. Pass --overwrite or use --out-dir.")

    with open(task_data_path) as f:
        task_list = json.load(f)["tasks"]
    _, _, _, _, domain_predicates = parse_domain(DOMAIN)
    synset_kind = make_synset_kind(ObjectTaxonomy())

    issues = []
    records = []
    seen = set()
    for task in task_list:
        if task["id"] in seen:
            issues.append(dict(task_id=task["id"], severity="warning", stage="load", code="duplicate_task_id", message="", detail=""))
            continue
        seen.add(task["id"])
        records.append(analyze_task(task, repo_root, domain_predicates, synset_kind, issues, args.crosscheck_timeout))

    ok = [r for r in records if r["parse_ok"]]
    for r in ok:  # private, set-valued helpers for the coverage computation
        r["_types"] = frozenset(r["predicate_types"])
        r["_alts"] = [frozenset(a) for a in r["requirement_alternatives"]]
        r["_tmpl"] = collections.Counter({p: v["n_templates"] for p, v in r["predicates"].items()})
        r["_ground"] = collections.Counter({p: v["n_grounded_atoms"] for p, v in r["predicates"].items()})
    by_id = {r["task_id"]: r for r in ok}
    totals = dict(templates=sum(r["n_template_occurrences"] for r in ok), ground=sum(r["n_grounded_atoms"] for r in ok))

    # ---------------- predicate frequency ----------------
    freq_rows = []
    for p in sorted(domain_predicates):
        users = [r for r in ok if p in r["_types"]]
        tps = [tm for r in ok for tm in r["templates"] if tm["predicate"] == p]
        freq_rows.append(
            dict(
                predicate=p,
                arity=len(domain_predicates[p]),
                kind=PREDICATE_KIND.get(p, "unannotated"),
                n_tasks=len(users),
                pct_tasks=round(100.0 * len(users) / len(ok), 1) if ok else 0.0,
                n_tasks_positive=sum(r["predicates"][p]["n_positive_templates"] > 0 for r in users),
                n_tasks_negative=sum(r["predicates"][p]["n_negative_templates"] > 0 for r in users),
                n_tasks_only_under_disjunction=sum(r["predicates"][p]["only_under_disjunction"] for r in users),
                n_tasks_sole_predicate_type=sum(r["_types"] == {p} for r in users),
                n_templates=len(tps),
                n_positive_templates=sum(tm["polarity"] == "positive" for tm in tps),
                n_negative_templates=sum(tm["polarity"] == "negative" for tm in tps),
                n_grounded_atoms=sum(r["_ground"][p] for r in users),
                n_distinct_arg1_categories=len({tm["arg_categories"][0] for tm in tps if tm["arg_categories"]}),
                n_distinct_arg2_categories=len({tm["arg_categories"][1] for tm in tps if len(tm["arg_categories"]) > 1}),
                arg_kind_signatures="; ".join(
                    f"{k}:{v}" for k, v in sorted(collections.Counter("-".join(tm["arg_kinds"]) for tm in tps).items())
                ),
                task_ids=" ".join(r["task_id"] for r in users),
            )
        )
    freq_rows.sort(key=lambda r: (-r["n_tasks"], -r["n_positive_templates"], -r["n_negative_templates"], r["arity"], r["predicate"]))
    for i, r in enumerate(freq_rows, 1):
        r["rank"] = i
    freq_fields = [
        "rank", "predicate", "arity", "kind", "n_tasks", "pct_tasks", "n_tasks_positive", "n_tasks_negative",
        "n_tasks_only_under_disjunction", "n_tasks_sole_predicate_type", "n_templates", "n_positive_templates",
        "n_negative_templates", "n_grounded_atoms", "n_distinct_arg1_categories", "n_distinct_arg2_categories",
        "arg_kind_signatures", "task_ids",
    ]  # fmt: skip
    write_csv(os.path.join(out_dir, "predicate_frequency.csv"), freq_rows, freq_fields)
    pred_order = [r["predicate"] for r in freq_rows]

    # ---------------- task x predicate matrix ----------------
    matrix_rows = []
    for r in records:
        row = dict(task_id=r["task_id"], task_name=r["task_name"], parse_ok=r["parse_ok"])
        if r["parse_ok"]:
            for p in pred_order:
                row[p] = r["_tmpl"][p]
            row.update(
                n_predicate_types=r["n_predicate_types"],
                n_template_occurrences=r["n_template_occurrences"],
                n_grounded_atoms=r["n_grounded_atoms"],
                family=r["family"],
                syntactic_equals_logical=r["syntactic_equals_logical"],
                requirement_alternatives=" | ".join(fmt_set(a) for a in r["_alts"]),
            )
        matrix_rows.append(row)
    matrix_fields = ["task_id", "task_name", "parse_ok"] + pred_order + [
        "n_predicate_types", "n_template_occurrences", "n_grounded_atoms", "family",
        "syntactic_equals_logical", "requirement_alternatives",
    ]  # fmt: skip
    write_csv(os.path.join(out_dir, "task_predicate_matrix.csv"), matrix_rows, matrix_fields)

    # ---------------- combinations ----------------
    pool = sorted({p for r in ok for p in r["_types"]})
    max_k = min(args.max_k, len(pool))
    all_rows = {k: [coverage(c, ok, totals) for c in itertools.combinations(pool, k)] for k in range(1, max_k + 1)}
    write_csv(
        os.path.join(out_dir, "all_combinations.csv"),
        [r for k in all_rows for r in sorted(all_rows[k], key=key_logical)],
        ["k", "predicates", "n_full_logical", "n_full_syntactic", "n_partial_logical", "n_partial_syntactic",
         "n_untouched", "pct_templates_covered", "pct_grounded_atoms_covered"],
    )  # fmt: skip
    best_rows = []
    smallest = {}
    for name, (key, metric) in RANKINGS.items():
        smallest[name] = None
        for k in range(1, max_k + 1):
            ranked = sorted(all_rows[k], key=key)
            best_score = ranked[0][metric]
            n_tied = sum(r[metric] == best_score for r in ranked)
            for i, r in enumerate(ranked[: args.top_n], 1):
                row = dict(r)
                row.update(
                    ranking=name,
                    rank_in_k=i,
                    n_combos_tied_at_best=n_tied,
                    meets_threshold=r[metric] >= args.threshold,
                    full_logical_task_ids=" ".join(r["_full_logical"]),
                    logical_only_task_ids=" ".join(sorted(set(r["_full_logical"]) - set(r["_full_syntactic"]))),
                )
                best_rows.append(row)
            hits = [r for r in ranked if r[metric] >= args.threshold]
            if hits and smallest[name] is None:
                smallest[name] = dict(k=k, combinations=[(h["predicates"], h[metric]) for h in hits])
    write_csv(
        os.path.join(out_dir, "best_combinations.csv"),
        best_rows,
        ["ranking", "k", "rank_in_k", "predicates", "n_full_logical", "n_full_syntactic", "n_partial_logical",
         "n_partial_syntactic", "n_untouched", "pct_templates_covered", "pct_grounded_atoms_covered",
         "n_combos_tied_at_best", "meets_threshold", "full_logical_task_ids", "logical_only_task_ids"],
    )  # fmt: skip

    # ---------------- proposed set ----------------
    proposed = frozenset(p.strip() for p in args.proposed.split(",") if p.strip())
    pc = coverage(proposed, ok, totals)
    same_k = sorted(all_rows.get(len(proposed), []), key=key_logical)
    rank_log = 1 + sum(key_logical(r)[0] < -pc["n_full_logical"] for r in same_k)
    rank_syn = 1 + sum(-r["n_full_syntactic"] < -pc["n_full_syntactic"] for r in same_k)
    partial_detail = []
    blocking = collections.Counter()
    for tid in pc["_partial_logical"]:
        miss = closest_missing(by_id[tid], proposed)
        for m in miss:
            for p in m:
                blocking[p] += 1
        partial_detail.append(
            dict(task_id=tid, family=by_id[tid]["family"], predicate_types=by_id[tid]["predicate_types"],
                 smallest_missing_sets=[sorted(m) for m in miss])
        )  # fmt: skip
    add_one = sorted(
        (
            dict(add=p, n_full_logical=coverage(proposed | {p}, ok, totals)["n_full_logical"],
                 n_full_syntactic=coverage(proposed | {p}, ok, totals)["n_full_syntactic"])
            for p in pool if p not in proposed
        ),
        key=lambda d: (-d["n_full_logical"], d["add"]),
    )  # fmt: skip
    swaps = []
    for out_p in sorted(proposed):
        for in_p in pool:
            if in_p in proposed:
                continue
            c = coverage((proposed - {out_p}) | {in_p}, ok, totals)
            swaps.append(dict(remove=out_p, add=in_p, n_full_logical=c["n_full_logical"], n_full_syntactic=c["n_full_syntactic"],
                              delta_logical=c["n_full_logical"] - pc["n_full_logical"]))  # fmt: skip
    swaps.sort(key=lambda d: (-d["n_full_logical"], d["remove"], d["add"]))
    alt_sets = [r for r in same_k[:5] if r["predicates"] != pc["predicates"]][:3]
    no_real_tasks = []
    for r in ok:  # sensitivity: treat `real` (object existence) as observable without a classifier
        no_real_tasks.append(dict(r, _types=r["_types"] - EXISTENCE, _alts=minimize(a - EXISTENCE for a in r["_alts"])))
    no_real_pc = coverage(proposed, no_real_tasks, totals)
    no_real_best = sorted(
        (coverage(c, no_real_tasks, totals) for c in itertools.combinations([p for p in pool if p not in EXISTENCE], len(proposed))),
        key=key_logical,
    )[:3]
    proposed_eval = dict(
        proposed=sorted(proposed),
        n_tasks_analyzed=len(ok),
        coverage={k: v for k, v in pc.items() if not k.startswith("_")},
        full_logical_task_ids=pc["_full_logical"],
        full_syntactic_task_ids=pc["_full_syntactic"],
        logical_only_task_ids=sorted(set(pc["_full_logical"]) - set(pc["_full_syntactic"])),
        partial_tasks=partial_detail,
        untouched_task_ids=sorted(set(by_id) - set(pc["_full_logical"]) - set(pc["_partial_logical"])),
        rank_among_same_size_logical=f"{rank_log} of {len(same_k)} (ties share a rank)",
        rank_among_same_size_syntactic=f"{rank_syn} of {len(same_k)} (ties share a rank)",
        blocking_predicates_in_partial_tasks=dict(blocking.most_common()),
        add_one_predicate=add_one,
        best_single_swaps=swaps[:10],
        diversity_of_covered_tasks=diversity(pc["_full_logical"], proposed, by_id),
        family_distribution_all_tasks=dict(collections.Counter(r["family"] for r in ok).most_common()),
        alternatives_same_size=[
            dict(predicates=a["predicates"], n_full_logical=a["n_full_logical"], n_full_syntactic=a["n_full_syntactic"],
                 full_logical_task_ids=a["_full_logical"],
                 diversity=diversity(a["_full_logical"], frozenset(a["predicates"].split("+")), by_id))
            for a in alt_sets
        ],  # fmt: skip
        sensitivity_real_treated_as_observable=dict(
            note="`real` removed from every requirement set (existence of sliced/diced/cooked objects assumed checkable "
            "without a relational classifier). Exploratory only.",
            proposed_n_full_logical=no_real_pc["n_full_logical"],
            proposed_full_logical_task_ids=no_real_pc["_full_logical"],
            best_same_size=[dict(predicates=b["predicates"], n_full_logical=b["n_full_logical"]) for b in no_real_best],
        ),
    )
    with open(os.path.join(out_dir, "proposed_set_evaluation.json"), "w") as f:
        json.dump(proposed_eval, f, indent=2, sort_keys=False)
        f.write("\n")

    # ---------------- task details ----------------
    details = []
    for r in records:
        details.append({k: v for k, v in r.items() if not k.startswith("_")})
    with open(os.path.join(out_dir, "task_details.json"), "w") as f:
        json.dump(dict(domain=DOMAIN, definition_index=DEFINITION_INDEX, n_tasks=len(records), tasks=details), f, indent=1)
        f.write("\n")

    # ---------------- parse errors / warnings ----------------
    write_csv(
        os.path.join(out_dir, "parse_errors.csv"),
        sorted(issues, key=lambda i: (i["severity"] != "error", i["task_id"], i["stage"], i["code"])),
        ["task_id", "severity", "stage", "code", "message", "detail"],
    )

    # ---------------- summary ----------------
    lines = []
    n_err = sum(i["severity"] == "error" for i in issues)
    n_warn = sum(i["severity"] == "warning" for i in issues)
    xc = [r for r in ok if r.get("bddl_crosscheck", {}).get("ok")]
    lines.append(f"Tasks in task_data.json: {len(task_list)} | parsed OK: {len(ok)} | errors: {n_err} | warnings: {n_warn}")
    lines.append(
        f"BDDL cross-check: {len(xc)}/{len(ok)} compiled; requirement sets match: "
        f"{sum(r['bddl_crosscheck']['alternatives_match'] for r in xc)}; ground atoms match: "
        f"{sum(r['bddl_crosscheck']['ground_atoms_match'] for r in xc)}"
    )
    lines.append(
        f"Predicate types used in goals: {len(pool)} of {len(domain_predicates)} domain predicates | "
        f"templates: {totals['templates']} | distinct grounded atoms: {totals['ground']}"
    )
    lines.append("Top predicates (tasks / +templates / -templates):")
    for r in freq_rows[: len(pool)]:
        lines.append(f"  {r['predicate']:<11} {r['n_tasks']:>3} tasks  +{r['n_positive_templates']:<4} -{r['n_negative_templates']:<4} arity {r['arity']}")
    differ = [r["task_id"] for r in ok if not r["syntactic_equals_logical"]]
    lines.append(f"Tasks where syntactic != logical requirements: {len(differ)} {differ}")
    for name, (key, metric) in RANKINGS.items():
        lines.append(f"Best combination per size ({name} full coverage):")
        for k in range(1, max_k + 1):
            b = sorted(all_rows[k], key=key)[0]
            lines.append(f"  k={k}: {b['predicates']:<52} full={b[metric]:>3}  (logical {b['n_full_logical']}, syntactic {b['n_full_syntactic']})")
        s = smallest[name]
        if s:
            lines.append(f"  Smallest k reaching >= {args.threshold} ({name}): k={s['k']}: " + "; ".join(f"{c} ({n})" for c, n in s["combinations"]))
        else:
            lines.append(f"  No combination up to k={max_k} reaches {args.threshold} ({name}).")
    lines.append(
        f"Proposed {fmt_set(proposed)}: full logical {pc['n_full_logical']} | full syntactic {pc['n_full_syntactic']} | "
        f"partial {pc['n_partial_logical']} | untouched {pc['n_untouched']} | templates {pc['pct_templates_covered']}% | "
        f"rank {proposed_eval['rank_among_same_size_logical']}"
    )
    lines.append(f"  Blocking predicates in its partial tasks: {dict(blocking.most_common(6))}")
    lines.append(f"  Best add-one: " + ", ".join(f"+{d['add']}->{d['n_full_logical']}" for d in add_one[:4]))
    summary = "\n".join(lines)
    with open(os.path.join(out_dir, "summary.txt"), "w") as f:
        f.write(summary + "\n")

    meta = dict(
        generated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        command=sys.argv,
        git_commit=args.git_commit or read_git_commit(repo_root),
        git_tracked_changes=args.git_dirty,
        python=sys.version,
        platform=platform.platform(),
        bddl_module=bddl.__file__,
        domain_file=os.path.relpath(get_domain_filename(DOMAIN), repo_root),
        domain_sha256=sha256_file(get_domain_filename(DOMAIN)),
        task_data=os.path.relpath(task_data_path, repo_root),
        task_data_sha256=sha256_file(task_data_path),
        script_sha256=sha256_file(os.path.abspath(__file__)),
        parameters=dict(max_k=args.max_k, top_n=args.top_n, threshold=args.threshold, proposed=sorted(proposed),
                        crosscheck_timeout=args.crosscheck_timeout),
    )  # fmt: skip
    with open(os.path.join(out_dir, "run_metadata.json"), "w") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")

    print(summary)
    print(f"\nWrote {len(OUTPUT_FILES)} files to {out_dir}")


if __name__ == "__main__":
    main()
