#!/usr/bin/env python3
"""Validate a CoInquiry story spec against the page contract. Exit 1 on errors.

Usage: validate_spec.py story.spec.json
Checks: question caps (<=4 main, 1-3 follow-ons each, <=8 total, 2 levels),
8 authored beats per question in the fixed facet order, known chart types,
chart geometry fields, grade vs scope completeness, approval for grade C/D.
"""
import json, sys

FACETS = ["Answer", "Evidence", "Context", "Anomalies & outliers",
          "Uncertainty & data issues", "Counterfactual", "Challenge", "What this changes"]
CHARTS = {"hbars": ["items", "max"], "pairs": ["rows", "max", "la", "lb"], "vbars": ["items", "max"],
          "range": ["items", "min", "max"], "lines": ["xl", "series", "min", "max", "ticks"],
          "box": ["items", "min", "max", "ticks"]}
MAX_MAIN, MAX_KIDS, MAX_TOTAL = 4, 3, 8


def grade(scope, comp):
    m = min(comp.get(c, 100) for c in scope)
    return "A" if m >= 95 else "B" if m >= 85 else "C" if m >= 70 else "D"


def validate(spec):
    errs, warns = [], []
    for k in ("meta", "summary", "questions"):
        if k not in spec:
            errs.append(f"missing top-level key: {k}")
    if errs:
        return errs, warns
    S, Q = spec["summary"], spec["questions"]
    comp = {c["n"]: c["p"] for c in S.get("quality", {}).get("columns", [])}
    if not comp:
        errs.append("summary.quality.columns is empty; grades cannot be checked")
    ids = [q.get("id") for q in Q]
    if len(set(ids)) != len(ids):
        errs.append("duplicate question ids")
    mains = [q for q in Q if not q.get("parent")]
    if not Q:
        errs.append("no questions")
    if len(mains) > MAX_MAIN:
        errs.append(f"{len(mains)} main questions; cap is {MAX_MAIN}")
    if len(Q) > MAX_TOTAL:
        errs.append(f"{len(Q)} questions in total; cap is {MAX_TOTAL}")
    for q in Q:
        p = q.get("parent")
        if p:
            par = next((x for x in Q if x["id"] == p), None)
            if par is None:
                errs.append(f"{q['id']}: parent {p} not found")
            elif par.get("parent"):
                errs.append(f"{q['id']}: nested deeper than 2 levels")
    for m in mains:
        n = sum(1 for q in Q if q.get("parent") == m["id"])
        if n > MAX_KIDS:
            errs.append(f"{m['id']}: {n} follow-ons; cap is {MAX_KIDS}")
    for q in Q:
        i = q.get("id", "?")
        for k in ("text", "scope", "answer", "beats", "grade"):
            if k not in q:
                errs.append(f"{i}: missing {k}")
        if "beats" not in q:
            continue
        if len(q["beats"]) != 8:
            errs.append(f"{i}: {len(q['beats'])} beats; author exactly 8 (the 9th, follow-ups/open threads, is generated)")
        for n, b in enumerate(q["beats"][:8]):
            if b.get("facet") != FACETS[n]:
                errs.append(f"{i} beat {n+1}: facet must be '{FACETS[n]}', got '{b.get('facet')}'")
            for k in ("head", "text", "visual"):
                if not b.get(k):
                    errs.append(f"{i} beat {n+1}: missing {k}")
            v = b.get("visual") or {}
            kind = v.get("kind")
            if n == 7 and kind != "take":
                warns.append(f"{i} beat 8: usually a 'take' visual (numbers to carry forward)")
            if kind == "chart":
                t = v.get("type")
                if t not in CHARTS:
                    errs.append(f"{i} beat {n+1}: unknown chart type {t}")
                else:
                    for f in CHARTS[t]:
                        if f not in v.get("o", {}):
                            errs.append(f"{i} beat {n+1}: chart '{t}' needs o.{f}")
                if not v.get("title"):
                    errs.append(f"{i} beat {n+1}: chart needs a title")
            elif kind == "take":
                if len(v.get("tiles", [])) != 3:
                    warns.append(f"{i} beat {n+1}: take visual is designed for 3 tiles")
            elif kind == "notes":
                if n != 6:
                    warns.append(f"{i} beat {n+1}: 'notes' visual is meant for the Challenge beat (beat 7)")
                if not 2 <= len(v.get("items", [])) <= 4:
                    warns.append(f"{i} beat {n+1}: notes visual should list 2-4 items (objection, what it rests on, what would overturn it)")
            else:
                errs.append(f"{i} beat {n+1}: visual.kind must be chart, take or notes, got {kind}")
            if n == 6 and kind != "notes":
                warns.append(f"{i} beat 7: the Challenge beat is usually a 'notes' visual")
        if n == 5 or True:
            cf = q["beats"][5] if len(q["beats"]) > 5 else {}
            txt = (cf.get("text", "") + cf.get("head", "") + str(cf.get("visual", {}).get("caption", ""))).lower()
            if cf and not any(w in txt for w in ("hypothetical", "conditional", "arithmetic", "if ")):
                warns.append(f"{i}: counterfactual should read as conditional arithmetic, not a causal claim")
        if not q.get("parent") and not q.get("open") and not any(x.get("parent") == q["id"] for x in Q):
            warns.append(f"{i}: no follow-ons and no 'open' threads to show")
        if comp and "scope" in q:
            g = grade(q["scope"], comp)
            if q.get("grade") != g:
                errs.append(f"{i}: grade is {q.get('grade')} but its scope computes to {g}")
            if g in ("C", "D") and not q.get("approved"):
                errs.append(f"{i}: grade {g} needs approved=true (user approval recorded in chat)")
            unknown = [c for c in q["scope"] if c not in comp]
            if unknown:
                warns.append(f"{i}: scope columns not in quality.columns: {unknown}")
    return errs, warns


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    e, w = validate(spec)
    for x in w:
        print("warn :", x)
    for x in e:
        print("ERROR:", x)
    print(f"{len(e)} error(s), {len(w)} warning(s)")
    sys.exit(1 if e else 0)
