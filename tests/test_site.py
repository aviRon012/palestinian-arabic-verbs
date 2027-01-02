# -*- coding: utf-8 -*-
"""End-to-end integrity checks for the generated static documentation site in site/.

Verifies:
  1. Exact page count (index + about + 404 + 8 guides + 13 binyan pages + master verb index + 1,411 verb pages = 1,436 HTML pages)
  2. Every internal href and src across ALL 1,436 HTML pages resolves to a real file in site/
  3. search-data.js parses as valid JS/JSON and every search URL exists in site/
  4. Key verb pages contain complete 10-pronoun tables, examples, derived words, and same-root links
  5. Zero legacy third-party prose in public datasets & canonical JSON/CSV exports stay in sync
"""
import csv
import json
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import build_site  # noqa: E402

SITE = REPO / "site"
ENRICHED_PATH = REPO / "data" / "enriched_verbs.json"

HREF_RE = re.compile(r'(?:href|src)="([^"]+)"')
ID_ATTR_RE = re.compile(r'\bid="([^"]+)"')
H1_OPEN_RE = re.compile(r"<h1\b")
BLANK_LINK_RE = re.compile(r'<a\b[^>]*\btarget="_blank"[^>]*>')


class TestGeneratedSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not ENRICHED_PATH.exists():
            raise AssertionError("data/enriched_verbs.json is missing — run 'python scripts/build_site.py' first")
        cls.enriched = json.loads(ENRICHED_PATH.read_text(encoding="utf-8"))
        cls.by_id = {str(v["id"]): v for v in cls.enriched}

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
        # 1 home + 1 about + 1 404 + 8 guides + 13 binyan (10 triliteral + 3 quad) + 1 verbs/index + 1411 verbs = 1436
        self.assertEqual(len(html_files), 1 + 1 + 1 + 8 + 13 + 1 + len(self.enriched))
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
        self.assertEqual(sm_txt.count("<url>"), 1 + 1 + 8 + 13 + 1 + len(self.enriched))
        for gfile in (
            "01-intro.html", "02-conjugation-basics.html", "03-form1-guide.html", "04-forms-2-10.html",
            "05-participles.html", "06-attached-pronouns.html", "07-pseudo-verbs-and-modals.html", "08-aspect-and-auxiliaries.html",
        ):
            self.assertTrue((SITE / "guides" / gfile).exists(), f"Missing guide page: {gfile}")
        self.assertTrue((SITE / "binyan" / "q1.html").exists())
        self.assertTrue((SITE / "binyan" / "q2.html").exists())
        self.assertTrue((SITE / "binyan" / "q4.html").exists())
        self.assertFalse((SITE / "binyan" / "irregular.html").exists())

    def test_search_index_valid_and_all_targets_exist(self):
        raw = (SITE / "assets" / "search-data.js").read_text(encoding="utf-8")
        self.assertTrue(raw.startswith("window.SEARCH_INDEX=") and raw.endswith(";"))
        self.assertNotIn("ش:", raw, "Confusing Arabic shin root prefix must not appear in search-data.js")
        items = json.loads(raw[len("window.SEARCH_INDEX="):-1])
        # 1 about + 8 guides + 13 binyan + 1411 verbs = 1433
        self.assertEqual(len(items), 1 + 8 + 13 + len(self.enriched))
        guide_items = [it for it in items if it["u"].startswith("guides/")]
        self.assertEqual(len(guide_items), 8)
        for it in guide_items:
            self.assertEqual(it.get("cat"), "מדריך")
            self.assertTrue(it.get("kw", "").strip(), f"Guide search entry missing indexed keywords/TOC: {it['u']}")
        binyan_items = [it for it in items if it["u"].startswith("binyan/")]
        self.assertEqual(len(binyan_items), 13)
        for it in binyan_items:
            self.assertEqual(it.get("k"), "b")
            self.assertEqual(it.get("cat"), "בניין")
        verb_items = [it for it in items if it["k"] == "v"]
        self.assertEqual(len(verb_items), len(self.enriched))
        has_pt = has_ap = has_v = has_m = 0
        for item in items:
            target = SITE / item["u"]
            self.assertTrue(target.exists(), f"Broken search index target: {item['u']}")
            if item["k"] == "v":
                self.assertNotIn("p", item, "Redundant 'p' field should not be duplicated in search-data.js")
                self.assertTrue(item.get("b"), f"Missing binyan label: {item['u']}")
                self.assertTrue(item.get("r"), f"Missing root: {item['u']}")
                if item.get("pt"):
                    has_pt += 1
                if item.get("ap"):
                    has_ap += 1
                if item.get("v"):
                    has_v += 1
                if item.get("m"):
                    has_m += 1
        self.assertEqual(has_pt, len(self.enriched), "Every verb should index 3ms present transliteration")
        self.assertGreater(has_ap, 1300, "Most verbs should index active participle")
        self.assertGreater(has_v, 300, "Curated spoken variants should be indexed")
        self.assertGreater(has_m, 1000, "Secondary sense meanings should be indexed")
        # Verify updated search controls and live region exist in generated HTML
        home_html = (SITE / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="search-clear"', home_html)
        self.assertIn('id="search-status"', home_html)
        self.assertIn('aria-live="polite"', home_html)

    def test_zero_broken_internal_links_across_all_pages(self):
        from concurrent.futures import ThreadPoolExecutor

        existing = {p.resolve() for p in SITE.rglob("*") if p.is_file()}
        all_html = [p for p in existing if p.suffix == ".html"]
        he_ar_diac_re = re.compile(r"[\u0590-\u05FF][\u0591-\u05C7׳]*[\u064B-\u065F]")
        geresh_niqqud_re = re.compile(r"׳[\u0591-\u05C7]")
        base_prefix = build_site.SITE_BASE_PATH

        def scan_page(page: Path):
            txt = page.read_text(encoding="utf-8")
            rel = str(page.relative_to(SITE))
            issues = []
            m_bad = he_ar_diac_re.search(txt)
            if m_bad:
                issues.append((rel, f"Arabic diacritic on Hebrew: {m_bad.group(0)!r}"))
            m_gn = geresh_niqqud_re.search(txt)
            if m_gn:
                issues.append((rel, f"Niqqud after geresh: {m_gn.group(0)!r}"))
            h1_count = len(H1_OPEN_RE.findall(txt))
            if h1_count != 1:
                issues.append((rel, f"Expected exactly 1 <h1>, found {h1_count}"))
            ids = ID_ATTR_RE.findall(txt)
            dup_ids = [k for k, cnt in Counter(ids).items() if cnt > 1]
            if dup_ids:
                issues.append((rel, f"Duplicate id attributes: {dup_ids}"))
            for tag in BLANK_LINK_RE.findall(txt):
                if "noopener" not in tag:
                    issues.append((rel, f'target="_blank" link missing rel="noopener": {tag}'))
            links = HREF_RE.findall(txt)
            return page, rel, set(ids), links, issues

        page_ids: dict[Path, set[str]] = {}
        scanned = []
        issues = []
        with ThreadPoolExecutor(max_workers=16) as pool:
            for page, rel, ids_set, links, page_issues in pool.map(scan_page, all_html):
                page_ids[page] = ids_set
                scanned.append((page, rel, links))
                issues.extend(page_issues)

        for page, rel, links in scanned:
            for link in links:
                if link.startswith(("http://", "https://", "mailto:")):
                    continue
                path_part, _, frag = link.partition("#")
                clean = path_part.split("?", 1)[0]
                if not clean:
                    if frag and frag not in page_ids[page]:
                        issues.append((rel, f"Broken local anchor: {link}"))
                    continue
                if clean.startswith(base_prefix):
                    resolved = (SITE / clean[len(base_prefix):]).resolve()
                else:
                    resolved = (page.parent / clean).resolve()
                if resolved not in existing:
                    issues.append((rel, f"Broken link: {link}"))
                elif frag and resolved in page_ids and frag not in page_ids[resolved]:
                    issues.append((rel, f"Broken anchor: {link}"))

        self.assertEqual(issues, [], f"Site HTML/link issues found: {issues[:10]}")

    def test_rich_verb_page_contents(self):
        # Verify clean past-present URL slugs with shadda doubling
        self.assertEqual(self.by_id["3283"]["slug"], "shirib-bishrab")
        self.assertEqual(self.by_id["1110"]["slug"], "katab-biktub")
        self.assertEqual(self.by_id["7180"]["slug"], "dar-bidur")
        self.assertEqual(self.by_id["440"]["slug"], "dar-bidir")
        self.assertEqual(self.by_id["booklet-01"]["slug"], "hasab-bihsib")

        def read_verb(vid: str) -> str:
            return (SITE / "verbs" / f"{self.by_id[vid]['slug']}.html").read_text(encoding="utf-8")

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

        # Consistency regressions: no Madrasa links, clean root on استحى, clean gloss on ضل, collapsible sections, site-wide report link, unified pager, no peers
        self.assertNotIn("milon.madrasafree.com", p)
        self.assertIn('data-sec="conjugation" open', p)
        self.assertIn("page-report", p)
        self.assertIn("issues/new?title=", p)
        self.assertNotIn("verb-report", p)
        self.assertNotIn("עוד פעלים באותו משקל", p)
        # Verify site-wide GitHub report link appears in footer on non-verb pages too
        for sample_rel in ("index.html", "about.html", "guides/01-intro.html", "binyan/1.html", "verbs/index.html"):
            sample_txt = (SITE / sample_rel).read_text(encoding="utf-8")
            self.assertIn("page-report", sample_txt, f"Missing page-report link on {sample_rel}")
            self.assertIn("issues/new?title=", sample_txt, f"Missing GitHub issue URL on {sample_rel}")
        # Verify unified frequency-ranked prev/next verb pager (#1 كان -> #2 قال -> #3 صار)
        p_kan = (SITE / "verbs" / f"{self.enriched[0]['slug']}.html").read_text(encoding="utf-8")
        p_qal = (SITE / "verbs" / f"{self.enriched[1]['slug']}.html").read_text(encoding="utf-8")
        self.assertIn(f'href="{self.enriched[1]["slug"]}.html"', p_kan)
        self.assertIn(f'href="{self.enriched[0]["slug"]}.html"', p_qal)
        self.assertIn(f'href="{self.enriched[2]["slug"]}.html"', p_qal)

        # Verify sidebar order & 100% symmetric prev/next pager chain across all 24 non-verb pages
        home_txt = (SITE / "index.html").read_text(encoding="utf-8")
        m_sb = re.search(r'<aside id="sidebar"[^>]*>(.*?)</aside>', home_txt, re.S)
        self.assertIsNotNone(m_sb)
        sb_hrefs = [
            str((SITE / h).resolve().relative_to(SITE.resolve())).replace("\\", "/")
            for h in re.findall(r'<a class="nav-link[^"]*"[^>]*href="([^"]+)"', m_sb.group(1))
        ]
        self.assertEqual(len(sb_hrefs), 1 + 8 + 13 + 1 + 1)
        self.assertEqual(sb_hrefs[0], "index.html")
        self.assertEqual(sb_hrefs[-2], "verbs/index.html")
        self.assertEqual(sb_hrefs[-1], "about.html")
        for idx, rel_p in enumerate(sb_hrefs):
            page = SITE / rel_p
            ptxt = page.read_text(encoding="utf-8")
            m_pg = re.search(r'<nav class="pager">(.*?)</nav>', ptxt, re.S)
            self.assertIsNotNone(m_pg, f"Missing <nav class='pager'> on {rel_p}")
            pg_inner = m_pg.group(1)
            prev_m = re.match(r'\s*<a href="([^"]+)">', pg_inner)
            next_m = re.search(r'<a class="pager-next" href="([^"]+)">', pg_inner)
            if idx == 0:
                self.assertIsNone(prev_m, f"First sidebar page {rel_p} should not have a prev link")
            else:
                self.assertIsNotNone(prev_m, f"Missing prev link on {rel_p}")
                got_prev = str((page.parent / prev_m.group(1)).resolve().relative_to(SITE.resolve())).replace("\\", "/")
                self.assertEqual(got_prev, sb_hrefs[idx - 1], f"Asymmetric prev on {rel_p}")
            if idx == len(sb_hrefs) - 1:
                self.assertIsNone(next_m, f"Last sidebar page {rel_p} should not have a next link")
            else:
                self.assertIsNotNone(next_m, f"Missing next link on {rel_p}")
                got_next = str((page.parent / next_m.group(1)).resolve().relative_to(SITE.resolve())).replace("\\", "/")
                self.assertEqual(got_next, sb_hrefs[idx + 1], f"Asymmetric next on {rel_p}")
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

    def test_roots_slugs_and_builder_helpers(self):
        slug_re = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        seen_slugs = set()
        for v in self.enriched:
            slug = v["slug"]
            self.assertRegex(slug, slug_re, f"Invalid slug {slug!r} on {v['id']}")
            self.assertNotIn(slug, seen_slugs, f"Duplicate slug {slug!r}")
            seen_slugs.add(slug)
            parts = v["root"].split(".")
            expected_len = 4 if v["binyan"] in (11, 12, 14) else 3
            self.assertEqual(len(parts), expected_len, f"Bad root {v['root']!r} for binyan {v['binyan']} id={v['id']}")
            self.assertTrue(all(len(p) == 1 for p in parts), f"Malformed root radical in {v['root']!r} id={v['id']}")

        # Verify Markdown inline renderer, TOC, nested lists & JS JSON escaping
        ext = build_site.render_inline_md("[GitHub](https://example.com)")
        self.assertIn('target="_blank" rel="noopener noreferrer"', ext)
        internal = build_site.render_inline_md("[מדריך](01-intro.html)")
        self.assertNotIn('target="_blank"', internal)
        paired = build_site.render_inline_md("`شِرِب`{{tr:שִׁרִבּ}}")
        self.assertIn('<span class="ar-tr-pair">', paired)
        self.assertIn('<span class="tr">שִׁרִבּ</span>', paired)
        self.assertNotIn("`", build_site.render_toc_label("זמן הווה (`بِـ`)"))
        self.assertIn('<code class="ar-code"', build_site.render_toc_label("זמן הווה (`بِـ`)"))
        escaped = build_site._js_json({"s": "</script>\u2028\u2029"})
        self.assertNotIn("</script>", escaped)
        self.assertNotIn("\u2028", escaped)
        self.assertNotIn("\u2029", escaped)

        # Verify generated guides have zero raw backticks in TOC, 3 per-question self-checks, table-only {{tr:...}}, callouts, and properly nested lists/blockquotes
        for md_path in sorted((REPO / "content" / "guides").glob("*.md")):
            for ln in md_path.read_text(encoding="utf-8").splitlines():
                if not ln.strip().startswith("|"):
                    self.assertNotIn("{{tr:", ln, f"Stray prose {{{{tr:...}}}} outside table in {md_path.name}")
        for gpage in sorted((SITE / "guides").glob("*.html")):
            gtxt = gpage.read_text(encoding="utf-8")
            m_toc = re.search(r'<nav class="toc-box"[^>]*>(.*?)</nav>', gtxt, re.S)
            if m_toc:
                self.assertNotIn("`", m_toc.group(1), f"Raw backtick leaked into TOC of {gpage.name}")
            self.assertEqual(gtxt.count('class="guide-check"'), 3, f"Expected 3 per-question self-check reveals in {gpage.name}")
        g2_txt = (SITE / "guides" / "02-conjugation-basics.html").read_text(encoding="utf-8")
        self.assertGreaterEqual(g2_txt.count("<ol>"), 1)
        self.assertIn('class="bq-warn"', g2_txt)
        self.assertIn('class="bq-heb"', g2_txt)
        g3_txt = (SITE / "guides" / "03-form1-guide.html").read_text(encoding="utf-8")
        self.assertNotIn("<p>- ", g3_txt, "Blockquote bullets in Guide 3 should render as <ul><li>, not raw '- '")
        g5_txt = (SITE / "guides" / "05-participles.html").read_text(encoding="utf-8")
        self.assertEqual(g5_txt.count("<ol>"), 1, "Guide 5 should have 1 unified ordered list")

        # Verify colloquial active participles on أَكَل / أَخَذ and fixed إِجا forms on generated pages
        p_akal = (SITE / "verbs" / f"{self.by_id['2376']['slug']}.html").read_text(encoding="utf-8")
        self.assertIn("ماكِل", p_akal)
        p_akhadh = (SITE / "verbs" / f"{self.by_id['413']['slug']}.html").read_text(encoding="utf-8")
        self.assertIn("ماخِذ", p_akhadh)
        p_ija = (SITE / "verbs" / f"{self.by_id['1781']['slug']}.html").read_text(encoding="utf-8")
        self.assertIn("مَجاش", p_ija)
        self.assertIn("ييجي", p_ija)
        self.assertNotIn("مَإِجاش", p_ija)

    def test_css_variables_and_themes_complete(self):
        css = (REPO / "assets" / "style.css").read_text(encoding="utf-8")
        root_block = re.search(r":root\s*\{([^}]+)\}", css).group(1)
        root_vars = set(re.findall(r"--([a-z0-9-]+)\s*:", root_block))
        used_vars = set(re.findall(r"var\(--([a-z0-9-]+)\)", css))
        self.assertEqual(sorted(root_vars - used_vars), [], "Unused CSS custom properties in :root")
        self.assertEqual(sorted(used_vars - root_vars), [], "Undefined CSS custom properties referenced")
        color_vars = {v for v in root_vars if not v.startswith(("sidebar", "header", "ar-scale", "font-"))}
        for theme in ("sepia", "nord", "hc-light", "hc-dark"):
            m = re.search(rf':root\[data-theme="{theme}"\]\s*\{{([^}}]+)\}}', css)
            self.assertIsNotNone(m, f"Missing theme block for {theme}")
            tvars = set(re.findall(r"--([a-z0-9-]+)\s*:", m.group(1)))
            self.assertEqual(sorted(color_vars - tvars), [], f"Theme {theme} missing color variables")
        app_js = (REPO / "assets" / "app.js").read_text(encoding="utf-8")
        build_py = (REPO / "scripts" / "build_site.py").read_text(encoding="utf-8")
        css_classes = sorted(set(re.findall(r"\.([a-z][a-z0-9_-]*)", css)))
        unused_classes = [c for c in css_classes if c not in (app_js + "\n" + build_py)]
        self.assertEqual(unused_classes, [], f"Unused CSS classes in assets/style.css: {unused_classes}")

    def test_seo_crawlability_structured_data_and_sitemap(self):
        ld_re = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)

        def parse_ld(rel_path: str) -> dict:
            txt = (SITE / rel_path).read_text(encoding="utf-8")
            m = ld_re.search(txt)
            self.assertIsNotNone(m, f"Missing JSON-LD on {rel_path}")
            return json.loads(m.group(1))

        # 1. Homepage: WebSite + SearchAction JSON-LD, GSC verification tag, and descriptive title (not generic "דף הבית")
        home_txt = (SITE / "index.html").read_text(encoding="utf-8")
        self.assertIn("<title>מערכת הפועל בערבית פלסטינית מדוברת", home_txt)
        self.assertIn('<meta name="google-site-verification" content="S6NBaMDV5ST2k9PPMXS6-FVPay9F1o01GdVk3H9f_IY">', home_txt)
        home_ld = parse_ld("index.html")
        self.assertEqual(home_ld.get("@type"), "WebSite")
        self.assertEqual(home_ld.get("potentialAction", {}).get("@type"), "SearchAction")
        self.assertIn("/verbs/index.html?q={search_term_string}", home_ld["potentialAction"]["target"])

        # 2. 404 page: noindex, follow and no canonical
        nf_txt = (SITE / "404.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex, follow">', nf_txt)
        self.assertNotIn('rel="canonical"', nf_txt)

        # 3. Pre-rendered static HTML verb links inside <tbody id="vt-rows"> on listing pages
        idx_txt = (SITE / "verbs" / "index.html").read_text(encoding="utf-8")
        m_tbody = re.search(r'<tbody id="vt-rows">(.*?)</tbody>', idx_txt, re.S)
        self.assertIsNotNone(m_tbody)
        idx_links = re.findall(r'<a class="ar-main"[^>]*href="([^"]+)"', m_tbody.group(1))
        self.assertEqual(len(idx_links), len(self.enriched), "verbs/index.html should pre-render all verb links")
        self.assertEqual(idx_links[0], f"{self.enriched[0]['slug']}.html")

        b1_txt = (SITE / "binyan" / "1.html").read_text(encoding="utf-8")
        m_b1 = re.search(r'<tbody id="vt-rows">(.*?)</tbody>', b1_txt, re.S)
        self.assertIsNotNone(m_b1)
        b1_links = re.findall(r'<a class="ar-main"[^>]*href="([^"]+)"', m_b1.group(1))
        expected_b1 = sum(1 for v in self.enriched if v["binyan"] == 1)
        self.assertEqual(len(b1_links), expected_b1, "binyan/1.html should pre-render all Form 1 verb links")
        self.assertTrue(all(h.startswith("../verbs/") and h.endswith(".html") for h in b1_links))

        # 4. Structured data on guides, binyanim, master index, and verb pages
        guide_ld = parse_ld("guides/01-intro.html")
        self.assertEqual({n["@type"] for n in guide_ld["@graph"]}, {"Article", "BreadcrumbList"})
        binyan_ld = parse_ld("binyan/1.html")
        self.assertEqual({n["@type"] for n in binyan_ld["@graph"]}, {"CollectionPage", "BreadcrumbList"})
        idx_ld = parse_ld("verbs/index.html")
        self.assertEqual({n["@type"] for n in idx_ld["@graph"]}, {"DefinedTermSet", "BreadcrumbList"})

        # 5. Verb page title/description include transliteration + present tense + DefinedTerm JSON-LD
        shirib_rel = f"verbs/{self.by_id['3283']['slug']}.html"
        shirib_txt = (SITE / shirib_rel).read_text(encoding="utf-8")
        self.assertIn("<title>شِرِب (שִרִבּ) — שתה · מערכת הפועל בערבית מדוברת</title>", shirib_txt)
        self.assertIn("שִרִבּ / בִּשְרַבּ", shirib_txt)
        verb_ld = parse_ld(shirib_rel)
        self.assertEqual({n["@type"] for n in verb_ld["@graph"]}, {"DefinedTerm", "BreadcrumbList"})
        term = next(n for n in verb_ld["@graph"] if n["@type"] == "DefinedTerm")
        self.assertIn("شِرِب", term["name"])
        self.assertIn("שִרִבּ", term["alternateName"])

        # 6. sitemap.xml has valid ISO <lastmod> dates on every URL entry
        sm_txt = (SITE / "sitemap.xml").read_text(encoding="utf-8")
        url_count = sm_txt.count("<url>")
        lastmods = re.findall(r"<lastmod>(\d{4}-\d{2}-\d{2})</lastmod>", sm_txt)
        self.assertEqual(len(lastmods), url_count, "Every sitemap <url> must include an ISO YYYY-MM-DD <lastmod>")


if __name__ == "__main__":
    unittest.main()
