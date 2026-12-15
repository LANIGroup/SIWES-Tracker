"""Turn codes into plain words for the main body of the documents.

Codes stay available in each document's appendix.
"""
import re

import config as C

EXCLUSION_PLAIN = {
    "INACTIVE": "Account switched off",
    "NO_CONSENT": "No consent",
    "DOMAIN_MISMATCH": "Course doesn't fit",
    "ALREADY_PLACED": "Already placed",
    "REQUIRED_CRITERION_FAILED": "Failed a must-have rule",
    "REQUIRED_EVIDENCE_MISSING": "Missing must-have evidence",
    "LOW_EVIDENCE": "Too little evidence",
}

REQ_PREFIX = r"(?:AUTH|STU|INS|EMP|ASM|MAT|DSH|ADM|NFR)-\d\d"
DEC = r"D\d\d"
# A list of codes such as "D04, D05", "D06 and D08 to D13", "EMP-02 to EMP-05"
CODE = rf"(?:{DEC}|{REQ_PREFIX})"
CODE_LIST = rf"{CODE}(?:(?:,\s*|\s+and\s+|\s+to\s+){CODE})*"


def _dec_words(m):
    nums = re.findall(r"D(\d\d)", m.group(0))
    joined = re.sub(r"D0?(\d+)", r"\1", m.group(0))
    return ("decisions " if len(nums) > 1 else "decision ") + joined


def plain(text):
    if not text:
        return text
    s = str(text)
    # Remove brackets that only hold codes: "(D04, D05)", "(EMP-11)", "(D13: ...)" keeps the rest
    s = re.sub(rf"\s*\((?:see\s+)?{CODE_LIST}\)", "", s)
    s = re.sub(rf"\(({CODE_LIST})(?:,\s*|:\s*)", "(", s)
    # Requirement IDs left in running text
    s = re.sub(rf"\b{REQ_PREFIX}\b(?:\s+to\s+\b{REQ_PREFIX}\b)?", "", s)
    # Decision IDs left in running text -> "decision 8"
    s = re.sub(rf"\b{DEC}(?:(?:,\s*|\s+and\s+|\s+to\s+){DEC})*\b", _dec_words, s)
    # Skill and certificate codes -> names
    s = re.sub(r"\b(?:TECH|ENG|ACC)_[A-Z_]+\b", lambda m: C.SKILLS[m.group(0)][1] if m.group(0) in C.SKILLS else m.group(0), s)
    s = re.sub(r"\bCERT_[A-Z0-9_]+\b", lambda m: C.CERTS[m.group(0)][0] if m.group(0) in C.CERTS else m.group(0), s)
    # Exclusion codes -> plain phrase
    for code, words in EXCLUSION_PLAIN.items():
        s = re.sub(rf"\b{code}\b", words, s)
    # Opportunity IDs -> Job n
    s = re.sub(r"\bO([1-4])\b", r"Job \1", s)
    # Tidy leftovers from removed codes
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r"\s+([,.;:])", r"\1", s)
    s = re.sub(r",\s*,", ",", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip() if isinstance(text, str) else s


if __name__ == "__main__":
    tests = [
        "Weights (D02, D03)", "Use the answers for D17 (must-have rules).", "go through D02 and D03.",
        "Evidence (15 min): D06 and D08 to D13.", "Employers see just the number for each reason (EMP-11).",
        "No proof of the must-have skill ENG_HSE.", "Left out: REQUIRED_EVIDENCE_MISSING.",
        "ranks #2 for O1. For O4 they have", "Oracle Java Foundations, verified (covers TECH_PROG)",
        "How long we keep it (D22)", "Documents are deleted as set in D22.", "Fairness check (D03): this score",
    ]
    for t in tests:
        print(repr(plain(t)))
