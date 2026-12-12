"""Generate the static Class 12 study library in docs/."""

from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent
SITE = ROOT / "docs"
CONTENT = ROOT / "content"
HEADER_SUBJECTS = ("mathematics", "physics", "chemistry")
DIRECTORY = json.loads((CONTENT / "class-12-subjects.json").read_text(encoding="utf-8"))
SUBJECT_INDEX = {subject["slug"]: subject for group in DIRECTORY for subject in group["subjects"]}
TEXTBOOK_LINK_SUBJECTS = {
    subject["slug"] for group in DIRECTORY if group["id"] in {"humanities", "languages"}
    for subject in group["subjects"]
}
LABELS = {slug: subject["name"] for slug, subject in SUBJECT_INDEX.items()}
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
        for slug in HEADER_SUBJECTS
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


def subject_group(group, catalog):
    rows = []
    for subject in group["subjects"]:
        slug = subject["slug"]
        material = "Syllabus and exam resources"
        if slug in catalog:
            chapters = catalog[slug]["chapters"]
            available = sum("solution" in record for chapter in chapters for record in chapter["exercises"])
            material = f'{len(chapters)} chapters · {available} worked exercise sets'
        rows.append(f'<tr><th scope="row"><a href="class-12/{slug}/">{escape(subject["name"])}</a></th>'
                    f'<td>{material}</td></tr>')
    group_id = group["id"]
    return f"""
      <section id="{group_id}" aria-labelledby="{group_id}-heading">
        <h2 id="{group_id}-heading">{escape(group["name"])}</h2>
        <table><thead><tr><th scope="col">Subject</th><th scope="col">Available materials</th></tr></thead>
        <tbody>{"".join(rows)}</tbody></table>
      </section>"""


def home(catalog):
    groups = "".join(subject_group(group, catalog) for group in DIRECTORY)
    shortcuts = "".join(f'<a href="#{group["id"]}">{escape(group["name"])}</a>' for group in DIRECTORY)
    return f"""
    <section class="intro home-intro">
      <p class="eyebrow">CBSE · Class 12</p>
      <h1>Class 12 study materials</h1>
      <p class="lead">Browse Class 12 subjects for CBSE syllabi, exam papers, and available chapter notes and solutions.</p>
      <nav class="resource-links" aria-label="Jump to subject group">{shortcuts}</nav>
    </section>
    <div class="directory">
      <div class="subject-groups">{groups}</div>
      <aside class="related" aria-labelledby="quick-title">
        <h2 id="quick-title">Quick links</h2>
        <ul><li><a href="{MATH_CHAPTER}">Relations and Functions</a></li>
          <li><a href="{PILOT}">Read Exercise 1.1 solutions</a></li>
          <li><a href="{PAPERS_ROUTE}">Worked board papers</a></li>
          <li><a href="https://cbseacademic.nic.in/SQP_CLASSXII_2026-27.html">Official CBSE sample papers</a></li></ul>
      </aside>
    </div>"""


def subject_chapter_table(chapters, *, book=None, heading_id="chapter-title"):
    rows = []
    for chapter in chapters:
        number = chapter.get("bookChapter", chapter["number"])
        chapter_title = f'<a href="{chapter["slug"]}/">{escape(chapter["title"])}</a>'
        exercises = chapter["exercises"]
        available = sum("solution" in record for record in exercises)
        progress = f'{available} of {len(exercises)} available' if available else "In preparation"
        if not exercises:
            progress = "—"
        notes = f'<a href="{chapter["slug"]}/notes/" aria-label="{escape(chapter["title"], quote=True)} revision notes">Notes</a>' if "notes" in chapter else "—"
        rows.append(f'<tr><td class="number">{number}</td><th scope="row">{chapter_title}</th>'
                    f'<td>{notes}</td><td>{progress}</td></tr>')
    return f"""
    <section aria-labelledby="{heading_id}"><h2 id="{heading_id}">{escape(book or "Chapter resources")}</h2>
      <table><thead><tr><th scope="col">No.</th><th scope="col">Chapter</th><th scope="col">Revision</th><th scope="col">Worked solutions</th></tr></thead>
      <tbody>{"".join(rows)}</tbody></table>
    </section>"""


def subject_page(slug, subject, papers):
    label = LABELS[slug]
    resources = SUBJECT_INDEX[slug]
    chapters = subject["chapters"]
    if any(chapter.get("book") for chapter in chapters):
        books = {}
        for chapter in chapters:
            books.setdefault(chapter.get("book"), []).append(chapter)
        tables = "".join(
            subject_chapter_table(items, book=book, heading_id=f"book-{index}")
            for index, (book, items) in enumerate(books.items(), 1)
        )
        tables = f'<div class="subject-groups">{tables}</div>'
    else:
        tables = subject_chapter_table(chapters)
    papers_url = (f"../past-papers/#{slug}" if slug in papers
                  else "https://www.cbse.gov.in/cbsenew/question-paper.html")
    scope = subject.get("chapterScope")
    scope_note = f'<p class="lead">{escape(scope)}</p>' if scope else ""
    return f"""
    {breadcrumbs([("Class 12", "../../"), (label, None)])}
    <section class="intro"><h1>Class 12 {label}</h1>
      <p class="lead">Browse chapter notes and worked exercises.</p>
      {scope_note}
      <div class="resource-links"><a href="{escape(resources['syllabus'], quote=True)}">Official CBSE syllabus</a>
        <a href="{escape(resources['samplePaper'], quote=True)}">Sample paper (PDF)</a>
        <a href="{escape(resources['sampleScheme'], quote=True)}">Sample marking scheme (PDF)</a>
        <a href="{papers_url}">Previous year papers</a></div>
    </section>
    {tables}"""


def chapter_subtitle(subject, chapter):
    number = chapter.get("bookChapter", chapter["number"])
    book = chapter.get("book")
    chapter_label = escape(chapter.get("chapterLabel", "Chapter"))
    return f"{chapter_label} {number} · {escape(book)}" if book else f"{chapter_label} {number} · Class 12 {LABELS[subject]}"


def resource_subject_page(subject):
    label = subject["name"]
    resources = (
        ("Syllabus", subject["syllabus"], "2026–27 curriculum (PDF)"),
        ("Sample question paper", subject["samplePaper"], "2026–27 sample paper (PDF)"),
        ("Sample-paper marking scheme", subject["sampleScheme"], "2026–27 marking scheme (PDF)"),
        ("Previous year papers", "https://www.cbse.gov.in/cbsenew/question-paper.html", "CBSE question paper archive"),
        ("Previous year marking schemes", "https://www.cbse.gov.in/cbsenew/marking-scheme.html", "CBSE marking scheme archive"),
    )
    rows = "".join(
        f'<tr><th scope="row">{name}</th><td><a href="{escape(url, quote=True)}">{link}</a></td></tr>'
        for name, url, link in resources
    )
    return f"""
    {breadcrumbs([("Class 12", "../../"), (label, None)])}
    <section class="intro"><h1>Class 12 {escape(label)}</h1></section>
    <section aria-labelledby="resources-title">
      <h2 id="resources-title">CBSE resources</h2>
      <table><thead><tr><th scope="col">Resource</th><th scope="col">Open</th></tr></thead>
      <tbody>{rows}</tbody></table>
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
        resource_label = escape(chapter.get("resourceLabel", "Official NCERT chapter PDF"))
        resources.append(f'<a href="{escape(textbook_url, quote=True)}">{resource_label}</a>')
    if "notes" in chapter:
        resources.append('<a href="notes/">Revision notes</a>')
    chapter_links = f'<div class="resource-links">{"".join(resources)}</div>' if resources else ""
    exercise_table = f"""
    <section aria-labelledby="exercises-title"><h2 id="exercises-title">Exercises</h2>
      <table><thead><tr><th scope="col">Exercise</th><th scope="col">Questions</th><th scope="col">Worked solutions</th></tr></thead>
      <tbody>{"".join(rows)}</tbody></table>
    </section>""" if rows else ""
    return f"""
    {breadcrumbs([("Class 12", "../../../"), (label, "../"), (title, None)])}
    <section class="intro"><h1>{escape(title)}</h1><p class="lead">{chapter_subtitle(subject, chapter)}</p>{chapter_links}</section>{exercise_table}{edition_note}"""


def notes_page(subject, chapter):
    label, title = LABELS[subject], chapter["title"]
    path = breadcrumbs([("Class 12", "../../../../"), (label, "../../"), (title, "../"), ("Revision notes", None)])
    notes = reading_material(subject, chapter["notes"])
    return f"""
    {path}
    <article class="worked math-worked notes">
      <div class="exercise-heading">
        <section class="intro">
          <h1>{escape(title)} revision notes</h1>
          <p class="lead">{chapter_subtitle(subject, chapter)}</p>
        </section>
        <button type="button" class="print-control" onclick="window.print()">Print / Save as PDF</button>
      </div>
      {notes}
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
    subjects = [slug for slug in SUBJECT_INDEX if slug in papers]
    subject_links = "".join(f'<a href="#{slug}">{LABELS[slug]}</a>' for slug in subjects)
    return f"""
    {breadcrumbs([("Class 12", "../../"), ("Previous year papers", None)])}
    <section class="intro">
      <h1>Class 12 previous year papers</h1>
      <p class="lead">Download CBSE papers and marking schemes for the main and supplementary exams. Match the paper code to its marking scheme.</p>
      <nav class="resource-links" aria-label="Jump to subject">{subject_links}</nav>
    </section>
    <div class="past-papers">{"".join(paper_table(slug, papers[slug]) for slug in subjects)}</div>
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


def reading_material(subject, fragment):
    return f'<div lang="hi">{fragment}</div>' if subject == "hindi-core" else fragment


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
    reading_class = "worked math-worked" if subject in {"mathematics", "applied-mathematics"} else "worked"
    question_source = "source material’s" if chapter.get("resourceLabel") else "textbook’s"
    reference_note = (
        "This original practice exercise accompanies the chapter."
        if record.get("originalPractice")
        else f"The solutions follow the {question_source} question numbering."
    )
    source_link = ""
    if chapter.get("textbookPdf") and (chapter.get("resourceLabel") or subject in TEXTBOOK_LINK_SUBJECTS):
        source_url = escape(chapter["textbookPdf"], quote=True)
        source_label = escape(chapter.get("resourceLabel", "Official NCERT chapter PDF"))
        source_link = f' <a href="{source_url}">{source_label}</a>'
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
        <p>{reference_note}{source_link}</p>
        {question_navigation(question_ids)}
        {reading_material(subject, record["solution"])}
        {edition_note}
        <p class="back-link"><a href="../">Back to {escape(chapter_title)}</a></p>
      </article>
    </div>"""


catalog = {}
for slug in SUBJECT_INDEX:
    subject_file = CONTENT / f"class-12-{slug}.json"
    if subject_file.is_file():
        catalog[slug] = json.loads(subject_file.read_text(encoding="utf-8"))
for slug, subject in catalog.items():
    chapter_slugs = set()
    for chapter in subject["chapters"]:
        route_slug = chapter.get("slug") or slugify(chapter["title"])
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", route_slug) or route_slug in chapter_slugs:
            raise ValueError(f"Invalid or duplicate chapter route in {slug}: {route_slug!r}")
        chapter_slugs.add(route_slug)
        chapter["slug"] = route_slug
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
for slug, subject in SUBJECT_INDEX.items():
    if slug not in catalog:
        write_page(f"class-12/{slug}/", f"Class 12 {subject['name']}", resource_subject_page(subject), subject=slug)
for slug, subject in catalog.items():
    route = f"class-12/{slug}/"
    write_page(route, f"Class 12 {LABELS[slug]}", subject_page(slug, subject, papers), subject=slug)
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
