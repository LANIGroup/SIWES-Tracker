import json

from docx.shared import Pt

import config as C
import engine as E
from build_a import RELATED
from docgen import Doc

M, S_, CO = "Must", "Should", "Could"

FRS = [
    ("2. Accounts and access", "AUTH", "BRD 7, NFR Security", [
        ("AUTH-01", "A student can sign up with email and password, confirm they are 18 or older (D21), and sign in.", M, 1, "The account, profile and student role are created. Sign-up is blocked if the student is not 18+."),
        ("AUTH-02", "Users can sign out. They can reset a forgotten password by email.", M, 1, "The reset link expires. The old password stops working after a reset."),
        ("AUTH-03", "An admin approves employer and school accounts. Each one is linked to one organization or school.", M, 1, "No one can make themselves an employer, school user or admin."),
        ("AUTH-04", "After sign-in, each user goes to their own dashboard. They can only open pages for their role.", M, 1, "Other roles' pages show 'not permitted'. The database also blocks the data, not just the screen."),
        ("AUTH-05", "An admin can switch off an account. A switched-off account cannot sign in or be matched.", M, 2, "The student is left out of the next match run (INACTIVE)."),
    ]),
    ("3. Student profile (BRD FR1)", "STU", "FR1", [
        ("STU-01", "On first sign-in, the student reads the consent notice (document 06) and makes their choices. We save the notice version, the choices and the time.", M, 2, "No data is used for matching before consent. The consent shows in the activity log."),
        ("STU-02", "The student enters school, program (from the list), level, graduation year, GPA and scale (5.0 or 4.0).", M, 2, "A GPA higher than the scale is rejected with a clear message."),
        ("STU-03", "The student adds skills from the skill list and picks a level (Beginner, Intermediate or Advanced).", M, 2, "Free-text skills are not allowed. Searching by name works."),
        ("STU-04", "The student adds certificates from the list, with dates and an optional file.", M, 2, "Shows 'not yet verified' until an admin checks it. Expired ones are marked."),
        ("STU-05", "The student adds projects with a title, description, skills used, and a link or file as proof.", M, 2, "Each project needs at least one skill."),
        ("STU-06", "The student uploads documents to private storage (PDF, JPG or PNG, up to 5 MB each).", M, 2, "Files are never public. Only the owner and allowed users get a short-lived link."),
        ("STU-07", "The student picks up to 5 preferred states and says whether they will relocate.", M, 2, "States come from a fixed list. This sets the location score (D07)."),
        ("STU-08", "The student sees a checklist of what would improve their match. It never says they are not eligible.", S_, 2, "The checklist shows missing optional evidence."),
        ("STU-09", "The student browses open opportunities and filters by domain and state.", M, 3, "Draft and closed opportunities never appear."),
        ("STU-10", "The student can apply once to each opportunity. A copy of their consent is saved with the application.", M, 3, "A second application to the same opportunity is refused."),
        ("STU-11", "The student sees their application status (submitted, shortlisted, tested, selected, not selected).", S_, 3, "Students never see other students' scores or ranks."),
        ("STU-12", "The student can withdraw consent or close their account. They are then left out of all new matching.", M, 2, "Left out with NO_CONSENT. Documents are deleted as set in D22."),
    ]),
    ("4. Institutions (BRD FR2)", "INS", "FR2", [
        ("INS-01", "A school user keeps the school profile up to date: name, type, state.", M, 2, "Only an admin can mark a school as verified."),
        ("INS-02", "A school user lists its faculties, departments and programs. Each program is linked to one on the platform list.", M, 2, "Programs not on the list are requested from an admin."),
        ("INS-03", "A school user submits ratings for each domain, with evidence and a review date (document 02, section 5).", M, 2, "After an admin checks it, the status changes from 'self-reported' to 'checked'."),
        ("INS-04", "A school sees a list of its students who agreed to share, with only the approved details.", S_, 2, "No GPA, documents or contact details unless agreed in D20 and document 06."),
        ("INS-05", "A school sees placement and test totals for its students.", S_, 5, "Numbers below 5 are hidden (D23)."),
    ]),
    ("5. Employers and opportunities (BRD FR3)", "EMP", "FR3, FR7", [
        ("EMP-01", "An employer fills in the organization profile (name, industry, state). An admin verifies it.", M, 2, "Unverified organizations can save drafts but cannot publish."),
        ("EMP-02", "An employer creates an opportunity: title, domain, description, number of places, state, dates and application period.", M, 3, "Saved as a draft. Each field shows its own error message."),
        ("EMP-03", "An employer picks required and preferred skills from the skill list.", M, 3, "At least one required skill."),
        ("EMP-04", "An employer sets must-have rules from the allowed list (D17).", M, 3, "Students can see the must-have rules on the opportunity page."),
        ("EMP-05", "An employer can change the weights (0% to 40% each). The screen shows the total and will not save unless it is 100%.", M, 3, "Default weights are filled in (D02)."),
        ("EMP-06", "An employer can filter the ranked list by preferred schools. This does not change scores (D19).", CO, 4, "Scores are the same with or without the filter."),
        ("EMP-07", "An employer can set up their own test (name, maximum score) and enter results for applicants.", S_, 3, "Scores outside the range are rejected. The entry is logged."),
        ("EMP-08", "An employer moves an opportunity from draft to published, closed and archived. Deleting a draft asks for confirmation.", M, 3, "A copy of the rules is saved at each match run."),
        ("EMP-09", "An employer starts matching for a published opportunity.", M, 4, "Results in under 10 seconds for the agreed test size. Clicking twice does not start two runs."),
        ("EMP-10", "An employer sees the Top 5, Top 10 or all ranked students, with the match %, the score for each part, strengths, gaps, missing evidence and any tie-break.", M, 4, "The values shown match the saved run exactly."),
        ("EMP-11", "An employer sees how many applicants were left out and why (numbers only), and how many were not ranked.", S_, 4, "The numbers add up to the total applicants."),
        ("EMP-12", "An employer can shortlist, mark as tested, select or reject students. Documents open only after shortlisting and with the student's consent (D20).", M, 4, "Every change is logged."),
    ]),
    ("6. Tests and checking certificates (BRD FR4)", "ASM", "FR4", [
        ("ASM-01", "Approved staff enter standard skill test results (skill, score, maximum, date) for a student (D24).", M, 3, "Only approved staff can do this. Scores are checked. The entry is logged."),
        ("ASM-02", "Results of an employer's own test are linked to that opportunity. Only that employer and the student can see them.", M, 3, "Other employers cannot read them."),
        ("ASM-03", "An admin verifies or rejects a student's certificate. The score reasons show whether it was verified.", M, 3, "The change is logged and the student is told in the app."),
    ]),
    ("7. Matching and ranking (BRD FR5, FR6, FR7)", "MAT", "FR5, FR6, FR7", [
        ("MAT-01", "The engine checks the six reasons for leaving a student out, in a fixed order. Each student gets at most one reason.", M, 4, "Results match document 05."),
        ("MAT-02", "The engine scores the seven parts from 0 to 100, as set out in document 04. A part with no evidence is 'not scored', with a reason.", M, 4, "Matches document 05 to one decimal place."),
        ("MAT-03", "Parts that are not scored are left out and the other parts share their weight. Students need 65% evidence coverage to be ranked.", M, 4, "Students with too little evidence are listed separately as 'not ranked'."),
        ("MAT-04", "Ties are broken in the order set in D15. The reason for the tie-break is shown.", M, 4, "Ties in document 05 come out as listed."),
        ("MAT-05", "Each run saves the rules version, the settings version, a fingerprint of the criteria, how long it took and how many students were checked.", M, 4, "Running again with the same data gives the same result."),
        ("MAT-06", "Location matching uses states, zones and willingness to relocate. No exact addresses (FR7).", M, 4, "The ranked list can be filtered by state or zone."),
        ("MAT-07", "Matching never uses gender, age, religion, ethnicity, state of origin or other unrelated personal details.", M, 4, "These details are never loaded into matching."),
    ]),
    ("8. Dashboards and reports (BRD FR8)", "DSH", "FR8", [
        ("DSH-01", "Employer dashboard: opportunities, applicants, eligible, shortlisted, tested and selected students; time to first shortlist; spread of scores.", M, 5, "Shows only their own organization."),
        ("DSH-02", "School dashboard: students who agreed, applications, placements, placement success rate, test results by program and domain.", M, 5, "Numbers below 5 are hidden (D23)."),
        ("DSH-03", "Admin dashboard: active organizations, opportunities by domain and state, placement funnel, school participation and rankings, data quality.", M, 5, "Totals only."),
        ("DSH-04", "Reports that can be downloaded: ranking summary, employer activity, school performance.", S_, 5, "No individual student records in downloads."),
    ]),
    ("9. Admin", "ADM", "Architecture 3", [
        ("ADM-01", "An admin verifies organizations and schools and checks school ratings.", M, 2, "Each decision is logged."),
        ("ADM-02", "An admin manages the skill, program and certificate lists. Every change is versioned.", M, 2, "Skill IDs are never reused."),
        ("ADM-03", "An admin manages the settings versions (default weights, levels, limits). Only one is active at a time. Old runs keep their version.", M, 4, "A new version does not change old results."),
        ("ADM-04", "An admin can view the activity log and filter it by person, action and date.", M, 1, "Log entries cannot be changed or deleted."),
    ]),
]

NFR = [
    ("NFR-01", "Speed", "Match results in under 10 seconds for 95% of runs, using the agreed test size. Record the size used."),
    ("NFR-02", "Availability", "The platform is up 99% of the time during the POC, measured each month."),
    ("NFR-03", "Security", "Each role can only reach its own data. This is enforced in the database and server, not just the screen. Everything is blocked unless allowed. Secret keys never reach the browser."),
    ("NFR-04", "Privacy", "Consent is saved with its version, choices and time. Documents are private. We collect only what we need. Data is kept only as long as D22 says. Check against the Nigeria Data Protection Act 2023 before using real data."),
    ("NFR-05", "Ease of use and accessibility", "Works on phones, tablets and computers. Main tasks can be done with a keyboard only, with visible focus, clear labels and good contrast (aim: WCAG 2.1 AA)."),
    ("NFR-06", "Explainable scores", "Every score shown can be worked out again from the saved data, settings version and rules."),
    ("NFR-07", "Activity log", "Sign-ups, consent, checks, tests, matching and status changes are logged, without sensitive details."),
    ("NFR-08", "Easy to maintain", "Code is split into clear parts. Weights, levels and limits are settings, not code. Database changes only go in through reviewed scripts."),
    ("NFR-09", "Room to grow", "Matching can later run in the background with paged results if the number of students grows."),
]


def frs(path):
    d = Doc("Functional Requirements Specification", "What the proof of concept must do for each user, and how we test it (BRD deliverable 2)", "P0-03")
    d.doc_control("Turns the BRD into requirements we can build and test. Each one has an ID, a priority, the phase that builds it, and a test.",
                  "Project team (developers, QA, UI/UX) and coordinator", RELATED)
    d.h1("1. Scope, users and how to read this")
    d.p("In scope: everything in the BRD 'In Scope' list, for Technology, Engineering and Accounting (D01). Not in scope: mobile apps, national rollout, advanced AI, links to university systems, logbooks, internship monitoring and government data warehouses.")
    d.table(["User", "Who", "What they want"], [
        ("Student", "A SIWES student aged 18 or older", "Build a profile with proof of skills, apply, track progress, and control their consent."),
        ("Employer", "Staff of a verified organization", "Post opportunities with clear rules and get a ranked shortlist with reasons."),
        ("School", "Staff of a verified institution", "Keep programs and ratings up to date and see how their students do."),
        ("Admin", "Platform team", "Check organizations, schools and certificates; manage lists and settings; review activity and data quality."),
        ("Assessor", "Approved school or platform staff", "Enter standard skill test results (D24). This is a permission, not a separate dashboard."),
    ], widths=[1, 1.8, 5])
    d.p("**Priority:** Must = needed for the POC to be done. Should = expected for the FME demo. Could = only if time allows. **Phase** = the workplan phase that builds it.")
    d.h2("1.1 Main user journeys")
    d.numbered([
        "**Student joins:** signs up, confirms 18+, reads the consent notice, adds school details, skills, a project and a certificate, picks preferred states, and sees the checklist.",
        "**Employer posts an opportunity:** sets up the organization (admin verifies it), creates an opportunity, picks skills, sets must-have rules and weights (total 100%), and publishes.",
        "**Apply and match:** students apply. The employer runs matching. The Top 5 or Top 10 appear with match %, score breakdown and reasons. The employer shortlists. Documents unlock.",
        "**School adds evidence:** the school links its programs and submits ratings with evidence. An admin checks them. The scores are then used in matching.",
        "**Admin review:** checks organizations and certificates, manages lists and settings, reads the activity log and dashboards.",
    ])
    for title, _, ref, reqs in FRS:
        d.h1(title)
        d.p(f"BRD reference: {ref}", italic=True, size=9)
        d.table(["Requirement", "Priority", "Phase", "How we test it"],
                [(r, p, ph, a) for i, r, p, ph, a in reqs], widths=[3.8, 0.7, 0.5, 2.8], font=8.5)
    d.h1("10. Quality requirements")
    d.table(["Area", "Requirement"], [(a, r) for _, a, r in NFR], widths=[1.6, 6], font=8.5)
    d.h1("11. Business rules")
    d.p("This document does not repeat the matching rules. You can find them here: weights, levels and limits in document 01 (D02 to D18) and document 04; skills and school ratings in document 02; consent and data retention in document 06. "
        "This way each rule is written in one place only.")
    d.h1("12. Open questions")
    d.bullets([
        "Should employers see a student's name before shortlisting, or should the list hide names (D20)?",
        "Will schools provide staff to enter standard test results, or will the platform team do it (D24)?",
        "Should employers be allowed to require a certificate (D17)?",
    ])
    d.appendix("Each requirement has a code so developers and testers can refer to it in tasks, tests and code. Everyone else can skip this section.")
    d.h2("Requirement codes")
    rows = []
    for title, _, ref, reqs in FRS:
        for i, r, p_, ph, a in reqs:
            rows.append((i, r))
    rows += [(i, f"{a}: {r}") for i, a, r in NFR]
    d.table(["Code", "Requirement"], rows, widths=[1, 6.5], font=8)
    d.h2("Link to the BRD")
    d.table(["BRD requirement", "Requirements in this document"], [
        ("FR1 Student Profile Management", "AUTH-01, STU-01 to STU-12"),
        ("FR2 Institutional Competency Framework", "INS-01 to INS-05, ADM-01"),
        ("FR3 Employer Requirement Management", "EMP-01 to EMP-08"),
        ("FR4 Candidate Assessment Engine", "ASM-01 to ASM-03, EMP-07"),
        ("FR5 Intelligent Matching Engine", "MAT-01 to MAT-05, MAT-07, EMP-09"),
        ("FR6 Candidate Ranking", "EMP-10, EMP-11, MAT-04"),
        ("FR7 Geo-Matching", "STU-07, MAT-06, EMP-04"),
        ("FR8 Analytics Dashboard", "DSH-01 to DSH-04, INS-05"),
        ("Quality requirements (BRD section 8)", "NFR-01 to NFR-09"),
        ("Success criteria (BRD section 10)", "EMP-02 to EMP-05, STU-02 to STU-07, EMP-10, document 02 (3 domains), document 05, and the Phase 6 comparison with current portals"),
    ], widths=[2.5, 5])
    d.save(path)


def med(path):
    d = Doc("Matching Engine Design", "How we rank SIWES students in a fair, repeatable way, with reasons for every score (BRD deliverable 4)", "P0-04")
    d.doc_control("Explains exactly how the engine decides who is eligible, how it scores and ranks students, and how it explains each result. We will build and test the engine against this. It will be finalised in Phase 4.",
                  "Matching engine owner, backend developers, QA and HR", RELATED)
    d.h1("1. Principles")
    d.bullets([
        ("Repeatable. ", "The same data and settings always give the same scores and order. There is no AI or machine learning in this phase."),
        ("Must-have rules come first. ", "A high score can never make up for failing a must-have rule."),
        ("Missing is not zero. ", "If evidence is missing, we leave that part out instead of giving 0. Students with too little evidence are listed as 'not ranked', not ranked low (D08, D09)."),
        ("Every score is explained. ", "We save the score for each part, the weights, what was missing and any tie-break. The employer sees exactly these values."),
        ("Versioned. ", "Each run saves the rules version, the settings version and a fingerprint of the employer's criteria."),
        ("Fair. ", "We only use evidence related to the job. Gender, age, religion, ethnicity and state of origin are never used. For location we only use the states the student prefers."),
        ("Support, not decision. ", "The ranking helps the employer decide. It never places a student by itself."),
    ])
    d.h1("2. What the engine uses")
    d.table(["From", "Details used"], [
        ("Opportunity", "Domain, state, status, application dates, required and preferred skills, must-have rules (D17), weights, employer's own test"),
        ("Student", "Account status, consent choices, program, school, level, GPA and scale, preferred states, willingness to relocate, declared skills, certificates (status and expiry), projects (skills and proof), test results"),
        ("School", "Ratings and review dates for the opportunity's domain"),
        ("Settings", f"Version {C.CONFIG_VERSION}: the levels, scores and limits in document 01"),
        ("Placements and applications", "Confirmed placements (to check for clashes) and application time (for ties)"),
    ], widths=[1.5, 6])
    d.h1("3. Steps")
    d.numbered([
        "**Check and copy:** make sure the person is an active member of the employer's organization. Save a copy of the criteria and weights, plus a fingerprint of them. Create the match run. A request ID stops repeated clicks from starting a second run.",
        "**Check the settings:** each weight is between 0% and 40% and the total is 100%. There is at least one required skill.",
        "**Load students:** for the POC, only students who applied (D18). Load only the details listed in section 2.",
        "**Step 1, who is eligible:** see section 4. Save one reason for each student who is left out.",
        "**Step 2, scoring:** see section 5. Check evidence coverage. Round the score.",
        "**Rank:** sort using the tie-break order in section 6. Number the ranks from 1. Keep a separate list of students who are not ranked.",
        "**Save:** save all results together, with the reasons in section 7. Record the totals, how long it took and whether it worked.",
    ])
    d.h1("4. Step 1: who is eligible")
    d.p("We run these checks in order. The first check a student fails is their only reason. This way the numbers always add up to the total.")
    d.table(["Order", "Check", "Short name", "Details"], [
        (1, "Account is active", "INACTIVE", "Account switched off or suspended."),
        (2, "Student agreed to matching", "NO_CONSENT", "No consent, consent withdrawn, or consent does not cover matching."),
        (3, "Course match is at or above the employer's lowest level", "DOMAIN_MISMATCH", "A program that is not on the list also fails."),
        (4, "No clashing placement", "ALREADY_PLACED", "Already has a confirmed placement at the same time."),
        (5, "Passes all must-have rules", "REQUIRED_CRITERION_FAILED", "Level too low, GPA too low, no proof of a must-have skill, wrong location, or failed a must-have test."),
        (6, "Has all must-have evidence", "REQUIRED_EVIDENCE_MISSING", "No GPA when a minimum GPA is set, or a must-have test not taken."),
    ], widths=[0.5, 2.3, 2, 3.5], font=8.5)
    d.p("A student has **proof of a skill** if any of these is true: they declared it at Intermediate or Advanced; a current certificate covers it; a project uses it; or they passed a test on it (D13).")
    d.h1("5. Step 2: scoring each part")
    d.p("Each part is worked out on its own. It gives a score from 0 to 100, or 'not scored' with a reason.")
    d.table(["Part", "How it is scored", "Not scored when"], [
        ("Course match", "Score for the program's level in this domain: Core 100, Closely related 70, Adjacent 40, Unrelated 0.", "The program is not on the list."),
        ("Academic performance", "GPA divided by the scale, times 100. Scales 5.0 and 4.0 only.", "No GPA, unknown scale, or GPA higher than the scale."),
        ("Institution rating", "Average of the school's up-to-date ratings for this domain, times 25.", "Fewer than 2 ratings checked in the last 24 months."),
        ("Certifications", "Best matching certificate that has not expired: verified 100, not yet verified 60. Add 10 for each extra one, up to 100. 'Matching' means it covers a required or preferred skill.", "No matching certificate that has not expired."),
        ("Projects and portfolio", "For each of the job's skills, check the student's projects. Required skills count 2, preferred skills count 1. A skill with proof gets full credit; without proof, 60%. Score = credit earned / most possible x 100.", "No project shows any of the job's skills."),
        ("Assessments", "Turn each test result into a score out of 100. Take the average. The employer's own test counts twice; standard skill tests on the job's skills count once.", "No test that relates to the job."),
        ("Location suitability", "Best result from the student's preferred states: same state 100, same zone 75, willing to relocate 50, otherwise 0.", "No preferred state given."),
    ], widths=[1.5, 4.2, 2], font=8.5)
    d.h2("5.1 Putting the parts together")
    d.p("Only the parts that were scored are used. **Score = (each part's score x its weight, added up) / (the weights of the scored parts, added up).** "
        "**Evidence coverage = the weights of the scored parts, added up, as a percentage.**")
    d.p(f"If coverage is below {int(C.MIN_COVERAGE * 100)}%, or no part could be scored, the student is eligible but **not ranked (too little evidence)**. Otherwise, the score is rounded to one decimal place.")
    d.h1("6. Ranking and ties")
    d.numbered(C.TIE_BREAK)
    d.p("**Proof of required skills** = how many of the job's required skills the student has proof of (see section 4). When two students have the same score, the reasons show which rule decided the order.")
    d.h1("7. What we save for each student")
    d.p("For each student, we save their score, the score for each part, what was missing, their strengths and gaps, and any tie-break. The employer sees these next to the match %. The appendix shows an example of the saved record.")
    res = E.run("O1")
    r = next(x for x in res["ranked"] if x["sid"] == "S02")
    o = res["opp"]
    strengths, gaps = E.explain(r, o)
    payload = {
        "algorithm_version": C.ALGORITHM_VERSION, "config_version": C.CONFIG_VERSION,
        "criteria_hash": "sha256:<fingerprint>", "student_id": "S02", "rank": r["rank"], "score": r["score"],
        "coverage": round(r["coverage"], 2), "required_skill_coverage": round(r["req_cov"], 2),
        "missing": r["missing"], "strengths": strengths, "gaps": gaps,
        "tie_break_applied": r["tiebreak"],
    }
    comps = [{"key": k, "value": None if r["comps"][k][0] is None else E.r1(r["comps"][k][0]),
              "weight": o["weights"][k], "reason": r["comps"][k][1]} for k in o["weights"]]
    text = json.dumps(payload, indent=2)[:-2] + ',\n  "components": [\n' + ",\n".join("    " + json.dumps(c) for c in comps) + "\n  ]\n}"
    d.p("**On screen:** strengths are parts scoring 75 or more. Gaps are parts scoring below 50. Parts that were not scored are listed with a simple reason. Certificates show whether they are verified. A tie-break is shown only when there was a tie.")
    d.h1("8. Worked example")
    d.p("S02 (Computer Science, Baobab State Polytechnic, Kano) for O1 Junior Software Developer Intern (Lagos), with the default weights:")
    rows = []
    for k in o["weights"]:
        v, note = r["comps"][k]
        w = o["weights"][k]
        rows.append((C.COMPONENT_NAME[k], "Not scored" if v is None else f"{v:.2f}", w, "-" if v is None else f"{v * w:.2f}", note))
    rows.append(("**Total**", "", sum(o['weights'].values()), f"**{r['weighted_total']:.2f}**", ""))
    d.table(["Part", "Score", "Weight", "Score x weight", "Why"], rows, widths=[1.8, 0.8, 0.7, 1.1, 3])
    d.p(f"Final score = {r['weighted_total']:.2f} / {r['available_weight']} = **{r['score']}**. Evidence coverage is {r['available_weight']}%.")
    d.bullets([
        "Projects: the 3 required skills (worth 2 each) and the 2 preferred skills (worth 1 each) are all shown with proof. 8 out of 8 = 100.",
        "Assessments: only the employer's test, 91 out of 100 = 91.0.",
        "Certification: Java Foundations, not yet verified = 60.",
        "Location: prefers Kano, willing to relocate = 50.",
    ])
    d.h1("9. What we store")
    d.table(["Table", "Main fields"], [
        ("match_runs", "id, opportunity, who started it, request ID (one per opportunity), rules version, settings version, copy of the criteria, fingerprint, status (waiting, running, done, failed), number of applicants, eligible, ranked, not ranked, count for each reason left out, start and end time, time taken"),
        ("match_results", "id, match run, student, eligible (yes/no), reason left out, rank (empty if not ranked or left out), score, evidence coverage, proof of required skills, score for each part, reasons. One result per student per run."),
    ], widths=[1.3, 6])
    d.bullets([
        "Only the matching function on the server can write runs and results. Employers can read results only for their own opportunities.",
        "Only admins can see details of students who were left out. Employers see just the number for each reason (EMP-11).",
        "If the same request ID is sent again, we return the existing run instead of starting a new one.",
    ])
    d.h1("10. Speed")
    d.bullets([
        "Target: under 10 seconds for 95% of runs, on the agreed test size. We propose 2,000 students with 50 applicants per opportunity, plus a test that searches all 2,000.",
        "Load the data in a few large queries, not one per student. Score in memory. Save all results at once.",
        "If runs get close to 10 seconds, run them in the background and show results in pages. Do not just raise the time limit.",
    ])
    d.h1("11. Testing")
    d.table(["Type", "What we check"], [
        ("Unit", "Each part with edge cases: GPA at the top of the scale, wrong scale, expired or unverified certificates, projects without proof, old school ratings, every location level."),
        ("Unit", "Sharing weights when parts are missing, the 65% limit (64.9 vs 65.0), rounding (x.x5 rounds up), each tie-break rule."),
        ("Acceptance", "Document 05: every score, rank, 'not ranked' and reason for leaving out must match exactly."),
        ("Repeatability", "Run again with the same data: the same results and fingerprint. Change one weight: a new fingerprint, and the old run stays the same."),
        ("General rules", "A score is always between 0 and 100. Adding a must-have rule never adds a student. Improving one part never lowers the score."),
        ("Speed", "Measured on the agreed test size and recorded in the Pilot Evaluation Report."),
    ], widths=[1.2, 6])
    d.h1("12. Known limits to discuss with HR")
    d.bullets([
        "Because missing parts are left out, a student with weak evidence in a part can score lower than a student with none. The 65% limit reduces this. Example: in O4 (document 05), S30 has no projects but ranks first.",
        "The institution rating rewards the school, not the student (D03).",
        "Course match works at domain level, so Mechanical and Electrical Engineering score the same for an electrical job (D04). Employers can make up for this with required skills and a minimum course level.",
        "Skills students declare themselves affect eligibility and ties, but not the score (D13).",
    ])
    d.appendix("Codes and data formats used by developers. Everyone else can skip this section.")
    d.h2("Codes for leaving a student out")
    from plain import EXCLUSION_PLAIN
    d.table(["Code", "Short name"], list(EXCLUSION_PLAIN.items()), widths=[3, 3])
    d.h2("Example of a saved result (student S02, opportunity O1)")
    para = d.d.add_paragraph()
    run = para.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(8)
    d.save(path)
