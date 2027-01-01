# Linguistic & Orthographic Conventions

This document describes the Spoken Palestinian Arabic grammatical conventions implemented in `scripts/conjugate.py`, `scripts/derivations.py`, and `scripts/build_site.py`.

## Dialect Target

- **Variety:** Urban/Central & Galilean Spoken Palestinian Arabic (Levantine).
- **10-pronoun system:** Includes distinct feminine plural forms `إنتن` (*intin*, "you f.pl.") and `هن` (*hin*, "they f.pl."), widely used in the Galilee and rural Palestinian dialects, alongside the shared urban forms `إنتو` (*intu*) and `هم` (*hum*).
- **Present-tense prefix:** `بِـ` (with `بَـ` for 1s `أنا`, e.g., `بَشْرَب`, `بِشْرَب`, `بِتِشْرَب`).
- **Negation:** Circumfix `مَـ...ـش` on past and present (`مَشِرِبْتِش`, `مَبَشْرَبِش`); drops prosthetic `اِ`/`إِ` on Forms 7–10/Q4 and irregular `إِجا` (`مَشْتَغَلِش`, `مَجاش`, `مَجيتِش`); `لا +` subjunctive for negated imperative (`لا تِشْرَب`, `لا تيجي`).
- **Future / Subjunctive:** Prefixless subjunctive (`أَشْرَب`, `تِشْرَب`, `يِشْرَب`, ...) used after `رَح` (future) and modal/auxiliary words (`بِدّي`, `لازِم`, `مُمْكِن`).

## Binyan Numbering (13 Binyanim)

Triliteral roots occupy Binyanim `1`–`10`; quadriliteral (4-consonant) roots occupy dedicated Binyanim `11`, `12`, and `14`:

| Internal ID | UI Name | File | Pattern (Past / Present) | Notes |
|---:|---|---|---|---|
| `1` | `בניין 1` | `binyan/1.html` | 18 sub-patterns | Basic triliteral verbs |
| `2` | `בניין 2` | `binyan/2.html` | `فَعَّل / بِفَعِّل` | Intensive / causative |
| `3` | `בניין 3` | `binyan/3.html` | `فاعَل / بِفاعِل` | Associative / directed |
| `4` | `בניין 4` | `binyan/4.html` | `أَفْعَل / بِفْعِل` | Causative / stative |
| `5` | `בניין 5` | `binyan/5.html` | `تْفَعَّل / بِتْفَعَّل` | Reflexive / passive of Form 2 |
| `6` | `בניין 6` | `binyan/6.html` | `تْفاعَل / بِتْفاعَل` | Reciprocal |
| `7` | `בניין 7` | `binyan/7.html` | `اِنْفَعَل / بِنْفِعِل` | Primary colloquial passive of Form 1 |
| `8` | `בניין 8` | `binyan/8.html` | `اِفْتَعَل / بِفْتِعِل` | Reflexive / middle |
| `9` | `בניין 9` | `binyan/9.html` | `اِفْعَلّ / بِفْعَلّ` | Colors & physical defects (geminate ending) |
| `10` | `בניין 10` | `binyan/10.html` | `اِسْتَفْعَل / بِسْتَفْعِل` | Requestive / estimative / reflexive |
| `11` | `מרובע 1` | `binyan/q1.html` | `فَعْلَل / بِفَعْلِل` | Quadriliteral Form I (conjugates identically to Form 2) |
| `12` | `מרובע 2` | `binyan/q2.html` | `تْفَعْلَل / بِتْفَعْلَل` | Quadriliteral Form II (conjugates identically to Form 5) |
| `14` | `מרובע 4` | `binyan/q4.html` | `اِفْعَلَلّ / بِفْعَلِلّ` | Quadriliteral Form IV (`اِطْمَأَنّ / بِطْمَئِنّ`, parallels Form 9 with `i` in present) |

*(Classical Quadriliteral Form III `اِفْعَنْلَل` is obsolete in spoken Arabic and has 0 entries.)*

## Root Shapes (`גזרות`)

Internal classification tracks fine-grained phonological classes (`ע"ו/ע"י`, `ל"י/ל"א`, `פ"ו`, `פ"א`, etc.) needed for exact conjugation rules. In the user-facing UI, all weak classes are unified into **4 clear labels**:

- **`שלמים`** — Sound (regular) roots.
- **`חולים`** — Weak roots (initial `و`/`أ`, hollow medial `ا`, or final weak `ى`/`ي`).
- **`כפולים`** — Geminate roots (identical 2nd & 3rd radicals, taking `ـيت` in past 1st/2nd person: `حَبّ → حَبّيت`, `اِهْتَمّ → اِهْتَمّيت`).
- **`חריג`** — Irregular verbs (`أَجَى / بِيجي`, `اِسْتَنّى`, etc.).

## Form 1's 18 Patterns (`משקלים`)

Every Form 1 verb is assigned to one of 18 deterministic patterns, displayed in the UI by concrete model verbs:

| Group | Internal Code | UI Label | Example |
|---|---|---|---|
| **Sound (`שלמים`)** | `S_ia`, `S_ai`, `S_au`, `S_aa`, `S_ii` | `שִרִבּ / בִּשְרַבּ`, `עַזַף / בִּעְזִף`, `דַרַס / בִּדְרֻס`, `סַאַל / בִּסְאַל`, `עִרִף / בִּעְרִף` | `شِرِب`, `عَزَف`, `دَرَس`, `سَأَل`, `عِرِف` |
| **Hollow (`חולים`)** | `H_u`, `H_i`, `H_a` | `רַאח / בִּרוּח`, `עַאש / בִּעִיש`, `נַאם / בִּנַאם` | `راح`, `عاش`, `نام` |
| **Final-weak (`חולים`)** | `FW_ai`, `FW_ia`, `FW_aa` | `חַכַּא / בִּחְכִּי`, `נִסִי / בִּנְסַא`, `קַרַא / בִּקְרַא` | `حَكَى`, `نِسِي`, `قَرَأ` |
| **Geminate (`כפולים`)** | `G_i`, `G_u`, `G_a` | `חַבּ / בִּחִבּ`, `חַט / בִּחֻט`, `צַ׳ל / בִּצַ׳ל` | `حَبّ`, `حَطّ`, `ضَلّ` |
| **Initial-weak (`חולים`)** | `W_ia`, `W_ai`, `HAMZA` | `וִצִל / בּוּצַל`, `וַעַד / בּוּעִד`, `אַכַּל / בּוּכִּל` | `وِصِل`, `وَعَد`, `أَكَل` |
| **Irregular (`חריג`)** | `IRREG` | `אִגַ׳א / בִּיגִ׳י` | `إِجا` |

## Participles & Derived Words

- **Active Participle (`בינוני פועל`):** Generated for all verbs across 4 forms (`ms`, `fs`, `pl`, `fp`), including colloquial `مـ`-prefixed forms for `أَكَل / أَخَذ` (`ماكِل`, `ماخِذ`). Stative/feeling Form 1 verbs also display their colloquial `فَعْلان` column (`تَعْبان`, `زَعْلان`, `فَرْحان`, etc.).
- **Passive Participle (`בינוני פעול`):** Generated for transitive verbs in Forms 1, 2, 3, 4, 8, 10, and Q1 (`مَفْعول` in Form 1; `مُـ...ـَـ` in derived forms). Intransitive/reflexive Binyanim (Forms 5, 6, 7, 9, Q2, Q4) and explicitly curated intransitive verbs in Forms 1–4/8/10 do not display a passive participle.
- **Verbal Nouns (`שם פעולה / מַצְדַר`) & Derived Words:** Curated semantically per verb in `data/source/curated_derivations.json` (never blindly matched by root regex), excluding participles already shown in the participle table. Derived nouns/adjectives are tagged into 7 morphological categories:
  1. `place_time` — Noun of place/time (`اسم مكان/زمان`, e.g., `مَكْتَب`)
  2. `instrument` — Noun of instrument (`اسم آلة`, e.g., `مِفْتاح`)
  3. `elative` — Elative / comparative-superlative (`اسم تفضيل`, e.g., `أَكْبَر`)
  4. `intensive` — Intensive / occupational (`صيغة مبالغة`, e.g., `خَبّاز`, `كَدّاب`)
  5. `stative_adj` — Assimilated / stative adjective (`صفة مشبهة`, e.g., `كَبير`, `قَديم`)
  6. `instance` — Noun of instance (`اسم مرة`, e.g., `ضَرْبَة`)
  7. `manner` — Noun of manner (`اسم هيئة`, e.g., `مِشْيِة`)

## Hebrew Transliteration & Mobile Font Safety

- Arabic shadda `U+0651` (`ّ`) **must never appear on Hebrew letters** — Android and iOS system fonts render cross-script Arabic combining marks on Hebrew glyphs as tofu boxes (`▯`).
- `clean_hebrew_tr()` in `scripts/conjugate.py` enforces this everywhere, converting medial gemination on safe Hebrew letters (`SAFE_DAGESH_HE`) to native Hebrew dagesh `U+05BC` and stripping unsafe combining shadda.
- Permanent regression checks in both `tests/test_conjugate.py` and `tests/test_site.py` fail the build if `U+0651` ever appears adjacent to a Hebrew character.

## Corpus Frequency Ranking

All 1,411 verbs are ranked by combined usage across **all conjugated forms** (present, past, subjunctive, negated past/present, imperatives, participles, and object clitics) rather than base lemmas alone:

- **Corpora:** Shami Levantine Dialect Corpus (`Palestinian.txt` weighted highest, plus `Jordanian.txt`, `Syrian.txt`, `Lebanese.txt`) blended with CAMeL Lab's 5.8B-token Dialectal Arabic frequency lists for tail resolution.
- **Homograph protection:** Automatically blocks surface tokens that collide with prepositions, particles, pronouns, proper names, and high-frequency nouns (e.g., `بعد`, `بعض`, `معي`, `بسبب`, `لها`, `مانو`), applies proportional slot compensation when bare/noun-colliding slots are excluded, disambiguates shared verb forms by unique-form evidence, and caps single-token spikes via Winsorization.
