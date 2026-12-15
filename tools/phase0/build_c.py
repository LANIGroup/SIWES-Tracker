import config as C
import engine as E
from build_a import RELATED
from dataset import INSTITUTIONS, OPPORTUNITIES, STUDENTS
from docgen import Doc


def fmt(v):
    return "Not scored" if v is None else f"{E.r1(v):.1f}"


def acceptance(path):
    d = Doc("Acceptance Dataset Specification", "Test students, schools and opportunities, with the results the matching engine must produce", "P0-05", landscape=True)
    d.doc_control("This is the test for Phase 4. The matching engine passes only if it gives exactly the results below: every student left out, every score, every rank and every 'not ranked'.",
                  "Data/QA owner, matching engine owner, and HR (to check the rankings make sense)", RELATED)
    d.h1("1. About this test data")
    d.bullets([
        "All people and organizations are made up. The states are real so we can test location.",
        f"Settings: {C.CONFIG_VERSION} (document 01). Ratings are checked as of {C.AS_OF}.",
        "Each opportunity only matches the students who applied to it.",
        "We worked out the expected results with a script that follows the rules in document 04. We then checked two students by hand (sections 7 and 8). **Before sign-off, the Data/QA owner should check at least one student per opportunity by hand.**",
        "If a decision in document 01 changes, work out the expected results again before Phase 4.",
    ])
    d.h1("2. Schools")
    rows = []
    for iid, inst in INSTITUTIONS.items():
        for dom in C.DOMAINS:
            ind = inst["ind"].get(dom)
            if not ind:
                rows.append((iid, inst["name"], inst["state"], C.DOMAINS[dom], "no data", "", "Not scored"))
                continue
            lv = ", ".join(f"{k} {l} ({dt})" for k, (l, dt) in ind.items())
            valid = [l for l, dt in ind.values() if E.months_between(E.date.fromisoformat(dt), E.AS_OF) <= C.EVIDENCE_VALIDITY_MONTHS]
            sc = "Not scored (out of date)" if len(valid) < C.MIN_VALID_INDICATORS else f"{sum(valid) / len(valid) * 25:.2f}"
            rows.append((iid, inst["name"], inst["state"], C.DOMAINS[dom], lv, f"{len(valid)}/4", sc))
    d.table(["ID", "School", "State", "Domain", "Ratings (review date)", "Up to date", "Score"], rows,
            widths=[0.4, 1.8, 0.6, 0.9, 4.5, 0.7, 1.0], font=7.5)
    d.p("Notes: I1 is a well-connected city university. I2 has few resources and few industry links. I3 has a strong engineering faculty. "
        "I4: two of its four Accounting ratings are more than 24 months old. I5: all its Technology ratings are out of date, so its Technology score is not used.", size=9)

    d.h1("3. Opportunities")
    rows = []
    for ok, o in OPPORTUNITIES.items():
        mand = [f"course at least {C.BAND_NAME[o['min_band']]}", f"level {o['min_level']}+"]
        if o["min_gpa_pct"]: mand.append(f"GPA at least {o['min_gpa_pct']}%")
        if o["mandatory_skills"]: mand.append("skill " + ", ".join(o["mandatory_skills"]))
        if o["location_mandatory"]: mand.append("location")
        if o["mandatory_assessment"]: mand.append(f"pass {o['mandatory_assessment']} test (50%+)")
        w = o["weights"]
        rows.append((ok, f"{o['title']}\n{o['org']}", f"{C.DOMAINS[o['domain']]}\n{o['state']}",
                     ", ".join(o["required"]), ", ".join(o["preferred"]), "; ".join(mand),
                     " / ".join(str(w[k]) for k, _, _ in C.COMPONENTS), o["purpose"]))
    d.table(["ID", "Title / employer", "Domain / state", "Required skills", "Preferred skills", "Must-have rules", "Weights C/I/A/P/As/Ce/L", "What it tests"],
            rows, widths=[0.35, 1.5, 0.9, 1.4, 1.1, 1.8, 0.9, 2.0], font=7.5)
    d.p("Weights order: Course / Institution / Academic / Projects / Assessments / Certifications / Location.", size=9)

    d.h1("4. Students")
    rows = []
    for sid, s in STUDENTS.items():
        gpa = "none" if s["gpa"] is None else f"{s['gpa']:.2f}/{s['scale']:.1f}"
        st_map = {"verified": "verified", "declared": "not verified", "expired": "expired"}
        certs = "; ".join(f"{C.CERTS[c][0]} ({st_map[st]})" for c, st in s["certs"]) or "-"
        projs = "; ".join(f"Project showing {', '.join(C.SKILLS[x][1] for x in sk)}{' (with proof)' if ev else ' (no proof)'}" for sk, ev in s["projects"]) or "-"
        asm = "; ".join(f"{'Employer test' if k.startswith('EMP:') else C.SKILLS[k][1] + ' test'} {sc}/{mx}" for k, sc, mx in s["assessments"]) or "-"
        decl = "; ".join(f"{C.SKILLS[k][1]} ({v[0].upper()})" for k, v in s["declared"].items()) or "-"
        flags = []
        if s["status"] != "active": flags.append("account off")
        if s["consent"] != "granted": flags.append(f"consent {s['consent']}")
        if s["placed"]: flags.append("already placed")
        rows.append((sid, f"{s['name']}\n{s['inst']} {s['program']} {s['level']}L", gpa,
                     ", ".join(s["prefs"]) + (" (will relocate)" if s["relocate"] else ""), decl, certs, projs, asm,
                     ", ".join(f"{k} {v[5:]}" for k, v in s["apps"].items()), ", ".join(flags) or "-"))
    d.table(["ID", "Student", "GPA", "Preferred states", "Declared skills (B/I/A)", "Certificates", "Projects", "Tests", "Applied (date, time)", "Notes"],
            rows, widths=[0.35, 1.5, 0.55, 0.85, 1.7, 1.4, 1.6, 1.1, 0.85, 0.55], font=6.5)
    d.p("Declared skill levels: B = Beginner, I = Intermediate, A = Advanced.", size=9)

    d.h1("5. Expected results")
    for ok in OPPORTUNITIES:
        res = E.run(ok)
        o = res["opp"]
        d.h2(f"{ok}: {o['title']} ({o['org']}, {o['state']})")
        keys = [k for k, _, _ in C.COMPONENTS]
        rows = []
        for r in res["ranked"]:
            rows.append((r["rank"], r["sid"], STUDENTS[r["sid"]]["name"], f"{r['score']:.1f}", f"{r['coverage'] * 100:.0f}%",
                         f"{r['req_cov'] * 100:.0f}%", *[fmt(r["comps"][k][0]) for k in keys], r["tiebreak"] or ""))
        d.table(["Rank", "ID", "Name", "Score", "Evidence coverage", "Required skills proved", "Course", "Inst.", "Acad.", "Proj.", "Tests", "Cert.", "Loc.", "Tie decided by"],
                rows, widths=[0.4, 0.4, 1.3, 0.5, 0.65, 0.65, 0.55, 0.55, 0.55, 0.55, 0.55, 0.6, 0.5, 1.2], font=7.5)
        if res["unranked"]:
            d.p("**Eligible but not ranked (too little evidence):** " + "; ".join(
                f"{r['sid']} {STUDENTS[r['sid']]['name']}: coverage {r['coverage'] * 100:.0f}% (not scored: {', '.join(C.COMPONENT_NAME[m] for m in r['missing'])})"
                for r in res["unranked"]), size=9)
        if res["excluded"]:
            d.table(["ID", "Name", "Reason left out", "Details"],
                    [(e["sid"], STUDENTS[e["sid"]]["name"], e["reason"], e["detail"]) for e in res["excluded"]],
                    widths=[0.4, 1.5, 2, 6], font=7.5)
        n_app, n_r, n_u, n_e = len(res["applicants"]), len(res["ranked"]), len(res["unranked"]), len(res["excluded"])
        assert n_app == n_r + n_u + n_e
        d.p(f"Check: {n_app} applicants = {n_r} ranked + {n_u} not ranked + {n_e} left out.", italic=True, size=9)

    d.h1("6. What each student tests")
    cases = [(sid, ", ".join(sorted(s["apps"])), s["why"]) for sid, s in STUDENTS.items()]
    d.table(["Student", "Applied to", "What this student tests"], cases, widths=[0.6, 1.0, 8.5], font=7.5)
    d.table(["Rule", "Tested by"], [
        ("All six reasons for leaving out", "INACTIVE S20; NO_CONSENT S09; DOMAIN_MISMATCH S08, S17; ALREADY_PLACED S18; REQUIRED_CRITERION_FAILED S14 (location), S23 (GPA); REQUIRED_EVIDENCE_MISSING S15 (test), S25 (GPA)"),
        ("Not ranked (too little evidence)", "S03 (O1, 60%), S02 and S06 (O4)"),
        ("Tie decided by proof of required skills", "S10 and S11 (O1)"),
        ("Tie decided by who applied first", "S26 and S27 (O3)"),
        ("Parts not scored, weight shared", "School ratings out of date (S06 in O1); certificates (many); projects (S30 in O4)"),
        ("Some school ratings out of date", "Ebony State University, Accounting (S21, S26, S27)"),
        ("Verified, unverified and expired certificates", "Not verified: S02, S13. Verified: S01, S12. Expired and ignored: S30."),
        ("Projects without proof", "S05, S16, S22"),
        ("Location levels", "Same state (S01), same zone (S19), willing to relocate (S02, S13), no match but not a must-have (S04, S30), no match and a must-have (S14)"),
        ("Employer changed the weights", "O4"),
        ("Key examples for the FME", "S02 (strong student, weak school) ranks #2 in O1. S03 (top GPA, best school, no evidence) is not ranked."),
    ], widths=[2.5, 7.5], font=8)

    d.h1("7. Checked by hand: S01 for O1")
    res = E.run("O1")
    r = next(x for x in res["ranked"] if x["sid"] == "S01")
    d.table(["Part", "Working", "Score", "Weight", "Score x weight"], [
        ("Course", "Computer Science is Core for Technology", "100", 20, "2000.00"),
        ("Institution", "Amber, Technology: (4 + 4 + 3 + 4) / 4 x 25", "93.75", 20, "1875.00"),
        ("Academic", "4.62 / 5.0 x 100", "92.40", 15, "1386.00"),
        ("Projects", "Programming, back-end and databases (required, 2 points each) shown with proof = 6. Git and front-end (preferred, 1 point each) not shown = 0. 6 out of 8.", "75.00", 15, "1125.00"),
        ("Assessments", "Employer test 82 counts twice, databases test 75 counts once: (82 + 82 + 75) / 3", "79.67", 15, "1195.00"),
        ("Certifications", "Oracle Java Foundations, verified (covers TECH_PROG)", "100", 10, "1000.00"),
        ("Location", "Prefers Lagos, same state as the job", "100", 5, "500.00"),
        ("**Total**", "", "", 100, f"**{r['weighted_total']:.2f}**"),
    ], widths=[1.2, 5, 0.8, 0.7, 1.2], font=8.5)
    d.p(f"Score = {r['weighted_total']:.2f} / 100 = {r['weighted_total'] / 100:.4f}. Rounded: **{r['score']}**. Expected rank: 1.")
    d.h1("8. Checked by hand: S03 for O1 (not ranked)")
    d.p("Parts we can score: Course 20 + Institution 20 + Academic 15 + Location 5 = 60. Parts not scored: Projects 15, Assessments 15, Certifications 10, because S03 has none. "
        "Evidence coverage is 60%, which is below 65%. So S03 is eligible but not ranked.")
    d.p("Without the 65% limit, S03's score would be (100 x 20 + 93.75 x 20 + 96 x 15 + 100 x 5) / 60 = 96.9. That would put a student with no proof of skills at the top. The limit stops this.")
    d.h1("9. Sign-off")
    d.table(["Check", "By", "Date", "Result"], [
        ("Expected results checked by hand for one student per opportunity", "Data/QA", "", ""),
        ("HR agrees the order for O1 to O4 makes sense", "HR (Osato)", "", ""),
        ("Test data frozen for Phase 4", "Matching owner", "", ""),
    ], widths=[5, 1.5, 1, 1.5])
    d.appendix("Codes the automated tests will check. Everyone else can skip this section.")
    from plain import EXCLUSION_PLAIN
    d.h2("Codes for leaving a student out")
    d.table(["Code", "Short name used above"], list(EXCLUSION_PLAIN.items()), widths=[3, 3])
    d.h2("Jobs")
    d.table(["Code", "Job"], [(k, f"{o['title']} ({o['org']})") for k, o in OPPORTUNITIES.items()], widths=[1, 6])
    d.h2("Expected reasons left out, by code")
    rows = []
    for ok in OPPORTUNITIES:
        res = E.run(ok)
        rows += [(ok, e["sid"], e["reason"]) for e in res["excluded"]]
        rows += [(ok, r["sid"], "LOW_EVIDENCE") for r in res["unranked"]]
    d.table(["Job", "Student", "Code"], rows, widths=[1, 1, 3], font=8.5)
    d.save(path)


def consent(path):
    d = Doc("Consent Text & Privacy Basics", "What students agree to, what employers and schools promise, and the basic privacy rules for the POC", "P0-06")
    d.doc_control("Draft consent wording and privacy rules we need before using any real student data. A legal adviser must review it before the pilot. Until then we use made-up data only.",
                  "Project team, a legal or privacy adviser, and HR", RELATED)
    d.callout("Important:", "This is a draft, not legal advice. Before collecting real student data, ask a qualified adviser to check it against the Nigeria Data Protection Act 2023 and guidance from the Nigeria Data Protection Commission (NDPC).")
    d.h1("1. Student consent notice (version S-0.1)")
    d.p("Students see this in full when they join. They can read it again from their profile at any time. We save the version number and the time they agreed, along with their choices.")
    d.h2("SIWES Match: how we use your information")
    d.p("**What this is.** SIWES Match is a trial platform. It helps students find SIWES placements based on their skills and evidence, not on who they know. "
        "The SIWES Match project team runs it as a proof of concept.")
    d.p("**What we collect.**")
    d.bullets([
        "Your name and email address.",
        "Your school, program, level, graduation year and GPA.",
        "Your skills, certificates, projects and any documents you choose to upload.",
        "The states where you would like a placement, and whether you will relocate.",
        "Your test results, applications and their status.",
    ])
    d.p("We do not ask for your religion, ethnicity, state of origin, gender or date of birth. We never use them to rank you.")
    d.p("**Why we use it.** To build your profile. To check if you meet an opportunity's rules. To work out your match score and explain it. "
        "To show employers a ranked shortlist. To make statistics about placements that do not identify anyone.")
    d.p("**Who can see it.**")
    d.bullets([
        "Employers you apply to see your first name, program, level, school, match score and the reasons for it. They see your full name, contact details and documents only if they shortlist you, and only if you allow it below.",
        "Your school sees that you are on the platform and whether you got a placement. It does not see your documents.",
        "Platform admins can see your profile to check certificates and keep the service running. We log every time they look.",
        "We never sell your information or use it for advertising.",
    ])
    d.p("**How your score works.** Your score comes from fixed rules that we publish. It is not artificial intelligence. It uses your course, grades, school, projects, tests, certificates and location. "
        "The employer makes the final choice; the platform never places you by itself. You can see which parts of your profile count and what is missing.")
    d.p("**How long we keep it.** We delete your data, or remove anything that identifies you, within 90 days after the pilot ends. If you withdraw consent or delete your account, we delete your documents within 30 days. "
        "We keep a record of when you agreed or withdrew for 12 months.")
    d.p("**Your rights.** You can see and correct your information at any time. You can withdraw consent or delete your account in Settings. "
        "After that, you will not be included in any new matching. Matching that already happened is not undone. "
        "To get a copy of your data or raise a concern, contact [privacy contact email, to be confirmed].")
    d.p("**Age.** You must be 18 or older to use the pilot.")
    d.h2("Consent choices")
    d.table(["Choice", "Required?", "What the student sees"], [
        ("Matching", "Yes, to take part", "I agree that SIWES Match can use my profile to check if I qualify and to work out match scores for opportunities I apply to."),
        ("Share with employers who shortlist me", "No", "If an employer shortlists me, they can see my full name, contact details and the documents I uploaded."),
        ("Let employers find me", "No", "Employers can find and rank my profile for opportunities I have not applied to."),
        ("Pilot research", "No", "My data can be used, without my name, in the pilot report and the FME presentation."),
        ("Age", "Yes", "I confirm I am 18 or older."),
    ], widths=[1.6, 1.2, 4.8])
    d.p("Buttons: **Agree and continue** or **Not now**. 'Not now' goes back to the sign-in page and we do not use any profile data. The 'Agree' button only works after both required boxes are ticked.")
    d.h2("Message when withdrawing consent")
    d.p("\"You are about to withdraw consent for matching. You will be removed from new match results, and employers will not see you in new shortlists. "
        "Applications already reviewed keep their history. Your documents will be deleted within 30 days. You can give consent again later.\" [Withdraw consent] [Cancel]", italic=True)

    d.h1("2. Employer promise (version E-0.1)")
    d.p("Each employer user agrees to this before publishing their first opportunity:")
    d.bullets([
        "I will only use student information to recruit for the opportunity it was shared for.",
        "I will not download, copy or share student documents outside my organization's hiring process.",
        "I understand the ranking is there to help me. The final choice is mine, and it must not be based on gender, religion, ethnicity or similar personal details.",
        "I will only set rules that relate to the job. I will not ask students for unrelated personal information.",
        "When hiring for this opportunity ends, I will delete any student information I hold outside the platform.",
    ])
    d.h1("3. School promise (version I-0.1)")
    d.bullets([
        "The ratings we submit are true as far as we know, and the evidence we give supports them.",
        "We will update our ratings when our facilities change, and at least every 24 months.",
        "We will only use student information we see to help our students get SIWES placements.",
    ])
    d.h1("4. Privacy basics")
    d.h2("4.1 What data we hold")
    d.table(["Data", "Why", "Who can see it", "How long we keep it (D22)"], [
        ("Name and email", "Sign-in and contact", "The student and admins. Employers after shortlisting, if the student agreed.", "90 days after the pilot"),
        ("School details and GPA", "Eligibility and scoring", "The student and admins. Employers see program, level and school.", "90 days after the pilot"),
        ("Skills, projects, certificates", "Scoring and reasons", "The student and admins. Employers see them in the score reasons.", "90 days after the pilot"),
        ("Uploaded documents", "Checking, and for employers to review", "The student and admins. Employers after shortlisting, if the student agreed (short-lived link).", "30 days after withdrawal or account deletion; otherwise 90 days after the pilot"),
        ("Test results", "Scoring", "The student, the person who entered it, and admins. An employer's own test: that employer only.", "90 days after the pilot"),
        ("Preferred states", "Location score", "The student and admins. Employers see only the location level.", "90 days after the pilot"),
        ("Match results", "Ranking and reasons", "The employer for their own opportunity, and admins.", "90 days after the pilot"),
        ("Consent records", "Proof of consent", "Admins", "12 months"),
        ("Activity log", "Security and accountability", "Admins", "12 months"),
    ], widths=[1.8, 1.6, 3, 1.6], font=8.5)
    d.h2("4.2 Our privacy principles")
    d.bullets([
        "Legal basis: the student's consent for each choice above, saved with the version and time. To be checked by a legal adviser.",
        "Collect only what we need: no personal details unrelated to the job are collected for matching.",
        "Use data only for its purpose: placement matching and the anonymous pilot report.",
        "Keep data safe: the database blocks everything unless allowed, files are private, links expire quickly, actions are logged, and secret keys stay on the server.",
        "Be open: we explain the scoring rules to students in plain language, and every score comes with reasons.",
    ])
    d.h2("4.3 Rules for the POC")
    d.bullets([
        "Until the privacy sign-off in Phase 6, we use only made-up data, or test data from people who have clearly agreed.",
        "Logs only record IDs and outcomes. Never documents, passwords or file links.",
        "If something goes wrong (draft process): whoever finds it tells the support owner straight away. The team stops it, checks the risk, and if personal data was exposed, tells the affected users and the regulator within the legal time limit.",
        "We review who has admin access at the start of the pilot and then every month.",
    ])
    d.h2("4.4 Questions for the legal adviser")
    d.numbered([
        "Is consent the right legal basis for each choice? Is the wording good enough?",
        "Is our proposed retention period acceptable for a pilot? What should happen to the data if we move to a later phase?",
        "Does the pilot's size mean we must register or file anything with the NDPC?",
        "Do GPA or school details need extra protection?",
        "Is 18 the right minimum age, or should we allow under-18s with a parent's or guardian's consent?",
    ])
    d.save(path)
