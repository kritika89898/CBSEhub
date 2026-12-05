# CBSE Study Hub

A static Class 12 study library with Mathematics, Physics, and Chemistry chapter catalogs and a growing collection of complete worked exercises.

Run `python build.py` to regenerate the pages in `docs/`. Open `docs/index.html` through a static HTTP server so directory links and saved theme preferences work across pages.

GitHub Pages can serve `/docs` on the `main` branch. The public pages link to the official NCERT website and CBSE syllabi. Worked solutions and diagrams are original.

Each chapter in `content/class-12-*.json` lists its textbook exercise groups. A reviewed exercise lives in `content/solutions/<subject>/<chapter-number>/<exercise-id>.html`. Set its verified question count in the catalog before adding the fragment. The build checks that one page contains every answer in sequence and shows unpublished exercises as in preparation.

For Mathematics, use a single reading column and explain the rule or substitution before the relevant calculation. Place consecutive calculations inside a `math-steps` block, one child element per line. Use native MathML for structured expressions such as fractions, roots, limits, and matrices. Use a `math-comparison` block only for proofs where students benefit from seeing both sides, with a labeled heading and its own `math-steps` block in each column. Use `math-result` to highlight the final line.
