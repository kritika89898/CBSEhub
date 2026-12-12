# CBSE Study Hub

A static Class 12 subject directory with official CBSE resources. Mathematics, Physics, Chemistry, Biology, Computer Science, Informatics Practices, Applied Mathematics, Accountancy, Business Studies, Economics, English Core, and Hindi Core have chapter notes and worked exercises. The past-paper archive includes worked Mathematics, Physics, and Chemistry papers.

Run `python build.py` to regenerate the pages in `docs/`. Open `docs/index.html` through a static HTTP server so directory links and saved theme preferences work across pages.

GitHub Pages serves `/docs` on the `main` branch. Each chapter page links to its official NCERT chapter or CBSE study material. Worked solutions and diagrams are original.

Each chapter in `content/class-12-*.json` lists its textbook exercise groups. A reviewed exercise lives in `content/solutions/<subject>/<chapter-number>/<exercise-id>.html`. Set its verified question count in the catalog before adding the fragment. The build checks that one page contains every answer in sequence and shows unpublished exercises as in preparation.

Add subjects and their official syllabus, sample paper and marking scheme links in `content/class-12-subjects.json`. Add a matching chapter catalog to publish chapter pages for a subject. A chapter may use `book` and `bookChapter` to group chapters by book and show the numbering printed in it.

Chapter notes live in `content/notes/<subject>/<chapter-number>.html`. The paper archive reads `content/class-12-past-papers.json`. A worked paper uses a numbered HTML fragment in `content/paper-solutions/<subject>/<year>-<paper-code>.html`, with slashes in the paper code replaced by hyphens.

For Mathematics, use a single reading column and explain the rule or substitution before the relevant calculation. Place consecutive calculations inside a `math-steps` block, one child element per line. Use native MathML for structured expressions such as fractions, roots, limits, and matrices. Use a `math-comparison` block only for proofs where students benefit from seeing both sides, with a labeled heading and its own `math-steps` block in each column. Use `math-result` to highlight the final line.
