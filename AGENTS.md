# AGENTS.md — Spoken Palestinian Arabic Verbs (`Verbs/`)

This file is the authoritative project guide for AI coding agents working on this repository. Read it before making changes so every session preserves the project's linguistic rules, UI preferences, data integrity invariants, and build/test workflow.

---

## 1. Project Overview

- **What it is:** A zero-dependency, statically generated RTL Hebrew grammar guide and interactive verb dictionary for **Spoken Palestinian Arabic**, covering **1,411 unique 3ms verbs** across triliteral Forms 1–10 and quadriliteral Forms Q1, Q2, and Q4.
- **Repository:** `https://github.com/aviRon012/palestinian-arabic-verbs` (public, branch `main`, SSH remote `origin`).
- **Live site:** `https://aviron012.github.io/palestinian-arabic-verbs/` (auto-built and deployed by `.github/workflows/pages.yml` on every push to `main`).
- **License:** Dual-licensed in `LICENSE` — MIT for software/code (`scripts/`, `assets/`, `tests/`, `.github/`) and CC BY-SA 4.0 for curated linguistic datasets & guides (`data/`, `content/`, `docs/`).

---

## 2. Hard Guardrails & Environment Rules

1. **Stay strictly inside `Verbs/`:** Never read, depend on, or modify any files outside `Verbs/` (this repository is 100% self-contained).
2. **Zero third-party copyrighted prose:** Never commit raw scraped third-party dictionary snapshots, external URLs (`madrasafree`), or unused legacy prose fields (`definition`, `usage`, `phrases`, `note`, `url`, `urls`, `source_ids`) into `data/`. Enforced automatically by `test_zero_legacy_third_party_prose_in_public_datasets`.
3. **Never commit generated outputs (`site/` or `data/enriched_verbs.json`):** Both are gitignored and rebuilt fresh by GitHub Actions on push to `main`.
4. **Python standard library only:** All scripts and tests require only Python 3.10+ (zero `pip` or Node runtime dependencies).
5. **Windows PowerShell 5.1:** Do not use `&&`/`||` chaining in PowerShell 5.1 (use `;` and check `$LASTEXITCODE`). For non-trivial Python one-offs, write a `.py` file rather than fighting inline shell quoting.

---

## 3. Repository Layout & Build Pipeline

```text
Verbs/
├── .github/workflows/pages.yml        # CI: PR + main test/build (enrich -> build -> unittest) + Pages deploy on main
├── assets/
│   ├── style.css                      # RTL theme system (6 themes), responsive tables, slot chips
│   ├── app.js                         # Instant ARIA search, URL-synced filters, toggles, persistence
│   ├── favicon.svg                    # Brand icon (ف)
│   └── og-card.png                    # 1200x630 Open Graph social preview card
├── content/
│   ├── about.md                       # About page (purpose, usage, AI disclaimer, credits, issue guide)
│   └── guides/01-intro.md .. 08-aspect-and-auxiliaries.md
├── data/
│   ├── all_verbs.{json,csv}           # 1,411 canonical 3ms lemmas (clean factual schema)
│   ├── form1_verbs.{json,csv}         # 516 Form 1 canonical lemmas
│   ├── enriched_verbs.json            # Generated precomputed dataset (gitignored; auto-rebuilt if stale)
│   └── source/
│       ├── curated_glosses.json       # 1,411 concise 3ms past-tense Hebrew headline glosses
│       ├── curated_senses.json        # 1,411 verbs: senses, Option-B patterns, examples, notes
│       ├── curated_derivations.json   # Verbal nouns (masdar) & categorized derived words
│       ├── curated_variants.json      # Structured spoken pronunciation/spelling/conjugation variants
│       ├── curated_relations.json     # 100% symmetric spoken Palestinian syn/ant graph
│       └── verb_frequencies.json      # Conjugated-form Shami + CAMeL Lab frequency rankings
├── docs/                              # ARCHITECTURE.md, LINGUISTIC_CONVENTIONS.md, CONTRIBUTING.md
├── scripts/
│   ├── conjugate.py                   # Rule-based 10-pronoun conjugation & transliteration engine
│   ├── derivations.py                 # Derivation categories & lookup engine
│   ├── enrich_verbs.py                # Combines all_verbs + source overlays -> enriched_verbs.json
│   └── build_site.py                  # Static generator -> site/ (1,436 HTML pages + sitemap + search)
└── tests/
    ├── test_conjugate.py              # 25 tests: paradigm models, edge cases, passive eligibility & sanity
    ├── test_senses.py                 # 10 tests: senses, slots, glosses, derivations, frequencies, variants & relations
    └── test_site.py                   # 9 tests: page count, links/anchors, SEO/JSON-LD/sitemap, a11y, CSS themes, sync & zero leaks
```

### Build & Test Commands

Run from `Verbs/`:

```powershell
# Recomputes data/enriched_verbs.json explicitly (also auto-triggered by build_site.py when source inputs change):
python scripts/enrich_verbs.py

# Always run after any data, script, guide, CSS, or JS edit:
python scripts/build_site.py

# Full verification suite (44 tests — must be 100% green before committing/pushing):
python -m unittest discover -s tests -v
```

- `build_site.py` automatically runs `enrich_verbs.py` whenever `data/enriched_verbs.json` is missing or older than any source input (`data/all_verbs.json`, `data/source/*.json`, `scripts/conjugate.py`, `scripts/derivations.py`, `scripts/enrich_verbs.py`).
- Editing only `assets/*`, `content/*`, or `scripts/build_site.py` reuses the existing `data/enriched_verbs.json`.
- Total generated HTML pages in `site/`: **1,436** (`1` home + `1` about + `1` 404 + `8` guides + `13` Binyan pages + `1` master verb index + `1,411` verb pages), plus `sitemap.xml`, `robots.txt`, `.nojekyll`, and `assets/search-data.js` (`1,433` search entries).

---

## 4. Linguistic, Grammatical & Data Conventions

### Dialect & Taxonomy
- **Target dialect:** Spoken Palestinian Arabic (urban/central default), documenting common rural/Galilean/Levantine pronunciation or conjugation variants in `curated_variants.json`.
- **13 Binyanim:** Triliteral `1`–`10` plus separate quadriliteral Binyanim `11` (`מרובע 1`, `q1.html`), `12` (`מרובע 2`, `q2.html`), and `14` (`מרובע 4`, `q4.html`, e.g., `اِطْمَأَنّ`).
- **Form 1 patterns (`משקלים`):** 18 concrete model-verb labels (`שִרִבּ / בִּשְרַבּ`, `דַרַס / בִּדְרֻס`, `רַאח / בִּרוּח`, etc.). Never display raw abstract `פעל` labels in the UI.
- **Root shapes (`גזרות`):** Simplified into 4 user-facing categories: `שלמים`, `חולים`, `כפולים`, `חריג`. Never expose raw internal tags (`ע"ו/ע"י`, `ל"י/ל"א`, `פ"ו`, `פ"א`) or register (`משלב`) / booklet tags in the UI.

### Conjugation & Participles (`scripts/conjugate.py`)
- **10 pronouns:** `أنا`, `إنتَ`, `إنتِ`, `هو`, `هي`, `إحنا`, `إنتو`, `إنتن`, `هم`, `هن` across `past`, `neg_past` (`مَـ...ـش`), `present` (`بِـ`), `neg_present`, and `subjunctive` (`رَح / بِدّي +`).
- **4-form imperative & neg_imperative:** `إنتَ`, `إنتِ`, `إنتو`, `إنتن`.
- **4-form participles:** `ms`, `fs`, `pl`, `fp` for active participle (`בינוני פועל`), Form 1 feeling adjective (`فَعْلان`) where applicable, and passive participle (`בינוני פעול`) where semantically valid (eligibility lives in `PASSIVE_EXCLUDE_F1`–`PASSIVE_EXCLUDE_F4` and `PASSIVE_ALLOW_F5_F6` / `PASSIVE_ALLOW_F8` / `PASSIVE_ALLOW_F10` in `scripts/conjugate.py`). Rendered in transposed layout (rows = gender/number, columns = participle types).

### Hebrew Transliteration Safety (Strictly Tested!)
1. **Zero Arabic combining marks (`U+064B–U+065F`, especially shadda `U+0651`) on Hebrew letters** — breaks mobile fonts with tofu boxes. Always run `conj.clean_hebrew_tr(...)`.
2. **Hebrew niqqud ALWAYS comes BEFORE geresh:** write `חַ׳`, `גַ׳`, `צַ׳`, `עַ׳`, `דַ׳`, `תַ׳`, `טַ׳` — **NEVER** `ח׳ַ` (regex `׳[\u0591-\u05C7]` fails tests).
3. **Word-final `ض` → `ץ׳`** (e.g., `רַפַץ׳`).
4. **Proper punctuation:** Use Hebrew geresh `׳` (`U+05F3`), never ASCII `'`. Use Hebrew maqaf `־` (`U+05BE`) in transliteration and glosses, never Arabic tatweel `ـ` (`U+0640`).
5. **Preserving maqaf when stripping niqqud:** Always use `[\u0591-\u05BD\u05BF-\u05C7]` — **NOT** `[\u0591-\u05C7]`, because `U+05BE` (maqaf `־`) falls inside `0591..05C7`!

### Curated Overlays (`data/source/`)
- **`curated_glosses.json` (100% coverage):** Concise 3ms masculine past-tense Hebrew headline glosses (`הוּא עבר`), 1–3 meanings ordered by spoken frequency, <=30 chars, unvocalized modern Hebrew, proper trailing maqaf (`הפך ל־`, `התברר כ־`), zero parentheses/slashes/`?`/`!`/`...`.
- **`curated_senses.json` (100% coverage):**
  - Uncapped senses ordered **frequency-first** (do not force literal first if a figurative/idiomatic sense is more common).
  - Categories: `literal`, `figurative`, `prepositional`, `functional`, `idiomatic`.
  - **Option B pattern placeholders:** All `[...]` slots in BOTH `pattern_ar` and `pattern_tr` use clean unvocalized Hebrew (e.g., `جاب [משהו / מישהו] (لَـ[מישהו])`), rendered by `build_site.py` as `<span class="pattern-slot">...</span>` chips. Enforced invariants: 100% bracket parity between `pattern_ar` and `pattern_tr`, zero Arabic chars inside `[...]`, zero Arabic chars in `pattern_tr`, zero unbracketed Hebrew in `pattern_ar`, zero bare `...` outside brackets.
- **`curated_derivations.json`:** Verbal noun (`masdar`) + 7 semantic categories (`place_time`, `instrument`, `elative`, `intensive`, `stative_adj`, `instance`, `manner`). Never duplicate active/passive participles already in the participle table; every entry must be actively used in Palestinian/Levantine Arabic and semantically tied to the verb.
- **`curated_variants.json`:** Structured `{ar, tr, note}` entries for genuine spoken Palestinian pronunciation/spelling/conjugation variants.
- **`curated_relations.json`:** Must remain **100% symmetric** (`B ∈ syn(A) ⇔ A ∈ syn(B)` and `B ∈ ant(A) ⇔ A ∈ ant(B)`), with zero self-loops and zero syn/ant overlap. Rendered with synonyms first, then antonyms, sorted by `freq_rank`.
- **URL Slugs:** Clean phonetic ASCII `past-present` with doubled consonants on shadda (`shirib-bishrab`, `khallas-bikhallis`, `dar-bidur` vs `dar-bidir`). Most frequent verb wins the bare slug on rare emphatic collisions (`-2` suffix for runner-up).

---

## 5. UI, UX & Accessibility Preferences

- **Home page & Sidebar Navigation:** Primary CTA is `התחילו במדריך הדקדוק` (highlighted), secondary CTA is `למילון הפעלים המלא`. Sidebar order follows the natural learning journey (`דף הבית` → 8 guides → 10 triliteral Binyanim → 3 quadriliteral Binyanim → `מילון הפעלים המלא` → `אודות האתר`), and every non-verb page's `<nav class="pager">` is generated from that exact spine so prev/next navigation is 100% symmetric with outward RTL arrows (`→ הקודם` / `הבא ←`).
- **Verb lists (`verbs/index.html`, `binyan/*.html`):**
  - Sorted globally by spoken corpus frequency (`freq_rank`).
  - Pre-rendered directly into static HTML inside `<tbody id="vt-rows">` for SEO crawlability and zero-CLS initial load, then hydrated in place by `app.js` using `window.PAGE_VERBS`.
  - Column order (RTL): **`#`** → **`ערבית`** (vocalized 3ms past from `conjugation.past.3ms.ar`, linked to verb page, stacked toggleable `.tr`) → **`עברית`** → **`תגיות`**.
  - Compact `<select>` dropdown filters with live cross-filtered counts and URL query synchronization (`?q=&binyan=&gzara=&pat=`). Form 1 pattern dropdown auto-hides for non-Form-1 Binyanim.
  - Keep `overflow-anchor: none; min-height: 55vh;` on `#verb-table-app` so live filtering never jumps scroll position.
- **Verb pages (`verbs/<slug>.html`):**
  - Collapsible `<details class="verb-sec" data-sec="...">` persisted per-section in `localStorage` (`verbs-docs-secs`), plus `הרחב הכל / צמצם הכל` button.
  - Combined **`נטיות, ציווי ובינוני (10 גופים)`** (`data-sec="conjugation"`) is **open by default**; all other sections (`senses`, `derivations`, `siblings`, `syn_ant`) are **collapsed by default**.
  - **Do not** add a "more verbs in the same pattern" section (intentionally removed).
  - Verb page prev/next pagers step sequentially through the unified frequency-ranked dictionary (`#1`–`#1411`) regardless of Binyan.
  - Keep the uniform GitHub issue report link (`.page-report`) in `.site-footer` on every page across the site.
- **Transliteration toggle:** Global `תעתיק: מוצג / מוסתר` controls `body.hide-tr` and hides/shows `.tr` everywhere (conjugations, verb lists, search dropdown subtitles/hints, examples, cards, variants, and guides via `{{tr:...}}` Markdown syntax).
- **Search (`#global-search` & `#vt-q`):** Both share the linguistic search engine in `assets/app.js` backed by `site/assets/search-data.js` (per-field relevance ranking, loose `ى`/`ا` and Hebrew *ktiv male*/*haser*, separated roots with Hebrew `שורש:` label—never Arabic `ش:`, Hebrew infinitives, spoken Arabic conjugation reverse-lookup, present transliteration, active participles, variants, secondary sense glosses, Latin slugs, multi-token AND search, edit-distance-1 fallback, `<mark class="sr-hl">` highlighting, recent items, `Ctrl+K`/`/` shortcuts, custom `#search-clear`, and `#search-status` live region).
- **Themes & Accessibility:**
  - 6 themes via `#theme-select`: `light`, `dark`, `sepia`, `nord`, `hc-light` (WCAG AAA), `hc-dark` (WCAG AAA), with automatic `prefers-contrast: more` detection and zero-FOUC inline `<head>` script.
  - Font-size cycler (`#font-toggle`: `normal` / `lg` 114% / `xl` 128% scaling `--ar-scale` too), `.skip-link` to `#main-content`, `scope="col"` / `<th scope="row">` on tables, full ARIA combobox on `#global-search`, `aria-hidden="true"` on decorative separators, and `@media (prefers-reduced-motion: reduce)`.
  - **Scroll-bug warning:** Never put `scroll-padding-top` on `html`! Chromium/Edge scrolls the page up on every keystroke in the sticky header search bar if `html` has `scroll-padding-top`. Keep `scroll-margin-top` scoped strictly to `h2[id], h3[id]`.
- **Static asset cache busting:** `build_site.py` appends `?v=<sha256[:8]>` to `style.css`, `app.js`, and `search-data.js`.
- **SEO & 404:** Maintain `meta description` (with Hebrew transliteration on verb pages), `canonical`, Open Graph (`assets/og-card.png`), JSON-LD structured data (`WebSite`+`SearchAction`, `Article`/`AboutPage`, `CollectionPage`, `DefinedTermSet`/`DefinedTerm`, `BreadcrumbList`), `sitemap.xml` (with ISO `<lastmod>` dates), `robots.txt`, the `GOOGLE_SITE_VERIFICATION` meta tag (do not remove), and `404.html` (root-relative `base="/palestinian-arabic-verbs/"` + `noindex, follow`).

---

## 6. Definition of Done Before Committing & Pushing

1. **Update docs if needed:** Before every commit, review `README.md`, `AGENTS.md`, and `docs/*.md` (`ARCHITECTURE.md`, `LINGUISTIC_CONVENTIONS.md`, `CONTRIBUTING.md`) and update any counts, pipeline behavior, conventions, or file lists affected by your changes.
2. **Rebuild static output:** Run `python scripts/build_site.py` (which automatically re-runs `enrich_verbs.py` whenever source data or engine scripts changed).
3. **Run the entire test suite:** Run `python -m unittest discover -s tests -v` and verify all tests pass with 0 failures.
4. **Commit & push cleanly:** Commit inside `Verbs/` (confirm `site/` and `data/enriched_verbs.json` remain gitignored) and push to `origin main`.
