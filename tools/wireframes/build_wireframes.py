"""Build the Phase 1 wireframe screens (UNVIBE.md style, iOS-style structure), plus plain preview pages.

Usage (Python 3.12 or newer, no packages needed):
    python build_wireframes.py [output_folder]      default: ./out

Writes:
    out/project/*.dc.html   the screens, for the design canvas (upload with canvas.json from this folder)
    out/preview/*.html      the same screens as plain pages: open in a browser to check them
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
PROJ = os.path.join(OUT, "project")
PREV = os.path.join(OUT, "preview")
os.makedirs(PROJ, exist_ok=True)
os.makedirs(PREV, exist_ok=True)

# Tokens: keep in step with src/index.css, where each contrast ratio is written down
FG, MUTED, BG, SURF, LINE, STRONG = "#14212B", "#4E5D6A", "#F3F6F8", "#FFFFFF", "#D5DDE3", "#76858F"
ACC, ACC_H, DANGER, TRACK = "#0B6B4F", "#095A42", "#B42318", "#E3E9EE"

MARK_SVG = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 10' preserveAspectRatio='none'%3E"
            "%3Cpath d='M1 7 C 20 3, 45 4, 60 5 S 90 6, 99 3' fill='none' stroke='%230B6B4F' stroke-width='2.5' "
            "stroke-linecap='round' vector-effect='non-scaling-stroke'/%3E%3C/svg%3E")

CSS = f"""
body{{margin:0;font-family:'Alegreya Sans',system-ui,sans-serif;font-size:18px;line-height:1.5;color:{FG};background:{BG}}}
*{{box-sizing:border-box}}
h1,h2,h3{{font-family:Alegreya,Georgia,serif;font-weight:700;margin:0;text-wrap:balance;letter-spacing:-0.01em}}
h1{{font-size:44px;line-height:1.05}} h2{{font-size:30px;line-height:1.15}} h3{{font-size:22px;line-height:1.2}}
p{{margin:0;text-wrap:pretty}} ul,ol,dl,dd{{margin:0;padding:0}} li{{list-style:none}}
a{{color:{FG};text-underline-offset:4px}} a:hover{{color:{ACC}}}
:focus-visible{{outline:3px solid {ACC};outline-offset:3px}}
.muted{{color:{MUTED}}} .small{{font-size:16px;line-height:1.45}} .nums{{font-variant-numeric:tabular-nums lining-nums}} .b{{font-weight:700}}
.top{{background:{SURF}}}
.top-in{{max-width:1200px;margin:0 auto;padding:0 32px;min-height:72px;display:flex;align-items:center;gap:48px;flex-wrap:wrap}}
.brand{{font-family:Alegreya,Georgia,serif;font-weight:700;font-size:24px;letter-spacing:-0.01em}}
.nav{{display:flex;gap:8px;flex:1 1 auto}}
.nav a{{display:inline-flex;align-items:center;min-height:48px;padding:0 12px;text-decoration:none;color:{MUTED}}}
.nav a[aria-current]{{color:{FG};font-weight:700;text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:10px}}
.who{{color:{MUTED}}}
.page{{max-width:1200px;margin:0 auto;padding:48px 32px 96px}}
.card{{background:{SURF};border:1px solid {LINE};border-radius:16px;padding:32px}}
.inset{{background:{BG};border-radius:10px;padding:16px 20px}}
.btn{{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 24px;border-radius:10px;font:inherit;font-weight:700;cursor:pointer;text-decoration:none;transition:background-color .15s ease-out}}
.btn-primary{{background:{ACC};color:#FFFFFF;border:0}} .btn-primary:hover{{background:{ACC_H};color:#FFFFFF}}
.btn-primary:disabled{{background:{LINE};color:{MUTED};cursor:not-allowed}}
.btn-secondary{{background:{SURF};color:{FG};border:1px solid {STRONG}}} .btn-secondary:hover{{background:{BG};color:{FG}}}
.link{{display:inline-flex;align-items:center;min-height:48px;font-weight:700}}
.mark{{background:url("{MARK_SVG}") left bottom/100% .38em no-repeat;padding-bottom:.1em}}
.t{{width:100%;border-collapse:collapse}}
.t th{{font-size:16px;font-weight:400;color:{MUTED};text-align:left;padding:0 16px 12px}}
.t td{{padding:16px;border-top:1px solid {LINE};vertical-align:middle}}
.bar{{height:8px;border-radius:6px;background:{TRACK}}} .bar>i{{display:block;height:8px;border-radius:6px;background:{MUTED}}}
.ico{{flex:none;width:22px;height:22px}}
.steps{{display:grid;gap:12px}} .steps li{{display:flex;flex-direction:column;gap:8px;font-size:16px;color:{MUTED}}}
.steps .seg{{height:6px;border-radius:6px;background:{LINE}}} .steps .done .seg,.steps .cur .seg{{background:{FG}}}
.steps .cur{{color:{FG};font-weight:700}}
.check{{display:flex;gap:16px;align-items:flex-start;padding:16px 20px;border:1px solid {STRONG};border-radius:10px;cursor:pointer}}
.check input{{width:22px;height:22px;margin:2px 0 0;accent-color:{FG};flex:none}}
input[type=range]{{width:100%;accent-color:{FG};height:32px;margin:0}}
.field{{font:inherit;min-height:48px;border:1px solid {STRONG};border-radius:10px;padding:0 12px;background:{SURF};color:{FG};width:88px;text-align:right;font-variant-numeric:tabular-nums}}
/* iOS-style structure, solid surfaces (no glass). Grouped inset list: white panel, rows split by
   inset hairlines that start at the text edge, the way a ledger rules its lines. */
.gh{{font-family:'Alegreya Sans',system-ui,sans-serif;font-size:18px;font-weight:700;letter-spacing:0;margin:0 0 8px 4px;display:flex;justify-content:space-between;align-items:baseline;gap:12px}}
.gh a{{font-weight:700;font-size:16px}}
.group{{background:{SURF};border:1px solid {LINE};border-radius:16px;overflow:hidden}}
.row{{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:56px;padding:12px 20px;position:relative;text-decoration:none;color:{FG}}}
.row+.row::before{{content:"";position:absolute;top:0;left:20px;right:0;height:1px;background:{LINE}}}
a.row:hover{{background:{BG};color:{FG}}}
.row .val{{color:{MUTED};text-align:right}}
.row .main{{min-width:0;flex:1 1 auto}}
.chev{{flex:none;width:18px;height:18px}}
.switch{{appearance:none;-webkit-appearance:none;flex:none;width:52px;height:32px;border-radius:16px;background:{STRONG};position:relative;margin:0;cursor:pointer;transition:background-color .2s ease-out}}
.switch::after{{content:"";position:absolute;top:3px;left:3px;width:26px;height:26px;border-radius:13px;background:#FFFFFF;transition:transform .2s ease-out}}
.switch:checked{{background:{FG}}} .switch:checked::after{{transform:translateX(20px)}}
.phone{{width:390px;display:flex;flex-direction:column;background:{BG};position:relative;overflow:hidden}}
.navbar{{display:flex;align-items:center;justify-content:space-between;min-height:52px;padding:0 8px}}
.navbar a,.navbar button{{display:inline-flex;align-items:center;gap:2px;min-height:48px;min-width:48px;padding:0 8px;font:inherit;font-weight:700;color:{FG};background:none;border:0;text-decoration:none;cursor:pointer}}
.ltitle{{padding:4px 20px 16px}} .ltitle h1{{font-size:36px}}
.float-bar{{position:absolute;left:16px;right:16px;bottom:24px;display:flex;gap:10px;align-items:center;z-index:2}}
/* Deliberate exception to UNVIBE.md, approved by the product owner: the floating tab bar and search
   button use clear glass, like iOS. Labels are ink (not grey) to give them the best chance on any
   background. Solid fallback for 'Reduce transparency' and for browsers without backdrop blur. */
.glass{{background:rgba(255,255,255,.42);-webkit-backdrop-filter:blur(18px) saturate(180%);backdrop-filter:blur(18px) saturate(180%);border:1px solid rgba(255,255,255,.7);box-shadow:0 6px 20px rgba(20,33,43,.14)}}
@media (prefers-reduced-transparency: reduce){{.glass{{background:{SURF};-webkit-backdrop-filter:none;backdrop-filter:none;border-color:{LINE}}}}}
@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))){{.glass{{background:{SURF};border-color:{LINE}}}}}
.capsule{{flex:1 1 auto;display:grid;border-radius:999px;padding:4px}}
.capsule a{{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;min-height:56px;border-radius:999px;font-size:14px;color:{FG};text-decoration:none}}
.capsule a[aria-current]{{background:rgba(20,33,43,.09);font-weight:700}}
.capsule svg{{width:24px;height:24px}}
.search{{flex:none;width:64px;height:64px;border-radius:50%;display:grid;place-items:center;color:{FG}}}
.search svg{{width:26px;height:26px}}
.dock{{background:{SURF};padding:16px 20px 28px;display:flex;flex-direction:column;gap:4px}}
.scrim{{position:absolute;inset:0;background:rgba(20,33,43,.48)}}
.sheet{{position:absolute;left:0;right:0;bottom:0;top:64px;background:{BG};border-radius:16px 16px 0 0;display:flex;flex-direction:column;overflow:hidden}}
.grabber{{width:40px;height:5px;border-radius:3px;background:{STRONG};margin:8px auto 0}}
@media (prefers-reduced-motion: reduce){{*{{transition:none!important}}}}
"""

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Alegreya:wght@700&amp;family=Alegreya+Sans:wght@400;700&amp;display=swap" rel="stylesheet">'

I_CHECK = f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="{FG}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M7.5 12.5l3 3 6-6.5"/></svg>'
I_OPEN = f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="{STRONG}" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/></svg>'
I_ALERT = f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="{DANGER}" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 7v6M12 16.5v.5"/></svg>'
I_CHEV = f'<svg class="chev" viewBox="0 0 24 24" fill="none" stroke="{STRONG}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'
I_BACK = f'<svg class="chev" style="width:22px;height:22px" viewBox="0 0 24 24" fill="none" stroke="{FG}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
I_PLUS = f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="{FG}" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>'

# One icon family for the tab bars: 24px grid, 2px stroke, rounded ends.
_T = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{}</svg>'
TAB_ICONS = {
    "home": _T.format('<path d="M4 11l8-7 8 7v9h-5v-6h-6v6H4z"/>'),
    "person": _T.format('<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4.5-6 8-6s7 2 8 6"/>'),
    "case": _T.format('<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5h6v2M3 13h18"/>'),
    "list": _T.format('<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>'),
    "org": _T.format('<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M9 8h2M13 8h2M9 12h2M13 12h2M10 21v-4h4v4"/>'),
    "search": _T.format('<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>'),
    "gear": _T.format('<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>'),
}


def tabbar(tabs, current, search_label):
    """iOS 26/27-style floating tab bar: a glass capsule of tabs plus a separate round search button.
    The current tab gets a soft pill and bold ink; the accent colour stays for actions."""
    items = "".join(
        f'<a href="#{n.lower().replace(" ", "-")}"{" aria-current=\"page\"" if n == current else ""}>{TAB_ICONS[i]}{n}</a>'
        for n, i in tabs)
    return (f'<div class="float-bar"><nav class="capsule glass" aria-label="Main" style="grid-template-columns:repeat({len(tabs)},1fr)">{items}</nav>'
            f'<a class="search glass" href="#search" aria-label="{search_label}">{TAB_ICONS["search"]}</a></div>')


def group(title, rows, action=""):
    """A titled grouped inset list. rows are ready-made .row elements."""
    head = f'<h2 class="gh"><span>{title}</span>{action}</h2>' if title else ""
    return f'<section>{head}<div class="group">{"".join(rows)}</div></section>'


def kv(label, value, href=None):
    tag, attr = ("a", f' href="{href}"') if href else ("div", "")
    chev = I_CHEV if href else ""
    return f'<{tag} class="row"{attr}><span>{label}</span><span style="display:flex;align-items:center;gap:8px"><span class="val nums">{value}</span>{chev}</span></{tag}>'


def header(nav, current, who, brand_extra=""):
    links = "".join(
        f'<a href="#{h}"{" aria-current=\"page\"" if n == current else ""}>{n}</a>' for n, h in nav)
    navhtml = f'<nav class="nav" aria-label="Main">{links}</nav>' if nav else '<span style="flex:1 1 auto"></span>'
    return (f'<header class="top"><div class="top-in"><span class="brand">SIWES Match{brand_extra}</span>'
            f'{navhtml}<span class="who">{who}</span></div></header>')


def doc(title, body, logic, w, h):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONTS}
<style>{CSS}</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
{logic}
</script>
</body>
</html>
"""


def preview(name, body, w):
    html = f'<!doctype html><html lang="en"><head><meta charset="utf-8">{FONTS}<style>{CSS}</style></head><body style="width:{w}px">{body}<script>document.fonts.ready.then(()=>{{document.title="H="+document.body.scrollHeight}})</script></body></html>'
    open(os.path.join(PREV, name + ".html"), "w", encoding="utf8").write(html)


STATIC = "class Component extends DCLogic {\n  renderVals() { return {}; }\n}"
out = {}

# ---------------------------------------------------------------- 1. Consent
steps4 = "".join(
    f'<li{" class=\"cur\" aria-current=\"step\"" if i == 0 else ""}><span class="seg"></span>{n}</li>'
    for i, n in enumerate(["Consent", "Academic details", "Skills and evidence", "Location"]))
info = [
    ("What we collect", "Your school, course, GPA, skills, certificates, projects, test results and preferred states."),
    ("What we never use", "Religion, ethnicity, state of origin, gender or age. None of these affect your ranking."),
    ("Who sees it", "Employers you apply to see your first name, course, school and score."),
    ("How long we keep it", "Deleted within 90 days after the pilot ends. You can withdraw at any time."),
]
infohtml = "".join(f'<div><dt class="b">{a}</dt><dd class="muted" style="margin-top:4px">{b}</dd></div>' for a, b in info)
main_body = f"""<div style="min-height: 1480px; padding: 40px 24px 96px">
  <div style="max-width: 680px; margin: 0 auto; display: flex; flex-direction: column; gap: 40px">
    <span class="brand">SIWES Match</span>
    <div style="display: flex; flex-direction: column; gap: 12px">
      <p class="small muted">Step 1 of 4</p>
      <ol class="steps" style="grid-template-columns: repeat(4, minmax(0, 1fr))" aria-label="Sign-up steps">{steps4}</ol>
    </div>
    <div style="display: flex; flex-direction: column; gap: 16px">
      <h1>How we use your information</h1>
      <p class="muted">We match you to placements on your skills and evidence, <span class="mark" style="color: {FG}">not on who you know</span>. Here is what that means for your data.</p>
    </div>
    <main class="card" style="display: flex; flex-direction: column; gap: 40px">
      <dl style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px 40px">{infohtml}</dl>
      <fieldset style="border: 0; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 12px">
        <legend class="h" style="padding: 0; margin-bottom: 12px"><h2 style="font-size: 22px">Needed to continue</h2></legend>
        <label class="check"><input type="checkbox" checked><span><span class="b">Use my profile for matching.</span> Check whether I qualify and work out my match score for placements I apply to.</span></label>
        <label class="check"><input type="checkbox" checked><span><span class="b">I am 18 or older.</span></span></label>
      </fieldset>
      <fieldset style="border: 0; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 12px">
        <legend style="padding: 0; margin-bottom: 12px"><h2 style="font-size: 22px">Your choice</h2><span class="small muted">You can change these later in your settings.</span></legend>
        <label class="check"><input type="checkbox"><span><span class="b">Share my phone and email</span> with employers who shortlist me.</span></label>
        <label class="check"><input type="checkbox"><span><span class="b">Let employers find me</span> for placements I have not applied to.</span></label>
        <label class="check"><input type="checkbox"><span><span class="b">Count me in the pilot report</span>, without my name.</span></label>
      </fieldset>
      <div style="display: flex; flex-direction: column; gap: 8px">
        <button type="button" class="btn btn-primary" style="width: 100%">Agree and continue</button>
        <div style="display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px">
          <a href="#not-now" class="link">Not now</a>
          <a href="#full-notice" class="link">Read the full privacy notice</a>
        </div>
      </div>
    </main>
  </div>
</div>"""
out["Main"] = (doc("Student consent", main_body, STATIC, 1280, 1480), main_body, 1280)

# ---------------------------------------------------------------- 1b. Consent on a phone
# Onboarding is a focused flow, so no tab bar. Choices are switches in grouped lists; the one
# main action sits in a solid dock at the bottom, where the thumb rests.
def sw(title, text, on, ident):
    t = f'<span class="b">{title}</span>' + (f' <span class="muted">{text}</span>' if text else "")
    return (f'<label class="row" for="{ident}" style="align-items:flex-start;padding-top:14px;padding-bottom:14px">'
            f'<span class="main">{t}</span><input class="switch" type="checkbox" role="switch" id="{ident}"{" checked" if on else ""}></label>')

info_rows = [f'<div class="row" style="flex-direction:column;align-items:flex-start;gap:2px;padding-top:14px;padding-bottom:14px"><span class="b">{a}</span><span class="muted small">{b}</span></div>' for a, b in info]
main_phone_body = f"""<div class="phone" style="min-height: 1520px">
  <div class="navbar"><span class="brand" style="font-size: 20px; padding: 0 12px">SIWES Match</span><span class="small muted" style="padding: 0 12px">Step 1 of 4</span></div>
  <div style="padding: 0 20px"><ol class="steps" style="grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px" aria-label="Sign-up steps">{"".join(f'<li{" class=\"cur\" aria-current=\"step\"" if i == 0 else ""}><span class="seg"></span><span style="position:absolute;left:-9999px">{n}</span></li>' for i, n in enumerate(["Consent", "Academic details", "Skills and evidence", "Location"]))}</ol></div>
  <div class="ltitle" style="padding-top: 24px"><h1 style="font-size: 34px">How we use your information</h1>
    <p class="muted" style="margin-top: 12px">We match you on your skills and evidence, <span class="mark" style="color: {FG}">not on who you know</span>.</p></div>
  <main style="padding: 8px 16px 32px; display: flex; flex-direction: column; gap: 28px">
    {group("What this means", info_rows)}
    {group("Needed to continue", [sw("Use my profile for matching.", "Check whether I qualify and work out my score for placements I apply to.", True, "c-match"), sw("I am 18 or older.", "", True, "c-age")])}
    <section>{group("Your choice", [sw("Share my phone and email", "with employers who shortlist me.", False, "c-contact"), sw("Let employers find me", "for placements I have not applied to.", False, "c-find"), sw("Count me in the pilot report", "without my name.", False, "c-report")])}<p class="small muted" style="margin: 8px 4px 0">You can change these later in your settings.</p></section>
    <a href="#full-notice" class="link" style="align-self: flex-start; padding-left: 4px">Read the full privacy notice</a>
  </main>
  <div class="dock" style="margin-top: auto">
    <button type="button" class="btn btn-primary" style="width: 100%">Agree and continue</button>
    <a href="#not-now" class="link" style="align-self: center">Not now</a>
  </div>
</div>"""
out["MainPhone"] = (doc("Student consent on a phone", main_phone_body, STATIC, 390, 1520), main_phone_body, 390)

# ---------------------------------------------------------------- 2. Profile
skills = [("Programming fundamentals", "Advanced"), ("Back-end and API development", "Intermediate"), ("Databases and SQL", "Intermediate")]
evidence = [
    ("Oracle Certified Foundations Associate, Java", "Certificate, issued [DATE].", I_OPEN, "Not yet verified"),
    ("Hostel booking web app", "Project showing programming, back-end and databases.", I_CHECK, "Proof attached"),
]
todo = [(True, "Academic details"), (True, "Skills"), (True, "A project with proof"), (False, "A verified certificate"), (False, "A skill test result")]

# Grouped-list rows shared by the desktop and phone profile.
EDIT = lambda anchor: f'<a href="#{anchor}">Edit</a>'
ADD_ROW = lambda label, anchor: f'<a class="row" href="#{anchor}" style="justify-content:flex-start;gap:12px;font-weight:700">{I_PLUS}{label}</a>'
ACAD_ITEMS = [("School", "Amber Federal University"), ("Course", "Computer Science"), ("Level", "400 level"), ("GPA", "4.62 out of 5.00"), ("Graduating", "2028")]
LOC_ITEMS = [("Preferred states", "Lagos"), ("Willing to relocate", "No")]
ACAD = [kv(a, b) for a, b in ACAD_ITEMS]
LOC = [kv(a, b) for a, b in LOC_ITEMS]
SKILL_ROWS = [kv(a, b) for a, b in skills]
EV_ROWS = [f'<a class="row" href="#evidence"><span class="main"><span class="b">{t}</span><br><span class="small muted">{d}</span></span>'
           f'<span class="small" style="display:flex;gap:8px;align-items:center;white-space:nowrap">{ic}{s}{I_CHEV}</span></a>' for t, d, ic, s in evidence]
EV_ROWS_PHONE = [f'<a class="row" href="#evidence"><span class="main"><span class="b">{t}</span><br><span class="small muted" style="display:inline-flex;gap:6px;align-items:center;margin-top:4px">{ic}{s}</span></span>{I_CHEV}</a>' for t, d, ic, s in evidence]
TODO_ROWS = [f'<div class="row" style="justify-content:flex-start;gap:12px"{"" if d else " "}><span style="display:flex;gap:12px;align-items:center"{"" if d else " class=\"muted\""}>{I_CHECK if d else I_OPEN}{t}</span><span style="position:absolute;left:-9999px">{"done" if d else "not done"}</span></div>' for d, t in todo]
prof_body = f"""<div style="min-height: 1480px">
  {header([("My profile", "profile"), ("Placements", "jobs"), ("Applications", "apps")], "My profile", "Adaeze Okafor")}
  <div class="page" style="display: flex; flex-direction: column; gap: 40px">
    <div style="display: flex; flex-direction: column; gap: 12px; max-width: 65ch">
      <h1>My profile</h1>
      <p class="muted">Employers see this when you apply. The more evidence you add, the more of your score we can work out.</p>
    </div>
    <div style="display: flex; flex-wrap: wrap; gap: 32px; align-items: flex-start">
      <main style="flex: 999 1 600px; min-width: 0; display: flex; flex-direction: column; gap: 32px">
        {group("Academic details", ACAD, EDIT("edit-academic"))}
        {group("Skills", SKILL_ROWS + [ADD_ROW("Add a skill", "add-skill")])}
        {group("Evidence", EV_ROWS + [ADD_ROW("Add evidence", "add-evidence")])}
        {group("Placement location", LOC, EDIT("edit-location"))}
      </main>
      <aside style="flex: 1 1 320px; min-width: 0; display: flex; flex-direction: column; gap: 32px">
        <section>{group("3 of 5 done", TODO_ROWS)}<p class="small muted" style="margin: 8px 4px 0">None of these is required. Anything missing is left out of your score, never counted as zero.</p></section>
        <section class="card" style="display: flex; flex-direction: column; gap: 16px; padding: 24px">
          <h2 style="font-size: 22px">Next step</h2>
          <p>Take a skill test. Test results count for 15% of most match scores.</p>
          <button type="button" class="btn btn-primary">Find a skill test</button>
        </section>
      </aside>
    </div>
  </div>
</div>"""
out["StudentProfile"] = (doc("Student profile", prof_body, STATIC, 1280, 1480), prof_body, 1280)

# ---------------------------------------------------------------- 2b. Profile on a phone
STUDENT_TABS = [("Profile", "person"), ("Placements", "case"), ("Applications", "list")]
prof_phone_body = f"""<div class="phone" style="min-height: 1900px">
  <div class="ltitle" style="padding-top: 40px"><h1>My profile</h1><p class="small muted" style="margin-top: 6px">Employers see this when you apply.</p></div>
  <main style="padding: 0 16px 120px; display: flex; flex-direction: column; gap: 28px">
    <section class="card" style="padding: 20px; display: flex; flex-direction: column; gap: 12px">
      <h2 style="font-size: 22px">Next step</h2>
      <p>Take a skill test. Test results count for 15% of most match scores.</p>
      <button type="button" class="btn btn-primary">Find a skill test</button>
    </section>
    {group("3 of 5 done", TODO_ROWS)}
    {group("Academic details", [kv(a, b, "#edit-academic") for a, b in ACAD_ITEMS])}
    {group("Skills", SKILL_ROWS + [ADD_ROW("Add a skill", "add-skill")])}
    {group("Evidence", EV_ROWS_PHONE + [ADD_ROW("Add evidence", "add-evidence")])}
    {group("Placement location", [kv(a, b, "#edit-location") for a, b in LOC_ITEMS])}
  </main>
  {tabbar(STUDENT_TABS, "Profile", "Search placements")}
</div>"""
out["ProfilePhone"] = (doc("Student profile on a phone", prof_phone_body, STATIC, 390, 1900), prof_phone_body, 390)

# ---------------------------------------------------------------- 3. Employer editor (interactive)
WMETA = [("course", "Course match", "How well their course fits Technology", 20),
         ("institution", "Institution rating", "The school's labs, equipment and industry links", 20),
         ("academic", "Academic performance", "GPA, converted to one scale", 15),
         ("projects", "Projects and portfolio", "Projects that show the skills you asked for", 15),
         ("assessments", "Assessments", "Your coding test and other skill tests", 15),
         ("certifications", "Certifications", "Certificates that match the skills", 10),
         ("location", "Location", "Lives in, or will move to, Lagos", 5)]
steps5 = [("Basics", "done"), ("Skills", "done"), ("Must-have rules", "done"), ("Weights", "cur"), ("Review", "")]
_srow = lambda text, sub="": f'<div class="row" style="flex-direction:column;align-items:flex-start;gap:2px"><span>{text}</span>{f"<span class=\"small muted\">{sub}</span>" if sub else ""}</div>'
SUMMARY = "".join([
    group("Basics", [_srow("Junior Software Developer Intern", "Technology placement in Lagos, 3 places.")], EDIT("edit-basics")),
    group("Skills", [_srow('<span class="b">Required:</span> programming, back-end, databases'), _srow('<span class="b">Preferred:</span> Git, front-end')], EDIT("edit-skills")),
    group("Must-have rules", [_srow("Course at least “adjacent” to Technology"), _srow("300 level or above"), _srow("Proof of programming")], EDIT("edit-rules")),
])

def emp_body(weight_rows, steps_html, total_html, disabled_attr):
    return f"""<div style="min-height: 1740px">
  {header([("Dashboard", "dash"), ("Placements", "opps"), ("Organisation", "org")], "Placements", "Kora Digital")}
  <div class="page" style="display: flex; flex-direction: column; gap: 40px">
    <div style="display: flex; flex-direction: column; gap: 8px">
      <a href="#opps" class="small" style="align-self: flex-start">Back to placements</a>
      <h1>New placement</h1>
    </div>
    <div style="display: flex; flex-direction: column; gap: 12px">
      <p class="small muted">Step 4 of 5</p>
      <ol class="steps" style="grid-template-columns: repeat(5, minmax(0, 1fr))" aria-label="Steps">{steps_html}</ol>
    </div>
    <div style="display: flex; flex-wrap: wrap; gap: 32px; align-items: flex-start">
      <main class="card" style="flex: 999 1 600px; min-width: 0; display: flex; flex-direction: column; gap: 40px; padding: 40px">
        <div style="display: flex; flex-direction: column; gap: 8px">
          <h2>How much should each part count?</h2>
          <p class="muted">We start from the recommended weights. Each part can be 0% to 40%, and together they must make 100%.</p>
        </div>
        <div style="display: flex; flex-direction: column; gap: 28px">{weight_rows}</div>
        {total_html}
        <div style="display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap">
          <button type="button" class="btn btn-secondary">Back</button>
          <button type="button" class="btn btn-primary"{disabled_attr}>Continue to review</button>
        </div>
      </main>
      <aside style="flex: 1 1 320px; min-width: 0; display: flex; flex-direction: column; gap: 28px">
        <h2 style="font-size: 22px; padding-left: 4px">Your placement so far</h2>
        {SUMMARY}
      </aside>
    </div>
  </div>
</div>"""

def wrow(id_, name, help_, value, onchange):
    return (f'<div style="display:flex;flex-direction:column;gap:8px">'
            f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:16px"><label for="{id_}" class="b">{name}</label><span class="b nums">{value}%</span></div>'
            f'<input type="range" id="{id_}" min="0" max="40" step="5" value="{value}"{onchange}>'
            f'<span class="small muted">{help_}</span></div>')

def total_box(icon, text, reset_attr):
    return (f'<div class="inset" role="status" style="display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap">'
            f'<span style="display:flex;gap:12px;align-items:center" class="b">{icon}{text}</span>'
            f'<button type="button" class="btn btn-secondary"{reset_attr}>Reset to recommended</button></div>')

dc_rows = '<sc-for list="{{weights}}" as="w" hint-placeholder-count="7">' + wrow("{{w.id}}", "{{w.name}}", "{{w.help}}", "{{w.value}}", ' onChange="{{w.onChange}}"') + "</sc-for>"
dc_steps = ('<sc-for list="{{steps}}" as="s" hint-placeholder-count="5"><li class="{{s.cls}}">'
            '<span class="seg"></span>{{s.label}}</li></sc-for>')
dc_total = ('<div class="inset" role="status" style="display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap">'
            f'<span style="display:flex;gap:12px;align-items:center" class="b"><span style="display: {{{{okShow}}}}">{I_CHECK}</span><span style="display: {{{{badShow}}}}">{I_ALERT}</span>{{{{totalText}}}}</span>'
            '<button type="button" class="btn btn-secondary" onClick="{{reset}}">Reset to recommended</button></div>')
emp_dc_body = emp_body(dc_rows, dc_steps, dc_total, ' disabled="{{notReady}}"')
emp_logic = """class Component extends DCLogic {
  constructor(props) {
    super(props);
    this.defaults = %s;
    this.state = { w: { ...this.defaults } };
  }
  renderVals() {
    const meta = %s;
    const w = this.state.w;
    const total = Object.values(w).reduce((a, b) => a + b, 0);
    const ok = total === 100;
    const steps = ['Basics', 'Skills', 'Must-have rules', 'Weights', 'Review'].map((label, i) => ({
      label, cls: i < 3 ? 'done' : (i === 3 ? 'cur' : '')
    }));
    return {
      steps,
      weights: meta.map(([k, name, help]) => ({
        id: 'w-' + k, name, help, value: w[k],
        onChange: (e) => this.setState({ w: { ...this.state.w, [k]: Number(e.target.value) } })
      })),
      totalText: ok ? 'Total 100%%. Ready to continue.' : `Total ${total}%%. ${total < 100 ? 'Add ' + (100 - total) : 'Take away ' + (total - 100)}%% to continue.`,
      okShow: ok ? 'flex' : 'none',
      badShow: ok ? 'none' : 'flex',
      notReady: !ok,
      reset: () => this.setState({ w: { ...this.defaults } })
    };
  }
}""" % ("{ " + ", ".join(f"{k}: {v}" for k, _, _, v in WMETA) + " }",
        "[\n      " + ",\n      ".join(f"['{k}', '{n}', {h!r}]".replace("\\'", "’") for k, n, h, _ in WMETA) + "\n    ]")
emp_prev = emp_body(
    "".join(wrow("w-" + k, n, h, v, "") for k, n, h, v in WMETA),
    "".join(f'<li class="{"done" if s == "done" else ("cur" if s == "cur" else "")}"><span class="seg"></span>{l}</li>' for l, s in steps5),
    total_box(I_CHECK, "Total 100%. Ready to continue.", ""), "")
out["EmployerOpportunity"] = (doc("Employer placement editor", emp_dc_body, emp_logic, 1280, 1740), emp_prev, 1280)

# ---------------------------------------------------------------- 4. Ranked candidates
RANK = [(1, "Adaeze", "Computer Science", "Amber Federal University", 90.8, "Verified certificate"),
        (2, "Musa", "Computer Science", "Baobab State Polytechnic", 77.3, "Highest coding test"),
        (3, "Halima", "Computer Science", "Fountain Polytechnic", 75.0, "2 parts had no evidence"),
        (4, "Ibinabo", "Computer Engineering", "Crescent University of Technology", 71.2, "Will not relocate"),
        (5, "Femi", "Mathematics", "Amber Federal University", 70.1, "Few projects"),
        (6, "Kelechi", "Computer Science", "Ebony State University", 68.8, 'Tied with Emeka; ranked higher for <span class="mark">proving more required skills</span>'),
        (7, "Emeka", "Computer Science", "Ebony State University", 68.8, "Tied with Kelechi"),
        (8, "Chiamaka", "Information Technology", "Ebony State University", 62.4, "Projects have no proof")]
rows = "".join(
    f'<tr{" style=\"background:" + BG + "\" aria-selected=\"true\"" if r == 2 else ""}>'
    f'<td class="nums b">{r}</td>'
    f'<td><div class="b">{n}</div><div class="small muted">{c}, {s}</div></td>'
    f'<td><div class="nums b">{v:.1f}%</div><div class="bar" style="margin-top:6px;width:120px"><i style="width:{v}%"></i></div></td>'
    f'<td class="small">{note}</td>'
    f'<td style="text-align:right">{"<span class=\"small b\">Showing</span>" if r == 2 else "<a href=\"#why\" class=\"link small\">See why</a>"}</td></tr>'
    for r, n, c, s, v, note in RANK)
PARTS = [("Course match", 20, 100, "Computer Science fits Technology."),
         ("Institution rating", 20, 31.3, "The school’s facilities are limited."),
         ("Academic performance", 15, 92.8, "GPA 3.71 out of 4.00."),
         ("Projects and portfolio", 15, 100, "Every required skill shown, with proof."),
         ("Assessments", 15, 91, "Kora coding test: 91 out of 100."),
         ("Certifications", 10, 60, "Java Foundations, not yet verified."),
         ("Location", 5, 50, "Lives in Kano, willing to relocate.")]
partshtml = '<ul style="display:flex;flex-direction:column;gap:20px">' + "".join(
    f'<li style="display:flex;flex-direction:column;gap:6px">'
    f'<div style="display:flex;justify-content:space-between;gap:12px"><span>{n} <span class="muted">({w}%)</span></span>'
    f'<span class="nums b">{v:.1f}{" <span class=\"muted\" style=\"font-weight:400\">low</span>" if v < 50 else ""}</span></div>'
    f'<div class="bar"><i style="width:{v}%"></i></div><span class="small muted">{note}</span></li>' for n, w, v, note in PARTS) + "</ul>"
seg = lambda labels, cur: ('<div role="group" aria-label="Show" style="display:inline-flex;border:1px solid ' + STRONG + ';border-radius:10px;overflow:hidden">' + "".join(
    f'<button type="button"{" aria-pressed=\"true\"" if l == cur else " aria-pressed=\"false\""} style="min-height:48px;padding:0 20px;border:0;font:inherit;cursor:pointer;'
    + (f'background:{FG};color:#FFFFFF;font-weight:700' if l == cur else f'background:{SURF};color:{FG}') + f'">{l}</button>' for l in labels) + "</div>")
ranked_body = f"""<div style="min-height: 1560px">
  {header([("Dashboard", "dash"), ("Placements", "opps"), ("Organisation", "org")], "Placements", "Kora Digital")}
  <div class="page" style="display: flex; flex-direction: column; gap: 40px">
    <div style="display: flex; justify-content: space-between; align-items: flex-end; flex-wrap: wrap; gap: 24px">
      <div style="display: flex; flex-direction: column; gap: 8px">
        <a href="#opps" class="small" style="align-self: flex-start">Junior Software Developer Intern, Lagos</a>
        <h1>Ranked candidates</h1>
        <p class="small muted">Matched on [DATE], in [N] seconds.</p>
      </div>
      <button type="button" class="btn btn-secondary">Run matching again</button>
    </div>
    <p class="nums" style="font-size: 22px; max-width: 70ch"><span class="b">11</span> students applied. <span class="b">8</span> are ranked below. <span class="b">1</span> had too little evidence to rank, and <span class="b">2</span> were left out: one course does not fit, and one student has not given consent.</p>
    <div style="display: flex; flex-wrap: wrap; gap: 32px; align-items: flex-start">
      <div style="flex: 999 1 640px; min-width: 0; display: flex; flex-direction: column; gap: 20px">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px">
          {seg(["Top 5", "Top 10", "All"], "Top 10")}
          <button type="button" class="btn btn-secondary">Filter by school</button>
        </div>
        <div class="card" style="padding: 24px 16px 8px; overflow-x: auto">
          <table class="t">
            <thead><tr><th scope="col">Rank</th><th scope="col">Candidate</th><th scope="col">Match</th><th scope="col">Note</th><th scope="col"><span style="position:absolute;left:-9999px">Details</span></th></tr></thead>
            <tbody>{rows}</tbody>
          </table>
        </div>
        <p class="small muted" style="max-width: 70ch">Not ranked: <span class="b" style="color: {FG}">Tobi</span>. Only 60% of the score could be worked out (no projects, tests or certificates), and the minimum is 65%.</p>
      </div>
      <aside class="card" style="flex: 1 1 340px; min-width: 0; display: flex; flex-direction: column; gap: 28px">
        <div>
          <h2>Musa</h2>
          <p class="small muted">Rank 2. Baobab State Polytechnic.</p>
        </div>
        <p style="display: flex; align-items: baseline; gap: 8px"><span class="nums" style="font-family: Alegreya, Georgia, serif; font-weight: 700; font-size: 56px; line-height: 1">77.3%</span><span class="muted">match</span></p>
        <div style="display: flex; flex-direction: column; gap: 12px"><h3>Why this score</h3>{partshtml}</div>
        <div style="display: flex; flex-direction: column; gap: 8px">
          <button type="button" class="btn btn-primary">Shortlist Musa</button>
          <p class="small muted" style="text-align: center">Contact details and documents unlock after you shortlist.</p>
        </div>
      </aside>
    </div>
  </div>
</div>"""
out["RankedCandidates"] = (doc("Ranked candidates", ranked_body, STATIC, 1280, 1560), ranked_body, 1280)

# ---------------------------------------------------------------- 4b. Mobile
EMP_TABS = [("Dashboard", "home"), ("Placements", "case"), ("Organisation", "org")]


def cand_row(r, n, s, v, note, selected=False):
    """One candidate in the grouped list. The whole row opens the 'See why' sheet."""
    plain = re.sub(r"<[^>]+>", "", note)
    return (f'<a class="row" href="#why-{n.lower()}" style="align-items:flex-start;padding-top:14px;padding-bottom:14px;gap:12px'
            f'{";background:" + BG if selected else ""}">'
            f'<span class="nums b" style="width:20px;flex:none">{r}</span>'
            f'<span class="main"><span class="b">{n}</span><br><span class="small muted">{s}</span><br><span class="small">{plain}</span></span>'
            f'<span style="display:flex;align-items:center;gap:6px;flex:none"><span class="nums b">{v:.1f}%</span>{I_CHEV}</span></a>')


def ranked_phone_list(rows_html):
    return f"""<div class="navbar"><a href="#opps">{I_BACK}Placements</a><button type="button">Run again</button></div>
  <div class="ltitle"><h1>Ranked candidates</h1><p class="small muted nums" style="margin-top: 6px">Junior Software Developer Intern. 8 ranked out of 11 who applied.</p></div>
  <main style="padding: 0 16px 32px; display: flex; flex-direction: column; gap: 20px">
    {seg(["Top 5", "Top 10", "All"], "Top 5").replace("display:inline-flex", "display:grid;grid-template-columns:repeat(3,1fr)")}
    <div class="group">{rows_html}</div>
    <p class="small muted" style="padding: 0 4px">Tap a candidate to see why they rank where they do. Shortlisting unlocks their contact details.</p>
  </main>"""


mob_body = f"""<div class="phone" style="height: 844px">
  {ranked_phone_list("".join(cand_row(r, n, s, v, note) for r, n, c, s, v, note in RANK[:5]))}
  {tabbar(EMP_TABS, "Placements", "Search candidates and placements")}
</div>"""
out["RankedMobile"] = (doc("Ranked candidates on a phone", mob_body, STATIC, 390, 844), mob_body, 390)

# ---------------------------------------------------------------- 4c. 'See why' as a bottom sheet
sheet_parts = [f'<div class="row" style="align-items:flex-start;padding-top:12px;padding-bottom:12px">'
               f'<span class="main">{n} <span class="muted">({w}%)</span><br><span class="small muted">{note}</span></span>'
               f'<span class="nums b" style="flex:none">{v:.1f}{" <span class=\"muted\" style=\"font-weight:400\">low</span>" if v < 50 else ""}</span></div>'
               for n, w, v, note in PARTS]
sheet_body = f"""<div class="phone" style="height: 844px">
  {ranked_phone_list("".join(cand_row(r, n, s, v, note, r == 2) for r, n, c, s, v, note in RANK[:5]))}
  <div class="scrim" aria-hidden="true"></div>
  <section class="sheet" role="dialog" aria-modal="true" aria-labelledby="sheet-title">
    <div class="grabber" aria-hidden="true"></div>
    <div style="display: flex; justify-content: space-between; align-items: flex-start; padding: 8px 8px 0 20px">
      <div style="padding-top: 8px"><h2 id="sheet-title">Musa</h2><p class="small muted">Rank 2. Baobab State Polytechnic.</p></div>
      <button type="button" class="link" style="background: none; border: 0; font: inherit; font-weight: 700; padding: 0 12px; cursor: pointer">Done</button>
    </div>
    <div style="flex: 1 1 auto; overflow: hidden; padding: 16px 16px 0; display: flex; flex-direction: column; gap: 16px">
      <p style="display: flex; align-items: baseline; gap: 8px; padding-left: 4px"><span class="nums" style="font-family: Alegreya, Georgia, serif; font-weight: 700; font-size: 48px; line-height: 1">77.3%</span><span class="muted">match</span></p>
      {group("Why this score", sheet_parts)}
    </div>
    <div class="dock">
      <button type="button" class="btn btn-primary" style="width: 100%">Shortlist Musa</button>
      <p class="small muted" style="text-align: center">Contact details and documents unlock after you shortlist.</p>
    </div>
  </section>
</div>"""
out["RankedSheet"] = (doc("Why this score, as a bottom sheet", sheet_body, STATIC, 390, 844), sheet_body, 390)

# ---------------------------------------------------------------- 5. Admin
anav = [("Organisations", "orgs"), ("Schools and ratings", "schools"), ("Certificates", "certs"),
        ("Skills and programmes", "lists"), ("Matching settings", "settings"), ("Activity log", "log")]
# Sidebar as a grouped list, like a settings app on a tablet: current page in ink and bold on a tinted row.
anavhtml = '<div class="group">' + "".join(
    f'<a class="row" href="#{h}"' + (f' aria-current="page" style="background:{BG};font-weight:700"' if n == "Matching settings" else f' style="color:{MUTED}"')
    + f'><span>{n}</span>{I_CHEV}</a>' for n, h in anav) + "</div>"
dw = [("course", "Course match", 20), ("inst", "Institution rating", 20), ("acad", "Academic performance", 15),
      ("proj", "Projects and portfolio", 15), ("assess", "Assessments", 15), ("certs", "Certifications", 10), ("loc", "Location", 5)]


def num(id_, label, val, unit):
    u = f'<span class="muted" style="width:56px">{unit}</span>' if unit else '<span style="width:56px"></span>'
    return (f'<div class="row" style="min-height:64px"><label for="{id_}" class="main">{label}</label>'
            f'<span style="display:flex;align-items:center;gap:8px"><input class="field" type="text" inputmode="numeric" id="{id_}" value="{val}">{u}</span></div>')


DW_ROWS = [num(f"dw-{k}", n, v, "%") for k, n, v in dw] + [
    f'<div class="row b" role="status" style="justify-content:flex-start;gap:12px;background:{BG}">{I_CHECK}Total 100%</div>']
bands = [("Course: core", 100), ("Course: closely related", 70), ("Course: adjacent", 40),
         ("Location: same state", 100), ("Location: same zone", 75), ("Location: will relocate", 50)]
ADMIN_TAG = '<span class="muted" style="font-family: Alegreya Sans, sans-serif; font-weight: 400; font-size: 18px; margin-left: 12px">Admin</span>'
admin_body = f"""<div style="min-height: 1380px">
  {header([], '', 'Platform admin', ADMIN_TAG)}
  <div class="page" style="display: flex; flex-wrap: wrap; gap: 40px; align-items: flex-start">
    <nav aria-label="Admin" style="flex: 1 1 240px">{anavhtml}</nav>
    <main style="flex: 999 1 640px; min-width: 0; display: flex; flex-direction: column; gap: 40px">
      <div style="display: flex; justify-content: space-between; align-items: flex-end; flex-wrap: wrap; gap: 24px">
        <div style="display: flex; flex-direction: column; gap: 8px; max-width: 60ch">
          <h1>Matching settings</h1>
          <p class="muted">Saving creates a new version. Past results keep the version they used.</p>
        </div>
        <button type="button" class="btn btn-primary">Save as new version</button>
      </div>
      <div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; align-items: start">
        {group("Default weights", DW_ROWS)}
        <div style="display: flex; flex-direction: column; gap: 32px">
          {group("Evidence rules", [num("cov", "Least evidence needed to be ranked", 65, "%"), num("cert", "Score for an unverified certificate", 60, ""), num("rate", "School ratings stay valid for", 24, "months")])}
          {group("Course and location scores", [kv(a, b) for a, b in bands], EDIT("edit-scores"))}
        </div>
      </div>
      <section style="display: flex; flex-direction: column; gap: 16px">
        <h2 style="font-size: 22px">Version history</h2>
        <div class="card" style="padding: 24px 16px 8px; overflow-x: auto">
          <table class="t">
            <thead><tr><th scope="col">Version</th><th scope="col">Status</th><th scope="col">Saved</th><th scope="col">By</th><th scope="col">Match runs</th></tr></thead>
            <tbody>
              <tr><td><div class="b">Version 2</div><div class="small muted">After the HR workshop</div></td><td class="b">In use</td><td>[DATE]</td><td>[ADMIN]</td><td class="nums">[N]</td></tr>
              <tr><td><div class="b">Version 1</div><div class="small muted">Phase 0 draft</div></td><td class="muted">Retired</td><td>[DATE]</td><td>[ADMIN]</td><td class="nums">[N]</td></tr>
            </tbody>
          </table>
        </div>
      </section>
    </main>
  </div>
</div>"""
out["AdminSettings"] = (doc("Admin matching settings", admin_body, STATIC, 1280, 1380), admin_body, 1280)

for name, (dchtml, prevbody, w) in out.items():
    open(os.path.join(PROJ, name + ".dc.html"), "w", encoding="utf8").write(dchtml)
    preview(name, prevbody, w)
    print("wrote", name)
