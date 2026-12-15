import engine as E
from dataset import STUDENTS
from docgen import Doc


def overview(path):
    d = Doc("Start Here: Phase 0 Overview", "What the Phase 0 documents are about, in plain English. Read this first.", "P0-00")

    d.h1("What we are building")
    d.p("A website where employers post SIWES places, students apply, and the platform **ranks the applicants** for the employer. "
        "Each student's rank comes with simple reasons, for example: \"strong projects and test scores, but the school has few facilities\".")
    d.p("The goal is to place students on **merit**, not on who they know. This is what we will show the Federal Ministry of Education (FME).")

    d.h1("What Phase 0 is for")
    d.p("Before we build anything, we must agree **how the ranking should work**. Changing these rules after we build would mean redoing work. "
        "So Phase 0 writes everything down, gets HR (Osato) and the team to agree, and then signs it off.")
    d.p("We have drafted six documents. Everything in them is a **suggestion** until the team agrees.")

    d.h1("The six documents in one line each")
    d.table(["Document", "In plain words", "Who should read it"], [
        ("01 Decision Sheet", "The questions we still need to answer, each with a suggested answer.", "Everyone, especially HR"),
        ("02 Competency Models", "The fixed lists of skills, courses and certificates for Technology, Engineering and Accounting, and how we rate schools.", "Team, HR, schools"),
        ("03 Requirements", "The list of features the website must have, for students, employers, schools and admins.", "Developers and testers"),
        ("04 Matching Engine", "The recipe for working out each student's score and rank.", "Developers, HR"),
        ("05 Test Data", "30 made-up students with the correct answers worked out, to test the engine.", "Testers, developers, HR"),
        ("06 Consent & Privacy", "What students agree to when they sign up, and how we protect their data.", "Team, a legal adviser"),
    ], widths=[1.6, 4.4, 1.6], bold_first_col=True)
    d.p("Each document has an appendix at the back with the codes developers need. You can skip it.", italic=True, size=9.5)

    d.h1("How the ranking works")
    d.numbered([
        "**Remove students who can't be considered.** For example: they didn't agree to matching, their course doesn't fit the job, they already have a placement, or they fail one of the employer's must-have rules (such as a minimum GPA).",
        "**Score everyone else on seven things:** how well their course fits, their school's facilities, their GPA, their projects, their test results, their certificates and their location.",
        "**Combine the seven scores into one percentage.** The employer chooses how much each one counts. If a student has no evidence for one of them, we skip it instead of giving 0.",
        "**Don't rank students with too little evidence.** If we can score less than 65% of the total, we list the student separately as 'not ranked'.",
        "**Sort, and break ties fairly.** Higher score first. Then whoever has proof of more required skills. Then whoever applied first.",
        "**Show the reasons.** The employer sees each student's score, strengths, gaps and anything missing.",
    ])
    r1 = next(r for r in E.run("O1")["ranked"] if r["sid"] == "S02")
    d.note(f"**Example from the test data.** {STUDENTS['S02']['name']} studies at a poorly equipped polytechnic in Kano but has strong projects and tests. "
           f"For the software job in Lagos, they rank **#{r1['rank']} with {r1['score']}%**. "
           f"{STUDENTS['S03']['name']} has the best GPA at the best-connected university but no projects, tests or certificates, so they are **not ranked**. "
           "This shows the platform rewards ability, not connections.")

    d.h1("The main questions for HR")
    d.bullets([
        "**How much should each thing count?** We suggest course 20%, school 20%, GPA 15%, projects 15%, tests 15%, certificates 10%, location 5%.",
        "**Is 20% too much for the school?** It can hold back a strong student from a weak school.",
        "**If a student has nothing to show for something** (no projects, say), should we skip it or count it as 0? We suggest skipping it.",
        "**Should a certificate count before we have checked it is real?** We suggest yes, but for less (60 instead of 100).",
        "**What should employers see before shortlisting?** We suggest first name, course and school, but no contact details or documents.",
        "**Which must-have rules can employers set?** We suggest minimum GPA, minimum level, must-have skills, location and a must-have test.",
    ])

    d.h1("What we need from you")
    d.table(["Step", "Who", "Done"], [
        ("Agree who owns each part of the work (frontend, database, matching, design, testing, documents)", "Team, at the kick-off", ""),
        ("Hold the HR meeting and write down the answers (agenda in document 01)", "Team and Osato", ""),
        ("Read and comment on documents 02, 03 and 04", "Team", ""),
        ("Check a few of the test answers in document 05 by hand", "Testing owner", ""),
        ("Send document 06 to a legal adviser", "Coordinator", ""),
        ("Sign off Phase 0 using the checklist at the end of document 01", "Coordinator", ""),
    ], widths=[5, 1.8, 0.7])

    d.h1("What comes next")
    d.p("Once Phase 0 is signed off (or while the HR meeting is being arranged), we start **Phase 1: Foundation**. "
        "First we draw the main screens (wireframes) for the team to review. Then we set up the project, sign-in for the four user types, the database and its security rules. "
        "Phase 1 is done when each type of user can sign in and see only their own data.")
    d.save(path)
