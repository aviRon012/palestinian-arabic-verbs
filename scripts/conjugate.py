# -*- coding: utf-8 -*-
"""Spoken Palestinian Arabic 10-pronoun verb conjugation engine.

Generates full, vocalized conjugation tables for all 1,402 canonical 3ms verbs
across Forms 1-10 (plus quadriliterals and irregular verbs):
  - Past (10 pronouns)
  - Negated Past (10 pronouns, مَـ...ـش)
  - Present / Indicative (10 pronouns, بِـ)
  - Negated Present (10 pronouns, مَـ...ـش)
  - Future / Subjunctive (10 pronouns, bare stem used after رَح / بِدّي / لازِم)
  - Imperative (2ms, 2fs, 2mp) + Negated Imperative (لا + subjunctive)
  - Active Participle (بيנוני פועל: m.sg, f.sg, pl — plus فَعْلان where applicable)
  - Automatic Hebrew transliteration for every conjugated form.

Dialect conventions follow Spoken Palestinian Arabic (aligned with the course booklet):
  - 10 pronouns: أنا، إنتَ، إنتِ، هو، هي، إحنا، إنتو، إنتن، هم، هن
  - 2fs past ends in -تِ; 1s/2ms past ends in -ِت (or -يت for geminate/final-weak)
  - 3ms present uses بِـ without ي (e.g. بِشْرَب، بِدْرُس، بِفَكِّر)
  - Geminates take -يت in 1st/2nd person past (حَبّيت، رَدّيت، اِهْتَمّيت، اِحْمَرّيت)
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any

# Unicode Arabic diacritics
FATHA = "\u064E"
DAMMA = "\u064F"
KASRA = "\u0650"
SUKUN = "\u0652"
SHADDA = "\u0651"
DIAC_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")

PRONOUNS = [
    ("1s",  "أنا",   "אני"),
    ("2ms", "إنتَ",  "אתה"),
    ("2fs", "إنتِ",  "את"),
    ("3ms", "هو",    "הוא"),
    ("3fs", "هي",    "היא"),
    ("1p",  "إحنا",  "אנחנו"),
    ("2mp", "إنتو",  "אתם"),
    ("2fp", "إنتن",  "אתן"),
    ("3mp", "هم",    "הם"),
    ("3fp", "هن",    "הן"),
]

IMP_PRONOUNS = [
    ("2ms", "إنتَ", "אתה"),
    ("2fs", "إنتِ", "את"),
    ("2mp", "إنتو", "אתם"),
    ("2fp", "إنتن", "אתן"),
]

F1_PAT_BY_HE = {
    "פַעַל / בִּפְעִל": "S_ai",
    "פַעַל / בִּפְעֻל": "S_au",
    "פִעִל / בִּפְעַל": "S_ia",
    "פַעַל / בִּפְעַל": "S_aa",
    "פִעִל / בִּפְעִל": "S_ii",
    "רַאח / בִּרוּח":   "H_u",
    "עַאש / בִּעִיש":   "H_i",
    "נַאם / בִּנַאם":   "H_a",
    "חַכַּא / בִּחְכִּי": "FW_ai",
    "נִסִי / בִּנְסַא": "FW_ia",
    "קַרַא / בִּקְרַא": "FW_aa",
    "חַבּ / בִּחִבּ":   "G_i",
    "חַט / בִּחֻט":     "G_u",
    "צַ׳ל / בִּצַ׳ל":   "G_a",
    "וִצִל / בּוּצַל":  "W_ia",
    "וַעַד / בּוּעִד":  "W_ai",
    "אַכַּל / בּוּכִּל": "HAMZA",
    "אִגַ׳א / בִּיגִ׳י": "IRREG",
}

# Feeling/stative verbs commonly using the فَعْلان participle in Spoken Palestinian
FALAN_PARTICIPLES: dict[str, tuple[str, str, str]] = {
    "تعب":  ("تَعْبان",  "تَعْبانِة",  "تَعْبانين"),
    "زهق":  ("زَهْقان",  "زَهْقانِة",  "زَهْقانين"),
    "زعل":  ("زَعْلان",  "زَعْلانِة",  "زَعْلانين"),
    "شبع":  ("شَبْعان",  "شَبْعانِة",  "شَبْعانين"),
    "عطش":  ("عَطْشان",  "عَطْشانِة",  "عَطْشانين"),
    "جاع":  ("جوعان",   "جوعانِة",   "جوعانين"),
    "خسر":  ("خَسْران",  "خَسْرانِة",  "خَسْرانين"),
    "فرح":  ("فَرْحان",  "فَرْحانِة",  "فَرْحانين"),
    "غلط":  ("غَلْطان",  "غَلْطانِة",  "غَلْطانين"),
    "خجل":  ("خَجْلان",  "خَجْلانِة",  "خَجْلانين"),
    "قلق":  ("قَلْقان",  "قَلْقانِة",  "قَلْقانين"),
    "نعس":  ("نَعْسان",  "نَعْسانِة",  "نَعْسانين"),
    "برد":  ("بَرْدان",  "بَرْدانِة",  "بَرْدانين"),
    "سكر":  ("سَكْران",  "سَكْرانِة",  "سَكْرانين"),
    "دفي":  ("دَفْيان",  "دَفْيانِة",  "دَفْيانين"),
    "فهم":  ("فَهْمان",  "فَهْمانِة",  "فَهْمانين"),
    "كره":  ("كَرْهان",  "كَرْهانِة",  "كَرْهانين"),
    "هلك":  ("هَلْكان",  "هَلْكانِة",  "هَلْكانين"),
    "ندم":  ("نَدْمان",  "نَدْمانِة",  "نَدْمانين"),
    "غضب":  ("غَضْبان",  "غَضْبانِة",  "غَضْبانين"),
    "سهر":  ("سَهْران",  "سَهْرانِة",  "سَهْرانين"),
    "كسل":  ("كَسْلان",  "كَسْلانِة",  "كَسْلانين"),
    "ربح":  ("رَبْحان",  "رَبْحانِة",  "رَبْحانين"),
    "تلف":  ("تَلْفان",  "تَلْفانِة",  "تَلْفانين"),
    "خرب":  ("خَرْبان",  "خَرْبانِة",  "خَرْبانين"),
    "عتب":  ("عَتْبان",  "عَتْبانِة",  "عَتْبانين"),
    "حزن":  ("حَزْنان",  "حَزْنانِة",  "حَزْنانين"),
}

# ---------------------------------------------------------------------------
# PASSIVE PARTICIPLE ELIGIBILITY ("where they exist")
# ---------------------------------------------------------------------------
# Forms 7, 9, Q2 (12), and Q4 (14) are passive/reflexive/intransitive -> never take a passive participle.
# Forms 5 & 6 are reflexive/reciprocal by default -> only curated transitive/attested IDs.
PASSIVE_ALLOW_F5_F6 = {
    "3428",  # تْبَنَّى -> مِتْبَنَّى (מְאוּמָּץ)
    "3502",  # تْوَقَّع -> مِتْوَقَّع (צָפוּי)
    "6010",  # تْطَلَّب -> مِتْطَلَّب (נִדְרָשׁ)
    "7985",  # تْخَيَّل -> مِتْخَيَّل (מְדֻמְיָן)
}

# Form 8: only transitive / attested verbs (most Form 8 verbs are reflexive/intransitive)
PASSIVE_ALLOW_F8 = {
    "897", "1405", "1416", "1727", "2397", "4622", "4826", "4834",
    "5123", "5201", "5229", "5302", "5643", "5674", "6078", "6151",
    "6234", "6235", "6241", "6250", "6341", "6345", "6440", "6816",
    "6876", "6935", "7853", "8348", "8653", "8718", "9055", "9059",
    "9196", "9245",
}

# Form 10: only transitive / attested verbs
PASSIVE_ALLOW_F10 = {
    "1445", "2277", "2525", "3722", "4211", "4728", "4999", "5446",
    "5448", "5449", "5738", "6159", "6826", "7318", "7368", "7510",
    "7533", "7945", "8236", "8811", "8849", "8851", "8860", "8873",
    "9564",
}

# Forms 1, 2, 3, 4: exclude genuinely intransitive / stative / weather / animal-sound verbs
PASSIVE_EXCLUDE_F1 = {
    "67", "70", "151", "222", "247", "263", "267", "315", "342", "355", "356",
    "404", "410", "421", "424", "426", "431", "552", "758", "960", "968",
    "1059", "1060", "1111", "1124", "1181", "1348", "1358", "1378", "1725",
    "1781", "1946", "1948", "2204", "2273", "2336", "2450", "2506", "2728",
    "2749", "2769", "2902", "2991", "3014", "3024", "3025", "3028", "3045",
    "3071", "3095", "3099", "3100", "3102", "3164", "3431", "3432", "3480",
    "3530", "3727", "3739", "3740", "3779", "3843", "4018", "4019", "4061",
    "4084", "4120", "4159", "4167", "4232", "4239", "4246", "4327", "4328",
    "4364", "4470", "4694", "4744", "4774", "4820", "4862", "4903", "4917",
    "4948", "5000", "5001", "5003", "5008", "5010", "5013", "5014", "5020",
    "5037", "5038", "5041", "5072", "5081", "5087", "5090", "5146", "5233",
    "5246", "5249", "5355", "5361", "5578", "5585", "5684", "5725", "5727",
    "5756", "5757", "5758", "5768", "5769", "5771", "5772", "5773", "5774",
    "5834", "5835", "5917", "5918", "6015", "6016", "6102", "6103", "6114",
    "6140", "6150", "6190", "6216", "6243", "6276", "6404", "6421", "6500",
    "6529", "6620", "6649", "6702", "6712", "6754", "6837", "6847", "6885",
    "6891", "7076", "7164", "7180", "7277", "7311", "7379", "7405", "7416",
    "7424", "7463", "7480", "7481", "7691", "7766", "7796", "7799", "7800",
    "7805", "7906", "7911", "7912", "7932", "7942", "7946", "7954", "8022",
    "8038", "8083", "8122", "8140", "8171", "8173", "8185", "8197", "8408",
    "8454", "8463", "8602", "8626", "8790", "8810", "8824", "8895", "8908",
    "8910", "8921", "8925", "8927", "8928", "8939", "8946", "8949", "8950",
    "9079", "9217", "9224", "9262", "9293", "9397", "9503", "9506", "9524",
    "9541", "9574", "9640",
    "booklet-04", "booklet-09", "booklet-11", "booklet-12", "booklet-14",
    "corpus-16",
}

PASSIVE_EXCLUDE_F2 = {
    "1198", "1218", "2349", "2466", "2732", "2767", "2768", "2997", "3248",
    "3375", "3603", "3610", "4227", "4247", "4814", "4922", "5247", "5490",
    "5546", "5591", "5639", "5667", "5668", "5671", "5833", "6251", "6321",
    "6350", "6385", "6522", "6523", "6602", "6676", "6711", "6788", "7075",
    "7118", "7386", "7433", "7483", "7503", "7668", "7996", "8007", "8082",
    "8101", "8225", "8486", "8543", "8702", "8703", "8876", "9073", "9105",
    "9344", "corpus-10",
}

PASSIVE_EXCLUDE_F3 = {
    "89", "157", "1482", "2715", "4029", "4859", "4871", "5678", "5783",
    "5785", "5788", "6486", "6518", "6528", "6588", "7048", "7392", "7926",
    "8003", "8070", "8978", "9203", "9216", "9388", "9672",
}

PASSIVE_EXCLUDE_F4 = {
    "406", "2981", "3103", "3286", "4992", "5076", "5420", "5919", "5942",
    "7385", "7940", "9247", "booklet-28", "corpus-07", "corpus-08",
}


def has_passive_participle(verb: dict[str, Any]) -> bool:
    """Return True if this verb forms a real Passive Participle (بيנוני פעול) in Palestinian Arabic."""
    b = verb["binyan"]
    vid = str(verb["id"])
    if b in (7, 9, 12, 14):
        return False
    if b in (5, 6):
        return vid in PASSIVE_ALLOW_F5_F6
    if b == 8:
        return vid in PASSIVE_ALLOW_F8
    if b == 10:
        return vid in PASSIVE_ALLOW_F10
    if b == 1:
        return vid not in PASSIVE_EXCLUDE_F1
    if b in (2, 11):
        return vid not in PASSIVE_EXCLUDE_F2
    if b == 3:
        return vid not in PASSIVE_EXCLUDE_F3
    if b == 4:
        return vid not in PASSIVE_EXCLUDE_F4
    return False


def strip_diac(s: str) -> str:
    return DIAC_RE.sub("", s or "")


def norm_bare(s: str) -> str:
    return (
        strip_diac(s)
        .replace("أ", "ا")
        .replace("إ", "ا")
        .replace("آ", "ا")
        .replace("ى", "ي")
    )


def get_f1_pattern(verb: dict[str, Any]) -> str:
    for g in verb.get("grammar", []):
        if g in F1_PAT_BY_HE:
            return F1_PAT_BY_HE[g]
    return ""


def get_gzarot(verb: dict[str, Any]) -> set[str]:
    gz = {"שלמים", 'ע"ו/ע"י', 'ל"י/ל"א', "כפולים", 'פ"ו', 'פ"א', "מרובע", "חריג"}
    return {g for g in verb.get("grammar", []) if g in gz}


def vocalize_f1_past(arabic: str, pattern: str) -> str:
    """Ensure a Form 1 3ms past lemma has clean, consistent Palestinian vocalization."""
    bare = strip_diac(arabic)
    # Normalize bare initial ا on 3-letter Form 1 verbs (e.g. اذى -> أذى)
    if len(bare) == 3 and bare[0] == "ا" and pattern != "IRREG":
        bare = "أ" + bare[1:]
    if pattern == "IRREG":
        return "إِجا"
    if pattern == "HAMZA":
        c = list(bare)
        return f"أَ{c[1]}َ{c[2]}"
    if pattern in ("S_ai", "S_au", "S_aa", "W_ai"):
        c = list(bare)
        if len(c) == 3:
            return f"{c[0]}{FATHA}{c[1]}{FATHA}{c[2]}"
    if pattern in ("S_ia", "S_ii", "W_ia"):
        c = list(bare)
        if len(c) == 3:
            if c[2] in ("ى", "ي"):  # doubly weak e.g. وعي
                return f"{c[0]}{KASRA}{c[1]}{KASRA}ي"
            return f"{c[0]}{KASRA}{c[1]}{KASRA}{c[2]}"
    if pattern in ("H_u", "H_i", "H_a"):
        c = list(bare)
        if len(c) == 3:
            return f"{c[0]}ا{c[2]}"
    if pattern == "FW_ai":
        c = list(bare)
        if len(c) == 3:
            end = "ى" if c[2] in ("ى", "ي", "ا", "أ") else c[2]
            return f"{c[0]}{FATHA}{c[1]}{FATHA}{end}"
    if pattern == "FW_ia":
        c = list(bare)
        if len(c) == 3:
            return f"{c[0]}{KASRA}{c[1]}{KASRA}ي"
    if pattern == "FW_aa":
        c = list(bare)
        if len(c) == 3:
            end = "ا" if c[2] in ("ا", "أ", "ى") else c[2]
            return f"{c[0]}{FATHA}{c[1]}{FATHA}{end}"
    if pattern in ("G_i", "G_u", "G_a"):
        c = list(bare)
        if len(c) == 2:
            return f"{c[0]}{FATHA}{c[1]}{SHADDA}"
    return arabic


def _strip_final_vowel_letter(s: str) -> str:
    """Remove trailing weak letter (ى/ا/ي/أ) and any diacritic directly on it."""
    s = re.sub(r"[ىايأ][\u064B-\u065F]*$", "", s)
    # Remove any trailing fatha/kasra/sukun right before adding a vowel suffix
    s = re.sub(r"[\u064E\u064F\u0650\u0652]+$", "", s)
    return s


def _split_last_letter_diac(s: str) -> tuple[str, str, str]:
    """Split vocalized word into (prefix_before_last_cons, last_cons, trailing_diacritics)."""
    m = re.match(r"^(.*?)([\u0621-\u064A])([\u064B-\u065F\u0670]*)$", s)
    if not m:
        return s, "", ""
    return m.group(1), m.group(2), m.group(3)


def _replace_last_short_vowel(s: str, new_v: str) -> str:
    """Replace the vowel on the penultimate consonant (e.g. بِتْرَيَّح -> مِتْرَيِّح)."""
    # Find the last two base letters
    letters = list(re.finditer(r"[\u0621-\u064A][\u064B-\u065F\u0670]*", s))
    if len(letters) < 2:
        return s
    pen = letters[-2]
    chunk = pen.group(0)
    cons = chunk[0]
    has_shadda = SHADDA in chunk
    rep = cons + (SHADDA if has_shadda else "") + new_v
    return s[:pen.start()] + rep + s[pen.end():]


def _drop_penultimate_short_vowel_if_open(s: str) -> str:
    """Optional light syncope for cleaner spoken forms (e.g., شِرِب + وا -> شِرْبوا)."""
    return s


# ---------------------------------------------------------------------------
# PAST TENSE CONJUGATOR
# ---------------------------------------------------------------------------

def conjugate_past(verb: dict[str, Any]) -> dict[str, str]:
    b = verb["binyan"]
    gz = get_gzarot(verb)
    pat = get_f1_pattern(verb) if b == 1 else ""
    ar = vocalize_f1_past(verb["arabic"], pat) if b == 1 else verb["arabic"]
    if b == 3 and ar == "فاجأ":
        ar = "فاجَأ"
    bare = strip_diac(ar)

    # 1. Irregular Form 1 إِجا
    if b == 1 and pat == "IRREG":
        return {
            "1s":  "إِجيت",
            "2ms": "إِجيت",
            "2fs": "إِجيتِ",
            "3ms": "إِجا",
            "3fs": "إِجَت",
            "1p":  "إِجينا",
            "2mp": "إِجيتوا",
            "2fp": "إِجيتِن",
            "3mp": "إِجوا",
            "3fp": "إِجِن",
        }

    # 2. Geminate verbs across ALL Binyanim (including F9 اِحْمَرّ and Q4 اِطْمَأَنّ)
    if "כפולים" in gz or b in (9, 14):
        # Stem ends in Cّ
        stem = ar if ar.endswith(SHADDA) else (ar + SHADDA)
        return {
            "1s":  stem + "يت",
            "2ms": stem + "يت",
            "2fs": stem + "يتِ",
            "3ms": stem,
            "3fs": stem + FATHA + "ت",
            "1p":  stem + "ينا",
            "2mp": stem + "يتوا",
            "2fp": stem + "يتِن",
            "3mp": stem + "وا",
            "3fp": stem + KASRA + "ن",
        }

    # 3. Final-Weak verbs across ALL Binyanim
    if 'ל"י/ל"א' in gz:
        # Distinguish Form 1 FW_ia (نِسِي / رِضِي / بِقِي / وِعِي) from -a ending (حَكى / خَلَّى / اِشْتَرى / تْعَشَّى / تْفاجَأ)
        is_f1_ia = (b == 1 and (pat == "FW_ia" or (pat == "W_ia" and bare.endswith("ي"))))
        base = _strip_final_vowel_letter(ar)
        if is_f1_ia:
            # نِسِي -> stem نِسْ / نِس
            c = list(bare)
            c1, c2 = c[0], c[1]
            s_open = f"{c1}{KASRA}{c2}{SUKUN}"
            s_closed = f"{c1}{KASRA}{c2}"
            return {
                "1s":  s_closed + "يت",
                "2ms": s_closed + "يت",
                "2fs": s_closed + "يتِ",
                "3ms": f"{c1}{KASRA}{c2}{KASRA}ي",
                "3fs": s_open + "يَت",
                "1p":  s_closed + "ينا",
                "2mp": s_closed + "يتوا",
                "2fp": s_closed + "يتِن",
                "3mp": s_open + "يوا",
                "3fp": s_open + "يِن",
            }
        else:
            # Ends in -a (ى / ا / أ) -> حَكيت، حَكَت، حَكوا
            # Ensure base ends cleanly (keep shadda if present, drop vowel on last cons before suffix)
            pre, last_c, d = _split_last_letter_diac(base)
            keep_sh = SHADDA if SHADDA in d else ""
            s = pre + last_c + keep_sh
            return {
                "1s":  s + "يت",
                "2ms": s + "يت",
                "2fs": s + "يتِ",
                "3ms": ar,
                "3fs": s + FATHA + "ت",
                "1p":  s + "ينا",
                "2mp": s + "يتوا",
                "2fp": s + "يتِن",
                "3mp": s + "وا",
                "3fp": s + KASRA + "ن",
            }

    # 4. Hollow verbs across ALL Binyanim (F1, F4, F7, F8, F10)
    if 'ע"ו/ע"י' in gz:
        # Locate the hollow long alif before the final consonant
        m = re.match(r"^(.*?)ا([\u0621-\u064A][\u064B-\u065F]*)$", ar)
        if m:
            before_a, last_c = m.group(1), strip_diac(m.group(2))
            if b == 1:
                short_v = DAMMA if pat == "H_u" else KASRA
            else:
                # F4 (أَراد->أَرَد), F7 (اِنْباع->اِنْبَع), F8 (اِرْتاح->اِرْتَح), F10 (اِسْتَفاد->اِسْتَفَد)
                short_v = FATHA
            # Replace any trailing vowel on the letter right before ا with short_v
            b_pre, b_c, b_d = _split_last_letter_diac(before_a)
            short_stem = b_pre + b_c + (SHADDA if SHADDA in b_d else "") + short_v + last_c
            return {
                "1s":  short_stem + KASRA + "ت",
                "2ms": short_stem + KASRA + "ت",
                "2fs": short_stem + SUKUN + "تِ",
                "3ms": ar,
                "3fs": ar + FATHA + "ت",
                "1p":  short_stem + SUKUN + "نا",
                "2mp": short_stem + SUKUN + "توا",
                "2fp": short_stem + SUKUN + "تِن",
                "3mp": ar + "وا",
                "3fp": ar + KASRA + "ن",
            }

    # 5. Form 1 CiCiC verbs (S_ia, S_ii, W_ia) — syncope of 2nd kasra before vowel suffixes
    if b == 1 and pat in ("S_ia", "S_ii", "W_ia"):
        c = list(bare)
        if len(c) == 3:
            c1, c2, c3 = c
            s_full = f"{c1}{KASRA}{c2}{KASRA}{c3}"
            s_sync = f"{c1}{KASRA}{c2}{SUKUN}{c3}"
            return {
                "1s":  s_full + KASRA + "ت",
                "2ms": s_full + KASRA + "ت",
                "2fs": s_full + SUKUN + "تِ",
                "3ms": s_full,
                "3fs": s_sync + FATHA + "ت",
                "1p":  s_full + SUKUN + "نا",
                "2mp": s_full + SUKUN + "توا",
                "2fp": s_full + SUKUN + "تِن",
                "3mp": s_sync + "وا",
                "3fp": s_sync + KASRA + "ن",
            }

    # 6. All other Sound / Quadriliteral / F1 CaCaC / F2-F8,F10 Sound stems
    return {
        "1s":  ar + KASRA + "ت",
        "2ms": ar + KASRA + "ت",
        "2fs": ar + SUKUN + "تِ",
        "3ms": ar,
        "3fs": ar + FATHA + "ت",
        "1p":  ar + SUKUN + "نا",
        "2mp": ar + SUKUN + "توا",
        "2fp": ar + SUKUN + "تِن",
        "3mp": ar + "وا",
        "3fp": ar + KASRA + "ن",
    }


# ---------------------------------------------------------------------------
# PRESENT (بِـ) & SUBJUNCTIVE (عתיד / תילוי) CONJUGATOR
# ---------------------------------------------------------------------------

def _add_imp_suffixes(stem: str, ends_ya: bool, ends_alif: bool) -> dict[str, str]:
    """Build suffix variants for base (sg), 2fs, pl (mp), fp."""
    if ends_ya:
        # e.g. حْكي / خَلِّي / نادي / عْطي / شْتِري
        root = _strip_final_vowel_letter(stem)
        pre, last_c, d = _split_last_letter_diac(root)
        s = pre + last_c + (SHADDA if SHADDA in d else "")
        return {
            "sg":  stem,
            "2fs": stem,            # بِتِحْكي (no double ي)
            "mp":  s + "وا",        # بِحْكوا / بِخَلّوا
            "fp":  stem + "ن",      # بِحْكين / بِخَلّين
        }
    if ends_alif:
        # e.g. نْسى / قْرا / تْعَشَّى / تْبارى / نْمَحى / سْتَنّى
        root = _strip_final_vowel_letter(stem)
        pre, last_c, d = _split_last_letter_diac(root)
        s = pre + last_c + (SHADDA if SHADDA in d else "")
        return {
            "sg":  stem,
            "2fs": s + "ي",         # بِتِنْسي / بِتِتْعَشّي
            "mp":  s + "وا",        # بِنْسوا / بِتْعَشّوا
            "fp":  s + "ين",        # بِنْسين / بِتْعَشّين
        }
    return {
        "sg":  stem,
        "2fs": stem + "ي",
        "mp":  stem + "وا",
        "fp":  stem + KASRA + "ن",
    }


def conjugate_present_and_subjunctive(verb: dict[str, Any]) -> tuple[dict[str, str], dict[str, str]]:
    b = verb["binyan"]
    gz = get_gzarot(verb)
    pat = get_f1_pattern(verb) if b == 1 else ""
    pres3ms = verb["present"].strip()

    # 1. Irregular Form 1 إِجا
    if b == 1 and pat == "IRREG":
        pres = {
            "1s":  "باجي",
            "2ms": "بْتيجي",
            "2fs": "بْتيجي",
            "3ms": "بيجي",
            "3fs": "بْتيجي",
            "1p":  "بْنيجي",
            "2mp": "بْتيجوا",
            "2fp": "بْتيجِن",
            "3mp": "بيجوا",
            "3fp": "بيجِن",
        }
        subj = {
            "1s":  "آجي",
            "2ms": "تيجي",
            "2fs": "تيجي",
            "3ms": "يجي",
            "3fs": "تيجي",
            "1p":  "نيجي",
            "2mp": "تيجوا",
            "2fp": "تيجِن",
            "3mp": "يجوا",
            "3fp": "يجِن",
        }
        return pres, subj

    # Extract imperfect stem by stripping leading ب + its diacritic
    m = re.match(r"^ب([\u064B-\u065F]*)(.*)$", pres3ms)
    assert m, f"Present must start with ب: {pres3ms}"
    b_vow, imp = m.group(1), m.group(2)

    ends_ya = strip_diac(imp).endswith("ي")
    ends_alif = strip_diac(imp).endswith(("ى", "ا")) and ('ל"י/ל"א' in gz)

    # Special case: Form 1 Initial-Waw (بُوصَل / بُوعِد / بُوعى) & Initial-Hamza (بُوكِل / بُوخُذ)
    # Here pres3ms = بُو + rest (e.g. بُوصَل -> imp = وصَل)
    if b == 1 and pat in ("W_ia", "W_ai", "HAMZA"):
        forms = _add_imp_suffixes(imp, ends_ya, ends_alif)
        # imp starts with و (e.g., وصَل / وكِل / وخُذ)
        pres = {
            "1s":  "بُ" + forms["sg"],
            "2ms": "بْتُ" + forms["sg"],
            "2fs": "بْتُ" + forms["2fs"],
            "3ms": "بُ" + forms["sg"],
            "3fs": "بْتُ" + forms["sg"],
            "1p":  "بْنُ" + forms["sg"],
            "2mp": "بْتُ" + forms["mp"],
            "2fp": "بْتُ" + forms["fp"],
            "3mp": "بُ" + forms["mp"],
            "3fp": "بُ" + forms["fp"],
        }
        subj = {
            "1s":  "أُ" + forms["sg"],
            "2ms": "تُ" + forms["sg"],
            "2fs": "تُ" + forms["2fs"],
            "3ms": "يُ" + forms["sg"],
            "3fs": "تُ" + forms["sg"],
            "1p":  "نُ" + forms["sg"],
            "2mp": "تُ" + forms["mp"],
            "2fp": "تُ" + forms["fp"],
            "3mp": "يُ" + forms["mp"],
            "3fp": "يُ" + forms["fp"],
        }
        return pres, subj

    # Special case: Form 4 Initial-Waw (أَوْصى / بِوصي)
    if b == 4 and strip_diac(imp).startswith("و"):
        forms = _add_imp_suffixes(imp, ends_ya, ends_alif)
        pres = {
            "1s":  "بَ" + forms["sg"],
            "2ms": "بْتُ" + forms["sg"],
            "2fs": "بْتُ" + forms["2fs"],
            "3ms": "بُ" + forms["sg"],
            "3fs": "بْتُ" + forms["sg"],
            "1p":  "بْنُ" + forms["sg"],
            "2mp": "بْتُ" + forms["mp"],
            "2fp": "بْتُ" + forms["fp"],
            "3mp": "بُ" + forms["mp"],
            "3fp": "بُ" + forms["fp"],
        }
        subj = {
            "1s":  "أُ" + forms["sg"],
            "2ms": "تُ" + forms["sg"],
            "2fs": "تُ" + forms["2fs"],
            "3ms": "يُ" + forms["sg"],
            "3fs": "تُ" + forms["sg"],
            "1p":  "نُ" + forms["sg"],
            "2mp": "تُ" + forms["mp"],
            "2fp": "تُ" + forms["fp"],
            "3mp": "يُ" + forms["mp"],
            "3fp": "يُ" + forms["fp"],
        }
        return pres, subj

    forms = _add_imp_suffixes(imp, ends_ya, ends_alif)

    # Determine prefix vowel for 2ms/3fs/1p/3ms-subjunctive:
    # - Forms 2 & 3 (فَكِّر, حاوِل, صَفْرِن): stem starts with CV -> prefix takes sukun in present (بِتْفَكِّر / بِنْفَكِّر) and bare in subj (تْفَكِّر / يْفَكِّر / نْفَكِّر)
    # - Form 1 Hollow (روح / عيش / نام) & Form 4 Hollow (ريد / ضيف): stem starts with C+long -> بِتْروح / تْروح / يْروح / نْروح
    # - Form 1 Geminate (حِبّ / رُدّ / ضَلّ) & Form 4 Geminate (صِرّ): stem starts with CV -> بِتْحِبّ / تْحِبّ / يْحِبّ / نْحِبّ (or تِحِبّ)
    # - Form 1 Sound / Final-Weak & Form 4 Sound / FW & Forms 5, 6, 7, 8, 9, 10, B0: stem starts with Cْ (cluster) -> prefix takes kasra (بِتِشْرَب / تِشْرَب / يِشْرَب / نِشْرَب; بِتِتْرَيَّح / تِتْرَيَّح; بِتِشْتِغِل / تِشْتِغِل)
    open_cv_stem = (
        b in (2, 3, 11)
        or (b in (1, 4) and ('ע"ו/ע"י' in gz or "כפולים" in gz))
    )

    if open_cv_stem:
        p_t, p_n, s_t, s_y, s_n = "بِتْ", "بِنْ", "تْ", "يْ", "نْ"
    elif b == 1 and pat == "S_au":
        # Booklet p.10 style / standard Palestinian u-harmony (or kasra): بْتُدْرُس / تُدْرُس / يُدْرُس / نُدْرُس
        p_t, p_n, s_t, s_y, s_n = "بِتُ", "بِنُ", "تُ", "يُ", "نُ"
    else:
        p_t, p_n, s_t, s_y, s_n = "بِتِ", "بِنِ", "تِ", "يِ", "نِ"

    # Special cleanup: for Form 1 `يِئِس / بِيْئَس` and `يِبِس / بِيْبَس` (initial يْ)
    if imp.startswith("يْ") or imp.startswith("ي"):
        p_1 = "بَ"
        s_1 = "أَ"
    else:
        p_1 = "بَ"
        s_1 = "أَ"

    # 3ms present preserves the exact curated `present` from all_verbs.json!
    p_3 = "ب" + (b_vow if b_vow else KASRA)

    pres = {
        "1s":  p_1 + forms["sg"],
        "2ms": p_t + forms["sg"],
        "2fs": p_t + forms["2fs"],
        "3ms": p_3 + forms["sg"],
        "3fs": p_t + forms["sg"],
        "1p":  p_n + forms["sg"],
        "2mp": p_t + forms["mp"],
        "2fp": p_t + forms["fp"],
        "3mp": p_3 + forms["mp"],
        "3fp": p_3 + forms["fp"],
    }
    subj = {
        "1s":  s_1 + forms["sg"],
        "2ms": s_t + forms["sg"],
        "2fs": s_t + forms["2fs"],
        "3ms": s_y + forms["sg"],
        "3fs": s_t + forms["sg"],
        "1p":  s_n + forms["sg"],
        "2mp": s_t + forms["mp"],
        "2fp": s_t + forms["fp"],
        "3mp": s_y + forms["mp"],
        "3fp": s_y + forms["fp"],
    }
    return pres, subj


# ---------------------------------------------------------------------------
# NEGATION (مَـ...ـش)
# ---------------------------------------------------------------------------

def negate_form(word: str, binyan: int = 1) -> str:
    """Apply Spoken Palestinian circumfix negation مَـ...ـش to a past or present verb."""
    w = word
    # Drop prosthetic alif on past F7/F8/F9/F10/Q4 (اِشْتَغَل -> مَشْتَغَلِش)
    if binyan in (7, 8, 9, 10, 14):
        if w.startswith(("اِ", "إِ")):
            w = w[2:]
        elif w.startswith(("ا", "إ")):
            w = w[1:]

    # Determine suffix according to ending
    bare = strip_diac(w)
    if bare.endswith("وا"):
        # شِرْبوا -> مَشِرْبوش
        neg_body = w[:-1] + "ش"
    elif w.endswith("تِ"):
        # شِرِبْتِ -> مَشِرِبْتيش
        neg_body = w[:-1] + "يش"
    elif bare.endswith(("ا", "ى")):
        # حَكى / شِرِبْنا / إِجا -> مَحَكاش / مَشِرِبْناش
        neg_body = (w[:-1] + "ا" if w.endswith("ى") else w) + "ش"
    elif bare.endswith("ي"):
        # نِسِي / بَحْكي / بِتِشْرَبي -> مَنِسيش / مَبَحْكيش
        neg_body = w + "ش"
    elif w.endswith(KASRA + "ت"):
        # دَرَسِت / شِرِبِت -> مَدَرَسْتِش / مَشِرِبْتِش (check booklet p.5/13!)
        neg_body = w[:-2] + SUKUN + "تِش"
    else:
        # Consonant ending: شِرِب -> مَشِرِبِش, بِشْرَب -> مَبِشْرَبِش, شِرِبْتِن -> مَشِرِبْتِنِش
        neg_body = w + KASRA + "ش"

    return "مَ" + neg_body


# ---------------------------------------------------------------------------
# IMPERATIVE (ציווי)
# ---------------------------------------------------------------------------

def conjugate_imperative(verb: dict[str, Any], subj: dict[str, str]) -> tuple[dict[str, str], dict[str, str]]:
    b = verb["binyan"]
    gz = get_gzarot(verb)
    pat = get_f1_pattern(verb) if b == 1 else ""
    bare_ar = strip_diac(verb["arabic"])

    neg_imp = {
        "2ms": "لا " + subj["2ms"],
        "2fs": "لا " + subj["2fs"],
        "2mp": "لا " + subj["2mp"],
        "2fp": "لا " + subj["2fp"],
    }

    # Special suppletive / colloquial imperatives
    if b == 1 and pat == "IRREG":
        return {"2ms": "تَعال", "2fs": "تَعالي", "2mp": "تَعالوا", "2fp": "تَعالِن"}, neg_imp
    if b == 1 and pat == "HAMZA":
        if "كل" in bare_ar:
            return {"2ms": "كُل", "2fs": "كُلي", "2mp": "كُلوا", "2fp": "كُلِن"}, neg_imp
        if "خذ" in bare_ar:
            return {"2ms": "خُذ", "2fs": "خُذي", "2mp": "خُذوا", "2fp": "خُذِن"}, neg_imp

    # Strip leading ت + optional vowel/sukun from 2ms/2fs/2mp/2fp subjunctive
    def strip_t(s: str) -> str:
        return re.sub(r"^ت[\u064B-\u065F]*", "", s, count=1)

    s_2ms, s_2fs, s_2mp, s_2fp = (
        strip_t(subj["2ms"]), strip_t(subj["2fs"]), strip_t(subj["2mp"]), strip_t(subj["2fp"])
    )

    if b == 1 and pat in ("W_ia", "W_ai"):
        # بُوصَل -> أُوصَل / أُوصَلي / أُوصَلوا / أُوصَلِن
        return {"2ms": "أُ" + s_2ms, "2fs": "أُ" + s_2fs, "2mp": "أُ" + s_2mp, "2fp": "أُ" + s_2fp}, neg_imp

    if b == 4 and strip_diac(s_2ms).startswith("و"):
        return {"2ms": "أُ" + s_2ms, "2fs": "أُ" + s_2fs, "2mp": "أُ" + s_2mp, "2fp": "أُ" + s_2fp}, neg_imp

    # Forms 2, 3, 5, 6, Q1, Q2 and Hollow/Geminate of Forms 1 & 4 take NO prosthetic alif
    no_prosthetic = (
        b in (2, 3, 5, 6, 11, 12)
        or (b in (1, 4) and ('ע"ו/ע"י' in gz or "כפולים" in gz))
    )
    if no_prosthetic:
        return {"2ms": s_2ms, "2fs": s_2fs, "2mp": s_2mp, "2fp": s_2fp}, neg_imp

    # Form 1 S_au uses prosthetic اُ (اُدْرُس / اُكْتُب), others use اِ (اِشْرَب / اِعْزِف / اِشْتِغِل / اِسْتَعْمِل)
    prost = "اُ" if (b == 1 and pat == "S_au") else "اِ"
    return {
        "2ms": prost + s_2ms,
        "2fs": prost + s_2fs,
        "2mp": prost + s_2mp,
        "2fp": prost + s_2fp,
    }, neg_imp


# ---------------------------------------------------------------------------
# ACTIVE PARTICIPLE (בינוני פועל)
# ---------------------------------------------------------------------------

def generate_participle(verb: dict[str, Any]) -> dict[str, Any]:
    b = verb["binyan"]
    gz = get_gzarot(verb)
    pat = get_f1_pattern(verb) if b == 1 else ""
    ar = vocalize_f1_past(verb["arabic"], pat) if b == 1 else verb["arabic"]
    if b == 3 and ar == "فاجأ":
        ar = "فاجَأ"
    bare = strip_diac(ar)

    extra_falan = None
    if b == 1 and bare in FALAN_PARTICIPLES:
        f_ms, f_fs, f_pl = FALAN_PARTICIPLES[bare]
        extra_falan = {"ms": f_ms, "fs": f_fs, "pl": f_pl, "fp": f_ms + "ات"}

    # Form 1 Active Participle (فاعِل)
    if b == 1:
        if pat == "IRREG":
            return {"ms": "جاي", "fs": "جايِة", "pl": "جايين", "fp": "جايات", "falan": extra_falan}
        if 'ע"ו/ע"י' in gz:
            c = list(bare)
            c1, c3 = c[0], c[2]
            return {
                "ms": f"{c1}ايِ{c3}",
                "fs": f"{c1}ايْ{c3}ِة",
                "pl": f"{c1}ايْ{c3}ين",
                "fp": f"{c1}ايْ{c3}ات",
                "falan": extra_falan,
            }
        if "כפולים" in gz:
            c = list(bare)
            c1, c2 = c[0], c[1]
            return {
                "ms": f"{c1}ا{c2}{SHADDA}",
                "fs": f"{c1}ا{c2}{SHADDA}{KASRA}ة",
                "pl": f"{c1}ا{c2}{SHADDA}ين",
                "fp": f"{c1}ا{c2}{SHADDA}ات",
                "falan": extra_falan,
            }
        if 'ל"י/ל"א' in gz:
            c = list(bare)
            c1, c2 = c[0], c[1]
            c1_a = "آ" if c1 in ("أ", "ا") else f"{c1}ا"
            return {
                "ms": f"{c1_a}{c2}ي",
                "fs": f"{c1_a}{c2}{SUKUN}يِة",
                "pl": f"{c1_a}{c2}{SUKUN}يين",
                "fp": f"{c1_a}{c2}{SUKUN}يات",
                "falan": extra_falan,
            }
        if pat == "HAMZA":
            c = list(bare)
            c2, c3 = c[1], c[2]
            return {
                "ms": f"آ{c2}{KASRA}{c3}",
                "fs": f"آ{c2}{SUKUN}{c3}ِة",
                "pl": f"آ{c2}{SUKUN}{c3}ين",
                "fp": f"آ{c2}{SUKUN}{c3}ات",
                "falan": extra_falan,
            }
        # Sound & Initial-Waw
        c = list(bare)
        if len(c) == 3:
            c1, c2, c3 = c
            c1_a = "آ" if c1 in ("أ", "ا") else f"{c1}ا"
            c2_i = "ئ" if c2 in ("أ", "إ", "ا", "ء") else c2
            return {
                "ms": f"{c1_a}{c2_i}{KASRA}{c3}",
                "fs": f"{c1_a}{c2_i}{SUKUN}{c3}ِة",
                "pl": f"{c1_a}{c2_i}{SUKUN}{c3}ين",
                "fp": f"{c1_a}{c2_i}{SUKUN}{c3}ات",
                "falan": extra_falan,
            }

    # Forms 2-10 & B0: built from imperfect stem with مْـ (F2, F3) or مِـ (F4-F10, B0)
    m = re.match(r"^ب[\u064B-\u065F]*(.*)$", verb["present"].strip())
    imp = m.group(1) if m else verb["present"]

    # Forms 5, 6, Q2 (12) & F10-irreg take kasra on penultimate consonant in participle
    if b in (5, 6, 12) or (b == 10 and "חריג" in gz):
        if 'ל"י/ל"א' in gz:
            # بِتْعَشَّى -> مِتْعَشِّي, بِتْبارى -> مِتْباري, بِسْتَنّى -> مِسْتَنّي
            root = _strip_final_vowel_letter(imp)
            pre, last_c, d = _split_last_letter_diac(root)
            s = pre + last_c + (SHADDA if SHADDA in d else "") + KASRA + "ي"
            imp_p = s
        else:
            imp_p = _replace_last_short_vowel(imp, KASRA)
    elif b == 7 and 'ל"י/ל"א' in gz:
        # بِنْمَحى -> مِنْـمَحي / مِنْـطَفي
        root = _strip_final_vowel_letter(imp)
        pre, last_c, d = _split_last_letter_diac(root)
        imp_p = pre + last_c + (SHADDA if SHADDA in d else "") + KASRA + "ي"
    else:
        imp_p = imp

    m_pref = "مْ" if b in (2, 3, 11) else "مِ"
    if b == 4 and strip_diac(imp_p).startswith("و"):
        m_pref = "مُ"
    ms = m_pref + imp_p

    # Build feminine (-ِة), masculine plural (-ين), and feminine plural (-ات)
    fs = ms + KASRA + "ة"
    pl = ms + "ين"
    fp = ms + "ات"

    return {"ms": ms, "fs": fs, "pl": pl, "fp": fp, "falan": None}


# ---------------------------------------------------------------------------
# PASSIVE PARTICIPLE (בינוני פעול / اِسْم الْمَفْعول)
# ---------------------------------------------------------------------------

def generate_passive_participle(verb: dict[str, Any]) -> dict[str, str] | None:
    """Generate the Spoken Palestinian passive participle (ms, fs, pl, fp) if one exists."""
    if not has_passive_participle(verb):
        return None

    b = verb["binyan"]
    gz = get_gzarot(verb)
    pat = get_f1_pattern(verb) if b == 1 else ""
    ar = vocalize_f1_past(verb["arabic"], pat) if b == 1 else verb["arabic"]
    if b == 3 and ar == "فاجأ":
        ar = "فاجَأ"
    bare = strip_diac(ar)

    if b == 1:
        if "כפולים" in gz and len(bare) == 2:
            c1, c2 = bare[0], bare[1]
            ms = f"مَ{c1}{SUKUN}{c2}و{c2}"
            return {"ms": ms, "fs": ms + KASRA + "ة", "pl": ms + "ين", "fp": ms + "ات"}
        if 'ע"ו/ע"י' in gz and len(bare) == 3:
            c1, c3 = bare[0], bare[2]
            ms = f"مَ{c1}{SUKUN}يو{c3}"
            return {"ms": ms, "fs": ms + KASRA + "ة", "pl": ms + "ين", "fp": ms + "ات"}
        if 'ל"י/ל"א' in gz and len(bare) == 3:
            if bare in ("قرا", "قرأ"):
                return {"ms": "مَقْروء", "fs": "مَقْروءِة", "pl": "مَقْروئين", "fp": "مَقْروءات"}
            c1, c2 = bare[0], bare[1]
            ms = f"مَ{c1}{SUKUN}{c2}{KASRA}ي"
            return {"ms": ms, "fs": ms + SHADDA + KASRA + "ة", "pl": ms + SHADDA + "ين", "fp": ms + SHADDA + "ات"}
        if len(bare) == 3:
            c1, c2, c3 = bare[0], bare[1], bare[2]
            if c2 in ("أ", "إ", "ا", "ء"):
                c2 = "ؤ"
            ms = f"مَ{c1}{SUKUN}{c2}و{c3}"
            return {"ms": ms, "fs": ms + KASRA + "ة", "pl": ms + "ين", "fp": ms + "ات"}
        return None

    # Derived Forms (2, 3, 4, 5, 8, 10, Q1): prefix مْـ (F2/F3/Q1), مِـ (F5), مُـ (F4/F8/F10) + past stem (with fatha)
    if b in (2, 3, 11):
        ms = "مْ" + ar
    elif b in (5, 6):
        ms = "مِ" + ar
    elif b == 4:
        stem = re.sub(r"^[أاإآ][\u064B-\u065F]*", "", ar)
        ms = "مُ" + stem
    elif b in (8, 10):
        stem = re.sub(r"^[اإ][\u064B-\u065F]*", "", ar)
        ms = "مُ" + stem
    else:
        return None

    # Feminine & plural formation
    if 'ל"י/ל"א' in gz or strip_diac(ms).endswith(("ى", "ا", "أ")):
        # e.g. مْعَبَّى -> مْعَبّايِة / مْعَبّايين / مْعَبّايات
        root = _strip_final_vowel_letter(ms)
        pre, last_c, d = _split_last_letter_diac(root)
        s = pre + last_c + (SHADDA if SHADDA in d else "")
        ms_clean = s + FATHA + "ى"
        return {
            "ms": ms_clean,
            "fs": s + "ايِة",
            "pl": s + "ايين",
            "fp": s + "ايات",
        }
    return {"ms": ms, "fs": ms + KASRA + "ة", "pl": ms + "ين", "fp": ms + "ات"}


# ---------------------------------------------------------------------------
# ARABIC -> HEBREW TRANSLITERATION
# ---------------------------------------------------------------------------

AR_CONS_TO_HE = {
    "ا": "א", "أ": "א", "إ": "א", "آ": "אַא", "ئ": "א", "ؤ": "א", "ء": "א",
    "ب": "בּ", "ت": "ת", "ث": "ת׳", "ج": "ג׳", "ح": "ח", "خ": "ח׳",
    "د": "ד", "ذ": "ד׳", "ر": "ר", "ز": "ז", "س": "ס", "ش": "ש",
    "ص": "צ", "ض": "צ׳", "ط": "ט", "ظ": "ט׳", "ع": "ע", "غ": "ע׳",
    "ف": "פ", "ق": "ק", "ك": "כּ", "ل": "ל", "م": "מ", "ن": "נ",
    "ه": "ה", "ة": "ה", "و": "ו", "ي": "י", "ى": "א",
}

FINAL_HE_MAP = {"מ": "ם", "נ": "ן", "פ": "ף", "צ": "ץ"}
HE_FATHA  = "\u05B7"   # פתח
HE_KASRA  = "\u05B4"   # חיריק
HE_DAMMA  = "\u05BB"   # קובוץ
HE_SHVA   = "\u05B0"   # שווא
HE_SEGOL  = "\u05B6"   # סגול
HE_DAGESH = "\u05BC"   # דגש עברי תקני (ללא שדה ערבית U+0651 על אותיות עבריות!)

# Medial Hebrew consonants where native Hebrew dagesh cleanly represents gemination
# (excludes ו which would look like shuruq וּ, פ which would sound like "p",
# gutturals א/ה/ח/ע/ר, and geresh letters like ג׳/צ׳/ח׳).
SAFE_DAGESH_HE = {"ד", "ז", "ט", "ל", "מ", "נ", "ס", "צ", "ק", "ש", "ת"}

_HE_AR_DIAC_RE = re.compile(r"([\u05D0-\u05EA])([\u0591-\u05C7׳]*)([\u064B-\u065F]+)")
_GERESH_NIQQUD_RE = re.compile(r"׳([\u0591-\u05C7]+)")


def clean_hebrew_tr(s: str) -> str:
    """Remove Arabic combining marks (especially U+0651 shadda) attached to Hebrew letters,
    replacing medial shadda with native Hebrew dagesh (U+05BC) on safe consonants,
    and ensure Hebrew niqqud sits directly on the letter before any geresh (חַ׳ not ח׳ַ)."""
    if not s:
        return s

    if "\u0651" in s or _HE_AR_DIAC_RE.search(s):
        def repl(m: re.Match) -> str:
            letter, he_marks, ar_marks = m.group(1), m.group(2), m.group(3)
            end = m.end()
            next_is_he = end < len(s) and ("\u05D0" <= s[end] <= "\u05EA")
            if "\u0651" in ar_marks and next_is_he and letter in SAFE_DAGESH_HE and "׳" not in he_marks and HE_DAGESH not in he_marks:
                return letter + HE_DAGESH + he_marks
            return letter + he_marks

        s = _HE_AR_DIAC_RE.sub(repl, s)

    return _GERESH_NIQQUD_RE.sub(r"\1׳", s)


def transliterate_word(ar_word: str) -> str:
    """Convert a vocalized Palestinian Arabic verb form to readable Hebrew transliteration."""
    if not ar_word:
        return ""
    if " " in ar_word:
        return " ".join(transliterate_word(p) for p in ar_word.split())

    # Tokenize into (letter, diacritics) pairs
    tokens = [(m.group(1), m.group(2)) for m in re.finditer(r"([\u0621-\u064A])([\u064B-\u065F\u0670]*)", ar_word)]
    if not tokens:
        return ar_word

    out: list[str] = []
    n = len(tokens)
    i = 0
    while i < n:
        ch, d = tokens[i]
        nxt_ch, nxt_d = tokens[i + 1] if i + 1 < n else ("", "")

        # Silent alif after plural وا
        if ch == "ا" and i == n - 1 and i > 0 and tokens[i - 1][0] == "و":
            i += 1
            continue

        # Initial alif / hamza
        if i == 0 and ch in ("ا", "إ", "أ", "آ"):
            if ch == "آ":
                out.append("אַא")
            elif KASRA in d or ch == "إ":
                out.append("אִ")
            elif DAMMA in d:
                out.append("אֻ")
            else:
                out.append("אַ")
            i += 1
            continue

        # Long vowel ا / ى (medially or finally), or bare word-final أ (e.g. فاجأ)
        if (ch in ("ا", "ى") and i > 0) or (ch == "أ" and i == n - 1 and not d):
            # Ensure previous consonant has fatha if unvoweled
            if out and not out[-1].endswith((HE_FATHA, HE_KASRA, HE_DAMMA, HE_SEGOL, HE_SHVA)):
                out[-1] += HE_FATHA
            out.append("א")
            i += 1
            continue

        # Feminine ة at end -> ה (with segol on preceding consonant)
        if ch == "ة" and i == n - 1:
            if out and out[-1].endswith(HE_KASRA):
                out[-1] = out[-1][:-1] + HE_SEGOL
            out.append("ה")
            i += 1
            continue

        # Long vowel و (no vowel on و itself, not initial, not shadda)
        if ch == "و" and i > 0 and not d and not (nxt_ch and FATHA in d):
            # Preceding consonant had damma or no vowel -> וּ
            if out and out[-1].endswith(HE_DAMMA):
                out[-1] = out[-1][:-1]
            out.append("וּ")
            i += 1
            continue

        # Long vowel ي (no vowel on ي itself, not initial, not shadda)
        if ch == "ي" and i > 0 and not d:
            # After fatha, shva, or long alif (جاي -> ג׳ַאי, بِقْيوا -> בִּקְיוּ) -> glide י, otherwise ī (ִי)
            if out and (out[-1].endswith((HE_FATHA, HE_SHVA)) or out[-1] == "א"):
                out.append("י")
            else:
                if out and not out[-1].endswith((HE_KASRA, HE_SEGOL, HE_FATHA, HE_DAMMA, HE_SHVA)):
                    out[-1] += HE_KASRA
                out.append("י")
            i += 1
            continue

        he = AR_CONS_TO_HE.get(ch, ch)
        # Word-final כּ -> כּ / final letters handled at end
        # Apply vowel diacritics (never emit Arabic U+0651 shadda onto Hebrew letters — breaks on mobile!)
        if SHADDA in d and i < n - 1 and he in SAFE_DAGESH_HE:
            he += HE_DAGESH
        if FATHA in d:
            he += HE_FATHA
        elif KASRA in d:
            he += HE_KASRA
        elif DAMMA in d:
            he += HE_DAMMA
        elif SUKUN in d and i < n - 1:
            he += HE_SHVA

        out.append(he)
        i += 1

    res = "".join(out)
    # Place Hebrew niqqud directly on the base letter before any geresh (חַ׳ instead of ח׳ַ)
    res = _GERESH_NIQQUD_RE.sub(r"\1׳", res)
    # Apply Hebrew final letter forms (ם, ן, ף, ץ, and final ץ׳ for word-final ض)
    if res.endswith("צ׳"):
        res = res[:-2] + "ץ׳"
    elif res and res[-1] in FINAL_HE_MAP:
        res = res[:-1] + FINAL_HE_MAP[res[-1]]
    return res


# ---------------------------------------------------------------------------
# MASTER ENTRY POINT
# ---------------------------------------------------------------------------

def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def conjugate_verb(verb: dict[str, Any]) -> dict[str, Any]:
    """Generate the complete conjugation & participle bundle for a canonical verb dict."""
    b = verb["binyan"]
    past = conjugate_past(verb)
    neg_past = {p: negate_form(form, b) for p, form in past.items()}
    present, subjunctive = conjugate_present_and_subjunctive(verb)
    neg_present = {p: negate_form(form, b) for p, form in present.items()}
    imperative, neg_imperative = conjugate_imperative(verb, subjunctive)
    participle = generate_participle(verb)
    passive_participle = generate_passive_participle(verb)

    def pack(mapping: dict[str, str]) -> dict[str, dict[str, str]]:
        return {k: {"ar": _nfc(v), "tr": _nfc(transliterate_word(v))} for k, v in mapping.items()}

    part_out: dict[str, Any] = {
        "ms": {"ar": _nfc(participle["ms"]), "tr": _nfc(transliterate_word(participle["ms"]))},
        "fs": {"ar": _nfc(participle["fs"]), "tr": _nfc(transliterate_word(participle["fs"]))},
        "pl": {"ar": _nfc(participle["pl"]), "tr": _nfc(transliterate_word(participle["pl"]))},
        "fp": {"ar": _nfc(participle["fp"]), "tr": _nfc(transliterate_word(participle["fp"]))},
    }
    if participle.get("falan"):
        f = participle["falan"]
        part_out["falan"] = {
            "ms": {"ar": _nfc(f["ms"]), "tr": _nfc(transliterate_word(f["ms"]))},
            "fs": {"ar": _nfc(f["fs"]), "tr": _nfc(transliterate_word(f["fs"]))},
            "pl": {"ar": _nfc(f["pl"]), "tr": _nfc(transliterate_word(f["pl"]))},
            "fp": {"ar": _nfc(f["fp"]), "tr": _nfc(transliterate_word(f["fp"]))},
        }

    pass_part_out = None
    if passive_participle:
        pass_part_out = {
            "ms": {"ar": _nfc(passive_participle["ms"]), "tr": _nfc(transliterate_word(passive_participle["ms"]))},
            "fs": {"ar": _nfc(passive_participle["fs"]), "tr": _nfc(transliterate_word(passive_participle["fs"]))},
            "pl": {"ar": _nfc(passive_participle["pl"]), "tr": _nfc(transliterate_word(passive_participle["pl"]))},
            "fp": {"ar": _nfc(passive_participle["fp"]), "tr": _nfc(transliterate_word(passive_participle["fp"]))},
        }

    return {
        "past": pack(past),
        "neg_past": pack(neg_past),
        "present": pack(present),
        "neg_present": pack(neg_present),
        "subjunctive": pack(subjunctive),
        "imperative": pack(imperative),
        "neg_imperative": pack(neg_imperative),
        "participle": part_out,
        "passive_participle": pass_part_out,
    }
