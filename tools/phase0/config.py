"""Phase 0 proposed configuration: single source for every document."""

CONFIG_VERSION = "cfg-2026.12-draft1"
ALGORITHM_VERSION = "match-v0.1-draft"
AS_OF = "2026-12-01"  # reference date used by the acceptance dataset

DOMAINS = {
    "technology": "Technology",
    "engineering": "Engineering",
    "accounting": "Accounting",
}

# Component keys in display order, with BRD preliminary weights.
COMPONENTS = [
    ("course", "Course match", 20),
    ("institution", "Institution rating", 20),
    ("academic", "Academic performance", 15),
    ("projects", "Projects and portfolio", 15),
    ("assessments", "Assessments", 15),
    ("certifications", "Certifications", 10),
    ("location", "Location suitability", 5),
]
DEFAULT_WEIGHTS = {k: w for k, _, w in COMPONENTS}
COMPONENT_NAME = {k: n for k, n, _ in COMPONENTS}

MIN_COVERAGE = 0.65  # share of configured weight that must be scorable to be ranked

# Course relevance bands
BANDS = [
    ("core", "Core", 100, "The program is made for this domain."),
    ("close", "Closely related", 70, "Covers most of the main skills."),
    ("adjacent", "Adjacent", 40, "Covers some basics. Big gaps are likely."),
    ("unrelated", "Unrelated", 0, "Little or nothing in common."),
]
BAND_SCORE = {k: s for k, _, s, _ in BANDS}
BAND_NAME = {k: n for k, n, _, _ in BANDS}
BAND_ORDER = ["unrelated", "adjacent", "close", "core"]
DEFAULT_MIN_BAND = "adjacent"

# Program -> {domain: band}; any domain not listed is "unrelated".
PROGRAMS = {
    "Computer Science": {"technology": "core", "engineering": "adjacent"},
    "Software Engineering": {"technology": "core", "engineering": "adjacent"},
    "Information Technology": {"technology": "core"},
    "Cyber Security": {"technology": "core"},
    "Computer Engineering": {"technology": "core", "engineering": "core"},
    "Mechatronics Engineering": {"technology": "close", "engineering": "core"},
    "Electrical/Electronic Engineering": {"technology": "close", "engineering": "core"},
    "Mechanical Engineering": {"engineering": "core"},
    "Civil Engineering": {"engineering": "core"},
    "Chemical Engineering": {"engineering": "core"},
    "Petroleum Engineering": {"engineering": "core"},
    "Mathematics": {"technology": "close", "engineering": "adjacent", "accounting": "adjacent"},
    "Statistics": {"technology": "close", "accounting": "adjacent"},
    "Physics": {"technology": "adjacent", "engineering": "adjacent"},
    "Accounting": {"accounting": "core"},
    "Banking and Finance": {"accounting": "close"},
    "Finance": {"accounting": "close"},
    "Taxation": {"accounting": "close"},
    "Economics": {"accounting": "adjacent"},
    "Business Administration": {"accounting": "adjacent"},
    "Actuarial Science": {"accounting": "adjacent", "technology": "adjacent"},
    "Insurance": {"accounting": "adjacent"},
}


def band_for(program, domain):
    return PROGRAMS.get(program, {}).get(domain, "unrelated") if program in PROGRAMS else None


# GPA
GPA_SCALES = [5.0, 4.0]
GPA_CLASSES = {
    5.0: [("First Class", 4.50, 5.00), ("Second Class Upper", 3.50, 4.49), ("Second Class Lower", 2.40, 3.49),
          ("Third Class", 1.50, 2.39), ("Pass", 1.00, 1.49)],
    4.0: [("Distinction", 3.50, 4.00), ("Upper Credit", 3.00, 3.49), ("Lower Credit", 2.50, 2.99),
          ("Pass", 2.00, 2.49)],
}

# Location
ZONES = {
    "North Central": ["Benue", "FCT", "Kogi", "Kwara", "Nasarawa", "Niger", "Plateau"],
    "North East": ["Adamawa", "Bauchi", "Borno", "Gombe", "Taraba", "Yobe"],
    "North West": ["Jigawa", "Kaduna", "Kano", "Katsina", "Kebbi", "Sokoto", "Zamfara"],
    "South East": ["Abia", "Anambra", "Ebonyi", "Enugu", "Imo"],
    "South South": ["Akwa Ibom", "Bayelsa", "Cross River", "Delta", "Edo", "Rivers"],
    "South West": ["Ekiti", "Lagos", "Ogun", "Ondo", "Osun", "Oyo"],
}
STATE_ZONE = {s: z for z, ss in ZONES.items() for s in ss}
LOCATION_BANDS = [
    ("same_state", "Same state", 100, "The student prefers the same state as the job."),
    ("same_zone", "Same geopolitical zone", 75, "The student prefers a state in the same zone as the job."),
    ("relocation", "Relocation accepted", 50, "No match, but the student is willing to relocate."),
    ("incompatible", "Incompatible", 0, "No match and the student will not relocate. If location is a must-have, the student is left out."),
]
LOC_SCORE = {k: s for k, _, s, _ in LOCATION_BANDS}
LOC_NAME = {k: n for k, n, _, _ in LOCATION_BANDS}

# Certifications
CERT_VALUE = {"verified": 100, "declared": 60, "expired": 0}
CERT_EXTRA_BONUS = 10  # per additional relevant, valid certification (capped at 100)

# Projects
PROJECT_SKILL_WEIGHT = {"required": 2, "preferred": 1}
PROJECT_CREDIT = {"with_evidence": 1.0, "no_evidence": 0.6}

# Assessments
EMPLOYER_TEST_WEIGHT = 2
STANDARD_ASSESSMENT_WEIGHT = 1
DEFAULT_PASS_MARK = 50

# Declared skill proficiency that counts as evidence for skill coverage / mandatory skills
PROFICIENCY_LEVELS = ["beginner", "intermediate", "advanced"]
MIN_DECLARED_PROFICIENCY = "intermediate"

# Institution rubric
INDICATORS = [
    ("lab", "Laboratory availability"),
    ("industry", "Industry exposure"),
    ("practical", "Practical training facilities"),
    ("equipment", "Specialized equipment access"),
]
INDICATOR_LEVELS = [
    (0, "None", "Not available, or no proof it exists."),
    (1, "Limited", "Exists, but students rarely use it, or it is very old."),
    (2, "Basic", "Good enough for main courses. Shared or only partly working."),
    (3, "Good", "Used often in courses. Adequate and kept in good order."),
    (4, "Excellent", "Modern, well kept, and used beyond the basic courses."),
]
INDICATOR_POINTS = 25  # level x 25 -> 0..100
EVIDENCE_VALIDITY_MONTHS = 24
MIN_VALID_INDICATORS = 2

TIE_BREAK = [
    "Higher score first",
    "Proof of more required skills first",
    "Earlier application first",
    "Lower candidate ID first",
]

EXCLUSION_REASONS = [
    ("INACTIVE", "The account is switched off or suspended."),
    ("NO_CONSENT", "The student has not agreed to matching, or has withdrawn."),
    ("DOMAIN_MISMATCH", "The student's course is below the lowest course match level the employer set."),
    ("ALREADY_PLACED", "The student already has a confirmed placement at the same time."),
    ("REQUIRED_CRITERION_FAILED", "The student fails a must-have rule. For example: GPA too low, no proof of a must-have skill, wrong location, failed a must-have test, or study level too low."),
    ("REQUIRED_EVIDENCE_MISSING", "Something the employer requires is missing. For example: no GPA when there is a minimum GPA, or a must-have test not taken."),
]

# ---------------------------------------------------------------------------
# Skill taxonomy
# ---------------------------------------------------------------------------
SKILLS = {
    # Technology
    "TECH_PROG": ("technology", "Programming fundamentals"),
    "TECH_WEB_FE": ("technology", "Front-end web development"),
    "TECH_WEB_BE": ("technology", "Back-end and API development"),
    "TECH_DB": ("technology", "Databases and SQL"),
    "TECH_GIT": ("technology", "Version control (Git)"),
    "TECH_NET": ("technology", "Computer networking"),
    "TECH_SEC": ("technology", "Cybersecurity fundamentals"),
    "TECH_SUPPORT": ("technology", "IT support and hardware troubleshooting"),
    "TECH_CLOUD": ("technology", "Cloud fundamentals"),
    "TECH_DATA": ("technology", "Data analysis"),
    "TECH_MOBILE": ("technology", "Mobile app development"),
    "TECH_UX": ("technology", "UI/UX design"),
    # Engineering
    "ENG_DRAW": ("engineering", "Technical drawing and CAD"),
    "ENG_CIRCUITS": ("engineering", "Circuit analysis and design"),
    "ENG_ELEC_INSTALL": ("engineering", "Electrical installation and wiring"),
    "ENG_PLC": ("engineering", "PLC and industrial automation"),
    "ENG_INSTR": ("engineering", "Instrumentation and measurement"),
    "ENG_HSE": ("engineering", "Health, safety and environment (HSE)"),
    "ENG_MAINT": ("engineering", "Maintenance and troubleshooting"),
    "ENG_MECH_DESIGN": ("engineering", "Mechanical design (CAD/CAE)"),
    "ENG_WORKSHOP": ("engineering", "Workshop practice and fabrication"),
    "ENG_SURVEY": ("engineering", "Surveying and site practice"),
    "ENG_STRUCT": ("engineering", "Structural analysis"),
    "ENG_SIM": ("engineering", "Engineering computation (MATLAB/simulation)"),
    "ENG_PROCESS": ("engineering", "Process and plant operations"),
    # Accounting
    "ACC_BOOK": ("accounting", "Bookkeeping and double entry"),
    "ACC_FINSTAT": ("accounting", "Financial statement preparation"),
    "ACC_RECON": ("accounting", "Bank and account reconciliation"),
    "ACC_TAX": ("accounting", "Nigerian taxation (PAYE, VAT, CIT, WHT)"),
    "ACC_AUDIT": ("accounting", "Auditing and assurance basics"),
    "ACC_COST": ("accounting", "Cost and management accounting"),
    "ACC_EXCEL": ("accounting", "Spreadsheet skills for finance"),
    "ACC_SOFTWARE": ("accounting", "Accounting software (e.g. Sage, QuickBooks)"),
    "ACC_PAYROLL": ("accounting", "Payroll processing"),
    "ACC_IFRS": ("accounting", "IFRS awareness"),
    "ACC_ANALYSIS": ("accounting", "Financial analysis and reporting"),
    "ACC_CONTROLS": ("accounting", "Internal controls"),
}

CERTS = {
    # id: (name, issuer, [skills])
    "CERT_COMPTIA_APLUS": ("CompTIA A+", "CompTIA", ["TECH_SUPPORT"]),
    "CERT_COMPTIA_NETPLUS": ("CompTIA Network+", "CompTIA", ["TECH_NET"]),
    "CERT_COMPTIA_SECPLUS": ("CompTIA Security+", "CompTIA", ["TECH_SEC"]),
    "CERT_CCNA": ("Cisco Certified Network Associate (CCNA)", "Cisco", ["TECH_NET"]),
    "CERT_GOOGLE_ITS": ("Google IT Support Professional Certificate", "Google / Coursera", ["TECH_SUPPORT", "TECH_NET"]),
    "CERT_AWS_CCP": ("AWS Certified Cloud Practitioner", "Amazon Web Services", ["TECH_CLOUD"]),
    "CERT_AZ900": ("Microsoft Azure Fundamentals (AZ-900)", "Microsoft", ["TECH_CLOUD"]),
    "CERT_ORACLE_JAVA_FND": ("Oracle Certified Foundations Associate, Java", "Oracle", ["TECH_PROG"]),
    "CERT_PCEP": ("PCEP Certified Entry-Level Python Programmer", "Python Institute", ["TECH_PROG"]),
    "CERT_META_FE": ("Meta Front-End Developer Professional Certificate", "Meta / Coursera", ["TECH_WEB_FE"]),
    "CERT_GOOGLE_DA": ("Google Data Analytics Professional Certificate", "Google / Coursera", ["TECH_DATA", "TECH_DB"]),
    "CERT_AUTOCAD_ACU": ("Autodesk Certified User: AutoCAD", "Autodesk", ["ENG_DRAW"]),
    "CERT_CSWA": ("Certified SOLIDWORKS Associate (CSWA)", "Dassault Systemes", ["ENG_MECH_DESIGN", "ENG_DRAW"]),
    "CERT_HSE1": ("HSE Level 1", "Accredited HSE training provider", ["ENG_HSE"]),
    "CERT_HSE2": ("HSE Level 2", "Accredited HSE training provider", ["ENG_HSE"]),
    "CERT_PLC_BASIC": ("PLC Programming Fundamentals", "Accredited automation training provider", ["ENG_PLC"]),
    "CERT_MATLAB_ONRAMP": ("MATLAB Onramp", "MathWorks", ["ENG_SIM"]),
    "CERT_ICAN_ATS": ("ICAN Accounting Technicians Scheme (ATS)", "ICAN", ["ACC_BOOK", "ACC_FINSTAT", "ACC_TAX"]),
    "CERT_ACCA_AK": ("ACCA Applied Knowledge exams", "ACCA", ["ACC_BOOK", "ACC_FINSTAT", "ACC_COST"]),
    "CERT_CITN_FOUNDATION": ("CITN Foundation level", "CITN", ["ACC_TAX"]),
    "CERT_MOS_EXCEL": ("Microsoft Office Specialist: Excel Associate", "Microsoft", ["ACC_EXCEL"]),
    "CERT_QB_CU": ("QuickBooks Certified User", "Intuit / Certiport", ["ACC_SOFTWARE"]),
    "CERT_SAGE": ("Sage Accounting certificate", "Sage / accredited provider", ["ACC_SOFTWARE"]),
}
