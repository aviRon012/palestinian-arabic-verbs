# Contributing Guide

Contributions that improve Palestinian Arabic accuracy, expand everyday vocabulary, fix conjugation edge cases, or clarify the Hebrew grammar guides are welcome!

## Prerequisites

- **Python 3.10+** (standard library only — no `pip install` needed).

## Common Workflows

### 1. Adding a New Verb

1. Add a new canonical 3ms entry directly to `data/all_verbs.json` (and `data/form1_verbs.json` if Form 1, keeping the matching `.csv` exports in sync) with a unique string `id`, vocalized `arabic`, `present`, `transliteration`, `hebrew`, `binyan` (`1`–`10`, `11`, `12`, or `14`), and factual `grammar` tags.
2. Add its concise headline gloss to `data/source/curated_glosses.json`, structured senses & examples to `data/source/curated_senses.json`, verbal noun & derived words to `data/source/curated_derivations.json`, and optional variants/relations to `curated_variants.json` / `curated_relations.json`.
3. Update passive participle eligibility in `scripts/conjugate.py` if needed: for intransitive verbs in Forms 1–4 or Q1, add the ID to `PASSIVE_EXCLUDE_F1`–`PASSIVE_EXCLUDE_F4`; for transitive verbs in Forms 5, 6, 8, or 10 with an attested passive participle, add the ID to `PASSIVE_ALLOW_F5_F6`, `PASSIVE_ALLOW_F8`, or `PASSIVE_ALLOW_F10`.
4. Update the expected total verb count in `tests/test_conjugate.py` (`self.assertEqual(len(ALL_VERBS), ...)`).
5. Rebuild and test:
   ```bash
   python scripts/build_site.py
   python -m unittest discover -s tests -v
   ```

### 2. Fixing a Conjugation Rule or Override

- Core rule logic lives in `scripts/conjugate.py`.
- Add or update a regression assertion in `tests/test_conjugate.py`.
- Re-run `enrich_verbs.py`, `build_site.py`, and the full test suite (`python -m unittest discover -s tests -v`).

### 3. Adding or Correcting Verbal Nouns & Derived Words

- Edit `data/source/curated_derivations.json` directly under the verb's string ID.
- Guidelines:
  - Include only words that are **actively used in Palestinian/Levantine Arabic** and **semantically connected** to the specific verb.
  - Do **not** repeat active or passive participles that already appear in the participle table.
  - Use clear Hebrew vocalization/glosses and one of the 7 valid `"cat"` tags (`place_time`, `instrument`, `elative`, `intensive`, `stative_adj`, `instance`, `manner`).
- Re-run `enrich_verbs.py`, `build_site.py`, and tests.

### 4. Editing Grammar Guides

- Guides live in `content/guides/01-intro.md` through `07-modals-and-auxiliaries.md` (and the About page lives in `content/about.md`).
- To add toggleable Hebrew transliteration under an Arabic example in Markdown, wrap the transliteration with `{{tr:...}}` right after the backticked Arabic:
  ```markdown
  `شِرِب`{{tr:שִׁרִבּ}}
  ```
  `build_site.py` renders this as a stacked Arabic + `.tr` span controlled by the global `תעתיק` toggle.
- After editing a guide, only `python scripts/build_site.py` and `python -m unittest tests/test_site.py -v` are required.

## Verification Checklist Before Committing

Run the full test suite and verify everything passes with zero warnings or broken links:

```bash
python -m unittest discover -s tests -v
```

- `tests/test_conjugate.py` checks all paradigm models, edge cases, passive participles, non-empty Hebrew glosses, and zero cross-script Arabic shadda (`U+0651`) on Hebrew letters.
- `tests/test_site.py` checks exact page count, valid `search-data.js`, zero broken internal links across every generated HTML page, and zero `U+0651` on Hebrew text in the built site.
- Never commit `site/` or `data/enriched_verbs.json` (both are gitignored and built automatically by GitHub Actions on push to `main`).
