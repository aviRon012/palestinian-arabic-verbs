# -*- coding: utf-8 -*-
"""Comprehensive verification suite for the Palestinian Arabic conjugation engine.

Tests:
  1. All 21 paradigm model verbs from the course booklet (Forms 1-10)
  2. Weak, hollow, geminate, initial-waw, initial-hamza, quadriliteral, and irregular edge cases
  3. Exhaustive sanity & diacritic-hygiene checks across all 1,411 verbs in data/all_verbs.json
"""
import json
import re
import sys
import unicodedata
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import conjugate as conj  # noqa: E402

ALL_VERBS = json.loads((REPO / "data" / "all_verbs.json").read_text(encoding="utf-8"))
BY_ID = {str(v["id"]): v for v in ALL_VERBS}

# Invalid double-vowel diacritic sequence (e.g. fatha+kasra on same letter)
BAD_DOUBLE_VOWEL_RE = re.compile(r"[\u064E\u064F\u0650\u0652]{2,}")
BAD_TRIPLE_SHADDA_RE = re.compile(r"\u0651{2,}")
BAD_HE_DOUBLE_VOWEL_RE = re.compile(r"[\u05B0-\u05BB]{2,}")
# No stray English/ASCII letters in Arabic forms
ASCII_RE = re.compile(r"[A-Za-z]")


def bare(s: str) -> str:
    return conj.strip_diac(s)


class TestBookletParadigms(unittest.TestCase):
    """Verify key cells against all 21 booklet paradigm tables (with booklet typos fixed)."""

    def check_verb(self, vid: str, past_exp: dict, pres_exp: dict, subj_exp: dict,
                   imp_exp: dict | None = None, neg_past_exp: dict | None = None,
                   part_exp: str | None = None):
        v = BY_ID[vid]
        res = conj.conjugate_verb(v)
        nfc = lambda s: unicodedata.normalize("NFC", s)
        for p, want in past_exp.items():
            got = res["past"][p]["ar"]
            self.assertEqual(got, nfc(want), f"{v['arabic']} past[{p}]: got {got!r} != {want!r}")
        for p, want in pres_exp.items():
            got = res["present"][p]["ar"]
            self.assertEqual(got, nfc(want), f"{v['arabic']} present[{p}]: got {got!r} != {want!r}")
        for p, want in subj_exp.items():
            got = res["subjunctive"][p]["ar"]
            self.assertEqual(got, nfc(want), f"{v['arabic']} subj[{p}]: got {got!r} != {want!r}")
        if imp_exp:
            for p, want in imp_exp.items():
                got = res["imperative"][p]["ar"]
                self.assertEqual(got, nfc(want), f"{v['arabic']} imp[{p}]: got {got!r} != {want!r}")
        if neg_past_exp:
            for p, want in neg_past_exp.items():
                got = res["neg_past"][p]["ar"]
                self.assertEqual(got, nfc(want), f"{v['arabic']} neg_past[{p}]: got {got!r} != {want!r}")
        if part_exp:
            got = res["participle"]["ms"]["ar"]
            self.assertEqual(got, nfc(part_exp), f"{v['arabic']} participle[ms]: got {got!r} != {part_exp!r}")

    def test_f1_shirib_S_ia(self):
        self.check_verb(
            "3283",
            past_exp={"1s": "شِرِبِت", "2fs": "شِرِبْتِ", "3ms": "شِرِب", "3fs": "شِرْبَت", "1p": "شِرِبْنا", "3mp": "شِرْبوا"},
            pres_exp={"1s": "بَشْرَب", "2ms": "بِتِشْرَب", "2fs": "بِتِشْرَبي", "3ms": "بِشْرَب", "1p": "بِنِشْرَب", "3mp": "بِشْرَبوا"},
            subj_exp={"1s": "أَشْرَب", "3ms": "يِشْرَب", "2mp": "تِشْرَبوا"},
            imp_exp={"2ms": "اِشْرَب", "2fs": "اِشْرَبي", "2mp": "اِشْرَبوا", "2fp": "اِشْرَبِن"},
            neg_past_exp={"1s": "مَشِرِبْتِش", "2fs": "مَشِرِبْتيش", "3ms": "مَشِرِبِش", "1p": "مَشِرِبْناش", "3mp": "مَشِرْبوش"},
            part_exp="شارِب",
        )

    def test_f1_azaf_S_ai(self):
        self.check_verb(
            "5018",
            past_exp={"1s": "عَزَفِت", "3ms": "عَزَف", "3fs": "عَزَفَت", "3mp": "عَزَفوا"},
            pres_exp={"1s": "بَعْزِف", "2fs": "بِتِعْزِفي", "3ms": "بِعْزِف", "1p": "بِنِعْزِف"},
            subj_exp={"1s": "أَعْزِف", "3ms": "يِعْزِف"},
            imp_exp={"2ms": "اِعْزِف", "2fs": "اِعْزِفي", "2mp": "اِعْزِفوا"},
            part_exp="عازِف",
        )

    def test_f1_daras_S_au(self):
        self.check_verb(
            "4354",
            past_exp={"1s": "دَرَسِت", "3ms": "دَرَس", "3fs": "دَرَسَت", "1p": "دَرَسْنا"},
            pres_exp={"1s": "بَدْرُس", "2ms": "بِتُدْرُس", "2fs": "بِتُدْرُسي", "3ms": "بِدْرُس", "1p": "بِنُدْرُس"},
            subj_exp={"1s": "أَدْرُس", "3ms": "يُدْرُس", "2mp": "تُدْرُسوا"},
            imp_exp={"2ms": "اُدْرُس", "2fs": "اُدْرُسي", "2mp": "اُدْرُسوا"},
            part_exp="دارِس",
        )

    def test_f1_akal_HAMZA(self):
        self.check_verb(
            "2376",
            past_exp={"1s": "أَكَلِت", "3ms": "أَكَل", "3fs": "أَكَلَت", "3mp": "أَكَلوا"},
            pres_exp={"1s": "بُوكِل", "2ms": "بْتُوكِل", "2fs": "بْتُوكِلي", "3ms": "بُوكِل", "1p": "بْنُوكِل", "3mp": "بُوكِلوا"},
            subj_exp={"1s": "أُوكِل", "3ms": "يُوكِل", "2mp": "تُوكِلوا"},
            imp_exp={"2ms": "كُل", "2fs": "كُلي", "2mp": "كُلوا", "2fp": "كُلِن"},
            part_exp="ماكِل",
        )
        akhadh = conj.conjugate_verb(BY_ID["413"])
        self.assertEqual(akhadh["participle"]["ms"]["ar"], "ماخِذ")
        self.assertEqual(akhadh["participle"]["fs"]["ar"], "ماخْذِة")
        self.assertEqual(akhadh["participle"]["pl"]["ar"], "ماخْذين")

    def test_f1_saal_S_aa(self):
        self.check_verb(
            "464",
            past_exp={"1s": "سَأَلِت", "3ms": "سَأَل", "3fs": "سَأَلَت", "3mp": "سَأَلوا"},
            pres_exp={"1s": "بَسْأَل", "2ms": "بِتِسْأَل", "3ms": "بِسْأَل", "1p": "بِنِسْأَل"},
            subj_exp={"1s": "أَسْأَل", "3ms": "يِسْأَل"},
            imp_exp={"2ms": "اِسْأَل", "2mp": "اِسْأَلوا"},
            part_exp="سائِل",
        )

    def test_f1_rah_H_u(self):
        self.check_verb(
            "960",
            past_exp={"1s": "رُحِت", "2fs": "رُحْتِ", "3ms": "راح", "3fs": "راحَت", "1p": "رُحْنا", "3mp": "راحوا"},
            pres_exp={"1s": "بَروح", "2ms": "بِتْروح", "2fs": "بِتْروحي", "3ms": "بِروح", "1p": "بِنْروح", "3mp": "بِروحوا"},
            subj_exp={"1s": "أَروح", "3ms": "يْروح", "2mp": "تْروحوا"},
            imp_exp={"2ms": "روح", "2fs": "روحي", "2mp": "روحوا"},
            neg_past_exp={"1s": "مَرُحْتِش", "2fs": "مَرُحْتيش", "3ms": "مَراحِش", "3mp": "مَراحوش"},
            part_exp="رايِح",
        )

    def test_f1_bat_H_a(self):
        self.check_verb(
            "8122",
            past_exp={"1s": "بِتِت", "3ms": "بات", "3fs": "باتَت", "1p": "بِتْنا", "3mp": "باتوا"},
            pres_exp={"1s": "بَبات", "2ms": "بِتْبات", "3ms": "بِبات", "1p": "بِنْبات"},
            subj_exp={"1s": "أَبات", "3ms": "يْبات"},
            imp_exp={"2ms": "بات", "2fs": "باتي", "2mp": "باتوا"},
            part_exp="بايِت",
        )

    def test_f1_aash_H_i(self):
        self.check_verb(
            "4018",
            past_exp={"1s": "عِشِت", "2fs": "عِشْتِ", "3ms": "عاش", "3fs": "عاشَت", "1p": "عِشْنا", "3mp": "عاشوا"},
            pres_exp={"1s": "بَعيش", "2ms": "بِتْعيش", "2fs": "بِتْعيشي", "3ms": "بِعيش", "1p": "بِنْعيش"},
            subj_exp={"1s": "أَعيش", "3ms": "يْعيش"},
            imp_exp={"2ms": "عيش", "2fs": "عيشي", "2mp": "عيشوا"},
            part_exp="عايِش",
        )

    def test_f1_haka_FW_ai(self):
        self.check_verb(
            "434",
            past_exp={"1s": "حَكيت", "2fs": "حَكيتِ", "3ms": "حَكَى", "3fs": "حَكَت", "1p": "حَكينا", "3mp": "حَكوا"},
            pres_exp={"1s": "بَحْكي", "2ms": "بِتِحْكي", "2fs": "بِتِحْكي", "3ms": "بِحْكي", "2mp": "بِتِحْكوا", "2fp": "بِتِحْكين"},
            subj_exp={"1s": "أَحْكي", "3ms": "يِحْكي", "3mp": "يِحْكوا"},
            imp_exp={"2ms": "اِحْكي", "2fs": "اِحْكي", "2mp": "اِحْكوا"},
            part_exp="حاكي",
        )

    def test_f1_nisi_FW_ia(self):
        self.check_verb(
            "2410",
            past_exp={"1s": "نِسيت", "2fs": "نِسيتِ", "3ms": "نِسِي", "3fs": "نِسْيَت", "1p": "نِسينا", "3mp": "نِسْيوا"},
            pres_exp={"1s": "بَنْسى", "2ms": "بِتِنْسى", "2fs": "بِتِنْسي", "3ms": "بِنْسى", "2mp": "بِتِنْسوا", "2fp": "بِتِنْسين"},
            subj_exp={"1s": "أَنْسى", "3ms": "يِنْسى", "2fs": "تِنْسي", "3mp": "يِنْسوا"},
            imp_exp={"2ms": "اِنْسى", "2fs": "اِنْسي", "2mp": "اِنْسوا"},
            part_exp="ناسي",
        )

    def test_f1_ija_IRREG(self):
        self.check_verb(
            "1781",
            past_exp={"1s": "إِجيت", "3ms": "إِجا", "3fs": "إِجَت", "1p": "إِجينا", "3mp": "إِجوا"},
            pres_exp={"1s": "باجي", "2ms": "بْتيجي", "3ms": "بيجي", "1p": "بْنيجي", "3mp": "بيجوا"},
            subj_exp={"1s": "آجي", "2ms": "تيجي", "3ms": "ييجي", "3mp": "ييجوا", "3fp": "ييجِن"},
            imp_exp={"2ms": "تَعال", "2fs": "تَعالي", "2mp": "تَعالوا", "2fp": "تَعالِن"},
            neg_past_exp={"1s": "مَجيتِش", "2fs": "مَجيتيش", "3ms": "مَجاش", "3fs": "مَجَتِش", "1p": "مَجيناش", "3mp": "مَجوش"},
            part_exp="جاي",
        )
        res = conj.conjugate_verb(BY_ID["1781"])
        self.assertEqual(res["subjunctive"]["3ms"]["tr"], "יִיגִ׳י")
        self.assertEqual(res["neg_imperative"]["2ms"]["ar"], "لا تيجي")
        self.assertEqual(res["neg_imperative"]["2fs"]["ar"], "لا تيجي")
        self.assertEqual(res["neg_imperative"]["2mp"]["ar"], "لا تيجوا")
        self.assertEqual(res["neg_imperative"]["2fp"]["ar"], "لا تيجِن")

    def test_f1_habb_G_i(self):
        self.check_verb(
            "1087",
            past_exp={"1s": "حَبّيت", "2fs": "حَبّيتِ", "3ms": "حَبّ", "3fs": "حَبَّت", "1p": "حَبّينا", "3mp": "حَبّوا"},
            pres_exp={"1s": "بَحِبّ", "2ms": "بِتْحِبّ", "2fs": "بِتْحِبّي", "3ms": "بِحِبّ", "1p": "بِنْحِبّ", "3mp": "بِحِبّوا"},
            subj_exp={"1s": "أَحِبّ", "3ms": "يْحِبّ"},
            imp_exp={"2ms": "حِبّ", "2fs": "حِبّي", "2mp": "حِبّوا"},
            part_exp="حابّ",
        )

    def test_f1_radd_G_u(self):
        self.check_verb(
            "1481",
            past_exp={"1s": "رَدّيت", "3ms": "رَدّ", "3fs": "رَدَّت", "3mp": "رَدّوا"},
            pres_exp={"1s": "بَرُدّ", "2ms": "بِتْرُدّ", "3ms": "بِرُدّ", "1p": "بِنْرُدّ"},
            subj_exp={"1s": "أَرُدّ", "3ms": "يْرُدّ"},
            imp_exp={"2ms": "رُدّ", "2fs": "رُدّي", "2mp": "رُدّوا"},
            part_exp="رادّ",
        )

    def test_f2_fakkar(self):
        self.check_verb(
            "1198",
            past_exp={"1s": "فَكَّرِت", "3ms": "فَكَّر", "3fs": "فَكَّرَت", "1p": "فَكَّرْنا", "3mp": "فَكَّروا"},
            pres_exp={"1s": "بَفَكِّر", "2ms": "بِتْفَكِّر", "2fs": "بِتْفَكِّري", "3ms": "بِفَكِّر", "1p": "بِنْفَكِّر"},
            subj_exp={"1s": "أَفَكِّر", "3ms": "يْفَكِّر"},
            imp_exp={"2ms": "فَكِّر", "2fs": "فَكِّري", "2mp": "فَكِّروا"},
            part_exp="مْفَكِّر",
        )

    def test_f3_hawal(self):
        self.check_verb(
            "5678",
            past_exp={"1s": "حاوَلِت", "3ms": "حاوَل", "3fs": "حاوَلَت", "3mp": "حاوَلوا"},
            pres_exp={"1s": "بَحاوِل", "2ms": "بِتْحاوِل", "3ms": "بِحاوِل", "1p": "بِنْحاوِل"},
            subj_exp={"1s": "أَحاوِل", "3ms": "يْحاوِل"},
            imp_exp={"2ms": "حاوِل", "2fs": "حاوِلي", "2mp": "حاوِلوا"},
            part_exp="مْحاوِل",
        )

    def test_f4_ajbar(self):
        self.check_verb(
            "3865",
            past_exp={"1s": "أَجْبَرِت", "3ms": "أَجْبَر", "3fs": "أَجْبَرَت", "3mp": "أَجْبَروا"},
            pres_exp={"1s": "بَجْبِر", "2ms": "بِتِجْبِر", "3ms": "بِجْبِر", "1p": "بِنِجْبِر"},
            subj_exp={"1s": "أَجْبِر", "3ms": "يِجْبِر"},
            imp_exp={"2ms": "اِجْبِر", "2fs": "اِجْبِري", "2mp": "اِجْبِروا"},
            part_exp="مِجْبِر",
        )

    def test_f5_trayyah(self):
        self.check_verb(
            "291",
            past_exp={"1s": "تْرَيَّحِت", "3ms": "تْرَيَّح", "3fs": "تْرَيَّحَت", "3mp": "تْرَيَّحوا"},
            pres_exp={"1s": "بَتْرَيَّح", "2ms": "بِتِتْرَيَّح", "3ms": "بِتْرَيَّح", "1p": "بِنِتْرَيَّح"},
            subj_exp={"1s": "أَتْرَيَّح", "2ms": "تِتْرَيَّح", "3ms": "يِتْرَيَّح"},
            imp_exp={"2ms": "تْرَيَّح", "2fs": "تْرَيَّحي", "2mp": "تْرَيَّحوا"},
            part_exp="مِتْرَيِّح",
        )

    def test_f6_tnazal(self):
        self.check_verb(
            "5401",
            past_exp={"1s": "تْنازَلِت", "3ms": "تْنازَل", "3fs": "تْنازَلَت", "3mp": "تْنازَلوا"},
            pres_exp={"1s": "بَتْنازَل", "2ms": "بِتِتْنازَل", "3ms": "بِتْنازَل", "1p": "بِنِتْنازَل"},
            subj_exp={"1s": "أَتْنازَل", "3ms": "يِتْنازَل"},
            imp_exp={"2ms": "تْنازَل", "2fs": "تْنازَلي", "2mp": "تْنازَلوا"},
            part_exp="مِتْنازِل",
        )

    def test_f7_injabar(self):
        self.check_verb(
            "booklet-45",
            past_exp={"1s": "اِنْجَبَرِت", "3ms": "اِنْجَبَر", "3fs": "اِنْجَبَرَت", "3mp": "اِنْجَبَروا"},
            pres_exp={"1s": "بَنْجِبِر", "2ms": "بِتِنْجِبِر", "3ms": "بِنْجِبِر", "1p": "بِنِنْجِبِر"},
            subj_exp={"1s": "أَنْجِبِر", "3ms": "يِنْجِبِر"},
            imp_exp={"2ms": "اِنْجِبِر", "2fs": "اِنْجِبِري", "2mp": "اِنْجِبِروا"},
            part_exp="مِنْجِبِر",
        )

    def test_f8_ishtaghal(self):
        self.check_verb(
            "3289",
            past_exp={"1s": "اِشْتَغَلِت", "3ms": "اِشْتَغَل", "3fs": "اِشْتَغَلَت", "3mp": "اِشْتَغَلوا"},
            pres_exp={"1s": "بَشْتِغِل", "2ms": "بِتِشْتِغِل", "3ms": "بِشْتِغِل", "1p": "بِنِشْتِغِل"},
            subj_exp={"1s": "أَشْتِغِل", "3ms": "يِشْتِغِل"},
            imp_exp={"2ms": "اِشْتِغِل", "2fs": "اِشْتِغِلي", "2mp": "اِشْتِغِلوا"},
            part_exp="مِشْتِغِل",
        )

    def test_f10_istaamal(self):
        self.check_verb(
            "3722",
            past_exp={"1s": "اِسْتَعْمَلِت", "3ms": "اِسْتَعْمَل", "3fs": "اِسْتَعْمَلَت", "3mp": "اِسْتَعْمَلوا"},
            pres_exp={"1s": "بَسْتَعْمِل", "2ms": "بِتِسْتَعْمِل", "3ms": "بِسْتَعْمِل", "1p": "بِنِسْتَعْمِل"},
            subj_exp={"1s": "أَسْتَعْمِل", "3ms": "يِسْتَعْمِل"},
            imp_exp={"2ms": "اِسْتَعْمِل", "2fs": "اِسْتَعْمِلي", "2mp": "اِسْتَعْمِلوا"},
            part_exp="مِسْتَعْمِل",
        )


class TestEdgeCases(unittest.TestCase):
    """Verify weak/hollow/geminate/quadriliteral/doubly-weak verbs across all Forms."""

    def test_edge_cases(self):
        # F1 Initial-Waw + doubly weak وعي
        v = conj.conjugate_verb(BY_ID["8185"])  # وعي / بُوعى
        self.assertEqual(v["past"]["1s"]["ar"], "وِعيت")
        self.assertEqual(v["present"]["2ms"]["ar"], "بْتُوعى")
        self.assertEqual(v["present"]["2fs"]["ar"], "بْتُوعي")
        self.assertEqual(v["present"]["3mp"]["ar"], "بُوعوا")

        # F4 Hollow أَراد / بِريد
        v = conj.conjugate_verb(BY_ID["5923"])
        self.assertEqual(v["past"]["1s"]["ar"], "أَرَدِت")
        self.assertEqual(v["past"]["3mp"]["ar"], "أَرادوا")
        self.assertEqual(v["present"]["1s"]["ar"], "بَريد")
        self.assertEqual(v["participle"]["ms"]["ar"], "مِريد")

        # F4 Geminate أَصَرّ / بِصِرّ
        v = conj.conjugate_verb(BY_ID["5420"])
        self.assertEqual(v["past"]["1s"]["ar"], "أَصَرّيت")
        self.assertEqual(v["present"]["2ms"]["ar"], "بِتْصِرّ")
        self.assertEqual(v["imperative"]["2ms"]["ar"], "صِرّ")

        # F7 Geminate اِنْحَلّ / بِنْحَلّ
        v = conj.conjugate_verb(BY_ID["3266"])
        self.assertEqual(v["past"]["1s"]["ar"], "اِنْحَلّيت")
        self.assertEqual(v["neg_past"]["1s"]["ar"], "مَنْحَلّيتِش")

        # F8 Hollow اِحْتار / بِحْتار
        v = conj.conjugate_verb(BY_ID["booklet-47"])
        self.assertEqual(v["past"]["1s"]["ar"], "اِحْتَرِت")
        self.assertEqual(v["past"]["3ms"]["ar"], "اِحْتار")
        self.assertEqual(v["present"]["1s"]["ar"], "بَحْتار")

        # F8 Initial-Waw اِتَّصَل / بِتَّصِل
        v = conj.conjugate_verb(BY_ID["3855"])
        self.assertEqual(v["past"]["1s"]["ar"], "اِتَّصَلِت")
        self.assertEqual(v["present"]["1s"]["ar"], "بَتَّصِل")
        self.assertEqual(v["present"]["2ms"]["ar"], "بِتِتَّصِل")

        # F9 اِحْمَرّ / بِحْمَرّ
        v = conj.conjugate_verb(BY_ID["3290"])
        self.assertEqual(v["past"]["1s"]["ar"], "اِحْمَرّيت")
        self.assertEqual(v["participle"]["ms"]["ar"], "مِحْمَرّ")

        # F10 Hollow اِسْتَفاد / بِسْتَفيد & Geminate اِسْتَمَرّ & Irreg اِسْتَنّى
        v = conj.conjugate_verb(BY_ID["4211"])
        self.assertEqual(v["past"]["1s"]["ar"], "اِسْتَفَدِت")
        self.assertEqual(v["present"]["3ms"]["ar"], "بِسْتَفيد")

        v = conj.conjugate_verb(BY_ID["3077"])
        self.assertEqual(v["past"]["1s"]["ar"], "اِسْتَمَرّيت")

        v = conj.conjugate_verb(BY_ID["4580"])
        self.assertEqual(v["past"]["1s"]["ar"], "اِسْتَنّيت")
        self.assertEqual(v["present"]["2fs"]["ar"], "بِتِسْتَنّي")
        self.assertEqual(v["participle"]["ms"]["ar"], unicodedata.normalize("NFC", "مِسْتَنِّي"))

        # Q4 quadriliteral اِطْمَأَنّ
        self.assertEqual(BY_ID["2999"]["binyan"], 14)
        self.assertEqual(BY_ID["3986"]["binyan"], 11)  # Q1 تَرْجَم
        self.assertEqual(BY_ID["3081"]["binyan"], 12)  # Q2 تْبَهْدَل
        v = conj.conjugate_verb(BY_ID["2999"])
        self.assertEqual(v["past"]["1s"]["ar"], "اِطْمَأَنّيت")
        self.assertEqual(v["present"]["1s"]["ar"], "بَطْمَئِنّ")
        self.assertEqual(v["participle"]["ms"]["ar"], "مِطْمَئِنّ")

        # F1 Feeling participle فَعْلان for تعب, عرق, ضعف
        v = conj.conjugate_verb(BY_ID["4019"])
        self.assertIn("falan", v["participle"])
        self.assertEqual(v["participle"]["falan"]["ms"]["ar"], "تَعْبان")
        v = conj.conjugate_verb(BY_ID["5041"])
        self.assertEqual(v["participle"]["falan"]["ms"]["ar"], "عَرْقان")
        v = conj.conjugate_verb(BY_ID["9640"])
        self.assertEqual(v["participle"]["falan"]["ms"]["ar"], "ضَعْفان")

    def test_passive_participles_where_they_exist(self):
        nfc = lambda s: unicodedata.normalize("NFC", s)
        # Positive transitive cases across Binyanim & root shapes
        expected_present = {
            "1110": ("مَكْتوب", "مَكْتوبِة", "مَكْتوبين", "مَكْتوبات"),        # B1 Sound كتب
            "61":   ("مَحْطوط", "مَحْطوطِة", "مَحْطوطين", "مَحْطوطات"),        # B1 Geminate حَطّ
            "9652": ("مَشْوِي", "مَشْوِيِّة", "مَشْوِيّين", "مَشْوِيّات"),       # B1 Final-Weak شَوَى
            "290":  ("مَبْيوع", "مَبْيوعِة", "مَبْيوعين", "مَبْيوعات"),        # B1 Hollow باع
            "4869": ("مَقْروء", "مَقْروءِة", "مَقْروئين", "مَقْروءات"),        # B1 Final-Hamza قرا
            "312":  ("مْسَكَّر", "مْسَكَّرِة", "مْسَكَّرين", "مْسَكَّرات"),     # B2 Sound سَكَّر
            "5686": ("مْعَبَّى", "مْعَبّايِة", "مْعَبّايين", "مْعَبّايات"),     # B2 Final-Weak عَبَّى
            "3986": ("مْتَرْجَم", "مْتَرْجَمِة", "مْتَرْجَمين", "مْتَرْجَمات"),   # Q1 Quad تَرْجَم
            "7475": ("مْبارَك", "مْبارَكِة", "مْبارَكين", "مْبارَكات"),       # B3 Sound بارَك
            "3865": ("مُجْبَر", "مُجْبَرِة", "مُجْبَرين", "مُجْبَرات"),        # B4 Sound أَجْبَر
            "1040": ("مُعْطَى", "مُعْطايِة", "مُعْطايين", "مُعْطايات"),        # B4 Final-Weak أَعْطى
            "3428": ("مِتْبَنَّى", "مِتْبَنّايِة", "مِتْبَنّايين", "مِتْبَنّايات"), # B5 attested تْبَنَّى
            "4826": ("مُحْتَرَم", "مُحْتَرَمِة", "مُحْتَرَمين", "مُحْتَرَمات"),   # B8 Sound اِحْتَرَم
            "1405": ("مُحْتَلّ", "مُحْتَلِّة", "مُحْتَلّين", "مُحْتَلّات"),     # B8 Geminate اِحْتَلّ
            "3722": ("مُسْتَعْمَل", "مُسْتَعْمَلِة", "مُسْتَعْمَلين", "مُسْتَعْمَلات"), # B10 Sound اِسْتَعْمَل
        }
        for vid, (ms, fs, pl, fp) in expected_present.items():
            pp = conj.conjugate_verb(BY_ID[vid])["passive_participle"]
            self.assertIsNotNone(pp, f"Expected passive participle for {vid}")
            self.assertEqual(pp["ms"]["ar"], nfc(ms), f"{vid} pp ms")
            self.assertEqual(pp["fs"]["ar"], nfc(fs), f"{vid} pp fs")
            self.assertEqual(pp["pl"]["ar"], nfc(pl), f"{vid} pp pl")
            self.assertEqual(pp["fp"]["ar"], nfc(fp), f"{vid} pp fp")

        # Negative intransitive / reflexive / passive cases MUST be None
        expected_none = [
            "960",        # B1 راح (went)
            "968",        # B1 نام (slept)
            "426",        # B1 مات (died)
            "1781",       # B1 إِجا (came)
            "4019",       # B1 تعب (got tired)
            "3375",       # B2 رَوَّح (went home)
            "157",        # B3 سافَر (traveled)
            "booklet-28", # B4 أَفْلَس (went bankrupt)
            "291",        # B5 تْرَيَّح (rested)
            "8591",       # B6 تْصالَح (reconciled)
            "booklet-45", # B7 اِنْجَبَر (was forced)
            "3289",       # B8 اِشْتَغَل (worked)
            "3290",       # B9 اِحْمَرّ (blushed)
            "9457",       # B10 اِسْتَراح (rested)
            "2999",       # Q4 quad اِطْمَأَنّ (calmed down)
        ]
        for vid in expected_none:
            pp = conj.conjugate_verb(BY_ID[vid])["passive_participle"]
            self.assertIsNone(pp, f"Intransitive/passive verb {vid} ({BY_ID[vid]['arabic']}) should NOT have passive participle")


class TestAllVerbsSanity(unittest.TestCase):
    """Run the conjugator across EVERY SINGLE verb in data/all_verbs.json."""

    def test_passive_eligibility_sets_have_no_stale_or_mismatched_ids(self):
        checks = [
            ("PASSIVE_ALLOW_F5_F6", conj.PASSIVE_ALLOW_F5_F6, {5, 6}),
            ("PASSIVE_ALLOW_F8", conj.PASSIVE_ALLOW_F8, {8}),
            ("PASSIVE_ALLOW_F10", conj.PASSIVE_ALLOW_F10, {10}),
            ("PASSIVE_EXCLUDE_F1", conj.PASSIVE_EXCLUDE_F1, {1}),
            ("PASSIVE_EXCLUDE_F2", conj.PASSIVE_EXCLUDE_F2, {2, 11}),
            ("PASSIVE_EXCLUDE_F3", conj.PASSIVE_EXCLUDE_F3, {3}),
            ("PASSIVE_EXCLUDE_F4", conj.PASSIVE_EXCLUDE_F4, {4}),
        ]
        for name, id_set, expected_binyans in checks:
            unknown = sorted(id_set - set(BY_ID.keys()))
            self.assertEqual(unknown, [], f"Stale/unknown verb IDs in {name}: {unknown}")
            wrong_b = [
                (vid, BY_ID[vid]["binyan"])
                for vid in sorted(id_set)
                if BY_ID[vid]["binyan"] not in expected_binyans
            ]
            self.assertEqual(wrong_b, [], f"Wrong-binyan verb IDs in {name}: {wrong_b}")

    def test_all_verbs_conjugate_cleanly(self):
        self.assertEqual(len(ALL_VERBS), 1411)
        for verb in ALL_VERBS:
            self.assertTrue(verb["hebrew"].strip(), f"Empty Hebrew gloss on {verb['id']} ({verb['arabic']})")
            res = conj.conjugate_verb(verb)
            vid = f"{verb['id']} ({verb['arabic']}/{verb['present']})"

            for tense in ("past", "neg_past", "present", "neg_present", "subjunctive"):
                self.assertEqual(len(res[tense]), 10, f"{vid} {tense} missing pronouns")
                for p, cell in res[tense].items():
                    ar, tr = cell["ar"], cell["tr"]
                    self.assertTrue(ar.strip(), f"Empty {vid} {tense}[{p}]")
                    self.assertTrue(tr.strip(), f"Empty translit {vid} {tense}[{p}]")
                    self.assertIsNone(BAD_DOUBLE_VOWEL_RE.search(ar), f"Double vowel in {vid} {tense}[{p}]: {ar!r}")
                    self.assertIsNone(BAD_TRIPLE_SHADDA_RE.search(ar), f"Double shadda in {vid} {tense}[{p}]: {ar!r}")
                    self.assertIsNone(BAD_HE_DOUBLE_VOWEL_RE.search(tr), f"Double Hebrew vowel in {vid} {tense}[{p}]: {tr!r}")
                    self.assertNotIn("\u0651", tr, f"Arabic shadda leaked into Hebrew tr {vid} {tense}[{p}]: {tr!r}")
                    self.assertIsNone(ASCII_RE.search(ar), f"ASCII in {vid} {tense}[{p}]: {ar!r}")
                    self.assertNotIn("واا", ar, f"Malformed plural in {vid} {tense}[{p}]: {ar!r}")

            for tense in ("imperative", "neg_imperative"):
                self.assertEqual(len(res[tense]), 4, f"{vid} {tense} wrong count")
                for p, cell in res[tense].items():
                    ar, tr = cell["ar"], cell["tr"]
                    self.assertTrue(ar.strip() and tr.strip(), f"Empty {vid} {tense}[{p}]")
                    self.assertIsNone(BAD_DOUBLE_VOWEL_RE.search(ar), f"Double vowel in {vid} {tense}[{p}]: {ar!r}")
                    self.assertIsNone(BAD_HE_DOUBLE_VOWEL_RE.search(tr), f"Double Hebrew vowel in {vid} {tense}[{p}]: {tr!r}")

            for form in ("ms", "fs", "pl", "fp"):
                ar = res["participle"][form]["ar"]
                tr = res["participle"][form]["tr"]
                self.assertTrue(ar.strip() and tr.strip(), f"Empty participle {vid}[{form}]")
                self.assertIsNone(BAD_DOUBLE_VOWEL_RE.search(ar), f"Double vowel in participle {vid}[{form}]: {ar!r}")
                self.assertIsNone(BAD_HE_DOUBLE_VOWEL_RE.search(tr), f"Double Hebrew vowel in participle {vid}[{form}]: {tr!r}")

            if res["passive_participle"]:
                for form in ("ms", "fs", "pl", "fp"):
                    ar = res["passive_participle"][form]["ar"]
                    tr = res["passive_participle"][form]["tr"]
                    self.assertTrue(ar.strip() and tr.strip(), f"Empty passive participle {vid}[{form}]")
                    self.assertIsNone(BAD_DOUBLE_VOWEL_RE.search(ar), f"Double vowel in passive participle {vid}[{form}]: {ar!r}")
                    self.assertIsNone(BAD_HE_DOUBLE_VOWEL_RE.search(tr), f"Double Hebrew vowel in passive participle {vid}[{form}]: {tr!r}")


if __name__ == "__main__":
    unittest.main()
