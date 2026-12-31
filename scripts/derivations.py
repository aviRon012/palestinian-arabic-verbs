# -*- coding: utf-8 -*-
"""Arabic derived nouns & adjectives engine for Spoken Palestinian Arabic verbs.

Uses the semantically curated & QA-verified Palestinian Arabic dataset in
data/source/curated_derivations.json as the primary source for:
  1. Verbal noun / Masdar (שם פעולה / مَصْدَر)
  2. Noun of Place / Time (שם מקום / זמן — اِسْم مَكان/زَمان)
  3. Noun of Instrument (שם כלי — اِسْم آلَة)
  4. Elative / Comparative-Superlative (ערך היתרון — اِسْم تَفْضيل)
  5. Intensive / Occupational Adjective (תואר הפלגה / מקצוע — صيغَة مُبالَغَة)
  6. Assimilated / Stative Adjective (תואר קבוע — صِفَة مُشَبَّهَة)
  7. Noun of Instance (שם פעם — اِسْم مَرَّة) & Noun of Manner (שם אופן — اِسْم هَيْئَة)

Explicitly excludes redundant active/passive participles (already shown in the
dedicated Participles table).
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Any

import conjugate as conj

HERE = Path(__file__).resolve().parent
CURATED_PATH = HERE.parent / "data" / "source" / "curated_derivations.json"

DIAC_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")

# Ordered display metadata for derivation categories
DERIV_CATEGORIES = [
    ("masdar",      "שם פעולה (מַצְדַר)",        "badge-pat"),
    ("place_time",  "שם מקום / זמן",              "badge-gzara"),
    ("instrument",  "שם כלי",                     "badge-binyan"),
    ("elative",     "ערך היתרון (השוואה)",        "badge-booklet"),
    ("intensive",   "תואר הפלגה / מקצוע",         "badge-reg"),
    ("stative_adj", "תואר קבוע",                  "badge-gzara"),
    ("instance",    "שם פעם",                     "badge-pat"),
    ("manner",      "שם אופן",                    "badge-pat"),
]
CAT_META = {k: (label, cls) for k, label, cls in DERIV_CATEGORIES}
CAT_RANK = {k: idx for idx, (k, _, _) in enumerate(DERIV_CATEGORIES)}


def strip_d(s: str) -> str:
    return DIAC_RE.sub("", s or "").strip()


def norm_key(s: str) -> str:
    s = strip_d(s)
    return s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")


def generate_masdar_f2_10(v: dict[str, Any]) -> str | None:
    """Fallback deterministic Masdar generator for Forms 2-10 if a verb is absent from curated_derivations.json."""
    b = v["binyan"]
    gz = conj.get_gzarot(v)
    ar = v["arabic"]
    bare = strip_d(ar)
    bare_a = bare.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")

    if b == 1:
        return None
    if b == 2:
        if "מרובע" in gz:
            return None if 'ל"י/ל"א' in gz else (ar + "ِة")
        if 'ל"י/ל"א' in gz:
            return f"تَ{bare[0]}ْ{bare[1]}ِيِة" if len(bare) == 3 else None
        if len(bare) == 3:
            c1, c2, c3 = bare[0], bare[1], bare[2]
            return f"تَأْ{c2}ي{c3}" if c1 in ("أ", "ا") else f"تَ{c1}ْ{c2}ي{c3}"
        return None
    if b == 3:
        return f"مُ{bare[:-1]}اة" if 'ל"י/ל"א' in gz else f"مُ{ar}ِة"
    if b == 4:
        if ar.startswith("آ"):
            return f"إي{bare[1]}ا{bare[2]}" if len(bare) == 3 else None
        stem = re.sub(r"^[أاإآ][\u064B-\u065F]*", "", ar)
        sb = strip_d(stem)
        if "כפולים" in gz and len(sb) == 2:
            return f"إِ{sb[0]}ْ{sb[1]}ا{sb[1]}"
        if 'ע"ו/ע"י' in gz and len(sb) == 3:
            return f"إِ{sb[0]}ا{sb[2]}ِة"
        if 'ל"י/ל"א' in gz and len(sb) == 3:
            return f"إي{sb[1]}اء" if sb[0] == "و" else f"إِ{sb[0]}ْ{sb[1]}اء"
        if len(sb) == 3:
            return f"إي{sb[1]}ا{sb[2]}" if sb[0] == "و" else f"إِ{sb[0]}ْ{sb[1]}ا{sb[2]}"
        return None
    if b == 5:
        stem = re.sub(r"^ت[\u064B-\u065F]*", "", ar)
        sb = strip_d(stem)
        if "מרובע" in gz and len(sb) == 4:
            return f"تَ{sb[0]}َ{sb[1]}ْ{sb[2]}ُ{sb[3]}"
        if 'ל"י/ל"א' in gz and len(sb) == 3:
            return f"تَ{sb[0]}َ{sb[1]}ِّي"
        if len(sb) == 3:
            return f"تَ{sb[0]}َ{sb[1]}ُّ{sb[2]}"
        return None
    if b == 6:
        stem = re.sub(r"^ت[\u064B-\u065F]*", "", ar)
        sb = strip_d(stem)
        if 'ל"י/ל"א' in gz and len(sb) == 4:
            return f"تَ{sb[0]}ا{sb[2]}ي"
        if len(sb) == 4 and sb[1] == "ا":
            return f"تَ{sb[0]}ا{sb[2]}ُ{sb[3]}"
        return None
    if b == 7:
        if "חריג" in gz:
            return None
        sb = bare_a[2:] if bare_a.startswith("ان") else bare_a
        if "כפולים" in gz and len(sb) == 2:
            return f"اِنْ{sb[0]}ِ{sb[1]}ا{sb[1]}"
        if 'ע"ו/ע"י' in gz and len(sb) == 3:
            return f"اِنْ{sb[0]}ِيا{sb[2]}"
        if 'ל"י/ל"א' in gz and len(sb) == 3:
            return f"اِنْ{sb[0]}ِ{sb[1]}اء"
        if len(sb) == 3:
            return f"اِنْ{sb[0]}ِ{sb[1]}ا{sb[2]}"
        return None
    if b == 8:
        sb = bare_a[1:] if bare_a.startswith("ا") else bare_a
        if 'פ"ו' in gz and len(sb) == 3:
            return f"اِتِّ{sb[1]}ا{sb[2]}"
        if "כפולים" in gz and len(sb) == 3:
            return f"اِ{sb[0]}ْ{sb[1]}ِ{sb[2]}ا{sb[2]}"
        if 'ע"ו/ע"י' in gz and len(sb) == 4:
            return f"اِ{sb[0]}ْ{sb[1]}ِيا{sb[3]}"
        if 'ל"י/ל"א' in gz and len(sb) == 4:
            return f"اِ{sb[0]}ْ{sb[1]}ِ{sb[2]}اء"
        if 'ל"י/ל"א' in gz and len(sb) == 3:
            return f"اِ{sb[0]}ِّ{sb[1]}اء"
        if len(sb) == 4:
            return f"اِ{sb[0]}ْ{sb[1]}ِ{sb[2]}ا{sb[3]}"
        return None
    if b == 11:
        return None if 'ל"י/ל"א' in gz else (ar + "ِة")
    if b == 12:
        stem = re.sub(r"^ت[\u064B-\u065F]*", "", ar)
        sb = strip_d(stem)
        return f"تَ{sb[0]}َ{sb[1]}ْ{sb[2]}ُ{sb[3]}" if len(sb) == 4 else None
    if b == 14:
        return "اِطْمِئْنان"
    if b == 9:
        sb = bare_a[1:] if bare_a.startswith("ا") else bare_a
        if len(sb) == 3:
            return f"اِ{sb[0]}ْ{sb[1]}ِ{sb[2]}ا{sb[2]}"
        return None
    if b == 10:
        if "חריג" in gz:
            return None
        sb = bare_a[3:] if bare_a.startswith("است") else bare_a
        if "כפולים" in gz and len(sb) == 2:
            return f"اِسْتِ{sb[0]}ْ{sb[1]}ا{sb[1]}"
        if 'ע"ו/ע"י' in gz and len(sb) == 3:
            return f"اِسْتِ{sb[0]}ا{sb[2]}ِة"
        if 'ל"י/ל"א' in gz and len(sb) == 3:
            return f"اِسْتِ{sb[0]}ْ{sb[1]}اء"
        if len(sb) == 3:
            if sb[0] == "و":
                return f"اِسْتِي{sb[1]}ا{sb[2]}"
            if bare[3] in ("أ", "إ"):
                return f"اِسْتِئْ{sb[1]}ا{sb[2]}"
            return f"اِسْتِ{sb[0]}ْ{sb[1]}ا{sb[2]}"
        return None
    return None


class DerivationEngine:
    def __init__(self):
        self.curated: dict[str, dict[str, Any]] = {}
        if CURATED_PATH.exists():
            self.curated = json.loads(CURATED_PATH.read_text(encoding="utf-8"))

    def build_for_verb(
        self,
        verb: dict[str, Any],
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """Return (masdars, derived_nouns) for one canonical verb."""
        vid = str(verb["id"])

        # Semantically curated Masdar(s) & Derived Nouns/Adjectives
        masdars: list[dict[str, Any]] = []
        derived: list[dict[str, Any]] = []
        seen_m: set[str] = set()
        seen_d: set[tuple[str, str]] = set()

        entry = self.curated.get(vid)
        if entry is not None:
            for item in entry.get("masdar") or []:
                ar = unicodedata.normalize("NFC", (item.get("ar") or "").strip())
                he = (item.get("he") or "").strip()
                if not ar or not he:
                    continue
                mk = norm_key(ar).replace("ة", "ه")
                if mk not in seen_m:
                    seen_m.add(mk)
                    masdars.append({
                        "arabic": ar,
                        "transliteration": conj.transliterate_word(ar),
                        "hebrew": he,
                        "cat": "masdar",
                    })
            for item in entry.get("derived") or []:
                cat = (item.get("cat") or "").strip()
                ar = unicodedata.normalize("NFC", (item.get("ar") or "").strip())
                he = (item.get("he") or "").strip()
                if cat not in CAT_META or not ar or not he:
                    continue
                dk = norm_key(ar).replace("ة", "ه")
                if dk in seen_m or (cat, dk) in seen_d:
                    continue
                seen_d.add((cat, dk))
                derived.append({
                    "cat": cat,
                    "label": CAT_META[cat][0],
                    "badge_cls": CAT_META[cat][1],
                    "arabic": ar,
                    "transliteration": conj.transliterate_word(ar),
                    "hebrew": he,
                })
        else:
            # Fallback only for any future uncurated verb
            gen_m = generate_masdar_f2_10(verb)
            if gen_m:
                ar = unicodedata.normalize("NFC", gen_m)
                first_he = verb["hebrew"].split(",")[0].strip()
                masdars.append({
                    "arabic": ar,
                    "transliteration": conj.transliterate_word(ar),
                    "hebrew": f"שם הפעולה של {first_he}",
                    "cat": "masdar",
                })

        derived.sort(key=lambda d: (CAT_RANK.get(d["cat"], 99), d["arabic"]))
        return masdars, derived[:10]
