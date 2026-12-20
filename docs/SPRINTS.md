# Sprints

The goal is a content site for learning beepslang. **Hugo** builds the pages and the **US Web Design System**
(USWDS) styles them. Docs-site ideas come from Hextra: the sidebar, the "on this page" list, search and dark mode.
Interactive parts are vanilla JavaScript web components. Python stays the single source of truth for the
language: it runs at build time, and in the browser through Pyodide on the playground page only.

## Rules for every sprint

- **The Python package owns the language.** The site never re-implements parsing or synthesis in JavaScript. It
  uses exported data, pre-rendered audio, or Pyodide.
- **Write examples in dictionary keys**, never in letters, so they survive recoining.
- **A bad example breaks the build.** Every sentence on the site passes `beepslang check`.
- **USWDS, but not a government site.** Use USWDS components, tokens and fonts. Never use the "An official
  website of the United States government" banner, the .gov identifier, seals, or anything else that suggests
  this is a federal site.
- **Supported browsers:** the last two versions of Chrome, Edge, Firefox and Safari, Firefox ESR, and iOS/iPadOS
  Safari 16.4 and later. Everything must work in Chromium, Firefox and WebKit under Playwright. Use small,
  feature-checked shims (see sprint 4) and no blanket polyfill bundles.
- **CI is strict.** Actions use readable tags locked in `actions.lock`. CI runs actionlint and zizmor in pedantic
  mode with no findings. Every run-time tool is pinned to an exact version. Installs use lock files only
  (`uv --locked`, `npm ci`), and pip-audit runs in CI. After changing a workflow, run `gh actions-lock` and
  `gh actions-lock --verify`.
- A sprint is done when its "Done when" list passes in CI. Not just locally.

---

## Sprint 1: Foundations and pronunciation

**Goal:** CI guards the language before any site work starts.

- [x] Mechanical pronunciation: `beepslang pronounce`, a respelling (`bai-chee`) and IPA (`/baɪ.tʃi/`).
      Long beeps are said as glides (ai, ei, au, oi), since English speakers can't hear vowel length, and a `say`
      tier in glosses. Respellings are tested never to collide.
- [x] Workflows: tests (Linux and Windows, Python 3.15 and 3.14), pip-audit, zizmor (pedantic), actionlint,
      lockfile verification, and Dependabot for Actions and uv.
- [ ] First green run on GitHub. Then make the checks required on `main`.

**Done when:** every workflow is green on GitHub, and `gh actions-lock --verify` passes.

## Sprint 2: Export for the site

**Goal:** one command produces everything Hugo needs.

- `beepslang export OUT/` writes:
  - `data/lexicon.json`: every word with its key, letters, digits, respelling, IPA, class, frame and meanings.
  - `data/phonology.json` and `data/pronunciation.json`.
  - `static/audio/words/KEY.EXT` for every word, plus `static/audio/beeps/` for the 24 beeps.
- **A sentence pipeline.** The exporter scans `content/**/*.md` for `gloss` shortcodes. It checks each sentence
  (the build fails with file and line if one is bad) and writes `data/sentences/HASH.json` (gloss rows,
  respelling, timing of each word in the audio) plus `static/audio/sentences/HASH.EXT`.
- **Audio format.** Measure WAV, and Opus and MP3 if a pinned converter is available, then pick the smallest one
  that plays in every supported browser. Record the decision in this file.
- Audio file names come from the content, so the browser can cache them indefinitely.

**Done when:** exporting twice gives byte-identical output, and an invalid example fails with its file and line.

## Sprint 3: Hugo and USWDS skeleton

**Goal:** an empty site that already looks right.

- `site/` holds the Hugo project, with no theme module and our own layouts.
- `site/package.json` and its lock pin `@uswds/uswds` 3.14.x, `sass-embedded` and `esbuild`. `npm ci` only.
  A theme file sets USWDS tokens (colours, Public Sans and Source Sans 3, spacing).
- **Layout:** a USWDS header with a site name and no government banner, a sidenav, the main column, an
  "on this page" list, and a footer.
- **Hextra-style touches:** dark mode (a USWDS token theme plus a toggle that remembers your choice), a sticky
  sidebar, previous/next links, and "edit this page on GitHub".
- `make site` runs the export, then `npm ci` and the Sass/JS build, then `hugo --minify`.
  `make serve` runs `hugo server` with assets rebuilt on change.

**Done when:** `make site` produces `public/`, the HTML is valid, and Playwright loads the home page in Chromium,
Firefox and WebKit.

## Sprint 4: Browser support and the JavaScript toolchain

**Goal:** the shims and tests every later component relies on.

- esbuild bundles ES modules targeting the browser list above. There is a `<script nomodule>` fallback message
  instead of old-browser bundles.
- `site/assets/js/compat.js` holds small, feature-checked shims:
  - `AudioContext` from `webkitAudioContext`.
  - Unlocking audio on the first tap or key (iOS and Safari autoplay rules).
  - The callback-style `decodeAudioData` fallback.
  - A `navigator.storage` and `localStorage` fallback for private browsing.
  - `requestIdleCallback`.
  - A clipboard API fallback.
- ESLint (flat config) and Prettier, with pinned versions, run in CI.
- Playwright runs Chromium, Firefox and WebKit in CI with `npm ci` and a pinned Playwright version. Browsers
  install from Playwright's own pinned download.
- A small web-component base class: attributes become properties, it renders in light DOM so USWDS styles apply,
  and every component works without JavaScript wherever it can (progressive enhancement).

**Done when:** a sample component passes the same Playwright test in all three engines, and CI fails on a lint
error.

## Sprint 5: Dictionary

**Goal:** every word has a page.

- A Hugo content adapter (`_content.gotmpl`) makes one page per word from `lexicon.json`: letters, digits,
  respelling, IPA, play button, class, frame, meanings and the corpus examples that use it.
- Browse by domain (machine, mind, logic, ...) and by class. A sortable USWDS table lists every word.
- A `<beep-play>` component plays word audio (falling back to a plain link without JavaScript).
- A `<beep-script>` toggle switches letters and digits on every page, and remembers the choice.

**Done when:** every word page builds, and every play button works in all three engines.

## Sprint 6: Glosses and sentence playback

**Goal:** the example format every lesson will use.

- A `{{< gloss keys="..." en="..." >}}` shortcode renders the tiers from `data/sentences`. The default tiers are
  letters, say, gloss and free translation. A tier picker can add digits, class and meaning.
- The gloss is responsive: words wrap together with their tiers on narrow screens and keep their alignment.
- `<beep-sentence>` plays the sentence and highlights each word as it sounds, using the exported timing. It also
  has a slow version (the `teacher` voice).
- A `{{< beeps >}}` shortcode for inline words in running text.

**Done when:** the corpus renders as a gallery page, and the word highlighting stays in sync in all three engines.

## Sprint 7: Sound lab

**Goal:** people can hear the system, and tell us what they can't hear.

- An interactive 6 x 4 chart of the 24 beeps (manner by contour). Click to hear any beep, in any voice.
- **A visual script:** each beep drawn as a small contour glyph (a line that is flat, rises, falls or warbles;
  thin, thick or dotted for the timbre; short or long). Every audio element also gets a visual form, for deaf and
  hard-of-hearing readers.
- A `<beep-quiz>` component ports the CLI's same-or-different quiz. It keeps results in the browser, shows your
  confusion pairs, and can download them as JSON in the same format as `quiz_results.jsonl`.
- `beepslang quiz-report FILES...` combines quiz results from many people into suggested `[distance]` weights for
  `phonology.toml`.

**Done when:** a quiz session's JSON loads into `quiz-report`, and the visual script has a test that it can be
told apart (no two glyphs identical).

## Sprint 8: Lessons 1 to 4

**Goal:** a beginner can say simple things.

1. **Sounds and scripts:** the 24 beeps, letters, digits and pronunciation. Word shapes: why grammar words
   never look like content words.
2. **Doing things:** AGT, UND and the verb at the end. "The robot deleted the file."
3. **Making things happen:** states, and adding AGT to cause them. "The door opened" and "the robot opened it."
4. **Asking and refusing:** Q, NOT, WHAT, WHO and DO. Yes and no.

Each lesson has a vocabulary list (linked to the dictionary), examples, and a self-check exercise.

**Done when:** each lesson has at least 10 checked examples and an exercise. Exercise answers are written in keys
and checked at build time.

## Sprint 9: Lessons 5 to 8

5. **Describing:** clause REL noun, GEN, compounds, and comparison with THAN and MORE.
6. **Numbers and math:** digits, the reverse-Polish operators, ORD and quantities.
7. **Logic:** IF, IFF, ALL, SOME, XOR and scope of NOT. Variables X, Y and N.
8. **Knowing:** the evidence words MEASURED, COMPUTED, TOLD, TRAINED and GUESS, and linking clauses with
   BECAUSE and THEN.

**Done when:** the same standard as sprint 8 is met. The relex score of the lesson examples is reported on the
lesson index page.

## Sprint 10: Playground

**Goal:** type anything and see what the language makes of it.

- A page loads Pyodide in a Web Worker, plus the beepslang wheel built by CI. The page caches both, and pins and
  self-hosts the Pyodide version (no third-party CDN at run time).
- Its tools: check (with readings and the tree), gloss, play, convert scripts, pronounce, and lorem with a seed.
- It shows a loading indicator, and before loading it tells people about the roughly 10 MB download.
- Shareable links: the text is in the URL fragment, so it never reaches a server.

**Done when:** the playground works in all three engines, and its results match the CLI for the whole corpus.

## Sprint 11: Practice

**Goal:** reasons to come back.

- Flashcards with spaced repetition. Three directions: beeps to meaning, meaning to letters, and audio only.
  Progress stays in the browser. It can be exported and imported as JSON.
- Dictation: hear a sentence (lorem or corpus) and type it. Mistakes are scored by sound distance, using the
  same costs as the spell checker, exported as JSON.
- Sentence builder: arrange word tiles into a grammatical sentence. The tiles are prechecked at build time; no
  Pyodide needed.

**Done when:** practice works offline once the page has loaded, and progress survives a reload in all three
engines.

## Sprint 12: Reference

**Goal:** the complete, citable description of the language.

- A grammar reference generated from `grammar.lark`: one section per rule, with railroad diagrams made at build
  time, and examples from the corpus.
- Generated tables: function words by class, verb frames, and the phonology with its distance weights.
- **Design notes:** why it is analytic, verb-final and toneless, the 750-word cap, and how coining and rerolls
  work.
- A relex report page: the scores and the comparison languages, plus how to read them.
- A changelog of language changes (words added, rerolled or retired), taken from `coinlog.txt` and git.

**Done when:** every grammar rule and every function word appears in the reference, enforced by a test.

## Sprint 13: Accessibility and quality

**Goal:** USWDS-level accessibility, checked by machines and by hand.

- axe through Playwright on every page template, with zero violations allowed.
- Keyboard-only paths through the quiz, flashcards and playground, with visible focus and skip links.
- Respect `prefers-reduced-motion` and `prefers-color-scheme`. Every sound has a visual equivalent (sprint 7) and
  a text one.
- Performance budgets: limits per page for HTML, CSS and JS, and Lighthouse CI with pinned versions.
- A link checker (lychee, pinned) runs on the built site, and HTML validation runs too.
- Manual passes with NVDA on Firefox and VoiceOver on Safari. Record the findings in `docs/a11y.md`.

**Done when:** all checks are in CI and green, and the manual pass findings are fixed or ticketed.

## Sprint 14: Reading and the LLM experiment

**Goal:** real text, and an answer to "can LLMs handle it?".

- A reader with short graded texts (robot dialogues, logs, a support chat, a proof). Every sentence is checked,
  and each has a toggle for interlinear or plain view.
- An LLM experiment as a local script, not in CI. Give a model the reference and dictionary, then measure:
  - translation into beepslang (the parser checks grammar, and a human scores meaning);
  - translation out of beepslang;
  - question answering.

  It is pinned to model IDs and dates, and the results are committed as JSON. It never runs automatically and
  never needs a key in CI.
- A results page with the method and its limits.

**Done when:** at least 20 texts are published, and one recorded experiment run with its write-up exists.

## Sprint 15: Launch

**Goal:** public, maintainable, and versioned.

- A Pages workflow: build in an unprivileged job, then deploy in a separate job with `pages: write` and
  `id-token: write` only, and the `github-pages` environment. It is added to the lock, with zizmor clean.
- SEO basics: titles and descriptions, a sitemap, OpenGraph images generated at build time, a 404 page, and
  `robots.txt`.
- **Language versioning:** tag a "lexicon 1.0" freeze. After it, rerolls need a changelog entry, and old forms
  stay listed in the dictionary as "formerly".
- A contributor guide: how to propose a word, write a lesson and run the site locally.
- A final check that nothing implies a government site, and that the README and license are complete.

**Done when:** the site is live on GitHub Pages from a green `main` and tagged `v1.0`. Pages deployment and
publication happen only when the owner says so.
