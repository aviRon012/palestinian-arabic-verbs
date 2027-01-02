# Architecture & Data Pipeline

This repository builds a completely static, zero-runtime-dependency website (`site/`) from structured JSON verb data, a rule-based Palestinian Arabic conjugation engine, and Markdown grammar guides.

## High-Level Pipeline

```mermaid
flowchart TD
    D1["data/all_verbs.json<br/>(1,411 canonical 3ms lemmas)"] --> B2["scripts/enrich_verbs.py"]
    C1["scripts/conjugate.py<br/>+ scripts/derivations.py"] --> B2
    S3["data/source/curated_*.json<br/>+ verb_frequencies.json"] --> B2
    B2 --> D2["data/enriched_verbs.json<br/>(full paradigms, roots, ranks)"]

    D2 --> B3["scripts/build_site.py"]
    G1["content/guides/*.md + about.md<br/>+ assets/*"] --> B3
    B3 --> OUT["site/<br/>(1,436 HTML pages + sitemap.xml + search-data.js)"]
    OUT --> CI[".github/workflows/pages.yml<br/>→ GitHub Pages"]
```

## Build Stages

### 1. Canonical Verb Table (`data/all_verbs.json`)
- Holds the 1,411 deduplicated **past 3rd-person masculine singular (`הוּא`)** Spoken Palestinian Arabic lemmas (`id`, `binyan`, `arabic`, `present`, `transliteration`, `hebrew`, `grammar`), preserving distinct homographs with different meanings and conjugations (e.g., `دار / بِدور` vs. `دار / بِدير`; `قام / بِقوم` vs. `قام / بِقيم`).
- Kept cleanly synchronized with `data/form1_verbs.json` (516 Form 1 verbs) and UTF-8 CSV exports.

### 2. Conjugation, Derivation & Ranking Enrichment (`scripts/enrich_verbs.py`)
- Runs `scripts/conjugate.py` on every canonical verb to generate:
  - 10-pronoun `past`, `neg_past`, `present`, `neg_present`, and `subjunctive` tables (Arabic with diacritics + safe Hebrew transliteration).
  - 4-form `imperative` and `neg_imperative` (`إنتَ`, `إنتِ`, `إنتو`, `إنتن`).
  - 4-form active `participle` (`ms`, `fs`, `pl`, `fp`), optional Form 1 feeling participle (`فَعْلان`), and optional 4-form `passive_participle` where semantically valid.
- Extracts normalized triliteral or quadriliteral roots (`root`) and computes `related_verbs` linking sibling verbs that share the same root across different Binyanim.
- Merges semantically verified `masdar` (verbal nouns) and `derived_words` from `data/source/curated_derivations.json` using category metadata from `scripts/derivations.py`.
- Merges structured senses, valency patterns, vocalized Palestinian examples, active participle notes, auxiliary chains, and Hebrew usage notes for all 1,411 verbs from `data/source/curated_senses.json`.
- Applies concise, uniform 3ms past-tense Hebrew headline glosses for all 1,411 verbs from `data/source/curated_glosses.json`.
- Merges structured spoken Palestinian pronunciation, spelling, and conjugation variants from `data/source/curated_variants.json` (`350` verbs / `395` entries).
- Builds the symmetric synonym & antonym graph (`syn_ant`) exclusively from `data/source/curated_relations.json` (`1,050` verbs / `1,858` syn + `1,240` ant links), making `enrich_verbs.py` 100% self-contained inside `Verbs/`.
- Applies corpus frequency rankings from `data/source/verb_frequencies.json` and sorts `data/enriched_verbs.json` from most frequent (`#1 كان`) to least frequent (`#1411`).
- Generates clean phonetic ASCII `past-present` URL slugs with doubled consonants on shadda (`slug`, e.g., `shirib-bishrab`, `khallas-bikhallis`, `dar-bidur` vs. `dar-bidir`).

### 3. Static Site Generation (`scripts/build_site.py`)
- Automatically runs `scripts/enrich_verbs.py` first if `data/enriched_verbs.json` (gitignored build artifact) is missing or older than any source file.
- Reads `data/enriched_verbs.json`, `content/about.md`, and `content/guides/01-intro.md` .. `08-aspect-and-auxiliaries.md` (parsed with a lightweight built-in Markdown renderer supporting optional `short_title`/`keywords` frontmatter, formatted TOC headings, tables, blockquotes with `[!WARN]`/`[!HEB]` callouts and nested lists, indented sub-lists, collapsible `:::details` self-checks, and inline `{{tr:...}}` toggleable transliteration pairs).
- Copies `assets/style.css`, `assets/app.js`, `assets/favicon.svg`, and `assets/og-card.png`, computing 8-character SHA-256 cache-busting query strings (`?v=<hash>`) for CSS, JS, and `search-data.js`.
- Generates **1,436 HTML pages** into `site/`:
  - `site/index.html` — Home page with grammar guide cards and triliteral + quadriliteral Binyan grids.
  - `site/about.html` — About page explaining the site's purpose, usage guide, AI disclaimer, and credits.
  - `site/404.html` — Custom Hebrew 404 page with root-relative asset paths and `<meta name="robots" content="noindex, follow">`.
  - `site/guides/*.html` (8 pages) — Structured Hebrew grammar guides with automatic table of contents, Hebrew-learner shortcuts/warnings, per-question collapsible self-checks, and symmetric sidebar-order prev/next navigation (shared across `index`, guides, Binyan hubs, `verbs/index`, and `about`).
  - `site/binyan/*.html` (13 pages: `1.html`–`10.html`, `q1.html`, `q2.html`, `q4.html`) — Binyan overview, 10-pronoun model paradigm, and pre-rendered + interactive filterable verb list.
  - `site/verbs/index.html` (1 page) — Full frequency-ranked master dictionary of all 1,411 verbs (pre-rendered static HTML rows hydrated by JS for filtering).
  - `site/verbs/<slug>.html` (1,411 pages) — Dedicated page for every verb with collapsible persisted sections: structured senses & examples, combined 10-pronoun conjugations + imperative & participles, verbal noun & derived words, same-root sibling verbs, and symmetric synonyms/antonyms (plus structured pronunciation/conjugation variants under the hero when applicable).
- Embeds JSON-LD structured data (`WebSite` + `SearchAction`, `Article`/`AboutPage`, `CollectionPage`, `DefinedTermSet`/`DefinedTerm`, and `BreadcrumbList`), Hebrew transliteration in verb `<title>`/`<meta name="description">`, and the `GOOGLE_SITE_VERIFICATION` meta tag.
- Writes `site/assets/search-data.js`, `site/sitemap.xml` (with per-section git-derived ISO `<lastmod>` dates), `site/robots.txt`, and `site/.nojekyll`.

## Key Data Schemas

### `data/all_verbs.json`
```json
{
  "id": "3283",
  "binyan": 1,
  "arabic": "شِرِب",
  "present": "بِشْرَب",
  "transliteration": "שִׁרִבּ",
  "hebrew": "שתה, עישן",
  "grammar": ["פועל", "זכר", "יחיד", "בניין 1", "שלמים", "פִעִל / בִּפְעַל"]
}
```

### `data/source/curated_derivations.json`
Keyed by string verb ID (`str(verb["id"])`):
```json
{
  "1110": {
    "masdar": [
      { "ar": "كِتابَة", "he": "כְּתִיבָה" }
    ],
    "derived": [
      { "ar": "مَكْتَب", "he": "מִשְׂרָד, שׁוּלְחַן כְּתִיבָה", "cat": "place_time" },
      { "ar": "مَكْتَبَة", "he": "סִפְרִיָּה, חֲנוּת סְפָרִים", "cat": "place_time" },
      { "ar": "كاتِب", "he": "סוֹפֵר", "cat": "intensive" }
    ]
  }
}
```
Supported `"cat"` values (defined in `scripts/derivations.py`): `place_time`, `instrument`, `elative`, `intensive`, `stative_adj`, `instance`, `manner`.

### `data/source/verb_frequencies.json`
Keyed by string verb ID:
```json
{
  "431": {
    "rank": 1,
    "score": 9.6985,
    "shami_hits": 20269.9,
    "fpm_pal": 16591.1,
    "fpm_lev": 24477.8,
    "fpm_da": 7787.1
  }
}
```

## Frontend Design (`assets/app.js` & `assets/style.css`)

- **Linguistic multi-script search:** Shared by both global header search (`#global-search`) and interactive verb table filters (`#vt-q`). Normalizes Hebrew niqqud (`U+0591–U+05C7`), Arabic harakat (`U+064B–U+065F`), alif/hamza/taa-marbuta variants (`أ إ آ ٱ → ا`, `ؤ → و`, `ئ/ى → ي`, `ة → ه`), loose final `ا`/`ي`, Hebrew *ktiv male*/*ktiv haser*, and separated roots (`ش.ر.ب` / `ش ر ب` / `ش-ر-ب`). Supports per-field relevance ranking, multi-token AND queries, Hebrew infinitive stemming (`לשתות` → `שתה`), spoken Arabic conjugation reverse-lookup (`مبشربش`, `شفت`, `يشرب`), active participles, curated spoken variants, secondary sense glosses, Latin URL slugs, edit-distance-1 typo fallback, diacritic-safe `<mark>` highlighting, recent items (`localStorage`), and `Ctrl+K`/`Cmd+K`/`/` shortcuts (layout-independent).
- **Interactive verb tables:** Pre-rendered directly into `<tbody id="vt-rows">` as static HTML on `verbs/index.html` and `binyan/*.html` (ensuring instant zero-JS crawlability and zero layout shift), then hydrated in place by `app.js` using compact `window.PAGE_VERBS` JSON for instant search and dropdown filtering. Dropdown filters compute live cross-filtered counts; selecting any non-Form-1 Binyan automatically clears and hides the Form 1 pattern dropdown.
- **Unified transliteration toggle:** Toggling `תעתיק: מוצג / מוסתר` sets `body.hide-tr` (persisted in `localStorage`) and controls every `.tr` element across verb lists, conjugation cells, derived cards, example sentences, and grammar guides.
- **Cache busting:** Every asset link includes `?v=<sha256[:8]>` so mobile and desktop browsers pick up CSS/JS/data updates immediately after deployment.

## CI/CD & Verification

On every pull request and push to `main`, `.github/workflows/pages.yml` runs:
1. `python scripts/enrich_verbs.py` — generates a fresh `data/enriched_verbs.json` directly from canonical sources (`data/all_verbs.json`, `data/source/*.json`, `scripts/conjugate.py`, and `scripts/derivations.py`).
2. `python scripts/build_site.py` — generates all 1,436 HTML pages, `sitemap.xml`, `robots.txt`, and `assets/search-data.js` into `site/`.
3. `python -m unittest discover -s tests -v` — runs all 44 tests across `test_conjugate.py`, `test_senses.py`, and `test_site.py` (paradigms, edge cases, passive eligibility, senses/slots, glosses, derivations, frequencies, variants, symmetric relations, exact page count `1,436`, zero broken internal links/anchors, SEO pre-rendering/JSON-LD/sitemap checks, heading & duplicate-ID a11y checks, CSS variable/theme completeness, canonical JSON/CSV sync, and mobile Hebrew font safety).
4. Deploys `site/` to GitHub Pages (on `main` pushes and manual dispatches).
