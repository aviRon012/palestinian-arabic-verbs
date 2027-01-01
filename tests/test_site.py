# -*- coding: utf-8 -*-
"""End-to-end integrity checks for the generated static documentation site in site/.

Verifies:
  1. Exact page count (index + about + 404 + 7 guides + 13 binyan pages + master verb index + 1,411 verb pages = 1,435 HTML pages)
  2. Every internal href and src across ALL 1,435 HTML pages resolves to a real file in site/
  3. search-data.js parses as valid JS/JSON and every search URL exists in site/
  4. Key verb pages contain complete 10-pronoun tables, examples, derived words, and same-root links
  5. Zero legacy third-party prose in public datasets & canonical JSON/CSV exports stay in sync
"""
import csv
import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SITE = REPO / "site"
ENRICHED = json.loads((REPO / "data" / "enriched_verbs.json").read_text(encoding="utf-8"))
BY_ID = {str(v["id"]): v for v in ENRICHED}

HREF_RE = re.compile(r'(?:href|src)="([^"]+)"')


class TestGeneratedSite(unittest.TestCase):
    def test_site_structure_and_page_count(self):
        self.assertTrue((SITE / "index.html").exists())
        self.assertTrue((SITE / "404.html").exists())
        self.assertTrue((SITE / "sitemap.xml").exists())
        self.assertTrue((SITE / "robots.txt").exists())
        self.assertTrue((SITE / ".nojekyll").exists())
        self.assertTrue((SITE / "assets" / "style.css").exists())
        self.assertTrue((SITE / "assets" / "app.js").exists())
        self.assertTrue((SITE / "assets" / "search-data.js").exists())
        self.assertTrue((SITE / "assets" / "og-card.png").exists())

        html_files = list(SITE.rglob("*.html"))
        # 1 home + 1 about + 1 404 + 7 guides + 13 binyan (10 triliteral + 3 quad) + 1 verbs/index + 1411 verbs = 1435
        self.assertEqual(len(html_files), 1 + 1 + 1 + 7 + 13 + 1 + len(ENRICHED))
        self.assertTrue((SITE / "about.html").exists())
        about_txt = (SITE / "about.html").read_text(encoding="utf-8")
        for needle in (
            "מטרת האתר", "איך משתמשים באתר", "תודות, מקורות וקרדיטים",
            'property="og:image"', "fonts.googleapis.com",
            'id="theme-select"', 'value="hc-dark"', 'value="hc-light"',
            'class="skip-link"', 'id="main-content"', 'id="font-toggle"', 'role="combobox"',
        ):
            self.assertIn(needle, about_txt)
        sm_txt = (SITE / "sitemap.xml").read_text(encoding="utf-8")
        self.assertEqual(sm_txt.count("<url>"), 1 + 1 + 7 + 13 + 1 + len(ENRICHED))
        self.assertTrue((SITE / "guides" / "07-modals-and-auxiliaries.html").exists())
        self.assertTrue((SITE / "binyan" / "q1.html").exists())
        self.assertTrue((SITE / "binyan" / "q2.html").exists())
        self.assertTrue((SITE / "binyan" / "q4.html").exists())
        self.assertFalse((SITE / "binyan" / "irregular.html").exists())

    def test_search_index_valid_and_all_targets_exist(self):
        raw = (SITE / "assets" / "search-data.js").read_text(encoding="utf-8")
        self.assertTrue(raw.startswith("window.SEARCH_INDEX=") and raw.endswith(";"))
        items = json.loads(raw[len("window.SEARCH_INDEX="):-1])
        # 1 about + 7 guides + 13 binyan + 1411 verbs = 1432
        self.assertEqual(len(items), 1 + 7 + 13 + len(ENRICHED))
        for item in items:
            target = SITE / item["u"]
            self.assertTrue(target.exists(), f"Broken search index target: {item['u']}")

    def test_zero_broken_internal_links_across_all_pages(self):
        from concurrent.futures import ThreadPoolExecutor

        existing = {p.resolve() for p in SITE.rglob("*") if p.is_file()}
        all_html = [p for p in existing if p.suffix == ".html"]
        he_ar_diac_re = re.compile(r"[\u0590-\u05FF][\u0591-\u05C7׳]*[\u064B-\u065F]")
        geresh_niqqud_re = re.compile(r"׳[\u0591-\u05C7]")

        def check_page(page: Path):
            txt = page.read_text(encoding="utf-8")
            bad = []
            m_bad = he_ar_diac_re.search(txt)
            if m_bad:
                bad.append((str(page.relative_to(SITE)), f"Arabic diacritic on Hebrew: {m_bad.group(0)!r}"))
            m_gn = geresh_niqqud_re.search(txt)
            if m_gn:
                bad.append((str(page.relative_to(SITE)), f"Niqqud after geresh: {m_gn.group(0)!r}"))
            for link in HREF_RE.findall(txt):
                if link.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                clean = link.split("#", 1)[0].split("?", 1)[0]
                if not clean:
                    continue
                if clean.startswith("/palestinian-arabic-verbs/"):
                    resolved = (SITE / clean[len("/palestinian-arabic-verbs/"):]).resolve()
                else:
                    resolved = (page.parent / clean).resolve()
                if resolved not in existing:
                    bad.append((str(page.relative_to(SITE)), link))
            return bad

        broken = []
        with ThreadPoolExecutor(max_workers=16) as pool:
            for bad in pool.map(check_page, all_html):
                broken.extend(bad)
        self.assertEqual(broken, [], f"Broken internal links found: {broken[:10]}")

    def test_rich_verb_page_contents(self):
        # Verify clean past-present URL slugs with shadda doubling
        self.assertEqual(BY_ID["3283"]["slug"], "shirib-bishrab")
        self.assertEqual(BY_ID["1110"]["slug"], "katab-biktub")
        self.assertEqual(BY_ID["7180"]["slug"], "dar-bidur")
        self.assertEqual(BY_ID["440"]["slug"], "dar-bidir")
        self.assertEqual(BY_ID["booklet-01"]["slug"], "hasab-bihsib")

        def read_verb(vid: str) -> str:
            return (SITE / "verbs" / f"{BY_ID[vid]['slug']}.html").read_text(encoding="utf-8")

        # Verify شِرِب (3283) has 10-pronoun table (with accessible scopes), 4 imperative forms, 4 participle forms, verbal noun, structured senses
        p = read_verb("3283")
        for needle in ("شِرِبِت", "مَشِرِبْتِش", "بَشْرَب", "اِشْرَب", "اِشْرَبِن", "شارِب", "شارْبات", "مَشْروبات", "משמעויות ודפוסי שימוש", "שם פעולה ומילים גזורות", "شُرُب", 'scope="row"', 'scope="col"'):
            self.assertIn(needle, p, f"Missing expected content {needle!r} on shirib-bishrab.html")

        # Verify booklet-only verb has no broken Madrasa link and no user-facing booklet badge/note
        p_bk = read_verb("booklet-01")
        self.assertIn("حَسَب", p_bk)
        self.assertIn("بِحْسِب", p_bk)
        self.assertNotIn("חוברת הקורס", p_bk)
        self.assertNotIn('href=""', p_bk)

        # Verify Form 1 feeling participle on تعب (4019) — and NO passive participle
        p_taab = read_verb("4019")
        self.assertIn("تَعْبان", p_taab)
        self.assertNotIn("בינוני פועל ובינוני פעול", p_taab)

        # Verify passive participle + categorized derivations on كتب (1110), فتح (452), كِبِر (4744), سَكَّر (312), حَطّ (61)
        p_ktb = read_verb("1110")
        self.assertIn("בינוני פועל ובינוני פעול", p_ktb)
        self.assertIn("مَكْتوب", p_ktb)
        self.assertIn("שם מקום / זמן", p_ktb)
        self.assertIn("مَكْتَب", p_ktb)

        p_fth = read_verb("452")
        self.assertIn("שם כלי", p_fth)
        self.assertIn("مِفْتاح", p_fth)

        p_kbr = read_verb("4744")
        self.assertIn("ערך היתרון", p_kbr)
        self.assertIn("أَكْبَر", p_kbr)
        self.assertIn("תואר קבוע", p_kbr)

        p_hatt = read_verb("61")
        self.assertIn("שם פעולה (מַצְדַר)", p_hatt)
        self.assertIn("مَحَطَّة", p_hatt)

        # Semantic purity regressions: unrelated root homonyms & wrong-binyan duplicates stay excluded
        p_saf = read_verb("6523")
        self.assertIn("صَفّارِة", p_saf)
        self.assertNotIn("أَصْفَر", p_saf)

        p_mna = read_verb("469")
        self.assertNotIn("منوّع", p_mna)

        p_tk = read_verb("5122")
        self.assertNotIn("مَكْتَب", p_tk)

        # Verify master verb table is sorted by spoken Palestinian/Levantine frequency & consistently vocalized
        idx_html = (SITE / "verbs" / "index.html").read_text(encoding="utf-8")
        m_verbs = re.search(r"window\.PAGE_VERBS=(\[.*?\]);", idx_html)
        self.assertIsNotNone(m_verbs)
        page_verbs = json.loads(m_verbs.group(1))
        top5 = [v["ar"] for v in page_verbs[:5]]
        self.assertEqual(top5, ["كان", "قال", "صار", "راح", "عِمِل"])
        # Verify unvocalized Madrasa headwords now show consistent vocalized 3ms (e.g. حَكَى, عِرِف, حَبّ)
        top15 = [v["ar"] for v in page_verbs[:15]]
        self.assertIn("حَكَى", top15)
        self.assertIn("عِرِف", top15)
        self.assertIn("حَبّ", top15)
        # Verify משלב filter and tags were cleanly removed
        self.assertNotIn('"משלב"', idx_html)
        self.assertNotIn("להג אחר", idx_html)

        p_skr = read_verb("312")
        self.assertIn("مْسَكَّر", p_skr)

        # Verify quadriliteral اِطْمَأَنّ (2999) lives under מרובע 4 with exact conjugation & masdar
        p_itm = read_verb("2999")
        self.assertIn("מרובע 4", p_itm)
        self.assertIn("بِطْمَئِنّ", p_itm)
        self.assertIn("اِطْمِئْنان", p_itm)
        self.assertNotIn("בניין חריג", p_itm)

        # Consistency regressions: no Madrasa links, clean root on استحى, clean gloss on ضل, collapsible sections, report link, no peers
        self.assertNotIn("milon.madrasafree.com", p)
        self.assertIn('data-sec="conjugation" open', p)
        self.assertIn("verb-report", p)
        self.assertIn("issues/new?title=", p)
        self.assertNotIn("עוד פעלים באותו משקל", p)
        p_istaha = read_verb("5047")
        self.assertIn("ح.ي.ي", p_istaha)
        self.assertNotIn("ا.س.ت.ح.ى", p_istaha)
        p_dall = read_verb("67")
        self.assertIn("נשאר, המשיך", p_dall)
        self.assertNotIn("המשיך?", p_dall)

    def test_zero_legacy_third_party_prose_in_public_datasets(self):
        forbidden_keys = {"definition", "usage", "phrases", "note", "url", "urls", "source_ids"}
        for name in ("all_verbs.json", "form1_verbs.json", "enriched_verbs.json"):
            raw_txt = (REPO / "data" / name).read_text(encoding="utf-8")
            self.assertNotIn("madrasafree", raw_txt.lower(), f"Third-party URL leaked in data/{name}")
            rows = json.loads(raw_txt)
            for row in rows:
                leaked = forbidden_keys & set(row.keys())
                self.assertEqual(leaked, set(), f"Legacy fields {leaked} found in data/{name} id={row.get('id')}")

    def test_canonical_json_and_csv_exports_in_sync(self):
        all_json = json.loads((REPO / "data" / "all_verbs.json").read_text(encoding="utf-8"))
        f1_json = json.loads((REPO / "data" / "form1_verbs.json").read_text(encoding="utf-8"))
        self.assertEqual(
            [v for v in all_json if v["binyan"] == 1],
            f1_json,
            "data/form1_verbs.json is out of sync with Form 1 entries in data/all_verbs.json",
        )
        for stem, rows in (("all_verbs", all_json), ("form1_verbs", f1_json)):
            with open(REPO / "data" / f"{stem}.csv", encoding="utf-8-sig", newline="") as f:
                csv_rows = list(csv.DictReader(f))
            self.assertEqual(len(csv_rows), len(rows), f"Row count mismatch in data/{stem}.csv")
            for jr, cr in zip(rows, csv_rows):
                self.assertEqual(str(jr["id"]), cr["id"], f"ID mismatch in data/{stem}.csv")
                self.assertEqual(str(jr["binyan"]), cr["binyan"], f"Binyan mismatch in data/{stem}.csv id={jr['id']}")
                self.assertEqual(jr["arabic"], cr["arabic"], f"Arabic mismatch in data/{stem}.csv id={jr['id']}")
                self.assertEqual(jr["present"], cr["present"], f"Present mismatch in data/{stem}.csv id={jr['id']}")
                self.assertEqual(jr["hebrew"], cr["hebrew"], f"Hebrew mismatch in data/{stem}.csv id={jr['id']}")


if __name__ == "__main__":
    unittest.main()
