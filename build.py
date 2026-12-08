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
PAPERS_ROUTE = "class-12/past-papers/"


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
    record["solution"] = read_numbered_answers(source, record.get("questionCount"))


def read_numbered_answers(source, count):
    solution = source.read_text(encoding="utf-8-sig")
    sections = AnswerSections()
    sections.feed(solution)
    if not count or sections.ids != [f"q{number}" for number in range(1, count + 1)]:
        raise ValueError(f"Question coverage does not match catalog: {source}")
    return solution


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
      <p class="lead">Find chapter notes, NCERT exercise solutions, and previous year papers for Mathematics, Physics, and Chemistry.</p>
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
          <li><a href="{PAPERS_ROUTE}">Previous year papers and marking schemes</a></li></ul>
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
        notes = f'<a href="{chapter["slug"]}/notes/" aria-label="{escape(chapter["title"], quote=True)} revision notes">Notes</a>' if "notes" in chapter else "—"
        rows.append(f'<tr><td class="number">{number}</td><th scope="row">{chapter_title}</th>'
                    f'<td>{notes}</td><td>{progress}</td></tr>')
    return f"""
    {breadcrumbs([("Class 12", "../../"), (label, None)])}
    <section class="intro"><h1>Class 12 {label}</h1>
      <p class="lead">Browse chapter notes and worked exercises.</p>
      <div class="resource-links"><a href="{escape(subject['syllabusSource'], quote=True)}">Official CBSE syllabus</a>
        <a href="../past-papers/#{slug}">Previous year papers</a></div>
    </section>
    <section aria-labelledby="chapter-title"><h2 id="chapter-title">Chapter resources</h2>
      <table><thead><tr><th scope="col">No.</th><th scope="col">Chapter</th><th scope="col">Revision</th><th scope="col">Worked solutions</th></tr></thead>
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
    resources = []
    if textbook_url:
        resources.append(f'<a href="{escape(textbook_url, quote=True)}">Official NCERT chapter PDF</a>')
    if "notes" in chapter:
        resources.append('<a href="notes/">Revision notes</a>')
    chapter_links = f'<div class="resource-links">{"".join(resources)}</div>' if resources else ""
    return f"""
    {breadcrumbs([("Class 12", "../../../"), (label, "../"), (title, None)])}
    <section class="intro"><h1>{escape(title)}</h1><p class="lead">Chapter {chapter["number"]} · Class 12 {label}</p>{chapter_links}</section>
    <section aria-labelledby="exercises-title"><h2 id="exercises-title">Exercises</h2>
      <table><thead><tr><th scope="col">Exercise</th><th scope="col">Questions</th><th scope="col">Worked solutions</th></tr></thead>
      <tbody>{"".join(rows)}</tbody></table>
    </section>{edition_note}"""


def notes_page(subject, chapter):
    label, title = LABELS[subject], chapter["title"]
    path = breadcrumbs([("Class 12", "../../../../"), (label, "../../"), (title, "../"), ("Revision notes", None)])
    return f"""
    {path}
    <article class="worked math-worked notes">
      <div class="exercise-heading">
        <section class="intro">
          <h1>{escape(title)} revision notes</h1>
          <p class="lead">Chapter {chapter["number"]} · Class 12 {label}</p>
        </section>
        <button type="button" class="print-control" onclick="window.print()">Print / Save as PDF</button>
      </div>
      {chapter["notes"]}
      <p class="back-link"><a href="../">See textbook and exercise solutions</a></p>
    </article>"""


def paper_table(subject, records):
    label = LABELS[subject]
    rows = []
    for record in records:
        year = str(record["year"])
        exam = {"main": "Main", "supplementary": "Supplementary"}[record["exam"]]
        description = f"{label}, {year} {exam.lower()}"
        paper = escape(record["paper"], quote=True)
        scheme = record.get("markingScheme")
        link = (f'<a href="{escape(scheme, quote=True)}" aria-label="Marking scheme for {description} (ZIP)">Scheme (ZIP)</a>'
                if scheme else "Unlisted by CBSE")
        worked = record.get("worked")
        solution_link = ""
        if worked and "solution" in worked:
            route = paper_solution_slug(record)
            code = escape(worked["code"])
            solution_link = f'<br><a href="{subject}/{route}/" aria-label="Worked set {code} for {description}">Worked set {code}</a>'
        rows.append(
            f'<tr><th scope="row">{year} {exam}</th>'
            f'<td><a href="{paper}" aria-label="Question papers for {description} (ZIP)">Papers (ZIP)</a>{solution_link}</td>'
            f'<td>{link}</td></tr>'
        )
    return f"""
    <section id="{subject}" aria-labelledby="{subject}-heading">
      <h2 id="{subject}-heading">{label}</h2>
      <table><thead><tr><th scope="col">Exam</th><th scope="col">Question papers</th><th scope="col">Marking schemes</th></tr></thead>
      <tbody>{"".join(rows)}</tbody></table>
    </section>"""


def past_papers_page(papers):
    subject_links = "".join(f'<a href="#{slug}">{LABELS[slug]}</a>' for slug in SUBJECTS)
    return f"""
    {breadcrumbs([("Class 12", "../../"), ("Previous year papers", None)])}
    <section class="intro">
      <h1>Class 12 previous year papers</h1>
      <p class="lead">Download CBSE papers and marking schemes for the main and supplementary exams. Match the paper code to its marking scheme.</p>
      <nav class="resource-links" aria-label="Jump to subject">{subject_links}</nav>
    </section>
    <div class="past-papers">{"".join(paper_table(slug, papers[slug]) for slug in SUBJECTS)}</div>
    <nav class="resource-links" aria-label="CBSE archives">
      <a href="https://www.cbse.gov.in/cbsenew/question-paper.html">CBSE question paper archive</a>
      <a href="https://www.cbse.gov.in/cbsenew/marking-scheme.html">CBSE marking scheme archive</a>
    </nav>"""


def paper_solution_slug(record):
    return f'{record["year"]}-{record["worked"]["code"].replace("/", "-")}'


def question_navigation(question_ids):
    links = "".join(f'<a href="#q{n}" aria-label="Question {escape(identifier)}">{escape(identifier)}</a>'
                    for n, identifier in enumerate(question_ids, 1))
    return f'<nav class="question-nav" aria-label="Jump to question"><strong>Jump to question</strong><div>{links}</div></nav>'


def paper_solution_page(subject, record):
    label = LABELS[subject]
    worked = record["worked"]
    count = worked["questionCount"]
    code = escape(worked["code"])
    title = f'{record["year"]} {label} board paper'
    path = breadcrumbs([("Class 12", "../../../../"), ("Previous year papers", "../../"), (f"{label} {code}", None)])
    resources = (
        ("Question paper for this set (PDF)", worked.get("questionPdf")),
        ("Marking scheme for this set (PDF)", worked.get("markingPdf")),
        ("All official papers (ZIP)", record["paper"]),
        ("All official marking schemes (ZIP)", record.get("markingScheme")),
    )
    links = "".join(
        f'<a href="{escape(url, quote=True)}">{label}</a>'
        for label, url in resources if url
    )
    return f"""
    {path}
    <article class="worked math-worked">
      <div class="exercise-heading">
        <section class="intro">
          <h1>{title} worked solutions</h1>
          <p class="lead">Class 12 · Set {code} · {count} questions</p>
        </section>
        <button type="button" class="print-control" onclick="window.print()">Print / Save as PDF</button>
      </div>
      <nav class="resource-links" aria-label="Paper and marking scheme downloads">{links}</nav>
      {question_navigation(map(str, range(1, count + 1)))}
      {worked["solution"]}
      <p class="back-link"><a href="../../#{subject}">Back to {label} past papers</a></p>
    </article>"""


def exercise_page(subject, chapter, record):
    label, chapter_title, title = LABELS[subject], chapter["title"], record["title"]
    path = breadcrumbs([("Class 12", "../../../../"), (label, "../../"),
                        (chapter_title, "../"), (title, None)])
    count = record["questionCount"]
    question_ids = record.get("questionIds") or [str(number) for number in range(1, count + 1)]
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
        {question_navigation(question_ids)}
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
        notes_file = CONTENT / "notes" / slug / f'{chapter["number"]}.html'
        if notes_file.is_file():
            chapter["notes"] = notes_file.read_text(encoding="utf-8-sig")
        for record in chapter["exercises"]:
            attach_solution(slug, chapter, record)

write_page("", "Class 12 study materials", home(catalog))
papers = json.loads((CONTENT / "class-12-past-papers.json").read_text(encoding="utf-8"))
for slug, records in papers.items():
    for record in records:
        worked = record.get("worked")
        if not worked:
            continue
        paper_slug = paper_solution_slug(record)
        source = CONTENT / "paper-solutions" / slug / f"{paper_slug}.html"
        if source.is_file():
            worked["solution"] = read_numbered_answers(source, worked["questionCount"])
            title = f'{LABELS[slug]} · {record["year"]} · {worked["code"]}'
            write_page(f"{PAPERS_ROUTE}{slug}/{paper_slug}/", title, paper_solution_page(slug, record), subject=slug)
write_page(PAPERS_ROUTE, "Class 12 previous year papers", past_papers_page(papers))
for slug, subject in catalog.items():
    route = f"class-12/{slug}/"
    write_page(route, f"Class 12 {LABELS[slug]}", subject_page(slug, subject), subject=slug)
    for chapter in subject["chapters"]:
        chapter_route = f'{route}{chapter["slug"]}/'
        write_page(chapter_route, chapter["title"], chapter_page(slug, chapter), subject=slug)
        if "notes" in chapter:
            write_page(chapter_route + "notes/", f'{chapter["title"]} revision notes', notes_page(slug, chapter), subject=slug)
        for record in chapter["exercises"]:
            if "solution" in record:
                exercise_route = chapter_route + exercise_slug(record["id"]) + "/"
                title = f'{chapter["title"]} · {record["title"]}'
                write_page(exercise_route, title, exercise_page(slug, chapter, record), subject=slug)
