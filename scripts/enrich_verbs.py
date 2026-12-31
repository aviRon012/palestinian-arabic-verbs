# -*- coding: utf-8 -*-
"""Enrich Verbs/data/all_verbs.json into Verbs/data/enriched_verbs.json.

100% self-contained inside Verbs/ (zero reads from parent workspace files):
  - slug: clean ASCII past-present URL slug with doubled shadda (e.g. 'shirib-bishrab', 'khallas-bikhallis')
  - root: extracted Arabic root letters (e.g. 'ش.ر.ب', 'ت.ر.ج.م')
  - in_booklet / booklet_page: internal tracking of course booklet coverage
  - conjugation: full 10-pronoun past, neg_past, present, neg_present, subjunctive,
                 4-form imperative & neg_imperative, and 4-form active/passive participles
  - senses_data: structured Palestinian Arabic senses, valency patterns & examples (curated_senses.json)
  - variants_list: structured pronunciation, spelling & conjugation variants (curated_variants.json)
  - masdar / derived_words: semantically curated verbal nouns & derived nouns/adjectives (curated_derivations.json)
  - syn_ant: symmetric Spoken Palestinian synonyms & antonyms (curated_relations.json)
  - related_verbs: sibling verbs sharing the same root across other Binyanim in our dictionary

Output: Verbs/data/enriched_verbs.json (consumed by scripts/build_site.py).
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA_DIR = REPO / "data"

sys.path.insert(0, str(HERE))
import conjugate as conj  # noqa: E402
import derivations as deriv  # noqa: E402

# ---------------------------------------------------------------------------
# ASCII Latin slug helper
# ---------------------------------------------------------------------------

AR_TO_LATIN = {
    "ا": "a", "أ": "a", "إ": "i", "آ": "aa", "ئ": "i", "ؤ": "u", "ء": "",
    "ب": "b", "ت": "t", "ث": "th", "ج": "j", "ح": "h", "خ": "kh",
    "د": "d", "ذ": "dh", "ر": "r", "ز": "z", "س": "s", "ش": "sh",
    "ص": "s", "ض": "d", "ط": "t", "ظ": "z", "ع": "", "غ": "gh",
    "ف": "f", "ق": "q", "ك": "k", "ل": "l", "م": "m", "ن": "n",
    "ه": "h", "ة": "a", "و": "w", "ي": "y", "ى": "a",
}


def phon_slug(ar_voc: str) -> str:
    """Convert a vocalized Arabic verb form to a clean phonetic ASCII slug, doubling consonants on shadda."""
    out: list[str] = []
    tokens = [(m.group(1), m.group(2)) for m in re.finditer(r"([\u0621-\u064A])([\u064B-\u065F\u0670]*)", ar_voc)]
    n = len(tokens)
    for i, (ch, d) in enumerate(tokens):
        if i == 0 and ch in ("ا", "أ", "إ", "آ"):
            out.append("i" if ("\u0650" in d or ch == "إ") else ("u" if "\u064F" in d else "a"))
            continue
        if ch in ("ا", "ى") and i > 0:
            if not out or not out[-1].endswith("a"):
                out.append("a")
            continue
        if ch == "و" and i > 0 and not d:
            if not (out and out[-1].endswith("u")):
                out.append("u")
            continue
        if ch == "ي" and i > 0 and not d:
            if not (out and out[-1].endswith("i")):
                out.append("i")
            continue
        if ch == "ع":
            if "\u064E" in d:
                out.append("a")
            elif "\u0650" in d:
                out.append("i")
            elif "\u064F" in d:
                out.append("u")
            elif "\u0652" in d:
                out.append("a")
            continue
        if ch in ("أ", "ئ", "ؤ"):
            if "\u064E" in d:
                out.append("a")
            elif "\u0650" in d:
                out.append("i")
            elif "\u064F" in d:
                out.append("u")
            elif i == n - 1 and (not out or not out[-1].endswith("a")):
                out.append("a")
            continue
        c = AR_TO_LATIN.get(ch, "")
        if "\u0651" in d and c:
            c = c + c
        out.append(c)
        if "\u064E" in d:
            out.append("a")
        elif "\u0650" in d:
            out.append("i")
        elif "\u064F" in d:
            out.append("u")
    s = re.sub(r"[^a-z0-9]+", "", "".join(out).lower())
    s = re.sub(r"([aeiou])\1+", r"\1", s)
    return s or "verb"


def make_past_present_slug(past_ar: str, pres_ar: str) -> str:
    """Create a clean phonetic ASCII past-present slug such as 'shirib-bishrab'."""
    return f"{phon_slug(past_ar)}-{phon_slug(pres_ar)}"


# ---------------------------------------------------------------------------
# Arabic root extraction
# ---------------------------------------------------------------------------

# Known H_a hollow middle radicals (default و unless specifically ي)
HA_YA_ROOTS = {"بات": "ي", "غار": "ي", "بان": "ي", "هاب": "ي"}

# Special Form 8 assimilated C1 roots (اِصْطاد -> ص.ي.د, اِزْداد -> ز.ي.د, اِضْطَرّ -> ض.ر.ر, اِدَّعى -> د.ع.ي)
F8_ROOT_OVERRIDES = {
    "اصطاد": "ص.ي.د",
    "ازداد": "ز.ي.د",
    "اضطر":  "ض.ر.ر",
    "ادعى":  "د.ع.ي",
    "اتخذ":  "أ.خ.ذ",
    "اتحد":  "و.ح.د",
    "اتصل":  "و.ص.ل",
    "اتفق":  "و.ف.ق",
    "اتضح":  "و.ض.ح",
    "اتهم":  "و.ه.م",
    "اتكل":  "و.ك.ل",
    "احتاج": "ح.و.ج",
    "احتار": "ح.ي.ر",
    "اختار": "خ.ي.ر",
    "ارتاح": "ر.و.ح",
    "اشتاق": "ش.و.ق",
    "احتال": "ح.ي.ل",
    "اعتاش": "ع.ي.ش",
    "امتاز": "م.ي.ز",
}

F7_HOLLOW_OVERRIDES = {
    "انباع": "ب.ي.ع",
    "انشاف": "ش.و.ف",
    "انصاب": "ص.ي.ب",
    "انهار": "ه.و.ر",
}

F10_HOLLOW_OVERRIDES = {
    "استعار": "ع.و.ر",
    "استفاد": "ف.ي.د",
    "استعاد": "ع.و.د",
    "استضاف": "ض.ي.ف",
    "استقال": "ق.ي.ل",
    "استراح": "ر.و.ح",
    "استشار": "ش.و.ر",
    "استاهل": "أ.ه.ل",
    "استريح": "ر.و.ح",
    "استنى":  "أ.ن.ي",
    "استحى":  "ح.ي.ي",
    "استجاب": "ج.و.ب",
}

HE_NIQQUD_RE = re.compile(r"[\u0591-\u05BD\u05BF-\u05C7]")
HEBREW_GLOSS_OVERRIDES = {
    "67": "נשאר, המשיך",
}
KTIV_MALE_FIXES = (
    ("אֹשֶׁר", "אושר"),
    ("בַּבֹּקֶר", "בבוקר"),
    ("לְאֹרֶךְ", "לאורך"),
    ("בֹּקֶר", "בוקר"),
    ("מְעֻנָּן", "מעונן"),
)


def clean_hebrew_gloss(vid: str, text: str) -> str:
    """Normalize Hebrew verb glosses to clean, consistent modern unvocalized Hebrew."""
    if vid in HEBREW_GLOSS_OVERRIDES:
        return HEBREW_GLOSS_OVERRIDES[vid]
    s = conj.clean_hebrew_tr(text or "")
    for src, dst in KTIV_MALE_FIXES:
        s = s.replace(src, dst)
    s = HE_NIQQUD_RE.sub("", s)
    return re.sub(r"\s+", " ", s).strip()


def extract_root(verb: dict[str, Any]) -> str:
    b = verb["binyan"]
    gz = conj.get_gzarot(verb)
    pat = conj.get_f1_pattern(verb) if b == 1 else ""
    bare = conj.strip_diac(verb["arabic"])
    bare_norm = bare.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")

    if b == 1:
        if pat == "IRREG":
            return "ج.ي.أ"
        if "כפולים" in gz and len(bare) == 2:
            return f"{bare[0]}.{bare[1]}.{bare[1]}"
        if 'ע"ו/ע"י' in gz and len(bare) == 3:
            if pat == "H_u":
                mid = "و"
            elif pat == "H_i":
                mid = "ي"
            else:
                mid = HA_YA_ROOTS.get(bare, "و")
            return f"{bare[0]}.{mid}.{bare[2]}"
        if 'ל"י/ל"א' in gz and len(bare) == 3:
            c1 = "أ" if bare[0] in ("أ", "ا") else bare[0]
            end = "أ" if pat == "FW_aa" and bare in ("قرا", "بدا", "قرأ", "بدأ") else "ي"
            return f"{c1}.{bare[1]}.{end}"
        if len(bare) == 3:
            c1 = "أ" if bare[0] in ("أ", "ا") else bare[0]
            return f"{c1}.{bare[1]}.{bare[2]}"

    if b == 2:
        if "מרובע" in gz:
            letters = list(bare)
            if letters[-1] == "ى":
                letters[-1] = "ي"
            return ".".join(letters)
        if len(bare) == 3:
            c1 = "أ" if bare[0] in ("أ", "ا") else bare[0]
            c3 = "ي" if bare[2] in ("ى", "ا") else bare[2]
            return f"{c1}.{bare[1]}.{c3}"

    if b == 3:
        # C1 + ا + C2 + C3
        if len(bare) == 4 and bare[1] == "ا":
            c3 = "ي" if bare[3] == "ى" else bare[3]
            return f"{bare[0]}.{bare[2]}.{c3}"

    if b == 4:
        # Strip initial أ
        stem = bare[1:] if bare[0] in ("أ", "ا", "إ") else bare
        if "כפולים" in gz and len(stem) == 2:
            return f"{stem[0]}.{stem[1]}.{stem[1]}"
        if 'ע"ו/ע"י' in gz and len(stem) == 3:
            mid = "و" if stem in ("راد", "هان", "دام", "عان") else "ي"
            return f"{stem[0]}.{mid}.{stem[2]}"
        if len(stem) == 3:
            c3 = "ي" if stem[2] == "ى" else stem[2]
            return f"{stem[0]}.{stem[1]}.{c3}"

    if b == 5:
        stem = bare[1:] if bare.startswith("ت") else bare
        if "מרובע" in gz:
            return ".".join(list(stem))
        if len(stem) == 3:
            c3 = "ي" if stem[2] in ("ى", "ا") else stem[2]
            return f"{stem[0]}.{stem[1]}.{c3}"

    if b == 6:
        # ت + C1 + ا + C2 + C3
        stem = bare[1:] if bare.startswith("ت") else bare
        if len(stem) == 4 and stem[1] == "ا":
            c3 = "ي" if stem[3] == "ى" else stem[3]
            return f"{stem[0]}.{stem[2]}.{c3}"

    if b == 7:
        if bare_norm == "اتاكل":
            return "أ.ك.ل"
        if bare_norm in F7_HOLLOW_OVERRIDES:
            return F7_HOLLOW_OVERRIDES[bare_norm]
        stem = bare_norm[2:] if bare_norm.startswith("ان") else bare_norm
        if "כפולים" in gz and len(stem) == 2:
            return f"{stem[0]}.{stem[1]}.{stem[1]}"
        if len(stem) == 3:
            c3 = "ي" if stem[2] == "ى" else stem[2]
            return f"{stem[0]}.{stem[1]}.{c3}"

    if b == 8:
        if bare_norm in F8_ROOT_OVERRIDES:
            return F8_ROOT_OVERRIDES[bare_norm]
        stem = bare_norm[1:] if bare_norm.startswith("ا") else bare_norm
        # C1 + ت + C2 + C3 (or C1 + ت + C2 for geminate)
        if len(stem) == 4 and stem[1] in ("ت", "ط", "د"):
            c3 = "ي" if stem[3] == "ى" else stem[3]
            return f"{stem[0]}.{stem[2]}.{c3}"
        if "כפולים" in gz and len(stem) == 3 and stem[1] in ("ت", "ط"):
            return f"{stem[0]}.{stem[2]}.{stem[2]}"

    if b == 11:
        letters = list(bare)
        if letters and letters[-1] == "ى":
            letters[-1] = "ي"
        return ".".join(letters)

    if b == 12:
        stem = bare[1:] if bare.startswith("ت") else bare
        return ".".join(list(stem))

    if b == 14:
        stem = bare[1:] if bare[0] in ("ا", "إ", "أ") else bare
        return ".".join(list(stem))

    if b == 9:
        stem = bare_norm[1:] if bare_norm.startswith("ا") else bare_norm
        if len(stem) == 3:
            return f"{stem[0]}.{stem[1]}.{stem[2]}"

    if b == 10:
        if bare_norm in F10_HOLLOW_OVERRIDES:
            return F10_HOLLOW_OVERRIDES[bare_norm]
        stem = bare_norm[3:] if bare_norm.startswith("است") else bare_norm
        if "כפולים" in gz and len(stem) == 2:
            return f"{stem[0]}.{stem[1]}.{stem[1]}"
        if len(stem) == 3:
            c3 = "ي" if stem[2] == "ى" else stem[2]
            return f"{stem[0]}.{stem[1]}.{c3}"

    return ".".join(list(bare))


# ---------------------------------------------------------------------------
# Course booklet membership map (binyan, norm_ar) -> booklet page
# ---------------------------------------------------------------------------

BOOKLET_TABLE_MAP: dict[tuple[int, str], int] = {}

_BOOKLET_RAW = [
    # F1 p.5-6
    (1, 5, "شرب"),
    *[(1, 6, w) for w in [
        "فهم","وقع","عمل","شلح","شبع","ربح","كسب","خسر","قلق","زعل","كره","ركب",
        "طلع","زهق","لحق","نزل","حلم","وقف","فرح","فشل","تعب","سمع","سهر","لبس",
        "وصل","قبل","يئس","يأس","لعب","هلك",
    ]],
    # F1 p.8-9
    (1, 8, "عزف"),
    *[(1, 9, w) for w in [
        "عزم","حلف","سرق","فقد","غصب","حسب","حرق","غسل","عرض","خبز","حجز","قفز",
        "كتب","عرف","عجن","كذب","وعد","غلب","دفن","قلب","هدم",
    ]],
    # F1 p.10
    *[(1, 10, w) for w in [
        "درس","حضن","عبط","غدر","طبخ","فطر","رفض","هرب","شرد","عطس","سكن","اخذ",
        "قرط","ربط","دكم","سكت","ركض","اسر","قعد","امر","ضرب","شكر",
    ]],
    # F1 p.11
    (1, 11, "اكل"),
    # F1 p.12
    *[(1, 12, w) for w in [
        "سال","سبح","قطع","مزح","حضر","مسح","دفع","مدح","شرح","طمح","فتح","قرا",
        "نصح","نجح","فضح","رفع","جرح","جمع","فحص",
    ]],
    # F1 p.13-15 Hollow
    *[(1, 13, w) for w in ["راح","شاف","كان","فات","زار","قام","دار","مات","قال"]],
    *[(1, 14, w) for w in ["بات","خاف","نام"]],
    *[(1, 15, w) for w in [
        "عاش","جاب","صار","باع","زاد","دار","قام","صاد","مال","قاس","طار","سال",
        "شال","صاب","صاح",
    ]],
    # F1 p.16-17 Final-Weak & Irreg
    *[(1, 16, w) for w in [
        "حكى","مشى","شوى","ضوى","بدا","مضى","رمى","قضى","بقى","طفا","بنى","بكى",
        "كوى","شفى","جلى",
    ]],
    *[(1, 17, w) for w in ["نسي","رضي","فضي","حفي","اجا","اجى"]],
    # F1 p.18-19 Geminates
    *[(1, 18, w) for w in [
        "حب","سب","كب","ذل","حس","خس","حل","حك","عد","رن","لم","مد","شم","هد",
        "فك","زت","شد","سد","لف",
    ]],
    *[(1, 19, w) for w in ["رد","نط","حط","عض"]],
    # F2 p.20-21,23
    (2, 20, "فكر"),
    *[(2, 21, w) for w in [
        "سمم","وقف","اجر","شغل","بين","وصى","تعب","غنى","شمر","بطل","كمل","جدد",
        "عدل","صور","نظف","غير","سهل","طول","فرح","سجل","عمر","اسس","فرق","فضل",
        "صدق","وسع","سوى","حوش","قسم","خلص","خلط","رتب","قرر","قرب","روح","علم",
    ]],
    (2, 23, "اجل"),
    # F3 p.22
    *[(3, 22, w) for w in [
        "حاول","سامح","جاوب","عارض","عامل","قاوم","عاتب","ناقش","تابع","لاحظ",
        "فارق","ساعد","صادف","وافق","شاور","ساوى","عالج","راجع","حافظ","رافق",
    ]],
    # F4 p.23
    *[(4, 23, w) for w in [
        "اجبر","اعطى","اقنع","انقذ","افلس","اسلم","ارسل","اعلن","اثبت","انهى",
        "احرج","اضرب",
    ]],
    # F5 p.24
    *[(5, 24, w) for w in [
        "تريح","تاخر","تعشى","تطلع","تبسم","تزوج","تهنى","تنفس","تطلق","تغدى",
        "توفق","تاسف","تعلم","تمنى","تطمن","تعود","تجوز",
    ]],
    # F6 p.25
    *[(6, 25, w) for w in [
        "تنازل","تزاعل","تعاطف","تقاسم","تفاهم","تراجع","تفاجا","تلاعب","تسابق",
        "تشاور","تقاتل","تقابل","تناقش","تعامل","تعاون","تصالح",
    ]],
    # F7 p.26
    (7, 26, "انجبر"),
    # F8 p.26-27
    (8, 26, "اشتغل"),
    *[(8, 27, w) for w in [
        "اشترك","اشتبك","احتار","اعتقد","اعتذر","انتقد","انتهى","اتصل","انتقل",
        "اشترى","اشتاق","اشتكى","احتاج","اعترف","اعتمد","اعتبر","اعتنى","اتفق",
    ]],
    # F10 p.27
    (10, 27, "استعمل"),
]

for _b, _pg, _w in _BOOKLET_RAW:
    BOOKLET_TABLE_MAP[(_b, conj.norm_bare(_w))] = _pg


def main() -> None:
    all_verbs = json.loads((DATA_DIR / "all_verbs.json").read_text(encoding="utf-8"))
    freq_path = DATA_DIR / "source" / "verb_frequencies.json"
    freq_map: dict[str, dict[str, Any]] = json.loads(freq_path.read_text(encoding="utf-8")) if freq_path.exists() else {}
    senses_path = DATA_DIR / "source" / "curated_senses.json"
    raw_senses_map: dict[str, dict[str, Any]] = json.loads(senses_path.read_text(encoding="utf-8")) if senses_path.exists() else {}
    variants_path = DATA_DIR / "source" / "curated_variants.json"
    variants_map: dict[str, list[dict[str, str]]] = json.loads(variants_path.read_text(encoding="utf-8")) if variants_path.exists() else {}
    relations_path = DATA_DIR / "source" / "curated_relations.json"
    relations_map: dict[str, dict[str, list[str]]] = json.loads(relations_path.read_text(encoding="utf-8")) if relations_path.exists() else {}
    glosses_path = DATA_DIR / "source" / "curated_glosses.json"
    glosses_map: dict[str, str] = json.loads(glosses_path.read_text(encoding="utf-8")) if glosses_path.exists() else {}
    deriv_engine = deriv.DerivationEngine()

    # Pre-compute conjugations and assign clean past-present slugs (most frequent verb wins base slug on rare collisions)
    conj_by_id: dict[str, dict[str, Any]] = {str(v["id"]): conj.conjugate_verb(v) for v in all_verbs}
    slug_by_id: dict[str, str] = {}
    enriched: list[dict[str, Any]] = []
    seen_slugs: set[str] = set()

    ordered_for_slugs = sorted(
        all_verbs,
        key=lambda x: (freq_map.get(str(x["id"]), {}).get("rank", 9999), x["binyan"], str(x["id"])),
    )
    for v in ordered_for_slugs:
        vid = str(v["id"])
        c = conj_by_id[vid]
        base_slug = make_past_present_slug(c["past"]["3ms"]["ar"], c["present"]["3ms"]["ar"])
        slug = base_slug
        n = 2
        while slug in seen_slugs:
            slug = f"{base_slug}-{n}"
            n += 1
        seen_slugs.add(slug)
        slug_by_id[vid] = slug

    # Pass 1: build enriched objects with conjugations, roots, booklet flags, senses, variants & derivations
    by_root: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for v in all_verbs:
        vid = str(v["id"])
        slug = slug_by_id[vid]
        root = extract_root(v)
        b = v["binyan"]
        nb = conj.norm_bare(v["arabic"])
        b_page = BOOKLET_TABLE_MAP.get((b, nb))
        # Distinguish `نصح` (S_aa = ייעץ in booklet p.12 vs S_ia = שמן not in booklet)
        if b == 1 and nb == "نصح" and conj.get_f1_pattern(v) != "S_aa":
            b_page = None
        if b == 1 and nb == "شفي" and conj.get_f1_pattern(v) != "FW_ai":
            b_page = None
        if b == 1 and nb == "سال":
            # Both سَأَل (p.12) and سال (p.15) are in the booklet
            b_page = 12 if conj.get_f1_pattern(v) == "S_aa" else 15
        if b == 1 and nb == "دار":
            b_page = 13 if conj.get_f1_pattern(v) == "H_u" else 15
        if b == 1 and nb == "قام":
            b_page = 13 if conj.get_f1_pattern(v) == "H_u" else 15

        # Build clean, categorized derivations (masdar + 7 derivation categories)
        tmp_verb = {**v, "root": root}
        masdars, derived_nouns = deriv_engine.build_for_verb(tmp_verb)

        # Clean any Arabic combining shadda from Hebrew transliteration fields (mobile font safety)
        for lst in (masdars, derived_nouns):
            for entry in lst:
                if entry.get("transliteration"):
                    entry["transliteration"] = conj.clean_hebrew_tr(entry["transliteration"])

        # Curated structured pronunciation / spelling / conjugation variants
        variants_list = [
            {
                "ar": item.get("ar", "").strip(),
                "tr": conj.clean_hebrew_tr(item.get("tr", "").strip()),
                "note": conj.clean_hebrew_tr(item.get("note", "").strip()),
            }
            for item in variants_map.get(vid, [])
            if item.get("ar", "").strip() and item.get("note", "").strip()
        ]

        finfo = freq_map.get(vid, {})
        conj_data = conj_by_id[vid]
        raw_s = raw_senses_map.get(vid)
        senses_clean = None
        if raw_s:
            senses_clean = {
                "senses": [
                    {
                        **s,
                        "pattern_tr": conj.clean_hebrew_tr(s.get("pattern_tr", "")),
                        "he": conj.clean_hebrew_tr(s.get("he", "")),
                        "examples": [
                            {
                                "ar": ex.get("ar", ""),
                                "tr": conj.clean_hebrew_tr(ex.get("tr", "")),
                                "he": conj.clean_hebrew_tr(ex.get("he", "")),
                            }
                            for ex in s.get("examples", [])
                        ],
                    }
                    for s in raw_s.get("senses", [])
                ],
                "participle_notes": [
                    {
                        "form_ar": pn.get("form_ar", ""),
                        "form_tr": conj.clean_hebrew_tr(pn.get("form_tr", "")),
                        "he": conj.clean_hebrew_tr(pn.get("he", "")),
                    }
                    for pn in raw_s.get("participle_notes", [])
                ],
                "auxiliary_use": (
                    {
                        "pattern_ar": raw_s["auxiliary_use"].get("pattern_ar", ""),
                        "pattern_tr": conj.clean_hebrew_tr(raw_s["auxiliary_use"].get("pattern_tr", "")),
                        "he": conj.clean_hebrew_tr(raw_s["auxiliary_use"].get("he", "")),
                    }
                    if raw_s.get("auxiliary_use") else None
                ),
                "usage_note_he": conj.clean_hebrew_tr(raw_s.get("usage_note_he") or ""),
            }
        item = {
            "id": vid,
            "binyan": v["binyan"],
            "arabic": v["arabic"],
            "present": v["present"],
            "grammar": v["grammar"],
            "hebrew": clean_hebrew_gloss(vid, glosses_map.get(vid) or v.get("hebrew", "")),
            "transliteration": conj_data["past"]["3ms"]["tr"],
            "variants_list": variants_list,
            "slug": slug,
            "root": root,
            "freq_rank": finfo.get("rank", 9999),
            "freq_score": finfo.get("score", 0.0),
            "in_booklet": b_page is not None,
            "booklet_page": b_page,
            "conjugation": conj_data,
            "senses_data": senses_clean,
            "masdar": masdars,
            "derived_words": derived_nouns,
            "syn_ant": [],
            "related_verbs": [],
        }
        enriched.append(item)
        by_root[root].append(item)

    # Pass 2: attach curated symmetric synonyms/antonyms & sibling verbs sharing the same root
    by_id = {str(x["id"]): x for x in enriched}
    for item in enriched:
        vid = str(item["id"])
        rel_entry = relations_map.get(vid, {})
        clean_sa = []
        seen_tids: set[str] = set()
        for rel_key, rel_label in (("syn", "נרדפת"), ("ant", "הפך")):
            targets = [
                by_id[tid]
                for tid in rel_entry.get(rel_key, [])
                if tid in by_id and tid != vid and tid not in seen_tids
            ]
            targets.sort(key=lambda t: (t["freq_rank"], t["slug"]))
            for tgt in targets:
                seen_tids.add(str(tgt["id"]))
                tc = tgt["conjugation"]
                clean_sa.append({
                    "arabic": f"{tc['past']['3ms']['ar']} / {tc['present']['3ms']['ar']}",
                    "transliteration": f"{tc['past']['3ms']['tr']} / {tc['present']['3ms']['tr']}",
                    "hebrew": tgt["hebrew"],
                    "relation": rel_label,
                    "verb_slug": tgt["slug"],
                })
        item["syn_ant"] = clean_sa

        sibs = [
            {
                "slug": other["slug"],
                "binyan": other["binyan"],
                "arabic": other["arabic"],
                "present": other["present"],
                "hebrew": other["hebrew"],
            }
            for other in by_root[item["root"]]
            if other["slug"] != item["slug"]
        ]
        sibs.sort(key=lambda x: (x["binyan"] if x["binyan"] > 0 else 99, x["slug"]))
        item["related_verbs"] = sibs

    # Sort globally by spoken Palestinian/Levantine frequency rank (most frequent first)
    enriched.sort(key=lambda x: (x["freq_rank"], x["binyan"], x["slug"]))

    out_path = DATA_DIR / "enriched_verbs.json"
    out_path.write_text(json.dumps(enriched, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Summary stats
    n_booklet = sum(1 for x in enriched if x["in_booklet"])
    n_variants = sum(1 for x in enriched if x["variants_list"])
    total_variants = sum(len(x["variants_list"]) for x in enriched)
    n_masdar = sum(1 for x in enriched if x["masdar"])
    n_derived = sum(1 for x in enriched if x["derived_words"])
    n_syn = sum(1 for x in enriched if x["syn_ant"])
    total_syn_ant = sum(len(x["syn_ant"]) for x in enriched)
    n_siblings = sum(1 for x in enriched if x["related_verbs"])
    n_senses = sum(1 for x in enriched if x.get("senses_data"))
    print(f"Enriched {len(enriched)} verbs -> {out_path.name} ({out_path.stat().st_size / 1e6:.2f} MB)")
    print(f"  In booklet tables:     {n_booklet}")
    print(f"  With curated senses:   {n_senses}")
    print(f"  With curated variants: {n_variants} ({total_variants} entries)")
    print(f"  With verbal noun:      {n_masdar}")
    print(f"  With derived nouns:    {n_derived}")
    print(f"  With syn/antonyms:     {n_syn} ({total_syn_ant} links)")
    print(f"  With same-root verbs:  {n_siblings} (across {len(by_root)} unique roots)")


if __name__ == "__main__":
    main()
