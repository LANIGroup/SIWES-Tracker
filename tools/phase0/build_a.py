import config as C
from decisions import DECISIONS
from docgen import Doc

RELATED = ("01 Decision & Configuration Sheet; 02 Domain Competency Models; 03 Functional Requirements Specification; "
           "04 Matching Engine Design; 05 Acceptance Dataset Specification; 06 Consent Text & Privacy Basics")

GLOSSARY = [
    ("Score part", "One of the seven things we score: course, institution, academic, projects, assessments, certifications, location."),
    ("Weight", "How much a score part counts towards the final score. All weights add up to 100%."),
    ("Not scored", "We have no evidence for this part that relates to the job. We leave the part out and the other parts share its weight. It is never counted as 0."),
    ("Evidence coverage", "How much of the score we could actually work out. For example, if parts worth 90% could be scored, coverage is 90%."),
    ("Must-have rule", "A rule set by the employer. A student who fails it is left out before scoring."),
    ("Not ranked", "The student passed the must-have rules but has too little evidence to rank fairly."),
    ("Course match level", "How closely a program fits a domain: Core, Closely related, Adjacent or Unrelated."),
]


def decision_sheet(path):
    d = Doc("Decision & Configuration Sheet", "Phase 0: the open decisions, what we propose, and the settings the matching engine will use", "P0-01")
    d.doc_control("One place to agree or change every Phase 0 decision. After sign-off, these settings become version " + C.CONFIG_VERSION.replace("draft1", "v1") + ".",
                  "Project team, coordinator (Prayer Ufot) and HR (Osato)", RELATED)
    d.h1("1. How to use this sheet")
    d.bullets([
        "Each decision has a number from 1 to 25. The other documents mention 'decision 8' and so on, instead of repeating the details.",
        "**Proposed** means we suggest an answer. You can accept, change or reject it. **Open** means there is no suggestion yet. **Decided** means it is agreed.",
        "At the HR workshop, start with the decisions marked HR. Write the result in the 'Outcome' column and update the status.",
        "The values in sections 3 to 9 are settings, not code. If one changes after sign-off, we save a new version. Old match results keep the version they used.",
    ])
    d.h2("1.1 Key words")
    d.table(["Word", "Meaning"], GLOSSARY, widths=[1.5, 6], bold_first_col=True)

    d.h1("2. Decisions")
    d.table(["#", "Decision", "What we propose", "Other options", "Who decides", "Status", "Outcome"],
            [(int(i[1:]), t, p, a, w, s, "") for i, t, p, a, w, s in DECISIONS],
            widths=[0.5, 1.3, 3.2, 2.3, 1.0, 0.8, 1.2], font=8)

    d.h1("3. Weights (D02, D03)")
    d.table(["Score part", "Default weight", "Employer can set", "What we look at"], [
        ("Course match", "20%", "0% to 40%", "How well the program fits the job's domain"),
        ("Institution rating", "20%", "0% to 40%", "The school's rating for the job's domain"),
        ("Academic performance", "15%", "0% to 40%", "GPA"),
        ("Projects and portfolio", "15%", "0% to 40%", "Projects that show the job's skills, with or without proof"),
        ("Assessments", "15%", "0% to 40%", "Standard skill tests and the employer's own test"),
        ("Certifications", "10%", "0% to 40%", "Certificates from the approved list, verified or not"),
        ("Location suitability", "5%", "0% to 40%", "Preferred states and willingness to relocate"),
        ("**Total**", "**100%**", "Must add up to 100%", ""),
    ], widths=[2, 1, 1.5, 3])

    d.h1("4. Course match (D04, D05)")
    d.table(["Level", "Score", "Meaning"], [(n, s, m) for _, n, s, m in C.BANDS], widths=[1.5, 0.7, 5])
    d.p("Each employer sets the **lowest course match level** they accept. The default is Adjacent. Students below it are left out (DOMAIN_MISMATCH). "
        "The table below shows the proposed level for each program. An admin must add any new program, with a level for each domain, before students can pick it.")
    rows = []
    for prog, m in C.PROGRAMS.items():
        rows.append((prog,) + tuple(C.BAND_NAME[C.band_for(prog, dom)] for dom in C.DOMAINS))
    d.table(["Program"] + list(C.DOMAINS.values()), rows, widths=[2.5, 1.5, 1.5, 1.5], font=8.5)

    d.h1("5. Academic performance (D06)")
    d.p("Score = GPA divided by the scale, times 100. We accept 5.0 and 4.0 scales only. If the GPA is missing, the scale is unknown, or the GPA is higher than the scale, this part is not scored. "
        "The degree classes below are shown for reference only. They do not change the score.")
    rows = []
    for scale, classes in C.GPA_CLASSES.items():
        for name, lo, hi in classes:
            rows.append((f"{scale:.1f}", name, f"{lo:.2f} to {hi:.2f}", f"{lo / scale * 100:.1f} to {hi / scale * 100:.1f}"))
    d.table(["Scale", "Class", "GPA range", "Score"], rows, widths=[0.7, 2, 1.3, 1.5])

    d.h1("6. Location (D07)")
    d.table(["Level", "Score", "When it applies"], [(n, s, r) for _, n, s, r in C.LOCATION_BANDS], widths=[1.6, 0.7, 5])
    d.p("If the student gives no preferred state, location is not scored. But if the employer made location a must-have, the student is left out. We use these zones:")
    d.table(["Zone", "States"], [(z, ", ".join(s)) for z, s in C.ZONES.items()], widths=[1.5, 5])

    d.h1("7. Evidence rules (D08 to D13)")
    d.table(["Setting", "Proposed value"], [
        ("Missing evidence", "Not scored. The other parts share its weight. Never counted as 0."),
        ("Minimum evidence coverage", f"{int(C.MIN_COVERAGE * 100)}%. Below this, the student is eligible but not ranked."),
        ("Certificate: verified", "100"),
        ("Certificate: not yet verified", "60"),
        ("Certificate: expired", "Ignored"),
        ("Each extra matching certificate", f"+{C.CERT_EXTRA_BONUS}, up to 100"),
        ("Project: skill weight", "Required skill 2, preferred skill 1"),
        ("Project: credit", "With proof 1.0 (full). Without proof 0.6."),
        ("Assessment: weight", f"Employer's own test {C.EMPLOYER_TEST_WEIGHT}. Standard skill test {C.STANDARD_ASSESSMENT_WEIGHT}."),
        ("Assessment: pass mark", f"{C.DEFAULT_PASS_MARK}% by default. Employers can set their own for a must-have test."),
        ("Declared skill counts as proof when", "The student says Intermediate or Advanced"),
    ], widths=[2.5, 5], bold_first_col=True)

    d.h1("8. Institution rating settings (D14)")
    d.table(["Setting", "Proposed value"], [
        ("What we rate", "; ".join(n for _, n in C.INDICATORS)),
        ("Rating scale", "0 None, 1 Limited, 2 Basic, 3 Good, 4 Excellent (see document 02)"),
        ("Score for each rating", "Rating x 25 (so 0 to 100)"),
        ("Institution score", "Average of the up-to-date ratings for the job's domain"),
        ("How long a rating lasts", f"{C.EVIDENCE_VALIDITY_MONTHS} months from the review date"),
        ("Minimum up-to-date ratings", f"{C.MIN_VALID_INDICATORS}. With fewer, this part is not scored."),
    ], widths=[2.5, 5], bold_first_col=True)

    d.h1("9. Leaving students out, ties and versions (D15 to D18)")
    d.p("We check these reasons in this order. Each student gets only the first reason that applies. This way the numbers always add up.")
    d.table(["Reason", "Meaning"], C.EXCLUSION_REASONS, widths=[2, 5], font=8.5)
    d.table(["Setting", "Proposed value"], [
        ("Tie-break order", " > ".join(C.TIE_BREAK)),
        ("Rounding", "Final score only, to one decimal place (0.05 rounds up)"),
        ("Who gets matched", "Students who applied (POC default)"),
        ("Settings version", C.CONFIG_VERSION),
        ("Matching rules version", C.ALGORITHM_VERSION),
    ], widths=[2.5, 5], bold_first_col=True)

    d.h1("10. Kick-off: who owns what (D25)")
    d.p("The workplan only suggests roles. Fill in the names at the Week 1 kick-off.")
    d.table(["Workstream", "Owner", "Back-up"], [
        ("Coordination, timeline, task board", "Prayer Ufot", ""), ("BRD updates and FRS sign-off", "", ""), ("Frontend", "", ""),
        ("Backend, database and access rules", "", ""), ("Matching engine", "", ""), ("UI/UX wireframes", "", ""),
        ("Data and QA (test dataset)", "", ""), ("Documentation and FME pack", "", ""), ("Contact with HR (Osato)", "", ""),
    ], widths=[3, 2, 2])

    d.h1("11. HR workshop plan (60 to 90 minutes)")
    d.numbered([
        "Introduction (10 min): the problem, and how a ranked list with reasons replaces a pile of applications.",
        "How HR judges SIWES students today (15 min): what matters, what rules a student out, what is a bonus. Use the answers for D17 (must-have rules).",
        "Weights (15 min): go through D02 and D03. Show the O1 and O4 results from document 05. Ask: does this order feel right?",
        "Evidence (15 min): D06 and D08 to D13. Should an unverified certificate count? Should projects need proof?",
        "Location and fairness (10 min): D07, D19 and D20. Should preferred schools change the score? What should employers see before shortlisting?",
        "Wrap-up (5 min): write the outcomes in section 2. List follow-ups and who owns them.",
    ])
    d.h1("12. Phase 0 sign-off checklist")
    d.table(["#", "Item", "Owner", "Done"], [
        (1, "Owners agreed (D25)", "Coordinator", ""), (2, "HR workshop held and outcomes written in section 2", "HR contact", ""),
        (3, "Every decision is Decided or clearly postponed", "Team", ""), (4, "Domain models approved (document 02)", "Team", ""),
        (5, "Institution rating approved (document 02, section 5)", "Team", ""), (6, "FRS reviewed (document 03)", "Team", ""),
        (7, "Matching Engine Design reviewed (document 04)", "Matching owner", ""),
        (8, "Expected results in document 05 checked by hand", "Data/QA", ""),
        (9, "Consent text approved and sent for legal review (document 06)", "Team", ""),
        (10, "Settings saved as " + C.CONFIG_VERSION.replace("draft1", "v1"), "Matching owner", ""),
    ], widths=[0.3, 5, 1.5, 0.7])
    d.appendix("Developers use these codes in the database and in the code. Everyone else can skip this page.")
    d.h2("Decision numbers")
    d.p("In the other documents and in code comments, decisions are written D01 to D25. D08 is decision 8, and so on.")
    d.h2("Reasons a student is left out")
    from plain import EXCLUSION_PLAIN
    d.table(["Code", "Plain name", "Meaning"], [(c, EXCLUSION_PLAIN[c], m) for c, m in C.EXCLUSION_REASONS] +
            [("LOW_EVIDENCE", EXCLUSION_PLAIN["LOW_EVIDENCE"], "Eligible, but evidence coverage is below the minimum, so not ranked.")],
            widths=[2.2, 1.8, 4], font=8.5)
    d.h2("Score part keys")
    d.table(["Key", "Score part"], [(k, n) for k, n, _ in C.COMPONENTS], widths=[2, 5])
    d.h2("Version names")
    d.table(["Item", "Name"], [("Settings version (draft)", C.CONFIG_VERSION), ("Matching rules version (draft)", C.ALGORITHM_VERSION)], widths=[3, 3])
    d.save(path)


SKILL_DESC = {
    "TECH_PROG": "Writes, runs and fixes small programs in at least one language (for example Python, Java or JavaScript).",
    "TECH_WEB_FE": "Builds web pages that work on phones and computers, using HTML, CSS and JavaScript.",
    "TECH_WEB_BE": "Builds the server side of an app: handles requests, checks input and returns errors.",
    "TECH_DB": "Creates simple tables and writes SQL queries.",
    "TECH_GIT": "Uses Git to save and share code with a team.",
    "TECH_NET": "Sets up basic networks and finds connection problems.",
    "TECH_SEC": "Follows basic security practice: strong passwords, updates, spotting common threats.",
    "TECH_SUPPORT": "Sets up and fixes computers, printers and common software.",
    "TECH_CLOUD": "Knows the main cloud services and how to put an app online.",
    "TECH_DATA": "Cleans data and makes summaries and charts.",
    "TECH_MOBILE": "Builds a simple mobile app.",
    "TECH_UX": "Draws simple screen designs and tests them with users.",
    "ENG_DRAW": "Reads and makes engineering drawings, including with CAD software such as AutoCAD.",
    "ENG_CIRCUITS": "Works out and builds basic electrical and electronic circuits.",
    "ENG_ELEC_INSTALL": "Wires buildings and equipment safely and to standard.",
    "ENG_PLC": "Reads and writes simple PLC programs; understands sensors and motors.",
    "ENG_INSTR": "Uses measuring tools, checks them, and records readings.",
    "ENG_HSE": "Follows site safety rules: permits, protective gear, spotting hazards.",
    "ENG_MAINT": "Services equipment and finds faults step by step.",
    "ENG_MECH_DESIGN": "Designs parts in CAD and does basic strength checks.",
    "ENG_WORKSHOP": "Uses hand and machine tools; basic welding and fabrication.",
    "ENG_SURVEY": "Uses surveying tools to measure and mark out sites.",
    "ENG_STRUCT": "Works out simple loads on beams and frames.",
    "ENG_SIM": "Uses MATLAB or similar tools for calculations and simulations.",
    "ENG_PROCESS": "Understands how a plant process works and follows plant procedures.",
    "ACC_BOOK": "Records transactions using double entry; keeps ledgers and a trial balance.",
    "ACC_FINSTAT": "Prepares the main financial statements for a small business.",
    "ACC_RECON": "Matches bank and supplier records and explains differences.",
    "ACC_TAX": "Works out and explains PAYE, VAT, company tax and withholding tax in simple cases.",
    "ACC_AUDIT": "Understands audit evidence, sampling and working papers.",
    "ACC_COST": "Works out costs, budgets and the difference between plan and actual.",
    "ACC_EXCEL": "Uses formulas, lookups, pivot tables and charts for finance work.",
    "ACC_SOFTWARE": "Enters transactions and runs reports in Sage, QuickBooks or similar.",
    "ACC_PAYROLL": "Prepares payroll, including tax and pension deductions.",
    "ACC_IFRS": "Knows the main accounting standards (IFRS) for small businesses.",
    "ACC_ANALYSIS": "Works out financial ratios and explains what they mean.",
    "ACC_CONTROLS": "Spots weak controls; understands why duties should be split between people.",
}

DOMAIN_INFO = {
    "technology": dict(
        scope="Software, IT support and networks, data and digital services.",
        placements="Software companies, bank IT departments, telecoms, internet providers, government IT units, start-ups.",
        subareas="Software development; IT support and networking; Cybersecurity; Data and cloud.",
        assessments=["Standard skill tests for TECH_PROG, TECH_DB, TECH_NET and TECH_WEB_FE. These are existing approved tests; approved staff enter the results.",
                     "Employer's own tests: a coding exercise, a fault-finding task or a take-home task."],
    ),
    "engineering": dict(
        scope="Electrical, electronic, mechanical, civil, chemical, petroleum and computer engineering.",
        placements="Power companies, factories, oil and gas service companies, construction firms, workshops.",
        subareas="Electrical and electronic; Mechanical and manufacturing; Civil and structural; Chemical and petroleum.",
        assessments=["Standard HSE (safety) test (ENG_HSE). Employers often make it a must-have.",
                     "Standard skill tests for ENG_CIRCUITS, ENG_DRAW and ENG_ELEC_INSTALL.",
                     "Employer's own tests: a practical task watched by a supervisor and given a score."],
    ),
    "accounting": dict(
        scope="Financial accounting, audit, tax and cost accounting.",
        placements="Audit and tax firms, bank finance departments, company finance teams, government finance offices.",
        subareas="Financial accounting and reporting; Audit; Tax; Cost and management accounting.",
        assessments=["Standard skill tests for ACC_BOOK, ACC_FINSTAT, ACC_TAX and ACC_EXCEL.",
                     "Employer's own tests: a case study (for example, prepare a trial balance) or an Excel task."],
    ),
}

INDICATOR_EVIDENCE = {
    "lab": ("Accreditation report (NUC or NBTE), list of lab equipment, timetable showing student lab hours.",
            "Labs students actually use. For Technology: working computers with internet. For Accounting: computers with spreadsheet and accounting software."),
    "industry": ("Signed agreements with employers, guest lectures and company visits in the last 2 years, past SIWES placement lists.",
                 "Real, recent contact with industry, not just signed papers."),
    "practical": ("Practical courses in the curriculum, photos or inspection notes, practical hours per level.",
                  "Hands-on training built into the courses, such as workshops, simulations or practice firms."),
    "equipment": ("List of equipment with its condition and age, licences for specialist software.",
                  "Tools for the domain, such as PLC trainers, CAD licences, network equipment or accounting software."),
}


def competency_models(path):
    d = Doc("Domain Competency Models", "Technology, Engineering and Accounting: skills, programs, certificates, tests and how we rate institutions", "P0-02")
    d.doc_control("Sets the fixed lists that students, employers and the matching engine all use. The engine cannot match free text, so these lists must exist first.",
                  "Project team, HR (Osato) and partner institutions", RELATED)
    d.h1("1. How these lists are used")
    d.bullets([
        "**Skills** are the shared language. Students pick skills from the list for their profile, projects, certificates and tests. Employers choose required and preferred skills from the same list.",
        "**Program levels** decide the course match score. They also decide who passes the employer's lowest course match level (D04, D05).",
        "**Certificates** come from a fixed list so we can link them to skills and check them (D10).",
        "**Tests** are either standard skill tests or the employer's own test (D12, D24).",
        "**Institution ratings** give every school a fair, evidence-based score for each domain (D14).",
        "After sign-off, an admin can add skills, programs and certificates. Every change is saved as a new version.",
    ])
    d.h2("1.1 Skill levels (students choose one for each skill)")
    d.table(["Level", "Meaning", "Counts as proof? (D13)"], [
        ("Beginner", "Has studied it but needs close help to use it.", "No"),
        ("Intermediate", "Has used it in coursework or a project. Needs only some help.", "Yes"),
        ("Advanced", "Has used it many times or in a real job. Could help a classmate.", "Yes"),
    ], widths=[1.2, 5, 1.5])

    for n, (dom, label) in enumerate(C.DOMAINS.items(), start=2):
        info = DOMAIN_INFO[dom]
        d.h1(f"{n}. {label}")
        d.table(["Item", "Detail"], [("What it covers", info["scope"]), ("Typical SIWES employers", info["placements"]), ("Main areas", info["subareas"])],
                widths=[1.5, 5], bold_first_col=True)
        d.h2(f"{n}.1 Skills")
        d.table(["Skill", "What Intermediate looks like"],
                [(v[1], SKILL_DESC[k]) for k, v in C.SKILLS.items() if v[0] == dom], widths=[2.4, 5.2], font=8.5)
        d.h2(f"{n}.2 Programs and their course match level")
        rows = [(p, C.BAND_NAME[C.band_for(p, dom)], C.BAND_SCORE[C.band_for(p, dom)])
                for p in C.PROGRAMS if C.band_for(p, dom) != "unrelated"]
        rows.sort(key=lambda r: -r[2])
        d.table(["Program", "Level", "Score"], rows, widths=[3, 2, 1])
        d.p("Any program not listed is Unrelated (score 0) for this domain.", italic=True, size=9)
        d.h2(f"{n}.3 Certificates")
        d.table(["Certificate", "Issued by", "Skills it shows"],
                [(v[0], v[1], "; ".join(C.SKILLS[x][1] for x in v[2])) for k, v in C.CERTS.items() if C.SKILLS[v[2][0]][0] == dom],
                widths=[3.2, 2, 2.6], font=8.5)
        d.h2(f"{n}.4 Tests")
        d.bullets(info["assessments"])

    d.h1("5. How we rate institutions")
    d.p("We rate each school **separately for each domain**, because a school can be strong in Engineering and weak in Accounting. "
        "We rate four things from BRD FR2. Every rating needs evidence and a review date. Ratings older than 24 months are ignored. "
        "If fewer than 2 ratings are up to date, the institution part is not scored for that domain (D14).")
    d.h2("5.1 Rating levels")
    d.table(["Rating", "Label", "Meaning", "Score"], [(l, n, desc, l * 25) for l, n, desc in C.INDICATOR_LEVELS], widths=[0.6, 1, 4.5, 1.2])
    d.h2("5.2 What we rate and what evidence we accept")
    d.table(["What we rate", "What to look for", "Evidence we accept"],
            [(name, INDICATOR_EVIDENCE[k][1], INDICATOR_EVIDENCE[k][0]) for k, name in C.INDICATORS], widths=[1.6, 3, 3.4], font=8.5)
    d.h2("5.3 Rules for recording ratings")
    d.bullets([
        "The school rates itself and attaches evidence. A platform admin checks it and sets the final rating. Until then it shows as 'self-reported'.",
        "Each rating records: school, domain, what is rated, the rating, the evidence, who checked it, and when.",
        "Students and employers see the school's score for the domain and the review date. They do not see the evidence itself.",
        "Example: ratings of 4, 4, 3 and 4 give (4 + 4 + 3 + 4) / 4 x 25 = 93.75. If two ratings are out of date, we average only the other two.",
    ])
    d.note("Fairness check (D03): this score is about the school, not the student. Document 05 includes a strong student from a weak school, so HR can judge whether 20% is the right weight.")
    d.appendix("Each skill and certificate has a fixed code used in the database. Codes are never reused or renamed. Everyone else can skip this section.")
    d.h2("Skill codes")
    d.table(["Code", "Skill", "Domain"], [(k, v[1], C.DOMAINS[v[0]]) for k, v in C.SKILLS.items()], widths=[2, 4, 1.5], font=8)
    d.h2("Certificate codes")
    d.table(["Code", "Certificate", "Skill codes"], [(k, v[0], ", ".join(v[2])) for k, v in C.CERTS.items()], widths=[2.2, 3.6, 2.2], font=8)
    d.save(path)
