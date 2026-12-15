"""Build the six Phase 1 wireframe screens (they follow UNVIBE.md), plus plain preview pages.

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
@media (prefers-reduced-motion: reduce){{*{{transition:none!important}}}}
"""

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Alegreya:wght@700&amp;family=Alegreya+Sans:wght@400;700&amp;display=swap" rel="stylesheet">'

I_CHECK = f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="{FG}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M7.5 12.5l3 3 6-6.5"/></svg>'
I_OPEN = f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="{STRONG}" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/></svg>'
I_ALERT = f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="{DANGER}" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 7v6M12 16.5v.5"/></svg>'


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

# ---------------------------------------------------------------- 2. Profile
def dl(items, cols):
    inner = "".join(f'<div><dt class="small muted">{a}</dt><dd class="nums" style="margin-top:4px">{b}</dd></div>' for a, b in items)
    return f'<dl style="display:grid;grid-template-columns:repeat({cols},minmax(0,1fr));gap:24px">{inner}</dl>'

def sec(title, action, inner, gap=24):
    return (f'<section class="card" style="display:flex;flex-direction:column;gap:{gap}px">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:16px"><h2 style="font-size:22px">{title}</h2>{action}</div>{inner}</section>')

skills = [("Programming fundamentals", "Advanced"), ("Back-end and API development", "Intermediate"), ("Databases and SQL", "Intermediate")]
skillhtml = '<ul style="display:flex;flex-direction:column;gap:12px">' + "".join(
    f'<li style="display:flex;justify-content:space-between;gap:16px"><span>{a}</span><span class="muted">{b}</span></li>' for a, b in skills) + "</ul>"
evidence = [
    ("Oracle Certified Foundations Associate, Java", "Certificate, issued [DATE].", I_OPEN, "Not yet verified"),
    ("Hostel booking web app", "Project showing programming, back-end and databases.", I_CHECK, "Proof attached"),
]
evhtml = '<ul style="display:flex;flex-direction:column;gap:12px">' + "".join(
    f'<li class="inset" style="display:flex;gap:24px;align-items:center;justify-content:space-between;flex-wrap:wrap">'
    f'<div style="min-width:0"><div class="b">{t}</div><div class="small muted" style="margin-top:2px">{d}</div></div>'
    f'<span class="small" style="display:flex;gap:8px;align-items:center;white-space:nowrap">{ic}{s}</span></li>' for t, d, ic, s in evidence) + "</ul>"
todo = [(True, "Academic details"), (True, "Skills"), (True, "A project with proof"), (False, "A verified certificate"), (False, "A skill test result")]
todohtml = '<ul style="display:flex;flex-direction:column;gap:12px">' + "".join(
    f'<li style="display:flex;gap:12px;align-items:center"{"" if d else " class=\"muted\""}>{I_CHECK if d else I_OPEN}{t}<span class="visually-hidden" style="position:absolute;left:-9999px">{"done" if d else "not done"}</span></li>' for d, t in todo) + "</ul>"
prof_body = f"""<div style="min-height: 1480px">
  {header([("My profile", "profile"), ("Placements", "jobs"), ("Applications", "apps")], "My profile", "Adaeze Okafor")}
  <div class="page" style="display: flex; flex-direction: column; gap: 40px">
    <div style="display: flex; flex-direction: column; gap: 12px; max-width: 65ch">
      <h1>My profile</h1>
      <p class="muted">Employers see this when you apply. The more evidence you add, the more of your score we can work out.</p>
    </div>
    <div style="display: flex; flex-wrap: wrap; gap: 32px; align-items: flex-start">
      <main style="flex: 999 1 600px; min-width: 0; display: flex; flex-direction: column; gap: 24px">
        {sec("Academic details", '<a href="#edit-academic" class="link">Edit</a>', dl([("School", "Amber Federal University"), ("Course", "Computer Science"), ("Level", "400 level"), ("GPA", "4.62 out of 5.00"), ("Graduating", "2028")], 3))}
        {sec("Skills", '<button type="button" class="btn btn-secondary">Add a skill</button>', skillhtml)}
        {sec("Evidence", '<button type="button" class="btn btn-secondary">Add evidence</button>', evhtml)}
        {sec("Placement location", '<a href="#edit-location" class="link">Edit</a>', dl([("Preferred states", "Lagos"), ("Willing to relocate", "No")], 2))}
      </main>
      <aside style="flex: 1 1 320px; min-width: 0; display: flex; flex-direction: column; gap: 24px">
        <section class="card" style="display: flex; flex-direction: column; gap: 20px">
          <div><h2 style="font-size: 22px">3 of 5 done</h2><p class="small muted" style="margin-top: 4px">Two more and employers can see your full picture.</p></div>
          {todohtml}
          <p class="small muted">None of these is required. Anything missing is left out of your score, never counted as zero.</p>
        </section>
        <section class="card" style="display: flex; flex-direction: column; gap: 16px">
          <h2 style="font-size: 22px">Next step</h2>
          <p>Take a skill test. Test results count for 15% of most match scores.</p>
          <button type="button" class="btn btn-primary">Find a skill test</button>
        </section>
      </aside>
    </div>
  </div>
</div>"""
out["StudentProfile"] = (doc("Student profile", prof_body, STATIC, 1280, 1480), prof_body, 1280)

# ---------------------------------------------------------------- 3. Employer editor (interactive)
WMETA = [("course", "Course match", "How well their course fits Technology", 20),
         ("institution", "Institution rating", "The school's labs, equipment and industry links", 20),
         ("academic", "Academic performance", "GPA, converted to one scale", 15),
         ("projects", "Projects and portfolio", "Projects that show the skills you asked for", 15),
         ("assessments", "Assessments", "Your coding test and other skill tests", 15),
         ("certifications", "Certifications", "Certificates that match the skills", 10),
         ("location", "Location", "Lives in, or will move to, Lagos", 5)]
steps5 = [("Basics", "done"), ("Skills", "done"), ("Must-have rules", "done"), ("Weights", "cur"), ("Review", "")]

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
      <aside class="card" style="flex: 1 1 320px; min-width: 0; display: flex; flex-direction: column; gap: 32px">
        <h2 style="font-size: 22px">Your placement so far</h2>
        <div style="display: flex; flex-direction: column; gap: 4px">
          <div style="display: flex; justify-content: space-between; align-items: center"><h3 style="font-size: 18px; font-family: inherit">Basics</h3><a href="#edit-basics" class="link small">Edit</a></div>
          <p>Junior Software Developer Intern</p>
          <p class="small muted">Technology placement in Lagos, 3 places.</p>
        </div>
        <div style="display: flex; flex-direction: column; gap: 4px">
          <div style="display: flex; justify-content: space-between; align-items: center"><h3 style="font-size: 18px; font-family: inherit">Skills</h3><a href="#edit-skills" class="link small">Edit</a></div>
          <p><span class="b">Required:</span> programming, back-end, databases.</p>
          <p><span class="b">Preferred:</span> Git, front-end.</p>
        </div>
        <div style="display: flex; flex-direction: column; gap: 4px">
          <div style="display: flex; justify-content: space-between; align-items: center"><h3 style="font-size: 18px; font-family: inherit">Must-have rules</h3><a href="#edit-rules" class="link small">Edit</a></div>
          <ul style="display: flex; flex-direction: column; gap: 4px">
            <li>Course at least “adjacent” to Technology</li><li>300 level or above</li><li>Proof of programming</li>
          </ul>
        </div>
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
mcards = "".join(
    f'<article class="card" style="padding:20px;display:flex;flex-direction:column;gap:12px">'
    f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:12px">'
    f'<div style="min-width:0"><div class="b">{r}. {n}</div><div class="small muted">{s}</div></div>'
    f'<span class="nums b" style="font-size:22px">{v:.1f}%</span></div>'
    f'<div class="bar"><i style="width:{v}%"></i></div>'
    f'<p class="small">{re.sub(r"<[^>]+>", "", note)}</p>'
    f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">'
    f'<a href="#why" class="btn btn-secondary">See why</a><button type="button" class="btn btn-secondary">Shortlist</button></div></article>'
    for r, n, c, s, v, note in RANK[:5])
mob_body = f"""<div style="width: 390px; min-height: 1520px; background: {BG}">
  <header class="top" style="padding: 12px 16px; display: flex; align-items: center; justify-content: space-between">
    <span class="brand" style="font-size: 22px">SIWES Match</span>
    <button type="button" class="btn btn-secondary" style="padding: 0 16px">Menu</button>
  </header>
  <main style="padding: 32px 16px 48px; display: flex; flex-direction: column; gap: 24px">
    <div style="display: flex; flex-direction: column; gap: 8px">
      <a href="#opps" class="small" style="align-self: flex-start">Junior Software Developer Intern</a>
      <h1 style="font-size: 36px">Ranked candidates</h1>
      <p class="small muted nums">8 ranked out of 11 who applied.</p>
    </div>
    <div style="display: grid">{seg(["Top 5", "Top 10", "All"], "Top 5").replace("display:inline-flex", "display:grid;grid-template-columns:repeat(3,1fr)")}</div>
    {mcards}
  </main>
</div>"""
out["RankedMobile"] = (doc("Ranked candidates on a phone", mob_body, STATIC, 390, 1520), mob_body, 390)

# ---------------------------------------------------------------- 5. Admin
anav = [("Organisations", "orgs"), ("Schools and ratings", "schools"), ("Certificates", "certs"),
        ("Skills and programmes", "lists"), ("Matching settings", "settings"), ("Activity log", "log")]
anavhtml = "".join(
    f'<a href="#{h}"' + (f' aria-current="page" style="background:{SURF};border:1px solid {LINE};font-weight:700;color:{FG}"' if n == "Matching settings" else f' style="color:{MUTED};border:1px solid transparent"')
    + f' class="anav">{n}</a>' for n, h in anav)
dw = [("course", "Course match", 20), ("inst", "Institution rating", 20), ("acad", "Academic performance", 15),
      ("proj", "Projects and portfolio", 15), ("assess", "Assessments", 15), ("certs", "Certifications", 10), ("loc", "Location", 5)]
dwhtml = "".join(
    f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px"><label for="dw-{k}">{n}</label>'
    f'<span style="display:flex;align-items:center;gap:8px"><input class="field" type="text" inputmode="numeric" id="dw-{k}" value="{v}"><span class="muted">%</span></span></div>'
    for k, n, v in dw)
def num(id_, label, val, unit):
    u = f'<span class="muted" style="width:56px">{unit}</span>' if unit else '<span style="width:56px"></span>'
    return (f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px"><label for="{id_}">{label}</label>'
            f'<span style="display:flex;align-items:center;gap:8px"><input class="field" type="text" inputmode="numeric" id="{id_}" value="{val}">{u}</span></div>')
bands = [("Course: core", 100), ("Course: closely related", 70), ("Course: adjacent", 40),
         ("Location: same state", 100), ("Location: same zone", 75), ("Location: will relocate", 50)]
bandhtml = '<table class="t small"><tbody>' + "".join(f'<tr><td style="padding:10px 0">{a}</td><td class="nums b" style="padding:10px 0;text-align:right">{b}</td></tr>' for a, b in bands) + "</tbody></table>"
ADMIN_TAG = '<span class="muted" style="font-family: Alegreya Sans, sans-serif; font-weight: 400; font-size: 18px; margin-left: 12px">Admin</span>'
admin_body = f"""<div style="min-height: 1380px">
  <style>.anav{{display:flex;align-items:center;min-height:48px;padding:0 16px;border-radius:10px;text-decoration:none}}</style>
  {header([], '', 'Platform admin', ADMIN_TAG)}
  <div class="page" style="display: flex; flex-wrap: wrap; gap: 40px; align-items: flex-start">
    <nav aria-label="Admin" style="flex: 1 1 220px; display: flex; flex-direction: column; gap: 4px">{anavhtml}</nav>
    <main style="flex: 999 1 640px; min-width: 0; display: flex; flex-direction: column; gap: 40px">
      <div style="display: flex; justify-content: space-between; align-items: flex-end; flex-wrap: wrap; gap: 24px">
        <div style="display: flex; flex-direction: column; gap: 8px; max-width: 60ch">
          <h1>Matching settings</h1>
          <p class="muted">Saving creates a new version. Past results keep the version they used.</p>
        </div>
        <button type="button" class="btn btn-primary">Save as new version</button>
      </div>
      <div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; align-items: start">
        <section class="card" style="display: flex; flex-direction: column; gap: 16px">
          <h2 style="font-size: 22px; margin-bottom: 8px">Default weights</h2>
          {dwhtml}
          <p class="inset b" role="status" style="display: flex; gap: 12px; align-items: center; margin-top: 8px">{I_CHECK}Total 100%</p>
        </section>
        <div style="display: flex; flex-direction: column; gap: 24px">
          <section class="card" style="display: flex; flex-direction: column; gap: 16px">
            <h2 style="font-size: 22px; margin-bottom: 8px">Evidence rules</h2>
            {num("cov", "Least evidence needed to be ranked", 65, "%")}
            {num("cert", "Score for an unverified certificate", 60, "")}
            {num("rate", "School ratings stay valid for", 24, "months")}
          </section>
          <section class="card" style="display: flex; flex-direction: column; gap: 8px">
            <div style="display: flex; justify-content: space-between; align-items: center"><h2 style="font-size: 22px">Course and location scores</h2><a href="#edit-scores" class="link">Edit</a></div>
            {bandhtml}
          </section>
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
