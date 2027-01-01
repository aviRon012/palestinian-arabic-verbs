# -*- coding: utf-8 -*-
"""Schema, linguistic-safety, and rendering checks for data/source/curated_senses.json."""
import json
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import derivations as deriv  # noqa: E402

ALL_VERBS = json.loads((REPO / "data" / "all_verbs.json").read_text(encoding="utf-8"))
ENRICHED_PATH = REPO / "data" / "enriched_verbs.json"
SENSES_PATH = REPO / "data" / "source" / "curated_senses.json"
VARIANTS_PATH = REPO / "data" / "source" / "curated_variants.json"
RELATIONS_PATH = REPO / "data" / "source" / "curated_relations.json"
GLOSSES_PATH = REPO / "data" / "source" / "curated_glosses.json"
DERIVATIONS_PATH = REPO / "data" / "source" / "curated_derivations.json"
FREQUENCIES_PATH = REPO / "data" / "source" / "verb_frequencies.json"
SITE = REPO / "site"

VALID_CATEGORIES = {"literal", "figurative", "prepositional", "functional", "idiomatic"}
VALID_REGISTERS = {"neutral", "elevated", "colloquial"}

HE_AR_DIAC_RE = re.compile(r"[\u0590-\u05FF][\u0591-\u05C7׳]*[\u064B-\u065F]")
GERESH_NIQQUD_RE = re.compile(r"׳[\u0591-\u05C7]")


def _load_enriched_by_id() -> dict:
    if not ENRICHED_PATH.exists():
        raise AssertionError("data/enriched_verbs.json is missing — run 'python scripts/build_site.py' first")
    return {str(v["id"]): v for v in json.loads(ENRICHED_PATH.read_text(encoding="utf-8"))}


class TestCuratedSenses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.senses = json.loads(SENSES_PATH.read_text(encoding="utf-8"))
        cls.valid_ids = {str(v["id"]) for v in ALL_VERBS}
        cls.by_id = _load_enriched_by_id()

    def test_all_keys_match_valid_verbs_and_valid_schema(self):
        self.assertEqual(len(self.senses), len(self.valid_ids), "curated_senses.json must cover 100% of canonical verbs")
        for vid, entry in self.senses.items():
            self.assertIn(vid, self.valid_ids, f"Unknown verb ID in curated_senses.json: {vid}")
            slist = entry.get("senses")
            self.assertIsInstance(slist, list)
            self.assertGreaterEqual(len(slist), 1, f"Verb {vid} has no senses")

            seen_ids = set()
            for s in slist:
                sid = str(s.get("id", ""))
                self.assertTrue(sid and sid not in seen_ids, f"Duplicate/empty sense id on {vid}")
                seen_ids.add(sid)
                self.assertIn(s.get("category"), VALID_CATEGORIES, f"Invalid category on {vid}#{sid}")
                self.assertIn(s.get("register", "neutral"), VALID_REGISTERS, f"Invalid register on {vid}#{sid}")
                self.assertTrue((s.get("he") or "").strip(), f"Empty Hebrew definition on {vid}#{sid}")
                self.assertIsInstance(s.get("examples", []), list)
                for ex in s.get("examples", []):
                    self.assertTrue((ex.get("ar") or "").strip(), f"Empty example Arabic on {vid}#{sid}")
                    self.assertTrue((ex.get("tr") or "").strip(), f"Empty example transliteration on {vid}#{sid}")
                    self.assertTrue((ex.get("he") or "").strip(), f"Empty example Hebrew on {vid}#{sid}")

    def test_zero_arabic_shadda_or_misordered_geresh_in_hebrew_fields(self):
        def check_text(val: str, ctx: str):
            self.assertIsNone(HE_AR_DIAC_RE.search(val), f"Arabic diacritic on Hebrew in {ctx}: {val!r}")
            self.assertIsNone(GERESH_NIQQUD_RE.search(val), f"Niqqud after geresh in {ctx}: {val!r}")

        for vid, entry in self.senses.items():
            for s in entry.get("senses", []):
                ctx = f"{vid}#{s.get('id')}"
                check_text(s.get("pattern_tr", ""), ctx + ".pattern_tr")
                check_text(s.get("he", ""), ctx + ".he")
                for ex in s.get("examples", []):
                    check_text(ex.get("tr", ""), ctx + ".ex.tr")
                    check_text(ex.get("he", ""), ctx + ".ex.he")
            for pn in entry.get("participle_notes", []):
                check_text(pn.get("form_tr", ""), f"{vid}.pn.form_tr")
                check_text(pn.get("he", ""), f"{vid}.pn.he")
            aux = entry.get("auxiliary_use")
            if aux:
                check_text(aux.get("pattern_tr", ""), f"{vid}.aux.pattern_tr")
                check_text(aux.get("he", ""), f"{vid}.aux.he")
            check_text(entry.get("usage_note_he") or "", f"{vid}.usage_note_he")

    def test_pattern_placeholders_are_clean_hebrew_and_rendered_as_slots(self):
        ar_re = re.compile(r"[\u0600-\u06FF]")
        he_re = re.compile(r"[\u0590-\u05FF]")
        for vid, entry in self.senses.items():
            objs = list(entry.get("senses", []))
            if entry.get("auxiliary_use"):
                objs.append(entry["auxiliary_use"])
            for obj in objs:
                par = obj.get("pattern_ar") or ""
                ptr = obj.get("pattern_tr") or ""
                if not par:
                    continue
                self.assertEqual(
                    re.findall(r"\[([^\]]+)\]", par),
                    re.findall(r"\[([^\]]+)\]", ptr),
                    f"Bracket slot mismatch on {vid}: AR={par!r} TR={ptr!r}",
                )
                self.assertIsNone(ar_re.search(ptr), f"Arabic char inside pattern_tr on {vid}: {ptr!r}")
                out_ar = re.sub(r"\[[^\]]+\]", " ", par)
                self.assertIsNone(he_re.search(out_ar), f"Unbracketed Hebrew in pattern_ar on {vid}: {par!r}")
                self.assertNotIn("...", out_ar, f"Unbracketed ellipsis in pattern_ar on {vid}: {par!r}")
                for inner in re.findall(r"\[([^\]]+)\]", par):
                    self.assertIsNone(ar_re.search(inner), f"Arabic left inside [{inner}] on {vid}: {par!r}")
        jab_slug = self.by_id["330"]["slug"]
        jab_html = (SITE / "verbs" / f"{jab_slug}.html").read_text(encoding="utf-8")
        self.assertIn('<span class="pattern-slot">משהו / מישהו</span>', jab_html)
        self.assertNotIn("שַׁחְ׳ץ", jab_html)
        kan_slug = self.by_id["431"]["slug"]
        kan_html = (SITE / "verbs" / f"{kan_slug}.html").read_text(encoding="utf-8")
        self.assertIn('<span class="pattern-slot">פועל בעבר</span>', kan_html)
        self.assertIn('<span class="pattern-slot">תנאי</span>', kan_html)

    def test_pilot_pages_render_structured_senses(self):
        # Verify طِلِع (222), صار (356), خَلَّى (774), دار/بِدور (7180), دار/بِدير (440) render structured senses cleanly
        for vid, expected in (
            ("222",  ("משמעויות ודפוסי שימוש", "עם מילת יחס", "שימוש מיוחד בבינוני פועל", "طالِع", "הערת שימוש")),
            ("356",  ("משמעויות ודפוסי שימוש", "תפקודי / עזר", "פועל עזר / שרשרת פעלים", "بِصير", "صار مْسافِر", "صار في")),
            ("774",  ("משמעויות ודפוסי שימוש", "خَلّيك قاعِد", "الله يْخَلّيك", "خَلّونا نْشوف")),
            ("7180", ("משמעויות ודפוסי שימוש", "הסתובב", "الْأَرْض بِتْدور")),
            ("440",  ("משמעויות ודפוסי שימוש", "دير بالَك", "دايِر بالُه")),
        ):
            slug = self.by_id[vid]["slug"]
            html_txt = (SITE / "verbs" / f"{slug}.html").read_text(encoding="utf-8")
            for needle in expected:
                self.assertIn(needle, html_txt, f"Missing {needle!r} on {slug}.html")


class TestCuratedVariantsAndRelations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.variants = json.loads(VARIANTS_PATH.read_text(encoding="utf-8"))
        cls.relations = json.loads(RELATIONS_PATH.read_text(encoding="utf-8"))
        cls.valid_ids = {str(v["id"]) for v in ALL_VERBS}
        cls.by_id = _load_enriched_by_id()

    def test_variants_schema_and_hebrew_safety(self):
        self.assertGreaterEqual(len(self.variants), 300)
        for vid, items in self.variants.items():
            self.assertIn(vid, self.valid_ids, f"Unknown verb ID in curated_variants.json: {vid}")
            self.assertIsInstance(items, list)
            self.assertGreaterEqual(len(items), 1)
            for item in items:
                ar = (item.get("ar") or "").strip()
                tr = (item.get("tr") or "").strip()
                note = (item.get("note") or "").strip()
                self.assertTrue(ar and tr and note, f"Incomplete variant on {vid}: {item}")
                self.assertIsNone(HE_AR_DIAC_RE.search(tr), f"Arabic diacritic on Hebrew tr in {vid}: {tr!r}")
                self.assertIsNone(GERESH_NIQQUD_RE.search(tr), f"Niqqud after geresh in {vid}: {tr!r}")
                self.assertIsNone(HE_AR_DIAC_RE.search(note), f"Arabic diacritic on Hebrew note in {vid}: {note!r}")
                self.assertIsNone(GERESH_NIQQUD_RE.search(note), f"Niqqud after geresh in {vid}: {note!r}")

    def test_relations_valid_symmetric_and_conflict_free(self):
        self.assertGreaterEqual(len(self.relations), 900)
        for vid, rec in self.relations.items():
            self.assertIn(vid, self.valid_ids, f"Unknown verb ID in curated_relations.json: {vid}")
            syn = rec.get("syn", [])
            ant = rec.get("ant", [])
            self.assertNotIn(vid, syn, f"Self-loop in syn on {vid}")
            self.assertNotIn(vid, ant, f"Self-loop in ant on {vid}")
            self.assertEqual(set(syn) & set(ant), set(), f"Syn/ant overlap on {vid}")
            for t in syn:
                self.assertIn(t, self.valid_ids, f"Invalid syn target {t} on {vid}")
                self.assertIn(vid, self.relations.get(t, {}).get("syn", []), f"Asymmetric syn {vid} -> {t}")
            for t in ant:
                self.assertIn(t, self.valid_ids, f"Invalid ant target {t} on {vid}")
                self.assertIn(vid, self.relations.get(t, {}).get("ant", []), f"Asymmetric ant {vid} -> {t}")

    def test_rendered_variants_and_relations_on_key_pages(self):
        for vid, expected in (
            ("1059", ("חלופות הגייה / נטייה", "نِزِل / بِنْزِل", "variant-item", "מילים נרדפות והפכים", "הפך")),
            ("4061", ("חלופות הגייה / נטייה", "مِشِي / بِمْشي", "variant-item")),
            ("404",  ("חלופות הגייה / נטייה", "بِدِي / بِبْدا", "מילים נרדפות והפכים", "بَلَّش", "خَلَّص")),
            ("452",  ("מילים נרדפות והפכים", "سَكَّر", "قَفَل", "הפך")),
        ):
            slug = self.by_id[vid]["slug"]
            html_txt = (SITE / "verbs" / f"{slug}.html").read_text(encoding="utf-8")
            for needle in expected:
                self.assertIn(needle, html_txt, f"Missing {needle!r} on {slug}.html")


class TestCuratedGlosses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.glosses = json.loads(GLOSSES_PATH.read_text(encoding="utf-8"))
        cls.valid_ids = {str(v["id"]) for v in ALL_VERBS}
        cls.by_id = _load_enriched_by_id()

    def test_100_percent_clean_curated_glosses(self):
        niqqud_re = re.compile(r"[\u0591-\u05BD\u05BF-\u05C7]")
        ar_re = re.compile(r"[\u0600-\u06FF]")
        bad_punct_re = re.compile(r"[()/?!;]|\.\.\.")
        dangling_prep_re = re.compile(r"(?:^|\s)([בלכמ])(?:,|$)")

        self.assertEqual(set(self.glosses.keys()), self.valid_ids)
        for vid, he in self.glosses.items():
            self.assertTrue(he.strip(), f"Empty gloss on {vid}")
            self.assertLessEqual(len(he), 36, f"Overly long gloss on {vid}: {he!r}")
            self.assertIsNone(niqqud_re.search(he), f"Niqqud in gloss on {vid}: {he!r}")
            self.assertIsNone(ar_re.search(he), f"Arabic char in gloss on {vid}: {he!r}")
            self.assertIsNone(bad_punct_re.search(he), f"Bad punctuation in gloss on {vid}: {he!r}")
            self.assertIsNone(dangling_prep_re.search(he), f"Dangling prep without maqaf on {vid}: {he!r}")
            self.assertEqual(self.by_id[vid]["hebrew"], he, f"Enriched hebrew out of sync on {vid}")

        # Verify key fixes & preserved Hebrew maqaf
        self.assertEqual(self.by_id["2977"]["hebrew"], "נסוג, פרש")
        self.assertEqual(self.by_id["5656"]["hebrew"], "נתן להריח, הוציא לטיול")
        self.assertIn("הפך ל־", self.by_id["356"]["hebrew"])
        self.assertIn("התברר כ־", self.by_id["222"]["hebrew"])
        self.assertIn("קנה", self.by_id["330"]["hebrew"])


class TestCuratedDerivationsAndFrequencies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.derivations = json.loads(DERIVATIONS_PATH.read_text(encoding="utf-8"))
        cls.frequencies = json.loads(FREQUENCIES_PATH.read_text(encoding="utf-8"))
        cls.valid_ids = {str(v["id"]) for v in ALL_VERBS}

    def test_derivations_schema_categories_and_hebrew_safety(self):
        self.assertEqual(set(self.derivations.keys()), self.valid_ids, "curated_derivations.json must cover 100% of canonical verbs")
        valid_cats = set(deriv.CAT_META.keys())
        for vid, rec in self.derivations.items():
            for item in rec.get("masdar") or []:
                ar = (item.get("ar") or "").strip()
                he = (item.get("he") or "").strip()
                self.assertTrue(ar and he, f"Incomplete masdar on {vid}: {item}")
                self.assertIsNone(HE_AR_DIAC_RE.search(he), f"Arabic diacritic on Hebrew masdar gloss {vid}: {he!r}")
                self.assertIsNone(GERESH_NIQQUD_RE.search(he), f"Niqqud after geresh on masdar gloss {vid}: {he!r}")
            derived_list = rec.get("derived") or []
            self.assertLessEqual(len(derived_list), 10, f"More than 10 derived items on {vid} would be truncated")
            for item in derived_list:
                cat = (item.get("cat") or "").strip()
                ar = (item.get("ar") or "").strip()
                he = (item.get("he") or "").strip()
                self.assertIn(cat, valid_cats, f"Invalid derivation category {cat!r} on {vid}")
                self.assertTrue(ar and he, f"Incomplete derived item on {vid}: {item}")
                self.assertIsNone(HE_AR_DIAC_RE.search(he), f"Arabic diacritic on Hebrew derived gloss {vid}: {he!r}")
                self.assertIsNone(GERESH_NIQQUD_RE.search(he), f"Niqqud after geresh on derived gloss {vid}: {he!r}")

    def test_frequencies_cover_all_verbs_with_unique_positive_ranks(self):
        self.assertEqual(set(self.frequencies.keys()), self.valid_ids, "verb_frequencies.json must cover 100% of canonical verbs")
        ranks = []
        for vid, rec in self.frequencies.items():
            rank = rec.get("rank")
            score = rec.get("score")
            self.assertIsInstance(rank, int, f"Non-integer rank on {vid}: {rank!r}")
            self.assertGreaterEqual(rank, 1, f"Non-positive rank on {vid}: {rank!r}")
            self.assertIsInstance(score, (int, float), f"Non-numeric score on {vid}: {score!r}")
            ranks.append(rank)
        self.assertEqual(sorted(ranks), list(range(1, len(self.valid_ids) + 1)), "Frequency ranks must form a contiguous 1..N sequence")


if __name__ == "__main__":
    unittest.main()
