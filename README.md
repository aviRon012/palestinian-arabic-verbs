# מערכת הפועל בערבית פלסטינית מדוברת — Spoken Palestinian Arabic Verbs

A statically generated, RTL Hebrew grammar guide and interactive verb dictionary for **Spoken Palestinian Arabic**, covering **1,411 unique verbs** across triliteral Forms 1–10 and quadriliteral Forms Q1, Q2, and Q4.

**Live site:** https://aviron012.github.io/palestinian-arabic-verbs/

## Highlights

- **1,411 unique 3ms dictionary verbs** ordered by real-world **Palestinian & Levantine spoken corpus frequency** (computed across all conjugated forms).
- **Full 10-pronoun conjugation tables** on every verb page: past, negated past (`مَـ...ـش`), present (`بِـ`), negated present, future/subjunctive (`رَح / بِدّي +`), 4-form imperative & negated imperative, 4-form active participle (`בינוני פועל`), feeling adjective (`فَعْلان`) where applicable, and 4-form passive participle (`בינוני פעול`) where applicable.
- **13 dedicated Binyan pages**: triliteral Forms 1–10 plus separate quadriliteral Binyanim (`מרובע 1`, `מרובע 2`, `מרובע 4`), each with a full model paradigm and interactive filterable verb table.
- **18 concrete Form 1 patterns (`משקלים`)** named by everyday model verbs (`שִרִבּ / בִּשְרַבּ`, `דַרַס / בִּדְרֻס`, `רַאח / בִּרוּח`, etc.) and **4 root-shape categories (`גזרות`)**: `שלמים`, `חולים`, `כפולים`, `חריג`.
- **Structured Palestinian Arabic senses & usage patterns (100% coverage):** All **1,411** verbs include categorized senses (`literal`, `figurative`, `prepositional`, `functional`, `idiomatic` — **3,768** senses total), valency patterns, **5,436** vocalized spoken Palestinian example sentences with toggleable Hebrew transliteration, **886** active participle usage notes, **65** auxiliary/aspectual chain guides, and Hebrew contrast notes.
- **Curated pronunciation/conjugation variants & symmetric syn/ant graph:** **350** verbs include structured spoken Palestinian dialectal/conjugation variants (`395` entries with vocalized Arabic, toggleable transliteration, and Hebrew notes), and **1,050** verbs are connected via a 100% symmetric, conflict-free synonym & antonym network (`1,858` synonym links + `1,240` antonym links).
- **Semantically curated derivations**: **1,356** verbs with verbal nouns (`שם פעולה / מַצְדַר`) and **369** verbs with categorized derived nouns & adjectives (place/time, instrument, elative, intensive/occupational, assimilated adjective, instance/manner), plus cross-links to same-root verbs across Binyanim.
- **8 structured Hebrew grammar guides** covering the 10-Binyan system, 10-pronoun conjugation & negation, Form 1's 18 patterns, Forms 2–10 & quadriliterals, participles & verbal nouns, attached object/indirect pronouns, pseudo-verbs & modals (`بِدّي`, `عِنْدي`, `في`, `لازِم`), and aspect markers & auxiliary verb chains (`رَح`, `عَم`, `كان`, `صار`).
- **Fast, zero-dependency static site**: pure HTML/CSS/vanilla JS (`1,436` pages including an About page and custom 404 page), linguistic instant search (`/` or `Ctrl+K` / `Cmd+K` — supporting Arabic/Hebrew diacritic-insensitive matching, Hebrew infinitives, spoken Arabic conjugation reverse-lookup, separated roots, present transliteration, active participles, variants, secondary meanings, Latin slugs, typo fallback, and recent items), dropdown filters with live counts, toggleable Hebrew transliteration everywhere, and 6 light/dark/high-contrast themes.

## Verb Coverage by Binyan

| Binyan | Pattern (Past / Present) | Model Verb | Count |
|---|---|---|---:|
| **בניין 1** (Form I) | 18 patterns (`فَعَل` / `فِعِل`) | `شِرِب / بِشْرَب` | 516 |
| **בניין 2** (Form II) | `فَعَّل / بِفَعِّل` | `فَكَّر / بِفَكِّر` | 295 |
| **בניין 3** (Form III) | `فاعَل / بِفاعِل` | `حاوَل / بِحاوِل` | 84 |
| **בניין 4** (Form IV) | `أَفْعَل / بِفْعِل` | `أَجْبَر / بِجْبِر` | 55 |
| **בניין 5** (Form V) | `تْفَعَّل / بِتْفَعَّل` | `تْرَيَّح / بِتْرَيَّح` | 141 |
| **בניין 6** (Form VI) | `تْفاعَل / بِتْفاعَل` | `تْنازَل / بِتْنازَل` | 40 |
| **בניין 7** (Form VII) | `اِنْفَعَل / بِنْفِعِل` | `اِنْجَبَر / بِنْجِبِر` | 67 |
| **בניין 8** (Form VIII) | `اِفْتَعَل / بِفْتِعِل` | `اِشْتَغَل / بِشْتِغِل` | 89 |
| **בניין 9** (Form IX) | `اِفْعَلّ / بِفْعَلّ` | `اِحْمَرّ / بِحْمَرّ` | 7 |
| **בניין 10** (Form X) | `اِسْتَفْعَل / بِسْتَفْعِل` | `اِسْتَعْمَل / بِسْتَعْمِل` | 50 |
| **מרובע 1** (Quad I) | `فَعْلَل / بِفَعْلِل` | `تَرْجَم / بِتَرْجِم` | 40 |
| **מרובע 2** (Quad II) | `تْفَعْلَل / بِتْفَعْلَل` | `تْبَهْدَل / بِتْبَهْدَل` | 26 |
| **מרובע 4** (Quad IV) | `اِفْعَلَلّ / بِفْعَلِلّ` | `اِطْمَأَنّ / بِطْمَئِنّ` | 1 |
| **Total** | | | **1,411** |

## Quick Start (Local Build & Preview)

Requires only **Python 3.10+** — zero third-party Python or Node packages.

```bash
# 1. Build enriched dataset (auto-triggered when missing/stale) & generate all 1,436 static HTML pages into site/
python scripts/build_site.py

# 2. Run the full verification suite (conjugation, senses/variants/relations, generated site & sync checks)
python -m unittest discover -s tests -v

# 3. Preview locally
python -m http.server 8000 -d site
# Then open http://localhost:8000
```

To force a fresh enrichment pass explicitly (optional — `build_site.py` already runs `enrich_verbs.py` automatically whenever source files are newer than `data/enriched_verbs.json`):

```bash
python scripts/enrich_verbs.py
python scripts/build_site.py
python -m unittest discover -s tests -v
```

## Repository Structure

```text
.
├── .github/workflows/pages.yml          # Automated test + build + GitHub Pages deploy on push to main
├── assets/
│   ├── style.css                        # RTL dark/light documentation theme & responsive tables
│   ├── app.js                           # Instant search, dropdown filters, transliteration & theme toggles
│   └── favicon.svg                      # Brand icon (ف)
├── content/
│   ├── about.md                         # About page (purpose, usage guide & credits)
│   ├── guides/                          # 8 Markdown grammar guides (01-intro.md .. 08-aspect-and-auxiliaries.md)
│   └── spec/                            # Original Form 1 categorization taxonomy reference
├── data/
│   ├── source/
│   │   ├── curated_derivations.json     # Semantically curated verbal nouns & derived nouns/adjectives
│   │   ├── curated_senses.json          # 100% structured senses, valency patterns & 5,436 Palestinian examples
│   │   ├── curated_glosses.json         # 100% concise 3ms past-tense Hebrew verb-list headline glosses
│   │   ├── curated_variants.json        # Structured pronunciation, spelling & conjugation variants (350 verbs)
│   │   ├── curated_relations.json       # Symmetric Palestinian synonyms & antonyms graph (1,050 verbs)
│   │   └── verb_frequencies.json        # Conjugated-form Palestinian/Levantine frequency rankings
│   ├── all_verbs.{json,csv}             # 1,411 canonical deduplicated 3ms dictionary verbs
│   ├── form1_verbs.{json,csv}           # 516 Form 1 canonical verbs
│   └── enriched_verbs.json              # Generated enriched dataset (gitignored; built by enrich_verbs.py)
├── docs/
│   ├── ARCHITECTURE.md                  # Pipeline architecture, JSON data schemas & frontend design
│   ├── LINGUISTIC_CONVENTIONS.md        # Grammatical taxonomy, conjugation rules & transliteration spec
│   └── CONTRIBUTING.md                  # How to add/fix verbs, derivations, or grammar guides
├── scripts/
│   ├── conjugate.py                     # Rule-based 10-pronoun Spoken Palestinian Arabic conjugation engine
│   ├── derivations.py                   # Verbal noun & derived noun/adjective taxonomy and helpers
│   ├── enrich_verbs.py                  # Enriches canonical verbs with conjugations, roots, derivations & ranks
│   └── build_site.py                    # Static site generator (1,436 HTML pages + sitemap.xml + search-data.js)
├── tests/
│   ├── test_conjugate.py                # 25 unit tests: paradigm models, edge cases, eligibility & all-1,411 checks
│   ├── test_senses.py                   # 10 tests: senses, glosses, derivations, frequencies, variants & relations
│   └── test_site.py                     # 9 integration tests: page count, links/anchors, SEO/JSON-LD, a11y, CSS, sync & leaks
└── site/                                # Generated static site (gitignored; built in CI for GitHub Pages)
```

## Documentation

- [**Architecture & Data Pipeline (`docs/ARCHITECTURE.md`)**](docs/ARCHITECTURE.md) — build stages, JSON schemas, frontend search/filter behavior, and GitHub Pages CI/CD.
- [**Linguistic Conventions (`docs/LINGUISTIC_CONVENTIONS.md`)**](docs/LINGUISTIC_CONVENTIONS.md) — dialect conventions, the 13-Binyan / 18-pattern taxonomy, passive participle rules, Hebrew transliteration safety, and corpus frequency ranking.
- [**Contributing Guide (`docs/CONTRIBUTING.md`)**](docs/CONTRIBUTING.md) — how to add new verbs, fix conjugations or glosses, edit grammar guides, and run tests.

## Data Sources & Acknowledgments

This project is an independent, continuously curated learning resource for Spoken Palestinian Arabic built by combining multiple lexical, grammatical, and corpus inputs:

- **Initial verb inventory baseline:** Initial canonical verb lemma list was seeded in part from the community-maintained [Madrasa Spoken Arabic Dictionary](https://milon.madrasafree.com/), while all visible content — conjugations, Hebrew headline glosses, structured senses, examples, derivations, pronunciation variants, and synonym/antonym links — is independently generated and curated inside this repository.
- **Spoken frequency rankings & high-frequency verb discovery:** Computed from conjugated forms across the **Shami Levantine Dialect Corpus** (Palestinian, Jordanian, Syrian, and Lebanese subcorpora) and **CAMeL Lab Dialectal Arabic Frequency Lists**.
- **Pedagogical inspiration:** Initial grammatical organization and 10-pronoun paradigm layout were inspired by Palestinian Arabic coursework materials (including Samia Abu Elu's *מערכת הפועל בשפה הערבית המדוברת*), and expanded into a unified, verified rule-based engine and standalone reference.

## License

Dual-licensed under [LICENSE](LICENSE):
- **Software & build scripts (`scripts/`, `assets/`, `tests/`):** MIT License
- **Curated linguistic data & Hebrew grammar guides (`data/`, `content/`, `docs/`):** CC BY-SA 4.0
