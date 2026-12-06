"""Generate the static Class 12 study library in docs/."""

from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent
SITE = ROOT / "docs"
CONTENT = ROOT / "content"
SUBJECTS = ("mathematics", "physics", "chemistry")
LABELS = {"mathematics": "Mathematics", "physics": "Physics", "chemistry": "Chemistry"}
MATH_CHAPTER = "class-12/mathematics/relations-and-functions/"
PILOT = MATH_CHAPTER + "exercise-1-1/"


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def exercise_slug(exercise_id):
    if re.fullmatch(r"\d+\.\d+", exercise_id):
        return "exercise-" + exercise_id.replace(".", "-")
    return slugify(exercise_id)


class AnswerSections(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []

    def handle_starttag(self, tag, attributes):
        question = dict(attributes).get("id", "")
        if tag == "section" and re.fullmatch(r"q\d+", question):
            self.ids.append(question)


def attach_solution(subject, chapter, record):
    source = CONTENT / "solutions" / subject / str(chapter["number"]) / f'{record["id"]}.html'
    if not source.is_file():
        return
    solution = source.read_text(encoding="utf-8")
    sections = AnswerSections()
    sections.feed(solution)
    count = record.get("questionCount")
    if not count or sections.ids != [f"q{number}" for number in range(1, count + 1)]:
        raise ValueError(f"Question coverage does not match catalog: {source}")
    record["solution"] = solution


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
        exercises = [record for chapter in subject["chapters"] for record in chapter["exercises"]]
        available = sum("solution" in record for record in exercises)
        ready = f'{available} of {len(exercises)} available'
        rows.append(f'<tr><th scope="row"><a href="class-12/{slug}/">{LABELS[slug]}</a></th>'
                    f'<td>{len(subject["chapters"])}</td><td>{ready}</td></tr>')
    return f"""
    <section class="intro home-intro">
      <p class="eyebrow">CBSE · Class 12</p>
      <h1>Class 12 study materials</h1>
      <p class="lead">Find NCERT textbook chapters and step-by-step exercise solutions for Mathematics, Physics, and Chemistry.</p>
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
        chapter_title = f'<a href="{chapter["slug"]}/">{escape(chapter["title"])}</a>'
        exercises = chapter["exercises"]
        available = sum("solution" in record for record in exercises)
        progress = f'{available} of {len(exercises)} available' if available else "In preparation"
        rows.append(f'<tr><td class="number">{number}</td><th scope="row">{chapter_title}</th>'
                    f'<td>{len(exercises)}</td><td>{progress}</td></tr>')
    return f"""
    {breadcrumbs([("Class 12", "../../"), (label, None)])}
    <section class="intro"><h1>Class 12 {label}</h1>
      <p class="lead">Browse the chapter list and open available exercise solutions.</p>
      <div class="resource-links"><a href="{escape(subject['syllabusSource'], quote=True)}">Official CBSE syllabus</a>
        <a href="https://ncert.nic.in/">Official NCERT website</a></div>
    </section>
    <section aria-labelledby="chapter-title"><h2 id="chapter-title">Chapter resources</h2>
      <table><thead><tr><th scope="col">No.</th><th scope="col">Chapter</th><th scope="col">Exercises</th><th scope="col">Worked solutions</th></tr></thead>
      <tbody>{"".join(rows)}</tbody></table>
    </section>"""


def chapter_page(subject, chapter):
    rows = []
    for record in chapter["exercises"]:
        status = '<span class="muted">In preparation</span>'
        count = record.get("questionCount")
        if "solution" in record:
            status = f'<a href="{exercise_slug(record["id"])}/">Read solutions</a>'
        question_count = str(count) if count is not None else "To be verified"
        rows.append(f'<tr><th scope="row">{escape(record["title"])}</th><td>{question_count}</td><td>{status}</td></tr>')
    title = chapter["title"]
    label = LABELS[subject]
    edition = chapter.get("indexedReprint")
    edition_note = f'<p class="edition">Exercise index checked against the NCERT {escape(edition)} reprint.</p>' if edition else ""
    textbook_url = chapter.get("textbookPdf")
    textbook_link = (
        f'<div class="resource-links"><a href="{escape(textbook_url, quote=True)}">Official NCERT chapter PDF</a></div>'
        if textbook_url else ""
    )
    return f"""
    {breadcrumbs([("Class 12", "../../../"), (label, "../"), (title, None)])}
    <section class="intro"><h1>{escape(title)}</h1><p class="lead">Chapter {chapter["number"]} · Class 12 {label}</p>{textbook_link}</section>
    <section aria-labelledby="exercises-title"><h2 id="exercises-title">Exercises</h2>
      <table><thead><tr><th scope="col">Exercise</th><th scope="col">Questions</th><th scope="col">Worked solutions</th></tr></thead>
      <tbody>{"".join(rows)}</tbody></table>
    </section>{edition_note}"""


def exercise_page(subject, chapter, record):
    label, chapter_title, title = LABELS[subject], chapter["title"], record["title"]
    path = breadcrumbs([("Class 12", "../../../../"), (label, "../../"),
                        (chapter_title, "../"), (title, None)])
    count = record["questionCount"]
    question_ids = record.get("questionIds") or [str(number) for number in range(1, count + 1)]
    links = "".join(f'<a href="#q{n}" aria-label="Question {escape(identifier)}">{escape(identifier)}</a>'
                    for n, identifier in enumerate(question_ids, 1))
    related = "".join(
        f'<a href="../{exercise_slug(other["id"])}/"'
        + (' aria-current="page"' if other is record else "")
        + f'>{escape(other["title"])}</a>'
        for other in chapter["exercises"] if "solution" in other
    )
    reprint = record.get("solutionReprint") or chapter.get("indexedReprint")
    edition_note = f'<p class="edition">Exercise checked against the NCERT {escape(reprint)} reprint.</p>' if reprint else ""
    reading_class = "worked math-worked" if subject == "mathematics" else "worked"
    return f"""
    {path}
    <div class="reading-layout">
      <aside class="reading-aside"><nav aria-label="In this chapter">
        <h2>In this chapter</h2><a href="../">Chapter overview</a>
        {related}
      </nav></aside>
      <article class="{reading_class}">
        <div class="exercise-heading"><section class="intro">
          <p class="eyebrow">{escape(chapter_title)}</p><h1>{escape(title)}</h1>
          <p class="lead">{count} worked solutions · Class 12 {label}</p>
        </section><button type="button" class="print-control" onclick="window.print()">Print / Save as PDF</button></div>
        <p>The solutions follow the textbook’s question numbering.</p>
        <nav class="question-nav" aria-label="Jump to question"><strong>Jump to question</strong><div>{links}</div></nav>
        {record["solution"]}
        {edition_note}
        <p class="back-link"><a href="../">Back to {escape(chapter_title)}</a></p>
      </article>
    </div>"""


catalog = {
    slug: json.loads((CONTENT / f"class-12-{slug}.json").read_text(encoding="utf-8"))
    for slug in SUBJECTS
}
for slug, subject in catalog.items():
    for chapter in subject["chapters"]:
        chapter["slug"] = slugify(chapter["title"])
        for record in chapter["exercises"]:
            attach_solution(slug, chapter, record)

write_page("", "Class 12 study materials", home(catalog))
for slug, subject in catalog.items():
    route = f"class-12/{slug}/"
    write_page(route, f"Class 12 {LABELS[slug]}", subject_page(slug, subject), subject=slug)
    for chapter in subject["chapters"]:
        chapter_route = f'{route}{chapter["slug"]}/'
        write_page(chapter_route, chapter["title"], chapter_page(slug, chapter), subject=slug)
        for record in chapter["exercises"]:
            if "solution" in record:
                exercise_route = chapter_route + exercise_slug(record["id"]) + "/"
                title = f'{chapter["title"]} · {record["title"]}'
                write_page(exercise_route, title, exercise_page(slug, chapter, record), subject=slug)
