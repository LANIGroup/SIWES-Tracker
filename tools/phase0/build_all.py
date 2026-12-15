"""Rebuild all seven Phase 0 Word documents.

Usage (from this folder):  python build_all.py [output_folder]
Default output folder: ./out  (never overwrites the signed-off copies in "docs/Phase 0/")
"""
import os
import sys

from build_a import competency_models, decision_sheet
from build_b import frs, med
from build_c import acceptance, consent
from build_overview import overview

DOCS = [
    ("00 Start Here - Phase 0 Overview.docx", overview),
    ("01 Decision & Configuration Sheet.docx", decision_sheet),
    ("02 Domain Competency Models.docx", competency_models),
    ("03 Functional Requirements Specification.docx", frs),
    ("04 Matching Engine Design.docx", med),
    ("05 Acceptance Dataset Specification.docx", acceptance),
    ("06 Consent Text & Privacy Basics.docx", consent),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)
    for name, build in DOCS:
        build(os.path.join(out, name))
        print("built", name)
