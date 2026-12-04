"""Generate the static Class 12 study library in docs/."""

from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SITE = ROOT / "docs"
CONTENT = ROOT / "content"
SUBJECTS = ("mathematics", "physics", "chemistry")
LABELS = {"mathematics": "Mathematics", "physics": "Physics", "chemistry": "Chemistry"}
MATH_CHAPTER = "class-12/mathematics/relations-and-functions/"
PILOT = MATH_CHAPTER + "exercise-1-1/"


def write_page(route, title, body, *, subject=None):
    destination = SITE / route / "index.html"
    destination.parent.mkdir(parents=True, exist_ok=True)
    base = "../" * len(Path(route).parts)
    topics = "".join(
        f'<a href="{base}class-12/{slug}/"'
        + (' aria-current="true"' if slug == subject else "")
        + f">{LABELS[slug]}</a>"
        for slug in SUBJECTS
    )
    destination.write_text(f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Class 12 CBSE chapter resources and step-by-step worked solutions.">
  <title>{escape(title)} | CBSE Study Hub</title>
  <script src="{base}assets/theme.js"></script>
  <link rel="stylesheet" href="{base}assets/site.css">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="wrap masthead">
      <a class="wordmark" href="{base if base else './'}"><span class="book" aria-hidden="true"></span>CBSE Study Hub</a>
      <button class="theme-control" type="button" hidden></button>
    </div>
  </header>
  <nav class="subject-nav" aria-label="Class 12 subjects"><div class="wrap">
    <a href="{base if base else './'}">Class 12</a>{topics}
  </div></nav>
  <main id="main" class="wrap">{body}</main>
  <footer class="site-footer"><div class="wrap">
    <span>CBSE Study Hub</span>
    <a href="https://ncert.nic.in/">Official NCERT website</a>
    <a href="https://cbseacademic.nic.in/curriculum_2027.html">CBSE curriculum</a>
  </div></footer>
</body>
</html>
""", encoding="utf-8")


def breadcrumbs(items):
    parts = [f'<a href="{href}">{escape(label)}</a>' if href else
             f'<span aria-current="page">{escape(label)}</span>' for label, href in items]
    return '<nav class="breadcrumbs" aria-label="Breadcrumb">' + '<span aria-hidden="true">/</span>'.join(parts) + "</nav>"


def home(catalog):
    rows = []
    for slug, subject in catalog.items():
        ready = '<a href="' + PILOT + '">Exercise 1.1</a>' if slug == "mathematics" else '<span class="muted">In preparation</span>'
        rows.append(f'<tr><th scope="row"><a href="class-12/{slug}/">{LABELS[slug]}</a></th>'
                    f'<td>{len(subject["chapters"])}</td><td>{ready}</td></tr>')
    return f"""
    <section class="intro home-intro">
      <p class="eyebrow">CBSE · Class 12</p>
      <h1>Class 12 study materials</h1>
      <p class="lead">Browse chapters in Mathematics, Physics, and Chemistry and read worked exercise solutions as they’re published.</p>
    </section>
    <div class="directory">
      <section aria-labelledby="subjects-title">
        <h2 id="subjects-title">Browse by subject</h2>
        <table><thead><tr><th scope="col">Subject</th><th scope="col">Chapters</th><th scope="col">Worked solutions</th></tr></thead>
        <tbody>{"".join(rows)}</tbody></table>
      </section>
      <aside class="related" aria-labelledby="quick-title">
        <h2 id="quick-title">Quick links</h2>
        <ul><li><a href="{MATH_CHAPTER}">Relations and Functions</a></li>
          <li><a href="{PILOT}">Read Exercise 1.1 solutions</a></li>
          <li><a href="https://www.cbse.gov.in/cbsenew/question-paper.html">Official CBSE past papers</a></li>
          <li><a href="https://www.cbse.gov.in/cbsenew/marking-scheme.html">Official marking schemes</a></li></ul>
      </aside>
    </div>"""


def subject_page(slug, subject):
    label = LABELS[slug]
    rows = []
    for chapter in subject["chapters"]:
        number = chapter["number"]
        chapter_title = escape(chapter["title"])
        resources = '<span class="muted">In preparation</span>'
        if slug == "mathematics" and number == 1:
            chapter_title = f'<a href="relations-and-functions/">{chapter_title}</a>'
            resources = '<a href="relations-and-functions/exercise-1-1/">Exercise 1.1 solutions</a>'
        rows.append(f'<tr><td class="number">{number}</td><th scope="row">{chapter_title}</th><td>{resources}</td></tr>')
    return f"""
    {breadcrumbs([("Class 12", "../../"), (label, None)])}
    <section class="intro"><h1>Class 12 {label}</h1>
      <p class="lead">Browse the chapter list and open available exercise solutions.</p>
      <div class="resource-links"><a href="{escape(subject['syllabusSource'], quote=True)}">Official CBSE syllabus</a>
        <a href="https://ncert.nic.in/">Official NCERT website</a></div>
    </section>
    <section aria-labelledby="chapter-title"><h2 id="chapter-title">Chapter resources</h2>
      <table><thead><tr><th scope="col">No.</th><th scope="col">Chapter</th><th scope="col">Worked solutions</th></tr></thead>
      <tbody>{"".join(rows)}</tbody></table>
    </section>"""


def chapter_page(chapter):
    rows = []
    for record in chapter["exercises"]:
        status = '<span class="muted">In preparation</span>'
        if record["id"] == "1.1":
            status = '<a href="exercise-1-1/">Read all 16 solutions</a>'
        rows.append(f'<tr><th scope="row">{escape(record["title"])}</th><td>{status}</td></tr>')
    return f"""
    {breadcrumbs([("Class 12", "../../../"), ("Mathematics", "../"), ("Relations and Functions", None)])}
    <section class="intro"><h1>Relations and Functions</h1><p class="lead">Chapter 1 · Class 12 Mathematics</p></section>
    <section aria-labelledby="exercises-title"><h2 id="exercises-title">Exercises</h2>
      <table><thead><tr><th scope="col">Exercise</th><th scope="col">Worked solutions</th></tr></thead>
      <tbody>{"".join(rows)}</tbody></table>
    </section>"""


def exercise_page():
    path = breadcrumbs([("Class 12", "../../../../"), ("Mathematics", "../../"),
                        ("Relations and Functions", "../"), ("Exercise 1.1", None)])
    links = "".join(f'<a href="#q{n}" aria-label="Question {n}">{n}</a>' for n in range(1, 17))
    exercise = (CONTENT / "exercise-1-1.html").read_text(encoding="utf-8")
    return f"""
    {path}
    <div class="reading-layout">
      <aside class="reading-aside"><nav aria-label="In this chapter">
        <h2>In this chapter</h2><a href="../">Chapter overview</a>
        <a href="./" aria-current="page">Exercise 1.1</a>
      </nav></aside>
      <article class="worked">
        <div class="exercise-heading"><section class="intro">
          <p class="eyebrow">Relations and Functions</p><h1>Exercise 1.1</h1>
          <p class="lead">16 worked solutions · NCERT Mathematics Part I</p>
        </section><button type="button" class="print-control" onclick="window.print()">Print / Save as PDF</button></div>
        <p>Keep your textbook open to Exercise 1.1. The solutions follow the textbook’s question numbering.</p>
        <nav class="question-nav" aria-label="Jump to question"><strong>Jump to question</strong><div>{links}</div></nav>
        {exercise}
        <p class="edition">Exercise numbering checked against the NCERT 2025–26 and 2026–27 reprints.</p>
        <p class="back-link"><a href="../">Back to Relations and Functions</a></p>
      </article>
    </div>"""


catalog = {
    slug: json.loads((CONTENT / f"class-12-{slug}.json").read_text(encoding="utf-8"))
    for slug in SUBJECTS
}
write_page("", "Class 12 study materials", home(catalog))
for slug, subject in catalog.items():
    write_page(f"class-12/{slug}/", f"Class 12 {LABELS[slug]}", subject_page(slug, subject), subject=slug)
write_page(MATH_CHAPTER, "Relations and Functions", chapter_page(catalog["mathematics"]["chapters"][0]), subject="mathematics")
write_page(PILOT, "Exercise 1.1", exercise_page(), subject="mathematics")
