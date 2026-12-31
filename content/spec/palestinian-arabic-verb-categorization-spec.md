# Palestinian Arabic Verb Categorization Specification

## 1. Purpose & Context

This document summarizes a linguistic taxonomy for categorizing **Spoken Palestinian (Levantine) Arabic** verbs—with a primary focus on **Form 1 (Binyan 1)** and an overview of **Forms 2–10** and **Quadriliterals**. It is designed to serve as a classification schema and edge-case guide for an AI agent organizing a verb dataset.

The underlying categories follow standard Arabic morphology (*ṣarf* / *gzarot*) and Levantine reference grammars (e.g., Elihay, Cowell), flattened into a frequency-aware structure:

* **Form 1:** 10 major productive patterns, 6 small memorizable groups, and 1 truly irregular verb.
* **Forms 2–10:** Fixed vowel templates per form, with predictable weak-root sub-patterns only in specific forms.

---

## 2. Form 1 (Binyan 1) Classification Schema

### A. The 10 Major Productive Patterns

Roughly \~95% of everyday spoken Form 1 verbs (\~500–650 active core verbs) fall into these 10 buckets, defined by **Root Shape** and **Past → Present Vowel Shift**:

| \# | Category / Root Shape | Vowel Pattern (Past → Present) | Model Verb | Additional Examples | Notes & Heuristics | Approx. Share of Core |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Sound (`a → i`)** | `فَعَل / بِفْعِل` | `عَزَف / بِعْزِف` | `كَسَر`, `غَسَل`, `حَرَق` | Default transitive/action pattern. | \~17% (80–120) |
| 2 | **Sound (`a → u`)** | `فَعَل / بِفْعُل` | `دَرَس / بِدْرُس` | `طَبَخ`, `سَكَن`, `عَبَط` | Common around emphatic/back consonants (`ط، ص، ض، ق، خ، ر`). | \~17% (80–120) |
| 3 | **Sound (`i → a`)** | `فِعِل / بِفْعَل` | `شِرِب / بِشْرَب` | `فِهِم`, `تِعِب`, `سِمِع` | Usually states, feelings, senses, or experiences. | \~17% (80–120) |
| 4 | **Sound (`a → a`)** | `فَعَل / بِفْعَل` | `سَأَل / بِسْأَل` | `فَتَح`, `دَفَع`, `مَسَح` | Almost always has a guttural (`ح، ع، خ، ه، ء`) as the 2nd or 3rd root letter. | \~11% (50–80) |
| 5 | **Hollow (`ā → ū`)** | `راح / بِروح` | `راح / بِروح` | `قال`, `شاف`, `كان`, `دار` (spin) | 1st/2nd person past takes short `u` (`رُحت`, `قُلت`). | \~8% (35–55) |
| 6 | **Hollow (`ā → ī`)** | `عاش / بِعيش` | `عاش / بِعيش` | `جاب`, `باع`, `صار`, `قام` (remove) | 1st/2nd person past takes short `i` (`عِشت`, `جِبت`). | \~5% (25–40) |
| 7 | **Final-Weak (`-a → -ī`)** | `حَكى / بِحْكي` | `حَكى / بِحْكي` | `مَشى`, `بَنى`, `رَمى` | Most action verbs ending in a vowel. | \~8% (40–60) |
| 8 | **Final-Weak (`-i → -a`)** | `نِسي / بِنْسى` | `نِسي / بِنْسى` | `رِضي`, `صِحي`, `بِقي` | Mostly states/experiences ending in a vowel. | \~4% (20–35) |
| 9 | **Geminate (`→ i`)** | Doubled `→ i` | `حَبّ / بِحِبّ` | `حَسّ`, `شَمّ`, `مَدّ` | Inserts `-ē-` in 1st/2nd person past (`حَبّيت`). | \~5% (25–40) |
| 10 | **Geminate (`→ u`)** | Doubled `→ u` | `حَطّ / بِحُطّ` | `رَدّ`, `كَبّ`, `لَفّ`, `نَطّ` | Same past (`حَطّيت`), takes `u` in present/subjunctive. | \~7% (30–50) |

### B. The 6 Small / Closed Groups

These follow distinct sub-rules but contain small, memorizable sets of everyday verbs:

1. **Initial-Hamza (`أ → ō/ū`) — 2 verbs:**
   * Strictly **`أَكَل / بُوكِل`** (or `باكُل`) and **`أَخَذ / بُوخُذ`** (or `باخُذ`).
   * Unique shortened imperatives: `كُل`, `خُذ`.
   * *Note:* Other initial-hamza verbs (e.g., `أَمَر / بِأْمُر`) behave as regular sound verbs.
2. **Hollow (`ā → ā`) — \~5–6 everyday verbs:**
   * Keep `ā` in the present; take short `i` in 1st/2nd person past (`نِمت`, `خِفت`).
   * Core list: **`نام / بِنام`** (sleep), **`خاف / بِخاف`** (fear), **`بات / بِبات`** (stay overnight), **`غار / بِغار`** (be jealous), **`بان / بِبان`** (appear).
3. **Geminate (`→ a`) — \~2–4 everyday verbs:**
   * Doubled verbs taking `a` in the present.
   * Core list: **`ضَلّ / بِضَلّ`** (`ظَلّ` - stay/keep doing), **`صَحّ / بِصَحّ`** (be right / get the chance), plus **`مَلّ / بِمَلّ`** (get bored) and **`عَضّ / بِعَضّ`** (bite) depending on dialect.
4. **Final-Weak (`-a → -a`) — \~5 everyday verbs:**
   * Mostly verbs that historically ended in a hamza (dropped in spoken Arabic) or have a guttural middle consonant.
   * Core list: **`قَرا / بِقْرا`** (read), **`بَدا / بِبْدا`** (start), **`هَدا / بِهْدا`** (calm down), **`رَعى / بِرْعى`** (graze/tend), **`سَعى / بِسْعى`** (strive).
5. **Initial-Waw (`و → ū/ō`) — \~15–20 everyday verbs:**
   * Regular in the past, but initial `و` merges into long `ū`/`ō` in present/subjunctive.
   * Sub-pattern `w-i → ū-a`: **`وِصِل / بُوصَل`**, **`وِقِف / بُوقَف`**, **`وِقِع / بُوقَع`**, **`وِجِع / بُوجَع`**, **`وِسِع / بُوسَع`**, **`وِثِق / بُوثَق`**, **`وِرِث / بُورَث`**.
   * Sub-pattern `w-a → ū-i`: **`وَعَد / بُوعِد`**, **`وَزَن / بُوزِن`**, **`وَصَف / بُوصِف`**, **`وَلَد / بُولِد`**.
   * Doubly-weak **`وِعي / بُوعى`** (wake up / be aware) combines this rule with Final-Weak `-i → -a`.
6. **Sound (`i → i`) — \~5–10 everyday verbs (dialect-sensitive overlap):**
   * Sound verbs taking `i` in both past and present: **`عِرِف / بِعْرِف`** (know), **`مِسِك / بِمْسِك`** (hold/catch), **`حِمِل / بِحْمِل`** (carry), **`كِذِب / بِكْذِب`** (lie).
   * *Footnote on Initial-`ي`:* Very rare (2–3 verbs like `يِئِس / بِيْئَس`, `يِبِس / بِيْبَس`); conjugate as regular Sound `i → a`.

### C. Truly Irregular Verbs (1 Verb)

* **`إجا / بيجي`** (to come):
  * **Past:** `إجيت` (or `جيت`), `إجا`, `إجت`, `إجوا`
  * **Present:** `باجي`, `بتيجي`, `بيجي`, `بنيجي`, `بتيجوا`, `بيجوا`
  * **Imperative:** Suppletive root **`تَعال / تَعالي / تَعالوا`**

---

## 3. Data-Cleaning Notes & Edge Cases for Categorization

If the dataset includes verbs from the user's course booklet or mixed dialect sources, the agent should watch out for the following:

1. **Homographs with Dual Meanings & Conjugations (must be split into separate entries):**
   * **`قام`**:
     * Hollow `ā → ū`: `قام / بِقوم` = got up, stood up (intransitive).
     * Hollow `ā → ī`: `قام / بِقيم` = removed, took away, lifted (transitive; historically Form 4).
   * **`دار`**:
     * Hollow `ā → ū`: `دار / بِدور` = turned around, spun, wandered (`הסתובב`).
     * Hollow `ā → ī`: `دار / بِدير` = poured, directed, managed, paid attention (`دير بالك`; historically Form 4).
2. **Regional / Dialectal Vowel Variation:**
   * **`حرق`** (burn): Primarily Sound `a → i` (`حَرَق / بِحْرِق`), though `a → u` (`بِحْرُق`) occurs in some rural dialects. Default to `a → i`.
   * **`نزل`** (go down): Varies regionally between `i → a` (`بِنْزَل`) and `i → i` (`بِنْزِل`).
3. **Specific Corrections to Source Booklet Misclassifications:**
   * **`عَبَط / بُعْبُط`** (hug): Confirmed **Form 1** (`a → u`), *not* Form 2 (`عبّط`).
   * **`بَدا / بِبْدا`** (start): Belongs in **Final-Weak `-a → -a`**, *not* `-a → -ī` (`حكى`).
   * **`بِقي / بِبْقى`** (stay/remain): Belongs in **Final-Weak `-i → -a`** (like `نسي`), *not* `-a → -ī` (`حكى`).
   * **`قَرا / بِقْرا`** (read): Behaves as **Final-Weak `-a → -a`** in spoken Levantine (final hamza drops), rather than regular Sound `a → a`.
   * **`أَخَذ`** (take): Belongs in **Initial-Hamza `أ → ō/ū`** with `أكل`, not regular `درس`.
   * **`شفى`** (heal): Means "healed" (`ריפא`), not "relaxed" (`הרפה`).
4. **Terminology & Extra Fields to Consider:**
   * **Subjunctive / Base Form:** Treat the "no-`بـ`" form (used after `رح`, `بدي`, `لازم`, `ممكن`, `لما`, or a second verb) as the **Subjunctive** rather than strictly "Future."
   * **High-Value Missing Fields:** In spoken Palestinian Arabic, the **Active Participle** (`رايح`, `جاي`, `قاعد`, `نايم`, `خايف`, `فاهم`, `عارف`, `لابس`, `ماشي`) is frequently used instead of the `بـ`-present for states and ongoing actions. Tracking **Imperative** and **Active Participle** alongside Past/Present is recommended.

---

## 4. Forms 2–10 & Quadriliterals Overview

Forms 2–10 are far more regular than Form 1 because **each form fixes its own vowel pattern**.

### A. Weak-Root Impact by Form

Forms **2, 3, 5, and 6** shield the middle consonant (via gemination or long `ā`), so hollow, geminate, and initial-`و` roots conjugate regularly in them—only **final-weak** roots change. Forms **7, 8, and 10** are the only derived forms where hollow, geminate, and final-weak roots trigger special patterns (and each only has *one* pattern per weak type).

| Form | Regular Model | Weak-Root Sensitivity | Weak Examples |
| :--- | :--- | :--- | :--- |
| **Form 2** | `عَلَّم / بِعَلِّم` | Final-weak only (`-a → -i`) | `خَلّى / بِخَلّي` |
| **Form 3** | `سافَر / بِسافِر` | Final-weak only (`-a → -i`) | `لاقى / بِلاقي` |
| **Form 4** | `أَعْلَن / بِعْلِن` | Rare in spoken Arabic (mostly MSA borrowings) | Main everyday verb: **`أَعْطى / بِعْطي`** (or `عَطى`) |
| **Form 5** | `تْعَلَّم / بِتْعَلَّم` | Final-weak only (`-a → -a`) | `تْعَشّى / بِتْعَشّى` |
| **Form 6** | `تْعامَل / بِتْعامَل` | Final-weak only (`-a → -a`) | `تْلاقى / بِتْلاقى` |
| **Form 7** | `انْكَسَر / بِنْكَسِر` | Hollow, Geminate, Final-weak | `انْشاف`, `انْحَطّ`, `انْحَكى` |
| **Form 8** | `اشْتَغَل / بِشْتِغِل` | Hollow, Geminate, Final-weak, Initial-`و` | `ارْتاح`, `اهْتَمّ`, `اشْتَرى`, `اتَّفَق` |
| **Form 9** | `احْمَرّ / بِحْمَرّ` | All act like geminates | Tiny closed class (mostly colors: `احْمَرّ`, `اصْفَرّ`, `اسْوَدّ`) |
| **Form 10** | `اسْتَعْمَل / بِسْتَعْمِل` | Hollow, Geminate, Final-weak | `اسْتَفاد`, `اسْتَمَرّ`, `اسْتَغْنى` |

### B. Key Derived-Form Exceptions & Rules

* **Form 8 Assimilation (of infixed `ت`):**
  * After `ص، ض، ط، ظ` → `ت` becomes **`ط`** (`اضْطَرّ`, `اصْطاد`).
  * After `د، ذ، ز` → `ت` becomes **`د`** (`ازْدَحَم`, `ادَّعى`).
  * After initial `و` → `و` assimilates into `ت` to form **`تّ`** (`اتَّفَق / بِتَّفِق`, `اتَّصَل / بِتَّصِل`).
* **Notable Exception — `اسْتَنّى / بِسْتَنّى` (to wait):** Looks like Form 10, but ends in **`-a`** in the present (`بِسْتَنّى`) instead of Form 10's normal `-i` (`بِسْتَغْني`). Historically a hybrid of Form 5 (`تَأَنّى`) with `اسْتـ`.
* **Quadriliterals (4-letter roots):**
  * Base (`تَرْجَم / بِتَرْجِم`, `دَرْدَش / بِدَرْدِش`) conjugates identically to **Form 2**.
  * Reflexive (`تْفَلْسَف / بِتْفَلْسَف`) conjugates identically to **Form 5**.