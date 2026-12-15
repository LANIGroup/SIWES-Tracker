"""Reference implementation of the proposed Phase 0 matching rules (for expected results only)."""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

import config as C
from dataset import INSTITUTIONS, OPPORTUNITIES, STUDENTS

AS_OF = date.fromisoformat(C.AS_OF)
PROF_RANK = {p: i for i, p in enumerate(C.PROFICIENCY_LEVELS)}


def months_between(d1, d2):
    return (d2.year - d1.year) * 12 + (d2.month - d1.month) - (1 if d2.day < d1.day else 0)


def r1(x):
    return float(Decimal(str(x)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def gpa_pct(s):
    if s["gpa"] is None or s["scale"] not in C.GPA_SCALES or not (0 <= s["gpa"] <= s["scale"]):
        return None
    return s["gpa"] / s["scale"] * 100


def location_band(s, o):
    prefs = s["prefs"]
    if not prefs:
        return None
    if o["state"] in prefs:
        return "same_state"
    if any(C.STATE_ZONE.get(p) == C.STATE_ZONE[o["state"]] for p in prefs):
        return "same_zone"
    if s["relocate"]:
        return "relocation"
    return "incompatible"


def evidenced_skills(s, o_key=None):
    ev = set()
    for k, p in s["declared"].items():
        if PROF_RANK[p] >= PROF_RANK[C.MIN_DECLARED_PROFICIENCY]:
            ev.add(k)
    for cert, status in s["certs"]:
        if status != "expired":
            ev.update(C.CERTS[cert][2])
    for skills, _ in s["projects"]:
        ev.update(skills)
    for key, score, mx in s["assessments"]:
        if not key.startswith("EMP:") and score / mx * 100 >= C.DEFAULT_PASS_MARK:
            ev.add(key)
    return ev


def eligibility(sid, s, o, okey):
    if s["status"] != "active":
        return "INACTIVE", "Account is switched off."
    if s["consent"] != "granted":
        return "NO_CONSENT", "Withdrew consent for matching."
    band = C.band_for(s["program"], o["domain"])
    if band is None or C.BAND_ORDER.index(band) < C.BAND_ORDER.index(o["min_band"]):
        return "DOMAIN_MISMATCH", f"{s['program']} is {C.BAND_NAME.get(band, 'not mapped').lower()} to {C.DOMAINS[o['domain']]}. The lowest level allowed is {C.BAND_NAME[o['min_band']].lower()}."
    if s["placed"]:
        return "ALREADY_PLACED", "Already has a confirmed placement at the same time."
    ev = evidenced_skills(s)
    if s["level"] < o["min_level"]:
        return "REQUIRED_CRITERION_FAILED", f"Study level {s['level']} is below the minimum of {o['min_level']}."
    g = gpa_pct(s)
    if o["min_gpa_pct"] is not None and g is not None and g < o["min_gpa_pct"]:
        return "REQUIRED_CRITERION_FAILED", f"GPA {s['gpa']:.2f} out of {s['scale']:.1f} is {g:.1f}%, below the required {o['min_gpa_pct']}%."
    for sk in o["mandatory_skills"]:
        if sk not in ev:
            return "REQUIRED_CRITERION_FAILED", f"No proof of the must-have skill {sk}."
    if o["location_mandatory"] and location_band(s, o) in ("incompatible", None):
        return "REQUIRED_CRITERION_FAILED", f"Job is in {o['state']}. Student prefers {', '.join(s['prefs'])} and will not relocate."
    ma = o["mandatory_assessment"]
    if ma:
        found = [a for a in s["assessments"] if a[0] == ma]
        if found and found[0][1] / found[0][2] * 100 < C.DEFAULT_PASS_MARK:
            return "REQUIRED_CRITERION_FAILED", f"Failed the must-have test {ma}."
    if o["min_gpa_pct"] is not None and g is None:
        return "REQUIRED_EVIDENCE_MISSING", "No GPA on record, but a minimum GPA is required."
    if ma and not any(a[0] == ma for a in s["assessments"]):
        return "REQUIRED_EVIDENCE_MISSING", f"Has not taken the must-have test {ma}."
    return None, None


def components(s, o, okey):
    out = {}
    # course
    band = C.band_for(s["program"], o["domain"])
    out["course"] = (C.BAND_SCORE[band], f"{s['program']}: {C.BAND_NAME[band].lower()}") if band else (None, "PROGRAM_UNMAPPED")
    # academic
    g = gpa_pct(s)
    out["academic"] = (g, f"GPA {s['gpa']:.2f} out of {s['scale']:.1f}") if g is not None else (None, "GPA_MISSING")
    # institution
    ind = INSTITUTIONS[s["inst"]]["ind"].get(o["domain"], {})
    valid = [lvl for lvl, d in ind.values() if months_between(date.fromisoformat(d), AS_OF) <= C.EVIDENCE_VALIDITY_MONTHS]
    if len(valid) >= C.MIN_VALID_INDICATORS:
        out["institution"] = (sum(valid) / len(valid) * C.INDICATOR_POINTS,
                              f"{len(valid)} of {len(ind)} ratings up to date")
    else:
        out["institution"] = (None, "INSTITUTION_EVIDENCE_STALE" if ind else "INSTITUTION_NO_DATA")
    # certifications
    opp_skills = set(o["required"]) | set(o["preferred"])
    if not s["certs"]:
        out["certifications"] = (None, "NO_CERTIFICATIONS")
    else:
        vals = sorted((C.CERT_VALUE[st] for c, st in s["certs"]
                       if st != "expired" and set(C.CERTS[c][2]) & opp_skills), reverse=True)
        if not vals:
            out["certifications"] = (None, "NO_RELEVANT_CERTIFICATION")
        else:
            v = min(100, vals[0] + C.CERT_EXTRA_BONUS * (len(vals) - 1))
            out["certifications"] = (v, f"{len(vals)} matching ({', '.join('verified' if st == 'verified' else 'not yet verified' for c, st in s['certs'] if st != 'expired' and set(C.CERTS[c][2]) & opp_skills)})")
    # projects
    if not s["projects"]:
        out["projects"] = (None, "NO_PROJECTS")
    else:
        num = den = 0
        for sk in o["required"] + o["preferred"]:
            w = C.PROJECT_SKILL_WEIGHT["required" if sk in o["required"] else "preferred"]
            credit = 0
            for skills, evid in s["projects"]:
                if sk in skills:
                    credit = max(credit, C.PROJECT_CREDIT["with_evidence" if evid else "no_evidence"])
            num += w * credit
            den += w
        out["projects"] = (num / den * 100, "skills shown in projects") if num > 0 else (None, "NO_RELEVANT_PROJECT")
    # assessments
    app = []
    for key, score, mx in s["assessments"]:
        if key == f"EMP:{okey}":
            app.append((score / mx * 100, C.EMPLOYER_TEST_WEIGHT))
        elif key in opp_skills:
            app.append((score / mx * 100, C.STANDARD_ASSESSMENT_WEIGHT))
    if app:
        out["assessments"] = (sum(v * w for v, w in app) / sum(w for _, w in app), f"{len(app)} test(s) counted")
    else:
        out["assessments"] = (None, "NO_APPLICABLE_ASSESSMENT")
    # location
    lb = location_band(s, o)
    out["location"] = (C.LOC_SCORE[lb], C.LOC_NAME[lb]) if lb else (None, "NO_LOCATION")
    return out


def run(okey):
    o = OPPORTUNITIES[okey]
    weights = o["weights"]
    assert sum(weights.values()) == 100
    applicants = [sid for sid, s in STUDENTS.items() if okey in s["apps"]]
    excluded, scored, unranked = [], [], []
    for sid in applicants:
        s = STUDENTS[sid]
        reason, detail = eligibility(sid, s, o, okey)
        if reason:
            excluded.append(dict(sid=sid, reason=reason, detail=detail))
            continue
        comps = components(s, o, okey)
        wt = av = 0
        missing = []
        for k, w in weights.items():
            v, _ = comps[k]
            if v is None:
                missing.append(k)
                continue
            wt += v * w
            av += w
        coverage = av / sum(weights.values())
        ev = evidenced_skills(s)
        req_cov = sum(1 for sk in o["required"] if sk in ev) / len(o["required"])
        rec = dict(sid=sid, comps=comps, missing=missing, coverage=coverage, req_cov=req_cov,
                   applied=s["apps"][okey], weighted_total=wt, available_weight=av)
        if av == 0 or coverage < C.MIN_COVERAGE:
            rec["reason"] = "LOW_EVIDENCE"
            unranked.append(rec)
            continue
        rec["score"] = r1(wt / av)
        scored.append(rec)
    scored.sort(key=lambda r: (-r["score"], -r["req_cov"], r["applied"], r["sid"]))
    for i, r in enumerate(scored, 1):
        r["rank"] = i
    # Tie-break annotations
    for i, r in enumerate(scored):
        r["tiebreak"] = None
        for j in (i - 1, i + 1):
            if 0 <= j < len(scored) and scored[j]["score"] == r["score"]:
                other = scored[j]
                if other["req_cov"] != r["req_cov"]:
                    r["tiebreak"] = "more required skills proved"
                elif other["applied"] != r["applied"]:
                    r["tiebreak"] = "applied earlier"
                else:
                    r["tiebreak"] = "lower candidate ID"
    return dict(opp=o, ranked=scored, unranked=unranked, excluded=excluded, applicants=applicants)


def explain(r, o):
    weights = o["weights"]
    strengths, gaps = [], []
    for k in weights:
        v, note = r["comps"][k]
        if v is None:
            continue
        if v >= 75:
            strengths.append(f"{C.COMPONENT_NAME[k]} {r1(v)}")
        elif v < 50:
            gaps.append(f"{C.COMPONENT_NAME[k]} {r1(v)}")
    return strengths, gaps


if __name__ == "__main__":
    for ok in OPPORTUNITIES:
        res = run(ok)
        print(f"\n=== {ok} {res['opp']['title']}  applicants={len(res['applicants'])}")
        for r in res["ranked"]:
            cs = " ".join(f"{k[:4]}={'--' if r['comps'][k][0] is None else r1(r['comps'][k][0])}" for k in res['opp']['weights'])
            print(f" #{r['rank']} {r['sid']} {r['score']:5.1f} cov={r['coverage']:.2f} req={r['req_cov']:.2f} tb={r['tiebreak']} | {cs}")
        for r in res["unranked"]:
            print(f" UNRANKED {r['sid']} cov={r['coverage']:.2f}")
        for e in res["excluded"]:
            print(f" EXCL {e['sid']} {e['reason']} - {e['detail']}")
