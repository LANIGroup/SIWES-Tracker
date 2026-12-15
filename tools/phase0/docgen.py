"""Small python-docx helpers for consistent Phase 0 documents."""
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

from plain import plain

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
GREY = RGBColor(0x55, 0x5F, 0x6D)
HEADER_FILL = "1F3A5F"
ALT_FILL = "F2F5F9"
CALLOUT_FILL = "FFF4E0"
NOTE_FILL = "EAF2FB"


def _shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def _field(run, instr):
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
    run._r.append(f1); run._r.append(it); run._r.append(f2)


class Doc:
    def __init__(self, title, subtitle, doc_id, landscape=False):
        self.d = Document()
        self.title = title
        self.plain = True
        st = self.d.styles
        st["Normal"].font.name = "Calibri"
        st["Normal"].font.size = Pt(10.5)
        st["Normal"].element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        st["Normal"].paragraph_format.space_after = Pt(6)
        st["Normal"].paragraph_format.line_spacing = 1.12
        for lvl, size in ((1, 15), (2, 12.5), (3, 11)):
            h = st[f"Heading {lvl}"]
            h.font.name = "Calibri"; h.font.size = Pt(size); h.font.bold = True
            h.font.color.rgb = NAVY
            h.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
            rf = h.element.rPr.rFonts
            for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                rf.set(qn(a), "Calibri")
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                if rf.get(qn(a)) is not None:
                    del rf.attrib[qn(a)]
            h.paragraph_format.space_before = Pt(14 if lvl == 1 else 10)
            h.paragraph_format.space_after = Pt(4)
            h.paragraph_format.keep_with_next = True
        sec = self.d.sections[0]
        if landscape:
            sec.orientation = WD_ORIENT.LANDSCAPE
            sec.page_width, sec.page_height = sec.page_height, sec.page_width
        for side in ("left_margin", "right_margin"):
            setattr(sec, side, Cm(2.2))
        sec.top_margin = Cm(2.0); sec.bottom_margin = Cm(2.0)
        # footer
        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = fp.add_run(f"{title}  |  Draft for Phase 0 review  |  Page ")
        r.font.size = Pt(8); r.font.color.rgb = GREY
        r2 = fp.add_run(); r2.font.size = Pt(8); r2.font.color.rgb = GREY
        _field(r2, "PAGE")
        # title block
        p = self.d.add_paragraph()
        r = p.add_run("SIWES Intelligent Matching & Placement Platform")
        r.font.size = Pt(10); r.font.color.rgb = GREY; r.bold = True
        p = self.d.add_paragraph()
        r = p.add_run(title); r.font.size = Pt(22); r.bold = True; r.font.color.rgb = NAVY
        p.paragraph_format.space_after = Pt(2)
        p = self.d.add_paragraph()
        r = p.add_run(subtitle); r.font.size = Pt(11.5); r.font.color.rgb = GREY
        self.content_width = sec.page_width - sec.left_margin - sec.right_margin

    # --- text ---------------------------------------------------------------
    def _f(self, t):
        return plain(t) if (self.plain and isinstance(t, str)) else t

    def h1(self, t): self.d.add_heading(self._f(t), 1)
    def h2(self, t): self.d.add_heading(self._f(t), 2)
    def h3(self, t): self.d.add_heading(self._f(t), 3)

    def appendix(self, intro):
        """Start the appendix. From here on, codes are shown as they are."""
        self.d.add_page_break()
        self.plain = False
        self.h1("Appendix: codes for developers")
        self.p(intro, italic=True, size=9.5)

    def p(self, text="", bold_lead=None, italic=False, size=None, color=None):
        para = self.d.add_paragraph()
        if bold_lead:
            para.add_run(bold_lead).bold = True
        self._rich(para, text, italic=italic, size=size, color=color)
        return para

    def _rich(self, para, text, italic=False, size=None, color=None):
        # **bold** segments
        parts = self._f(text).split("**")
        for i, part in enumerate(parts):
            if not part:
                continue
            r = para.add_run(part)
            r.bold = i % 2 == 1
            r.italic = italic
            if size: r.font.size = Pt(size)
            if color: r.font.color.rgb = color

    def bullets(self, items, style="List Bullet"):
        for it in items:
            para = self.d.add_paragraph(style=style)
            para.paragraph_format.space_after = Pt(2)
            if isinstance(it, tuple):
                para.add_run(self._f(it[0])).bold = True
                self._rich(para, it[1])
            else:
                self._rich(para, it)

    def numbered(self, items):
        # Manual numbering so every list restarts at 1.
        for n, it in enumerate(items, 1):
            para = self.d.add_paragraph()
            pf = para.paragraph_format
            pf.left_indent = Cm(0.9); pf.first_line_indent = Cm(-0.6); pf.space_after = Pt(2)
            para.add_run(f"{n}.\t")
            pf.tab_stops.add_tab_stop(Cm(0.9))
            self._rich(para, it)

    # --- tables -------------------------------------------------------------
    def table(self, header, rows, widths=None, font=9, zebra=True, bold_first_col=False):
        t = self.d.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(header):
            c = t.rows[0].cells[i]
            c.text = ""
            r = c.paragraphs[0].add_run(self._f(str(h))); r.bold = True; r.font.size = Pt(font)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            _shade(c, HEADER_FILL)
        # repeat header row
        trPr = t.rows[0]._tr.get_or_add_trPr()
        th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
        for ri, row in enumerate(rows):
            cells = t.add_row().cells
            for i, v in enumerate(row):
                cells[i].text = ""
                para = cells[i].paragraphs[0]
                para.paragraph_format.space_after = Pt(0)
                txt = "" if v is None else self._f(str(v))
                lines = txt.split("\n")
                for li, line in enumerate(lines):
                    if li:
                        para = cells[i].add_paragraph(); para.paragraph_format.space_after = Pt(0)
                    parts = line.split("**")
                    for pi, part in enumerate(parts):
                        if not part: continue
                        r = para.add_run(part); r.font.size = Pt(font)
                        r.bold = (pi % 2 == 1) or (bold_first_col and i == 0)
                if zebra and ri % 2 == 1:
                    _shade(cells[i], ALT_FILL)
        if widths:
            total = sum(widths)
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = int(self.content_width * w / total)
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    def callout(self, label, text, fill=CALLOUT_FILL):
        t = self.d.add_table(rows=1, cols=1)
        t.style = "Table Grid"
        c = t.rows[0].cells[0]
        _shade(c, fill)
        c.text = ""
        para = c.paragraphs[0]
        r = para.add_run(label + "  "); r.bold = True; r.font.size = Pt(9.5); r.font.color.rgb = NAVY
        for i, part in enumerate(self._f(text).split("**")):
            if part:
                rr = para.add_run(part); rr.font.size = Pt(9.5); rr.bold = i % 2 == 1
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)

    def decision(self, did, text):
        self.callout(f"Decision {did}:", text)

    def note(self, text):
        self.callout("Note:", text, fill=NOTE_FILL)

    def doc_control(self, purpose, audience, related):
        self.table(["Item", "Detail"], [
            ("Status", "Draft 0.1. Everything here is a proposal. Nothing is final until the Phase 0 sign-off."),
            ("Date", "December 2026"),
            ("For", audience),
            ("Purpose", purpose),
            ("Sources", "BRD v1.0, Technical Architecture v1.0, and the Workplan (all November 2026)"),
            ("Other Phase 0 documents", related),
        ], widths=[1, 4], bold_first_col=True)

    def page_break(self):
        self.d.add_page_break()

    def save(self, path):
        self.d.save(path)
