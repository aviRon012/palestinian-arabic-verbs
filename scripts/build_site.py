# -*- coding: utf-8 -*-
"""Static documentation website generator for Spoken Palestinian Arabic Verbs.

Reads (self-contained inside Verbs/, works identically locally and on GitHub Actions):
  - data/enriched_verbs.json (auto-rebuilt via enrich_verbs.py if missing or stale)
  - content/guides/*.md + content/about.md
  - assets/style.css, assets/app.js, assets/favicon.svg, assets/og-card.png

Produces into site/ (1,436 HTML pages + sitemap.xml + robots.txt + search-data.js):
  - index.html                      (Landing page with Binyan grid & guide cards)
  - about.html                      (About page: purpose, usage guide & credits)
  - 404.html                        (Custom Hebrew 404 page)
  - guides/<slug>.html              (8 structured Hebrew grammar guides)
  - binyan/<1..10|q1|q2|q4>.html    (13 Binyan overview pages + model tables + interactive verb lists)
  - verbs/index.html                (Master searchable 1,411-verb dictionary)
  - verbs/<slug>.html               (1,411 dedicated verb conjugation pages)
  - assets/style.css, app.js, search-data.js, favicon.svg, og-card.png
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlparse

SITE_URL = "https://aviron012.github.io/palestinian-arabic-verbs"
SITE_BASE_PATH = urlparse(SITE_URL).path.rstrip("/") + "/"
REPO_URL = "https://github.com/aviRon012/palestinian-arabic-verbs"
SITE_NAME = "מערכת הפועל בערבית פלסטינית מדוברת"
DEFAULT_DESC = "מדריך דקדוקי מסודר ומילון פעלים אינטראקטיבי לערבית פלסטינית מדוברת — 1,411 פעלים ייחודיים בבניינים 1–10 ומרובעים, עם טבלאות נטייה ל-10 גופים, משמעויות, דוגמאות ומילים גזורות."
# Google Search Console HTML-tag verification token (keep present to stay verified)
GOOGLE_SITE_VERIFICATION = os.environ.get(
    "GOOGLE_SITE_VERIFICATION",
    "S6NBaMDV5ST2k9PPMXS6-FVPay9F1o01GdVk3H9f_IY",
).strip()

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA_DIR = REPO / "data"
CONTENT_DIR = REPO / "content"
GUIDES_DIR = CONTENT_DIR / "guides"
ASSETS_DIR = REPO / "assets"
SITE_DIR = REPO / "site"

sys.path.insert(0, str(HERE))
import conjugate as conj  # noqa: E402

BINYAN_META: dict[int, dict[str, Any]] = {
    1:  {"file": "1",  "name": "בניין 1",  "pattern": "فَعَل / فِعِل",            "he_par": "קל (פָּעַל)",         "desc": "פעולות בסיסיות ויומיומיות. כולל 18 משקלים מסודרים לפי שלמים, חולים וכפולים.", "model_id": "3283"},
    2:  {"file": "2",  "name": "בניין 2",  "pattern": "فَعَّل / بِفَعِّل",         "he_par": "פיעל",                "desc": "פעולה אינטנסיבית או גרימת פעולה לאחר (`فَكَّر`, `خَلَّص`, `عَلَّم`, `سَكَّر`).", "model_id": "1198"},
    3:  {"file": "3",  "name": "בניין 3",  "pattern": "فاعَل / بِفاعِل",           "he_par": "פיעל / הפעיל",         "desc": "פעולה מכוונת כלפי אדם אחר או פעולה מתמשכת (`حاوَل`, `ساعَد`, `سافَر`).", "model_id": "5678"},
    4:  {"file": "4",  "name": "בניין 4",  "pattern": "أَفْعَل / بِفْعِل",         "he_par": "הפעיל",               "desc": "גרימת פעולה או מעבר למצב חדש (`أَعْطى`, `أَجْبَر`, `أَعْلَن`).", "model_id": "3865"},
    5:  {"file": "5",  "name": "בניין 5",  "pattern": "تْفَعَّل / بِتْفَعَّل",     "he_par": "התפעל",               "desc": "הבניין החוזר (הרפלקסיבי) של בניין 2 (`تْرَيَّح`, `تْعَلَّم`, `تْغَيَّر`).", "model_id": "291"},
    6:  {"file": "6",  "name": "בניין 6",  "pattern": "تْفاعَل / بِتْفاعَل",       "he_par": "התפעל הדדי",          "desc": "פעולה הדדית המתרחשת בין שניים או יותר (`تْعامَل`, `تْصالَح`, `تْقابَل`).", "model_id": "5401"},
    7:  {"file": "7",  "name": "בניין 7",  "pattern": "اِنْفَعَل / بِنْفِعِل",     "he_par": "נפעל",                "desc": "הבניין הסביל המרכזי של בניין 1 במדוברת (`اِنْكَسَر`, `اِنْجَبَر`, `اِنْحَلّ`).", "model_id": "booklet-45"},
    8:  {"file": "8",  "name": "בניין 8",  "pattern": "اِفْتَعَل / بِفْتِعِل",     "he_par": "התפעל / נפעל",        "desc": "פעולה חוזרת או בעלת מעורבות אישית — מהבניינים השימושיים ביותר (`اِشْتَغَل`, `اِشْتَرى`, `اِحْتاج`).", "model_id": "3289"},
    9:  {"file": "9",  "name": "בניין 9",  "pattern": "اِفْعَلّ / بِفْعَلّ",       "he_par": "צבעים ותכונות",       "desc": "קבוצה מצומצמת של 7 פעלים משולשים המתארים קבלת צבע או תכונה פיזית (`اِحْمَرّ`, `اِصْفَرّ`).", "model_id": "3290"},
    10: {"file": "10", "name": "בניין 10", "pattern": "اِسْتَفْعَل / بِسْتَفْعِل", "he_par": "השתמש / הסתפק",       "desc": "בקשה, שימוש או תפיסה של משהו כבעל תכונה (`اِسْتَعْمَل`, `اِسْتَقْبَل`, `اِسْتَنّى`).", "model_id": "3722"},
    11: {"file": "q1", "name": "מרובע 1",  "pattern": "فَعْلَل / بِفَعْلِل",       "he_par": "מרובע בסיסי (≈ בניין 2)", "desc": "בניין ראשון לשורשים בני 4 אותיות (`تَرْجَم`, `بَهْدَل`, `خَرْبَط`, `بَرْمَج`). נוטה בדיוק כמו בניין 2.", "model_id": "3986"},
    12: {"file": "q2", "name": "מרובע 2",  "pattern": "تْفَعْلَل / بِتْفَعْلَل",   "he_par": "מרובע חוזר (≈ בניין 5)",  "desc": "הבניין החוזר/סביל של מרובע 1 (`تْبَهْدَل`, `تْخَرْبَط`, `تْمَسْخَر`). נוטה בדיוק כמו בניין 5.", "model_id": "3081"},
    14: {"file": "q4", "name": "מרובע 4",  "pattern": "اِفْعَلَلّ / بِفْعَلِلّ",   "he_par": "מרובע מצבי (≈ בניין 9)", "desc": "הבניין הרביעי של המרובעים — מוסיף `اِـ` בתחילה ושַׁדָּה בסוף למצבים פנימיים (`اِطْمَأَنّ / بِطْمَئِنّ`).", "model_id": "2999"},
}

TRILATERAL_ORDER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
QUAD_ORDER = [11, 12, 14]
BINYAN_ORDER = TRILATERAL_ORDER + QUAD_ORDER

WEAK_GZAROT = {'ע"ו/ע"י', 'ל"י/ל"א', 'פ"ו', 'פ"א'}
GZAROT_ORDER = ["שלמים", "חולים", "כפולים", "חריג"]
GZARA_TIPS = {
    "שלמים": "אותיות שורש רגילות, בלי אות חולה ובלי אות כפולה",
    "חולים": "פועל עם אות חולה (ا / و / ي / أ) בתחילה, באמצע או בסוף השורש",
    "כפולים": "שתי האותיות האחרונות זהות ונכתבות עם שדה (ّ)",
    "חריג": "נטייה מיוחדת/חריגה",
}

F1_PAT_DISPLAY = {
    "פִעִל / בִּפְעַל": "שִרִבּ / בִּשְרַבּ",
    "פַעַל / בִּפְעִל": "עַזַף / בִּעְזִף",
    "פַעַל / בִּפְעֻל": "דַרַס / בִּדְרֻס",
    "פַעַל / בִּפְעַל": "סַאַל / בִּסְאַל",
    "פִעִל / בִּפְעִל": "עִרִף / בִּעְרִף",
    "רַאח / בִּרוּח":   "רַאח / בִּרוּח",
    "עַאש / בִּעִיש":   "עַאש / בִּעִיש",
    "נַאם / בִּנַאם":   "נַאם / בִּנַאם",
    "חַכַּא / בִּחְכִּי": "חַכַּא / בִּחְכִּי",
    "נִסִי / בִּנְסַא": "נִסִי / בִּנְסַא",
    "קַרַא / בִּקְרַא": "קַרַא / בִּקְרַא",
    "חַבּ / בִּחִבּ":   "חַבּ / בִּחִבּ",
    "חַט / בִּחֻט":     "חַט / בִּחֻט",
    "צַ׳ל / בִּצַ׳ל":   "צַ׳ל / בִּצַ׳ל",
    "וִצִל / בּוּצַל":  "וִצִל / בּוּצַל",
    "וַעַד / בּוּעִד":  "וַעַד / בּוּעִד",
    "אַכַּל / בּוּכִּל": "אַכַּל / בּוּכִּל",
    "אִגַ׳א / בִּיגִ׳י": "אִגַ׳א / בִּיגִ׳י",
}
F1_PATTERNS_ORDER = list(F1_PAT_DISPLAY.values())


def display_gzarot(verb: dict[str, Any]) -> list[str]:
    """Map raw internal gzara tags to a single clean user-facing Hebrew category."""
    out: list[str] = []
    for g in verb.get("grammar", []):
        if g in WEAK_GZAROT:
            lbl = "חולים"
        elif g in GZAROT_ORDER:
            lbl = g
        else:
            continue
        if lbl not in out:
            out.append(lbl)
    if "חריג" in out:
        return ["חריג"]
    return out


def display_f1_pattern(verb: dict[str, Any]) -> str:
    for g in verb.get("grammar", []):
        if g in F1_PAT_DISPLAY:
            return F1_PAT_DISPLAY[g]
    return ""


def verb_past_ar(verb: dict[str, Any]) -> str:
    """Canonical vocalized past 3ms Arabic form (matches the verb's own page)."""
    return verb["conjugation"]["past"]["3ms"]["ar"]


def verb_pres_ar(verb: dict[str, Any]) -> str:
    """Canonical vocalized present 3ms Arabic form (matches the verb's own page)."""
    return verb["conjugation"]["present"]["3ms"]["ar"]

AR_CHAR_RE = re.compile(r"[\u0600-\u06FF]")


def e(s: Any) -> str:
    return html.escape(str(s or ""), quote=True)


def _js_json(obj: Any) -> str:
    """Serialize obj as compact JSON safe for inline <script> embedding."""
    return (
        json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        .replace("<", "\\u003c")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


# ---------------------------------------------------------------------------
# Lightweight Markdown -> HTML renderer (zero external packages)
# ---------------------------------------------------------------------------

def render_inline_md(text: str) -> str:
    # Extract inline code spans first so bold/links inside code are untouched
    code_slots: list[str] = []

    def stash_code(m: re.Match) -> str:
        inner = m.group(1)
        if AR_CHAR_RE.search(inner):
            code_slots.append(f'<code class="ar-code" dir="rtl" lang="ar">{e(inner)}</code>')
        else:
            code_slots.append(f"<code>{e(inner)}</code>")
        return f"\x00CODE{len(code_slots) - 1}\x00"

    s = re.sub(r"`([^`]+)`", stash_code, text)
    s = e(s)
    # Links [text](href) — open external http(s) links in a new tab safely
    def render_link(m: re.Match) -> str:
        label, href = m.group(1), m.group(2)
        if href.startswith(("http://", "https://")):
            return f'<a href="{href}" target="_blank" rel="noopener noreferrer">{label}</a>'
        return f'<a href="{href}">{label}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", render_link, s)
    # Bold **...**
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    # Italic *...*
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    # Toggleable transliteration stacked under Arabic: {{tr:...}}
    s = re.sub(r"\{\{tr:([^}]+)\}\}", r'<span class="tr">\1</span>', s)
    # Keep paired `Arabic`{{tr:...}} (even when wrapped in <a> or <strong>) together as an inline-flex column
    s = re.sub(
        r"((?:<(?:a|strong)\b[^>]*>)*\x00CODE\d+\x00(?:</(?:a|strong)>)*)<span class=\"tr\">([^<]+)</span>",
        lambda m: f'<span class="ar-tr-pair">{m.group(1)}<span class="tr">{m.group(2)}</span></span>',
        s,
    )
    # Restore remaining code spans
    s = re.sub(r"\x00CODE(\d+)\x00", lambda m: code_slots[int(m.group(1))], s)
    return s


def render_toc_label(title: str) -> str:
    """Render inline Markdown for TOC links without emitting nested <a> tags."""
    no_links = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", title)
    return render_inline_md(no_links)


_OL_ITEM_RE = re.compile(r"^\d+\.\s+")


def _is_list_item(stripped: str) -> bool:
    return stripped.startswith("- ") or bool(_OL_ITEM_RE.match(stripped))


def _parse_md_list(lines: list[str], start: int) -> tuple[str, int]:
    """Parse an ordered or unordered Markdown list, nesting indented sub-lists inside their parent <li>."""
    n = len(lines)
    base_indent = len(lines[start]) - len(lines[start].lstrip(" "))
    is_ordered = bool(_OL_ITEM_RE.match(lines[start].strip()))
    tag = "ol" if is_ordered else "ul"
    items: list[str] = []
    i = start

    while i < n:
        stripped = lines[i].strip()
        if not stripped:
            break
        indent = len(lines[i]) - len(lines[i].lstrip(" "))
        if indent != base_indent:
            break
        if is_ordered:
            if not _OL_ITEM_RE.match(stripped):
                break
            item_text = _OL_ITEM_RE.sub("", stripped, count=1)
        else:
            if not stripped.startswith("- "):
                break
            item_text = stripped[2:].strip()

        i += 1
        nested_blocks: list[str] = []
        while i < n:
            nxt_stripped = lines[i].strip()
            if not nxt_stripped:
                break
            nxt_indent = len(lines[i]) - len(lines[i].lstrip(" "))
            if nxt_indent > base_indent and _is_list_item(nxt_stripped):
                sub_html, i = _parse_md_list(lines, i)
                nested_blocks.append(sub_html)
            else:
                break

        items.append(f"<li>{render_inline_md(item_text)}{''.join(nested_blocks)}</li>")

    return f"<{tag}>{''.join(items)}</{tag}>", i


def _render_blockquote_lines(q_lines: list[str]) -> str:
    """Render blockquote inner lines, supporting [!WARN]/[!HEB] styles and '- ' lists."""
    cls = ""
    if q_lines:
        first = q_lines[0].strip()
        if first.startswith("[!WARN]"):
            cls = ' class="bq-warn"'
            rest = first[len("[!WARN]"):].strip()
            q_lines = ([rest] if rest else []) + q_lines[1:]
        elif first.startswith("[!HEB]"):
            cls = ' class="bq-heb"'
            rest = first[len("[!HEB]"):].strip()
            q_lines = ([rest] if rest else []) + q_lines[1:]

    blocks: list[str] = []
    i = 0
    n = len(q_lines)
    while i < n:
        ql = q_lines[i].strip()
        if not ql:
            i += 1
            continue
        if ql.startswith("- "):
            bullets = []
            while i < n and q_lines[i].strip().startswith("- "):
                bullets.append(q_lines[i].strip()[2:].strip())
                i += 1
            blocks.append("<ul>" + "".join(f"<li>{render_inline_md(b)}</li>" for b in bullets) + "</ul>")
            continue
        blocks.append(f"<p>{render_inline_md(ql)}</p>")
        i += 1
    return f"<blockquote{cls}>" + "".join(blocks) + "</blockquote>"


def _parse_md_blocks(lines: list[str], toc: list[tuple[str, str]] | None = None) -> str:
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        # Collapsible self-check / details block: :::details Summary ... :::
        if stripped.startswith(":::details "):
            summary_text = stripped[len(":::details "):].strip()
            i += 1
            inner: list[str] = []
            while i < n and lines[i].strip() != ":::":
                inner.append(lines[i])
                i += 1
            if i < n and lines[i].strip() == ":::":
                i += 1
            inner_html = _parse_md_blocks(inner, toc=None)
            out.append(
                f'<details class="guide-check"><summary>{render_inline_md(summary_text)}</summary>'
                f'<div class="guide-check-body">{inner_html}</div></details>'
            )
            continue

        # Headings
        if stripped.startswith("## "):
            title = stripped[3:].strip()
            if toc is not None:
                hid = f"sec-{len(toc) + 1}"
                toc.append((hid, title))
                out.append(f'<h2 id="{hid}">{render_inline_md(title)}</h2>')
            else:
                out.append(f"<h2>{render_inline_md(title)}</h2>")
            i += 1
            continue
        if stripped.startswith("### "):
            title = stripped[4:].strip()
            out.append(f"<h3>{render_inline_md(title)}</h3>")
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            q_lines = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(_render_blockquote_lines(q_lines))
            continue

        # Markdown table
        if stripped.startswith("|") and i + 1 < n and lines[i + 1].strip().startswith("|---"):
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2  # skip separator row
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            th = "".join(f'<th scope="col">{render_inline_md(c)}</th>' for c in header_cells)
            trs = "".join(
                "<tr>" + "".join(f"<td>{render_inline_md(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(f'<div class="table-scroll"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
            continue

        # Unordered / Ordered list (supports nested indented sub-lists)
        if _is_list_item(stripped):
            list_html, i = _parse_md_list(lines, i)
            out.append(list_html)
            continue

        # Paragraph
        p_lines = []
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", ">", "|", "- ", ":::"))
            and not _OL_ITEM_RE.match(lines[i].strip())
        ):
            p_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline_md(' '.join(p_lines))}</p>")

    return "\n".join(out)


def parse_markdown_file(path: Path) -> tuple[dict[str, str], str, list[tuple[str, str]]]:
    raw = path.read_text(encoding="utf-8")
    meta: dict[str, str] = {}
    body = raw
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            for line in parts[1].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            body = parts[2].strip()

    toc: list[tuple[str, str]] = []
    html_out = _parse_md_blocks(body.splitlines(), toc=toc)
    return meta, html_out, toc


# ---------------------------------------------------------------------------
# Shared HTML Layout & Reusable Components
# ---------------------------------------------------------------------------

ASSET_VERSIONS: dict[str, str] = {"css": "", "js": "", "search": ""}


def _file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def _git_lastmod(paths: list[Path]) -> str:
    """Return latest YYYY-MM-DD git commit date for given paths, falling back to mtime."""
    rel_paths = []
    for p in paths:
        if p.exists():
            try:
                rel_paths.append(str(p.relative_to(REPO)).replace("\\", "/"))
            except ValueError:
                pass
    if rel_paths:
        try:
            out = subprocess.check_output(
                ["git", "-C", str(REPO), "log", "-1", "--format=%cs", "--", *rel_paths],
                stderr=subprocess.DEVNULL,
                text=True,
                timeout=5,
            ).strip()
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", out):
                return out
        except Exception:
            pass
    mtimes = [p.stat().st_mtime for p in paths if p.exists()]
    ts = max(mtimes) if mtimes else time.time()
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")


def _breadcrumb_ld(items: list[tuple[str, str]]) -> dict[str, Any]:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx,
                "name": name,
                "item": url,
            }
            for idx, (name, url) in enumerate(items, 1)
        ],
    }


def render_shell(
    *,
    title: str,
    base: str,
    active_key: str,
    body_html: str,
    guides_nav: list[dict[str, str]],
    binyan_counts: dict[int, int],
    total_verbs: int,
    description: str = "",
    canonical_path: str | None = "",
    report_title: str = "",
    extra_scripts: str = "",
    full_title_override: str = "",
    og_type: str = "website",
    robots: str = "",
    json_ld: dict[str, Any] | None = None,
) -> str:
    def nav_item(key: str, href: str, label: str, count: int | None = None) -> str:
        is_active = key == active_key
        cls = "nav-link active" if is_active else "nav-link"
        aria_cur = ' aria-current="page"' if is_active else ""
        cnt = f'<span class="nav-count">{count}</span>' if count is not None else ""
        return f'<a class="{cls}"{aria_cur} href="{base}{href}"><span>{e(label)}</span>{cnt}</a>'

    guides_links = "\n".join(
        nav_item(f"guide:{g['slug']}", f"guides/{g['slug']}.html", f"{idx}. {g['short_title']}")
        for idx, g in enumerate(guides_nav, 1)
    )
    binyan_links = "\n".join(
        nav_item(f"binyan:{b}", f"binyan/{BINYAN_META[b]['file']}.html", BINYAN_META[b]["name"], binyan_counts[b])
        for b in TRILATERAL_ORDER
    )
    quad_links = "\n".join(
        nav_item(f"binyan:{b}", f"binyan/{BINYAN_META[b]['file']}.html", BINYAN_META[b]["name"], binyan_counts[b])
        for b in QUAD_ORDER
    )

    meta_desc = description.strip() or DEFAULT_DESC
    full_title = full_title_override.strip() or f"{title} · מערכת הפועל בערבית מדוברת"
    og_image = f"{SITE_URL}/assets/og-card.png"
    canonical_block = ""
    og_url_block = ""
    report_page_url = f"{SITE_URL}/"
    if canonical_path is not None:
        page_url = f"{SITE_URL}/{canonical_path}" if canonical_path else f"{SITE_URL}/"
        report_page_url = page_url
        canonical_block = f'\n<link rel="canonical" href="{e(page_url)}">'
        og_url_block = f'\n<meta property="og:url" content="{e(page_url)}">'

    robots_block = f'\n<meta name="robots" content="{e(robots)}">' if robots else ""
    gsc_block = (
        f'\n<meta name="google-site-verification" content="{e(GOOGLE_SITE_VERIFICATION)}">'
        if GOOGLE_SITE_VERIFICATION else ""
    )
    ld_block = (
        f'\n<script type="application/ld+json">{_js_json(json_ld)}</script>'
        if json_ld else ""
    )

    issue_title = quote(report_title or f"תיקון בעמוד: {title}")
    issue_body = quote(f"עמוד: {report_page_url}\n\nתיאור הטעות / ההצעה:\n")
    report_url = f"{REPO_URL}/issues/new?title={issue_title}&body={issue_body}"

    return f"""<!DOCTYPE html>
<html lang="he" dir="rtl" data-base="{base}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(meta_desc)}">{robots_block}{gsc_block}{canonical_block}
<meta property="og:type" content="{e(og_type)}">
<meta property="og:locale" content="he_IL">
<meta property="og:site_name" content="{e(SITE_NAME)}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(meta_desc)}">{og_url_block}
<meta property="og:image" content="{e(og_image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(full_title)}">
<meta name="twitter:description" content="{e(meta_desc)}">
<meta name="twitter:image" content="{e(og_image)}">{ld_block}
<link rel="icon" type="image/svg+xml" href="{base}assets/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;500;600;700;800&family=Noto+Naskh+Arabic:wght@500;600;700&display=swap">
<script>
try {{
  const valid = ["light", "dark", "sepia", "nord", "hc-light", "hc-dark"];
  const t = localStorage.getItem("verbs-docs-theme");
  if (valid.includes(t)) document.documentElement.dataset.theme = t;
  else if (matchMedia("(prefers-contrast: more)").matches) document.documentElement.dataset.theme = matchMedia("(prefers-color-scheme: dark)").matches ? "hc-dark" : "hc-light";
  const fs = localStorage.getItem("verbs-docs-font-size");
  if (fs === "lg" || fs === "xl") document.documentElement.dataset.fontSize = fs;
}} catch {{}}
</script>
<link rel="stylesheet" href="{base}assets/style.css?v={ASSET_VERSIONS['css']}">
</head>
<body>
<a class="skip-link" href="#main-content">דלג לתוכן הראשי</a>
<header class="topbar">
  <button id="menu-toggle" class="menu-btn" type="button" aria-label="תפריט ניווט" aria-expanded="false">☰</button>
  <a class="brand" href="{base}index.html">
    <span class="brand-dot" aria-hidden="true">ف</span>
    <span class="brand-text">מערכת הפועל <span aria-hidden="true">·</span> ערבית מדוברת</span>
  </a>
  <button id="search-open" class="btn-tool search-open-btn" type="button" aria-label="פתח חיפוש" aria-expanded="false" aria-controls="global-search" title="חיפוש מהיר">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><line x1="20" y1="20" x2="16.2" y2="16.2"/></svg>
  </button>
  <div class="search-wrap">
    <input id="global-search" type="search" dir="rtl" autocomplete="off"
           role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="search-results" aria-haspopup="listbox"
           aria-label="חיפוש מהיר" placeholder="חיפוש פועל (עברית / ערבית / שורש / תעתיק) או מדריך...">
    <button id="search-clear" class="search-clear-btn" type="button" aria-label="נקה חיפוש" hidden>✕</button>
    <span class="search-kbd" aria-hidden="true">/</span>
    <button id="search-close" class="btn-tool search-close-btn" type="button" aria-label="סגור חיפוש">✕</button>
    <div id="search-results" class="search-results" role="listbox" aria-label="תוצאות חיפוש" hidden></div>
    <div id="search-status" class="sr-only" role="status" aria-live="polite"></div>
  </div>
  <div class="top-actions">
    <button id="tr-toggle" class="btn-tool on" type="button" aria-pressed="true" title="הצג או הסתר תעתיק עברי בטבלאות">תעתיק: מוצג</button>
    <button id="font-toggle" class="btn-tool" type="button" aria-pressed="false" title="הגדל כתב (114%)" aria-label="הגדל כתב (114%)">א+</button>
    <select id="theme-select" class="btn-tool theme-select" aria-label="בחירת ערכת צבעים" title="ערכת צבעים וניגודיות">
      <option value="light">☀ בהיר</option>
      <option value="dark">☾ כהה</option>
      <option value="sepia">📖 ספר</option>
      <option value="nord">❄ אוקיינוס</option>
      <option value="hc-light">◐ ניגודיות גבוהה (בהיר)</option>
      <option value="hc-dark">◑ ניגודיות גבוהה (כהה)</option>
    </select>
  </div>
</header>

<div id="backdrop" class="backdrop" aria-hidden="true"></div>

<div class="layout">
  <aside id="sidebar" class="sidebar" aria-label="ניווט ראשי">
    <div class="nav-section">
      <div class="nav-title">התחלה</div>
      {nav_item("home", "index.html", "דף הבית")}
    </div>
    <div class="nav-section">
      <div class="nav-title">מדריך מערכת הפועל</div>
      {guides_links}
    </div>
    <div class="nav-section">
      <div class="nav-title">בניינים 1–10 (משולש)</div>
      {binyan_links}
    </div>
    <div class="nav-section">
      <div class="nav-title">בניינים מרובעים</div>
      {quad_links}
    </div>
    <div class="nav-section">
      <div class="nav-title">מילון ומידע</div>
      {nav_item("verbs-index", "verbs/index.html", "מילון הפעלים המלא", total_verbs)}
      {nav_item("about", "about.html", "אודות האתר")}
    </div>
  </aside>

  <main id="main-content" class="content-wrap" tabindex="-1">
    <div class="content">
      {body_html}
      <footer class="site-footer">
        <div class="site-footer-meta">
          מערכת הפועל בערבית פלסטינית מדוברת <span aria-hidden="true">·</span> {total_verbs:,} פעלים ייחודיים בבניינים 1–10 ומרובעים <span aria-hidden="true">·</span> <a href="{base}about.html">אודות</a> <span aria-hidden="true">·</span> <a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub</a>
        </div>
        <div class="page-report">מצאתם טעות בעמוד זה? <a href="{report_url}" target="_blank" rel="noopener noreferrer">דווחו ב־GitHub</a></div>
      </footer>
    </div>
  </main>
</div>

<script defer src="{base}assets/search-data.js?v={ASSET_VERSIONS['search']}"></script>
{extra_scripts}
<script defer src="{base}assets/app.js?v={ASSET_VERSIONS['js']}"></script>
</body>
</html>
"""


def render_badges(verb: dict[str, Any], base: str, link_binyan: bool = True) -> str:
    b = verb["binyan"]
    b_meta = BINYAN_META[b]
    parts = []
    if link_binyan:
        parts.append(f'<a class="badge badge-binyan" href="{base}binyan/{b_meta["file"]}.html">{e(b_meta["name"])}</a>')
    else:
        parts.append(f'<span class="badge badge-binyan">{e(b_meta["name"])}</span>')

    for g in display_gzarot(verb):
        tip = GZARA_TIPS.get(g, "")
        parts.append(f'<span class="badge badge-gzara" title="{e(tip)}">{e(g)}</span>')

    pat_lbl = display_f1_pattern(verb)
    if pat_lbl:
        parts.append(f'<span class="badge badge-pat" title="משקל בבניין 1">{e(pat_lbl)}</span>')
    return '<div class="badges">' + "".join(parts) + "</div>"


def render_full_conjugation_table(c: dict[str, Any]) -> str:
    rows = []
    for p_key, p_ar, p_he in conj.PRONOUNS:
        past = c["past"][p_key]
        npast = c["neg_past"][p_key]
        pres = c["present"][p_key]
        npres = c["neg_present"][p_key]
        subj = c["subjunctive"][p_key]
        rows.append(f"""<tr>
  <th class="pron" scope="row"><span class="pron-ar" lang="ar">{e(p_ar)}</span><span class="pron-he">{e(p_he)}</span></th>
  <td class="cell-form"><span class="cell-ar" lang="ar">{e(past['ar'])}</span><span class="tr">{e(past['tr'])}</span></td>
  <td class="cell-form cell-neg"><span class="cell-ar" lang="ar">{e(npast['ar'])}</span><span class="tr">{e(npast['tr'])}</span></td>
  <td class="cell-form cell-pres"><span class="cell-ar" lang="ar">{e(pres['ar'])}</span><span class="tr">{e(pres['tr'])}</span></td>
  <td class="cell-form cell-neg"><span class="cell-ar" lang="ar">{e(npres['ar'])}</span><span class="tr">{e(npres['tr'])}</span></td>
  <td class="cell-form"><span class="cell-ar" lang="ar">{e(subj['ar'])}</span><span class="tr">{e(subj['tr'])}</span></td>
</tr>""")
    return f"""<div class="table-scroll">
<table class="conj-table">
  <thead>
    <tr>
      <th scope="col">גוף</th>
      <th scope="col">עבר</th>
      <th scope="col">שלילת עבר (مَـ...ـش)</th>
      <th scope="col">הווה (بِـ)</th>
      <th scope="col">שלילת הווה</th>
      <th scope="col">עתיד / תילוי (رَح / بِدّي +)</th>
    </tr>
  </thead>
  <tbody>
    {"".join(rows)}
  </tbody>
</table>
</div>"""


def render_imp_and_participle(c: dict[str, Any]) -> str:
    imp_rows = []
    for p_key, p_ar, p_he in conj.IMP_PRONOUNS:
        pos = c["imperative"][p_key]
        neg = c["neg_imperative"][p_key]
        imp_rows.append(f"""<tr>
  <th class="pron" scope="row"><span class="pron-ar" lang="ar">{e(p_ar)}</span><span class="pron-he">{e(p_he)}</span></th>
  <td class="cell-form cell-pres"><span class="cell-ar" lang="ar">{e(pos['ar'])}</span><span class="tr">{e(pos['tr'])}</span></td>
  <td class="cell-form cell-neg"><span class="cell-ar" lang="ar">{e(neg['ar'])}</span><span class="tr">{e(neg['tr'])}</span></td>
</tr>""")

    pt = c["participle"]
    fl = pt.get("falan")
    pp = c.get("passive_participle")

    pt_cols: list[tuple[str, dict[str, Any], str]] = [("בינוני פועל", pt, "")]
    if fl:
        pt_cols.append(("תחושה (فَعْلان)", fl, " cell-pres"))
    if pp:
        pt_cols.append(("בינוני פעול", pp, " cell-pres"))

    pt_headers = '<th scope="col">מין ומספר</th>' + "".join(f'<th scope="col">{label}</th>' for label, _, _ in pt_cols)
    pt_rows = []
    for form_key, form_he in (("ms", "יחיד"), ("fs", "יחידה"), ("pl", "רבים"), ("fp", "רבות")):
        cells = "".join(
            f'<td class="cell-form{cls}"><span class="cell-ar" lang="ar">{e(data[form_key]["ar"])}</span><span class="tr">{e(data[form_key]["tr"])}</span></td>'
            for _, data, cls in pt_cols
        )
        pt_rows.append(f'<tr><th class="pron" scope="row"><span class="pron-he">{form_he}</span></th>{cells}</tr>')

    pt_heading = "בינוני פועל ובינוני פעול" if pp else "בינוני פועל"

    return f"""<div class="mini-grid">
  <div>
    <h3>ציווי וציווי שלילי</h3>
    <div class="table-scroll">
      <table class="conj-table">
        <thead><tr><th scope="col">גוף</th><th scope="col">ציווי</th><th scope="col">ציווי שלילי (لا +)</th></tr></thead>
        <tbody>{"".join(imp_rows)}</tbody>
      </table>
    </div>
  </div>
  <div>
    <h3>{pt_heading}</h3>
    <div class="table-scroll">
      <table class="conj-table">
        <thead><tr>{pt_headers}</tr></thead>
        <tbody>{"".join(pt_rows)}</tbody>
      </table>
    </div>
  </div>
</div>"""


SENSE_CAT_META: dict[str, tuple[str, str]] = {
    "literal":       ("מילולי",       "badge-pat"),
    "figurative":    ("השאלה",        "badge-reg"),
    "prepositional": ("עם מילת יחס",  "badge-gzara"),
    "functional":    ("תפקודי / עזר", "badge-binyan"),
    "idiomatic":     ("ביטוי",        "badge-booklet"),
}


def render_pattern_html(text: str) -> str:
    """Escape pattern text and style [...] placeholders as crisp inline Hebrew slot chips."""
    escaped = e(text)
    return re.sub(r"\[([^\]]+)\]", r'<span class="pattern-slot">\1</span>', escaped)


def render_senses_section(sd: dict[str, Any]) -> str:
    """Render structured Palestinian Arabic sense inventory, patterns, examples, and usage notes."""
    cards = []
    for idx, s in enumerate(sd.get("senses", []), 1):
        cat_lbl, cat_cls = SENSE_CAT_META.get(s.get("category", "literal"), ("מילולי", "badge-pat"))
        reg_badge = '<span class="badge badge-reg">משלב גבוה</span>' if s.get("register") == "elevated" else ""
        pat_html = ""
        if s.get("pattern_ar"):
            pat_tr = f'<span class="tr">{render_pattern_html(s["pattern_tr"])}</span>' if s.get("pattern_tr") else ""
            pat_html = f'<div class="sense-pattern"><span class="sense-pattern-ar" dir="rtl" lang="ar">{render_pattern_html(s["pattern_ar"])}</span>{pat_tr}</div>'

        ex_items = []
        for ex in s.get("examples", []):
            ex_tr = f'<div class="sense-ex-tr tr">{e(ex["tr"])}</div>' if ex.get("tr") else ""
            ex_items.append(
                f'<div class="sense-ex">'
                f'<div class="sense-ex-ar" dir="rtl" lang="ar">{e(ex["ar"])}</div>'
                f'{ex_tr}'
                f'<div class="sense-ex-he">{e(ex["he"])}</div>'
                f'</div>'
            )
        ex_block = f'<div class="sense-examples">{"".join(ex_items)}</div>' if ex_items else ""

        cards.append(f"""<div class="sense-card">
  <div class="sense-head">
    <span class="sense-num">{idx}</span>
    <div class="sense-he">{e(s['he'])}</div>
    <div class="badges"><span class="badge {cat_cls}">{e(cat_lbl)}</span>{reg_badge}</div>
  </div>
  {pat_html}
  {ex_block}
</div>""")

    extras = []
    aux = sd.get("auxiliary_use")
    if aux:
        aux_tr = f'<span class="tr">{render_pattern_html(aux["pattern_tr"])}</span>' if aux.get("pattern_tr") else ""
        extras.append(f"""<div class="sense-extra-card">
  <div class="sense-extra-title">פועל עזר / שרשרת פעלים</div>
  <div class="sense-pattern"><span class="sense-pattern-ar" dir="rtl" lang="ar">{render_pattern_html(aux['pattern_ar'])}</span>{aux_tr}</div>
  <p>{e(aux['he'])}</p>
</div>""")

    pnotes = sd.get("participle_notes") or []
    if pnotes:
        pn_rows = []
        for pn in pnotes:
            pn_tr = f'<span class="tr">{e(pn["form_tr"])}</span>' if pn.get("form_tr") else ""
            pn_rows.append(
                f'<div class="sense-pn-item">'
                f'<div class="sense-pn-form"><span class="sense-pattern-ar" dir="rtl" lang="ar">{e(pn["form_ar"])}</span>{pn_tr}</div>'
                f'<div class="sense-pn-he">{e(pn["he"])}</div>'
                f'</div>'
            )
        extras.append(f"""<div class="sense-extra-card">
  <div class="sense-extra-title">שימוש מיוחד בבינוני פועל</div>
  {"".join(pn_rows)}
</div>""")

    unote = (sd.get("usage_note_he") or "").strip()
    if unote:
        extras.append(f"""<div class="sense-extra-card sense-contrast">
  <div class="sense-extra-title">הערת שימוש</div>
  <p>{e(unote)}</p>
</div>""")

    extras_html = f'<div class="sense-extras">{"".join(extras)}</div>' if extras else ""
    return f'<div class="sense-list">{"".join(cards)}</div>{extras_html}'


def render_verb_section(sec_id: str, title_html: str, body_html: str, *, count: int | None = None, default_open: bool = False) -> str:
    """Render a collapsible verb-page section whose open/closed state persists via app.js."""
    open_attr = " open" if default_open else ""
    cnt_html = f'<span class="sec-count">{count}</span>' if count is not None else ""
    return (
        f'<details class="verb-sec" data-sec="{sec_id}"{open_attr}>'
        f'<summary class="verb-sec-head">'
        f'<span class="sec-chev" aria-hidden="true"></span>'
        f'<h2 class="sec-title">{title_html}</h2>'
        f'{cnt_html}'
        f'</summary>'
        f'<div class="verb-sec-body">{body_html}</div>'
        f'</details>'
    )


def compact_verb_row_data(v: dict[str, Any], include_binyan: bool = True) -> dict[str, Any]:
    b_name = BINYAN_META[v["binyan"]]["name"]
    gz_list = display_gzarot(v)
    pat_lbl = display_f1_pattern(v)

    tags = [b_name] + gz_list + ([pat_lbl] if pat_lbl else [])

    vis: list[list[str]] = []
    if include_binyan:
        vis.append(["badge-binyan", b_name])
    for g in gz_list:
        vis.append(["badge-gzara", g])
    if pat_lbl:
        vis.append(["badge-pat", pat_lbl])
    return {
        "sl": v["slug"],
        "he": v["hebrew"],
        "ar": verb_past_ar(v),
        "pr": verb_pres_ar(v),
        "tr": v["transliteration"],
        "rt": v["root"],
        "tags": tags,
        "vis": vis,
    }


def _render_static_verb_row(idx: int, item: dict[str, Any], verb_prefix: str) -> str:
    """Pre-render a verb table row in static HTML for crawlability & zero-JS / zero-CLS load."""
    href = f"{verb_prefix}{item['sl']}.html"
    tr_html = f'<span class="tr">{e(item["tr"])}</span>' if item["tr"] else ""
    badges_html = "".join(
        f'<span class="badge {cls}"'
        + (f' title="{e(GZARA_TIPS[txt])}"' if txt in GZARA_TIPS else "")
        + f'>{e(txt)}</span>'
        for cls, txt in item["vis"]
    )
    return (
        f'<tr>'
        f'<td class="v-num">{idx}</td>'
        f'<td class="v-ar"><a class="ar-main" dir="rtl" lang="ar" href="{e(href)}">{e(item["ar"])}</a>{tr_html}</td>'
        f'<td class="v-he">{e(item["he"])}</td>'
        f'<td><div class="badges">{badges_html}</div></td>'
        f'</tr>'
    )


def render_interactive_table_widget(
    verbs_subset: list[dict[str, Any]],
    groups: list[tuple[str, list[str]]],
    verb_prefix: str,
    include_binyan_col: bool = True,
) -> tuple[str, str]:
    payload = [compact_verb_row_data(v, include_binyan=include_binyan_col) for v in verbs_subset]
    static_rows = "\n".join(
        _render_static_verb_row(i, item, verb_prefix) for i, item in enumerate(payload, 1)
    )
    initial_count = f"{len(payload):,} פעלים (לחצו על כל פועל לדף ההטיה המלא)"
    html_block = f"""<div id="verb-table-app" data-verb-prefix="{verb_prefix}">
  <div class="filter-panel">
    <div class="filter-bar">
      <input id="vt-q" type="search" dir="rtl" aria-label="סינון טבלה" placeholder="סינון לפי עברית, ערבית, תעתיק או שורש...">
      <button id="vt-clear" type="button">נקה סינון</button>
    </div>
    <div id="vt-groups"></div>
  </div>
  <div id="vt-count" class="filter-count" role="status">{initial_count}</div>
  <noscript><p class="noscript-note">להפעלת הסינון האינטראקטיבי יש להפעיל JavaScript בדפדפן. כל הפעלים מוצגים בטבלה למטה.</p></noscript>
  <div class="table-scroll verb-table-wrap">
    <table class="verb-table">
      <thead>
        <tr>
          <th class="v-num" scope="col">#</th>
          <th scope="col">ערבית</th>
          <th scope="col">עברית</th>
          <th scope="col">תגיות</th>
        </tr>
      </thead>
      <tbody id="vt-rows">
{static_rows}
      </tbody>
    </table>
  </div>
</div>"""
    script_block = (
        "<script>"
        f"window.PAGE_VERBS={_js_json(payload)};"
        f"window.PAGE_GROUPS={_js_json(groups)};"
        f"window.TAG_TIPS={_js_json(GZARA_TIPS)};"
        "</script>"
    )
    return html_block, script_block


# ---------------------------------------------------------------------------
# Page Builders
# ---------------------------------------------------------------------------

def ensure_enriched_fresh() -> Path:
    """Rebuild data/enriched_verbs.json automatically if missing or older than any source input."""
    enriched_path = DATA_DIR / "enriched_verbs.json"
    inputs = [
        DATA_DIR / "all_verbs.json",
        *sorted((DATA_DIR / "source").glob("*.json")),
        HERE / "conjugate.py",
        HERE / "derivations.py",
        HERE / "enrich_verbs.py",
    ]
    newest_src = max(p.stat().st_mtime for p in inputs if p.exists())
    if not enriched_path.exists() or enriched_path.stat().st_mtime < newest_src:
        print("Rebuilding data/enriched_verbs.json from source inputs...")
        import enrich_verbs  # noqa: E402
        enrich_verbs.main()
    return enriched_path


def build_site() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.perf_counter()
    enriched_path = ensure_enriched_fresh()
    verbs: list[dict[str, Any]] = json.loads(enriched_path.read_text(encoding="utf-8"))
    by_id = {str(v["id"]): v for v in verbs}
    by_slug = {v["slug"]: v for v in verbs}
    by_binyan: dict[int, list[dict[str, Any]]] = defaultdict(list)

    for v in verbs:
        by_binyan[v["binyan"]].append(v)

    binyan_counts = {b: len(by_binyan[b]) for b in BINYAN_ORDER}
    total_verbs = len(verbs)

    # Parse all Markdown guides
    guides_raw = []
    for md_path in sorted(GUIDES_DIR.glob("*.md")):
        meta, body_html, toc = parse_markdown_file(md_path)
        guides_raw.append({
            "slug": md_path.stem,
            "order": int(meta.get("order", "99")),
            "title": meta.get("title", md_path.stem),
            "short_title": meta.get("short_title") or meta.get("title", md_path.stem).split("—")[0].strip(),
            "subtitle": meta.get("subtitle", ""),
            "keywords": meta.get("keywords", ""),
            "html": body_html,
            "toc": toc,
        })
    guides_raw.sort(key=lambda g: g["order"])

    # Prepare clean output directories
    if SITE_DIR.exists():
        shutil.rmtree(SITE_DIR)
    for sub in ("assets", "guides", "binyan", "verbs"):
        (SITE_DIR / sub).mkdir(parents=True, exist_ok=True)
    shutil.copy2(ASSETS_DIR / "style.css", SITE_DIR / "assets" / "style.css")
    shutil.copy2(ASSETS_DIR / "app.js", SITE_DIR / "assets" / "app.js")
    shutil.copy2(ASSETS_DIR / "favicon.svg", SITE_DIR / "assets" / "favicon.svg")
    if (ASSETS_DIR / "og-card.png").exists():
        shutil.copy2(ASSETS_DIR / "og-card.png", SITE_DIR / "assets" / "og-card.png")
    ASSET_VERSIONS["css"] = _file_hash(SITE_DIR / "assets" / "style.css")
    ASSET_VERSIONS["js"] = _file_hash(SITE_DIR / "assets" / "app.js")
    # Prevent GitHub Pages Jekyll processing
    (SITE_DIR / ".nojekyll").write_text("", encoding="utf-8")

    # -----------------------------------------------------------------------
    # 1. Build Global Search Index (site/assets/search-data.js)
    # -----------------------------------------------------------------------
    ar_char_re = re.compile(r"[\u0600-\u06FF]")
    meta_he_prefixes = ("פועל ", "משמש ", "מילת ", "ביטוי ", "במשפט ", "עבר קדום", "ובמשפט")

    def _extract_secondary_senses(v: dict[str, Any]) -> list[str]:
        headline_parts = {
            p.strip().rstrip("־")
            for p in re.split(r"[,;/]", v["hebrew"])
            if p.strip()
        }
        extras: list[str] = []
        seen = set(headline_parts)
        for sense in (v.get("senses_data") or {}).get("senses", []):
            he_txt = sense.get("he", "")
            clean = re.sub(r"\([^)]*\)", "", he_txt)
            clean = re.sub(r"\[[^\]]*\]", "", clean)
            for part in re.split(r"[,;/]", clean):
                part = re.sub(r"\s+", " ", part).strip(" .-–—'\"")
                if not part or len(part) < 2 or len(part) > 26:
                    continue
                if "+" in part or "'" in part or ar_char_re.search(part):
                    continue
                if any(part.startswith(pfx) for pfx in meta_he_prefixes):
                    continue
                # Preserve proper Hebrew trailing maqaf on dangling prepositions (ל־ / ב־ / ש־ / כ־ / מ־)
                if re.search(r" [לבשכמ]$", part):
                    part = part + "־"
                key = part.rstrip("־")
                if not key or key in seen:
                    continue
                seen.add(key)
                extras.append(part)
                if len(extras) >= 8:
                    return extras
        return extras

    about_meta, about_html, about_toc = parse_markdown_file(CONTENT_DIR / "about.md")
    search_items: list[dict[str, Any]] = [
        {
            "k": "g", "cat": "מידע", "u": "about.html",
            "t": about_meta.get("title", "אודות האתר"),
            "s": about_meta.get("subtitle", ""),
            "kw": "",
        }
    ]
    for g in guides_raw:
        toc_text = " ".join(re.sub(r"`+", "", ht) for _, ht in g["toc"])
        kw_blob = " ".join(part for part in (toc_text, g["keywords"]) if part).strip()
        search_items.append({
            "k": "g", "cat": "מדריך", "u": f"guides/{g['slug']}.html",
            "t": g["title"], "s": g["subtitle"],
            "kw": kw_blob,
        })
    for b in BINYAN_ORDER:
        bm = BINYAN_META[b]
        search_items.append({
            "k": "b", "cat": "בניין", "u": f"binyan/{bm['file']}.html",
            "t": f"{bm['name']} — {bm['he_par']}",
            "s": f"{binyan_counts[b]} פעלים · {bm['pattern']}",
            "a": bm["pattern"].split("/")[0].strip(),
            "kw": bm["pattern"],
        })
    for v in verbs:
        b_name = BINYAN_META[v["binyan"]]["name"]
        vp, vpr = verb_past_ar(v), verb_pres_ar(v)
        conj = v.get("conjugation") or {}
        pres_tr = (conj.get("present") or {}).get("3ms", {}).get("tr", "")
        part_ms = (conj.get("participle") or {}).get("ms") or {}
        ap_ar, ap_tr = part_ms.get("ar", ""), part_ms.get("tr", "")

        entry: dict[str, Any] = {
            "k": "v",
            "u": f"verbs/{v['slug']}.html",
            "t": v["hebrew"],
            "b": b_name,
            "a": f"{vp} / {vpr}",
            "tr": v["transliteration"],
            "r": v["root"],
        }
        if pres_tr:
            entry["pt"] = pres_tr
        if ap_ar:
            entry["ap"] = [ap_ar, ap_tr] if ap_tr else [ap_ar]
        vl = v.get("variants_list") or []
        if vl:
            v_pairs: list[list[str]] = []
            for vr in vl:
                va = (vr.get("ar") or "").strip()
                vt = (vr.get("tr") or "").strip()
                if va:
                    v_pairs.append([va, vt] if vt else [va])
            if v_pairs:
                entry["v"] = v_pairs
        sec_meanings = _extract_secondary_senses(v)
        if sec_meanings:
            entry["m"] = sec_meanings
        search_items.append(entry)

    search_js_path = SITE_DIR / "assets" / "search-data.js"
    search_js_path.write_text(
        "window.SEARCH_INDEX=" + _js_json(search_items) + ";",
        encoding="utf-8",
    )
    ASSET_VERSIONS["search"] = _file_hash(search_js_path)

    # Canonical sidebar & symmetric prev/next spine for all 24 non-verb pages
    site_spine: list[tuple[str, str]] = [
        ("index.html", "דף הבית"),
        *[(f"guides/{g['slug']}.html", f"{i}. {g['short_title']}") for i, g in enumerate(guides_raw, 1)],
        *[(f"binyan/{BINYAN_META[b]['file']}.html", BINYAN_META[b]["name"]) for b in BINYAN_ORDER],
        ("verbs/index.html", "מילון הפעלים המלא"),
        ("about.html", "אודות האתר"),
    ]
    spine_pos = {href: idx for idx, (href, _) in enumerate(site_spine)}

    def render_spine_pager(current_href: str, base: str) -> str:
        idx = spine_pos[current_href]
        prev_html = (
            f'<a href="{base}{site_spine[idx - 1][0]}">'
            f'<span class="pager-dir">→ הקודם</span>'
            f'<span class="pager-title">{e(site_spine[idx - 1][1])}</span></a>'
            if idx > 0 else '<span></span>'
        )
        next_html = (
            f'<a class="pager-next" href="{base}{site_spine[idx + 1][0]}">'
            f'<span class="pager-dir">הבא ←</span>'
            f'<span class="pager-title">{e(site_spine[idx + 1][1])}</span></a>'
            if idx + 1 < len(site_spine) else '<span></span>'
        )
        return f'<nav class="pager">{prev_html}{next_html}</nav>'

    # -----------------------------------------------------------------------
    # 2. Build Home Page (site/index.html)
    # -----------------------------------------------------------------------
    def make_binyan_card(b: int) -> str:
        bm = BINYAN_META[b]
        mv = by_id[bm["model_id"]]
        return f"""<a class="card" href="binyan/{bm['file']}.html">
  <div class="card-top">
    <span class="card-title">{e(bm['name'])}</span>
    <span class="badge badge-binyan">{binyan_counts[b]}</span>
  </div>
  <div class="card-ar" lang="ar">{e(verb_past_ar(mv))} / {e(verb_pres_ar(mv))}</div>
  <div class="card-sub">{e(bm['he_par'])} · דגם: {e(mv['hebrew'].split(',')[0])}</div>
</a>"""

    binyan_cards = [make_binyan_card(b) for b in TRILATERAL_ORDER]
    quad_cards = [make_binyan_card(b) for b in QUAD_ORDER]

    guide_cards = []
    for idx, g in enumerate(guides_raw, 1):
        guide_cards.append(f"""<a class="card" href="guides/{g['slug']}.html">
  <div class="card-top">
    <span class="card-title">{idx}. {e(g['short_title'])}</span>
  </div>
  <div class="card-sub">{e(g['subtitle'])}</div>
</a>""")

    home_body = f"""<section class="hero">
  <h1>מערכת הפועל בערבית פלסטינית מדוברת</h1>
  <p class="subtitle">מדריך דקדוקי מסודר ומילון פעלים אינטראקטיבי — {total_verbs:,} פעלים ייחודיים בבניינים 1–10 ומרובעים, כל אחד עם דף נטייה מלא ל-10 גופים, ציווי, בינוני פועל, מילים גזורות ודוגמאות.</p>
  <div class="badges hero-badges">
    <span class="badge badge-pat">{total_verbs:,} פעלים ייחודיים</span>
    <span class="badge badge-gzara">10 גופים · עבר, הווה, שלילה, עתיד וציווי</span>
  </div>
  <div class="hero-actions">
    <a class="btn-primary" href="guides/01-intro.html">התחילו במדריך הדקדוק</a>
    <a class="btn-secondary" href="verbs/index.html">למילון הפעלים המלא ({total_verbs:,})</a>
  </div>
</section>

<h2>מדריך מערכת הפועל</h2>
<div class="card-grid wide">
  {"".join(guide_cards)}
</div>

<h2>עשרת הבניינים (שורש משולש)</h2>
<div class="card-grid">
  {"".join(binyan_cards)}
</div>

<h2>בניינים מרובעים (שורש בן 4 אותיות)</h2>
<div class="card-grid">
  {"".join(quad_cards)}
</div>
{render_spine_pager("index.html", "./")}"""

    home_ld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": f"{SITE_URL}/#website",
        "name": SITE_NAME,
        "alternateName": "Spoken Palestinian Arabic Verbs",
        "url": f"{SITE_URL}/",
        "inLanguage": "he",
        "description": DEFAULT_DESC,
        "potentialAction": {
            "@type": "SearchAction",
            "target": f"{SITE_URL}/verbs/index.html?q={{search_term_string}}",
            "query-input": "required name=search_term_string",
        },
    }

    (SITE_DIR / "index.html").write_text(
        render_shell(
            title="דף הבית",
            base="./",
            active_key="home",
            body_html=home_body,
            guides_nav=guides_raw,
            binyan_counts=binyan_counts,
            total_verbs=total_verbs,
            description=DEFAULT_DESC,
            canonical_path="",
            full_title_override=f"{SITE_NAME} — מדריך דקדוקי ומילון {total_verbs:,} פעלים",
            json_ld=home_ld,
        ),
        encoding="utf-8",
    )

    # -----------------------------------------------------------------------
    # 2b. Build About Page (site/about.html) & Custom Hebrew 404 Page (site/404.html)
    # -----------------------------------------------------------------------
    about_toc_html = ""
    if about_toc:
        about_toc_items = "".join(f'<li><a href="#{hid}">{render_toc_label(htitle)}</a></li>' for hid, htitle in about_toc)
        about_toc_html = f'<nav class="toc-box" aria-label="תוכן העמוד"><strong>בעמוד זה</strong><ul>{about_toc_items}</ul></nav>'

    about_title = about_meta.get("title", "אודות האתר")
    about_desc = about_meta.get("subtitle", DEFAULT_DESC)
    about_body = f"""<nav class="crumbs" aria-label="פירורי לחם"><a href="index.html">דף הבית</a> <span aria-hidden="true">›</span> <span>{e(about_title)}</span></nav>
<h1>{e(about_title)}</h1>
<p class="subtitle">{e(about_meta.get('subtitle', ''))}</p>
{about_toc_html}
<article class="prose">
{about_html}
</article>
{render_spine_pager("about.html", "./")}"""

    about_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "AboutPage",
                "name": about_title,
                "description": about_desc,
                "url": f"{SITE_URL}/about.html",
                "inLanguage": "he",
                "isPartOf": {"@id": f"{SITE_URL}/#website"},
            },
            _breadcrumb_ld([
                ("דף הבית", f"{SITE_URL}/"),
                (about_title, f"{SITE_URL}/about.html"),
            ]),
        ],
    }

    (SITE_DIR / "about.html").write_text(
        render_shell(
            title=about_title,
            base="./",
            active_key="about",
            body_html=about_body,
            guides_nav=guides_raw,
            binyan_counts=binyan_counts,
            total_verbs=total_verbs,
            description=about_desc,
            canonical_path="about.html",
            og_type="article",
            json_ld=about_ld,
        ),
        encoding="utf-8",
    )

    notfound_base = SITE_BASE_PATH
    notfound_body = f"""<section class="hero hero-center">
  <div class="ar-lg notfound-code" lang="ar">404</div>
  <h1>העמוד שחיפשתם לא נמצא</h1>
  <p class="subtitle">ייתכן שהכתובת שונתה או הוקלדה עם טעות. תוכלו לחפש כל פועל או מדריך בשורת החיפוש למעלה (או להקיש <code>/</code>).</p>
  <div class="hero-actions">
    <a class="btn-primary" href="{notfound_base}verbs/index.html">למילון הפעלים המלא ({total_verbs:,})</a>
    <a class="btn-secondary" href="{notfound_base}index.html">חזרה לדף הבית</a>
  </div>
</section>"""
    (SITE_DIR / "404.html").write_text(
        render_shell(
            title="העמוד לא נמצא (404)",
            base=notfound_base,
            active_key="",
            body_html=notfound_body,
            guides_nav=guides_raw,
            binyan_counts=binyan_counts,
            total_verbs=total_verbs,
            description="העמוד המבוקש לא נמצא במילון הפעלים בערבית פלסטינית מדוברת.",
            canonical_path=None,
            robots="noindex, follow",
        ),
        encoding="utf-8",
    )

    # -----------------------------------------------------------------------
    # 3. Build 8 Grammar Guide Pages (site/guides/*.html)
    # -----------------------------------------------------------------------
    for idx, g in enumerate(guides_raw):
        toc_html = ""
        if g["toc"]:
            toc_items = "".join(f'<li><a href="#{hid}">{render_toc_label(htitle)}</a></li>' for hid, htitle in g["toc"])
            toc_html = f'<nav class="toc-box" aria-label="תוכן העמוד"><strong>בעמוד זה</strong><ul>{toc_items}</ul></nav>'

        guide_href = f"guides/{g['slug']}.html"
        guide_url = f"{SITE_URL}/{guide_href}"
        guide_desc = g["subtitle"] or g["title"]
        guide_body = f"""<nav class="crumbs" aria-label="פירורי לחם"><a href="../index.html">דף הבית</a> <span aria-hidden="true">›</span> <span>מדריך</span> <span aria-hidden="true">›</span> <span>{e(g['short_title'])}</span></nav>
<h1>{e(g['title'])}</h1>
<p class="subtitle">{e(g['subtitle'])}</p>
{toc_html}
<article class="prose">
{g['html']}
</article>
{render_spine_pager(guide_href, "../")}"""

        guide_ld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Article",
                    "headline": g["title"],
                    "description": guide_desc,
                    "inLanguage": "he",
                    "url": guide_url,
                    "isPartOf": {"@id": f"{SITE_URL}/#website"},
                },
                _breadcrumb_ld([
                    ("דף הבית", f"{SITE_URL}/"),
                    (g["short_title"], guide_url),
                ]),
            ],
        }

        (SITE_DIR / "guides" / f"{g['slug']}.html").write_text(
            render_shell(
                title=g["title"],
                base="../",
                active_key=f"guide:{g['slug']}",
                body_html=guide_body,
                guides_nav=guides_raw,
                binyan_counts=binyan_counts,
                total_verbs=total_verbs,
                description=guide_desc,
                canonical_path=guide_href,
                og_type="article",
                json_ld=guide_ld,
            ),
            encoding="utf-8",
        )

    # -----------------------------------------------------------------------
    # 4. Build 13 Binyan Pages (site/binyan/*.html)
    # -----------------------------------------------------------------------
    for idx, b in enumerate(BINYAN_ORDER):
        bm = BINYAN_META[b]
        b_verbs = by_binyan[b]
        mv = by_id[bm["model_id"]]

        # Determine relevant filter groups for this Binyan
        present_gz = [g for g in GZAROT_ORDER if any(g in display_gzarot(v) for v in b_verbs)]
        groups: list[tuple[str, list[str]]] = []
        if len(present_gz) > 1:
            groups.append(("גזרה", present_gz))
        if b == 1:
            groups.append(("משקל", F1_PATTERNS_ORDER))

        table_html, table_script = render_interactive_table_widget(
            b_verbs, groups, verb_prefix="../verbs/", include_binyan_col=False
        )

        # Extra Binyan guide callout
        f1_callout = ""
        if b == 1:
            f1_callout = '<div class="callout"><p>להסבר מפורט על 18 המשקלים של בניין 1, ראו את <a href="../guides/03-form1-guide.html"><strong>מדריך בניין 1 המלא</strong></a>.</p></div>'
        elif b in (11, 12, 14):
            f1_callout = '<div class="callout"><p><strong>קיצור דרך ללימוד:</strong> הבניינים המרובעים מקבילים בנטייה לבניינים המשולשים — <strong>מרובע 1</strong> נוטה בדיוק כמו <a href="2.html">בניין 2</a>, <strong>מרובע 2</strong> בדיוק כמו <a href="5.html">בניין 5</a>, ו־<strong>מרובע 4</strong> מקביל ל<a href="9.html">בניין 9</a> (עם חיריק בהווה). להסבר המלא ראו <a href="../guides/04-forms-2-10.html#sec-4"><strong>מדריך בניינים 2–10 ומרובעים</strong></a>.</p></div>'

        binyan_href = f"binyan/{bm['file']}.html"
        binyan_url = f"{SITE_URL}/{binyan_href}"
        binyan_desc = f"{bm['name']} ({bm['he_par']}) בערבית פלסטינית מדוברת — {len(b_verbs)} פעלים, טבלת נטייה מלאה לפועל דגם ורשימה אינטראקטיבית."
        b_body = f"""<nav class="crumbs" aria-label="פירורי לחם"><a href="../index.html">דף הבית</a> <span aria-hidden="true">›</span> <span>בניינים</span> <span aria-hidden="true">›</span> <span>{e(bm['name'])}</span></nav>
<div class="verb-hero">
  <div class="verb-forms-row">
    <div class="verb-form-pair">
      <span class="verb-form-label">תבנית הבניין</span>
      <span class="verb-past" lang="ar">{e(bm['pattern'])}</span>
    </div>
  </div>
  <h1>{e(bm['name'])} — {e(bm['he_par'])}</h1>
  <p class="subtitle subtitle-tight">{render_inline_md(bm['desc'])}</p>
  <div class="badges">
    <span class="badge badge-binyan">{len(b_verbs)} פעלים</span>
  </div>
</div>
{f1_callout}

<h2>פועל דגם: <a href="../verbs/{mv['slug']}.html"><span class="ar" lang="ar">{e(verb_past_ar(mv))} / {e(verb_pres_ar(mv))}</span> ({e(mv['hebrew'].split(',')[0])})</a></h2>
{render_full_conjugation_table(mv['conjugation'])}
{render_imp_and_participle(mv['conjugation'])}

<h2>כל {len(b_verbs)} הפעלים ב{e(bm['name'])}</h2>
{table_html}
{render_spine_pager(binyan_href, "../")}"""

        binyan_ld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "CollectionPage",
                    "name": f"{bm['name']} — {bm['he_par']}",
                    "description": binyan_desc,
                    "inLanguage": "he",
                    "url": binyan_url,
                    "isPartOf": {"@id": f"{SITE_URL}/#website"},
                },
                _breadcrumb_ld([
                    ("דף הבית", f"{SITE_URL}/"),
                    (bm["name"], binyan_url),
                ]),
            ],
        }

        (SITE_DIR / "binyan" / f"{bm['file']}.html").write_text(
            render_shell(
                title=f"{bm['name']} ({bm['he_par']})",
                base="../",
                active_key=f"binyan:{b}",
                body_html=b_body,
                guides_nav=guides_raw,
                binyan_counts=binyan_counts,
                total_verbs=total_verbs,
                description=binyan_desc,
                canonical_path=binyan_href,
                extra_scripts=table_script,
                json_ld=binyan_ld,
            ),
            encoding="utf-8",
        )

    # -----------------------------------------------------------------------
    # 5. Build Master Verb Index (site/verbs/index.html)
    # -----------------------------------------------------------------------
    master_groups = [
        ("בניין", [BINYAN_META[b]["name"] for b in BINYAN_ORDER]),
        ("גזרה", GZAROT_ORDER),
        ("משקל (בניין 1)", F1_PATTERNS_ORDER),
    ]
    idx_table_html, idx_table_script = render_interactive_table_widget(
        verbs, master_groups, verb_prefix="", include_binyan_col=True
    )
    index_desc = f"מילון פעלים מלא בערבית פלסטינית מדוברת — {total_verbs:,} פעלים מסודרים לפי שכיחות שימוש, עם סינון לפי בניין, גזרה ומשקל."
    index_body = f"""<nav class="crumbs" aria-label="פירורי לחם"><a href="../index.html">דף הבית</a> <span aria-hidden="true">›</span> <span>מילון הפעלים המלא</span></nav>
<h1>מילון הפעלים המלא ({total_verbs:,} פעלים)</h1>
<p class="subtitle">הפעלים מסודרים מהנפוץ ביותר לנדיר לפי שכיחות שימוש בפועל בערבית פלסטינית ולבנטינית. לחצו על כל פועל לדף ההטיה המלא.</p>
{idx_table_html}
{render_spine_pager("verbs/index.html", "../")}"""

    verbs_index_url = f"{SITE_URL}/verbs/index.html"
    verbs_index_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "DefinedTermSet",
                "@id": f"{verbs_index_url}#termset",
                "name": f"מילון הפעלים המלא בערבית פלסטינית מדוברת ({total_verbs:,} פעלים)",
                "description": index_desc,
                "inLanguage": ["he", "ar"],
                "url": verbs_index_url,
                "isPartOf": {"@id": f"{SITE_URL}/#website"},
            },
            _breadcrumb_ld([
                ("דף הבית", f"{SITE_URL}/"),
                ("מילון הפעלים המלא", verbs_index_url),
            ]),
        ],
    }

    (SITE_DIR / "verbs" / "index.html").write_text(
        render_shell(
            title="מילון הפעלים המלא",
            base="../",
            active_key="verbs-index",
            body_html=index_body,
            guides_nav=guides_raw,
            binyan_counts=binyan_counts,
            total_verbs=total_verbs,
            description=index_desc,
            canonical_path="verbs/index.html",
            extra_scripts=idx_table_script,
            json_ld=verbs_index_ld,
        ),
        encoding="utf-8",
    )

    # -----------------------------------------------------------------------
    # 6. Build All 1,411 Dedicated Verb Pages (site/verbs/<slug>.html)
    # -----------------------------------------------------------------------
    verb_pages: list[tuple[Path, str]] = []
    for pos, v in enumerate(verbs):
        b = v["binyan"]
        bm = BINYAN_META[b]
        c = v["conjugation"]
        past_3ms = c["past"]["3ms"]["ar"]
        pres_3ms = c["present"]["3ms"]["ar"]

        senses_data = v.get("senses_data")
        senses_html = (
            render_verb_section(
                "senses",
                "משמעויות ודפוסי שימוש",
                render_senses_section(senses_data),
                count=len(senses_data.get("senses", [])),
                default_open=False,
            )
            if senses_data else ""
        )

        # Curated structured pronunciation / spelling / conjugation variants
        variants_list = v.get("variants_list") or []
        info_html = ""
        if variants_list:
            v_items = []
            for var in variants_list:
                tr_html = f'<span class="tr">{e(var["tr"])}</span>' if var.get("tr") else ""
                v_items.append(
                    f'<div class="variant-item">'
                    f'<div class="variant-form"><span class="variant-ar" dir="rtl" lang="ar">{e(var["ar"])}</span>{tr_html}</div>'
                    f'<div class="variant-note">{e(var["note"])}</div>'
                    f'</div>'
                )
            info_html = (
                f'<section class="callout variant-box">'
                f'<div class="variant-title">חלופות הגייה / נטייה</div>'
                f'<div class="variant-list">{"".join(v_items)}</div>'
                f'</section>'
            )

        # Combined Conjugation + Imperative + Participles section (open by default)
        conj_html = render_verb_section(
            "conjugation",
            "נטיות, ציווי ובינוני (10 גופים)",
            render_full_conjugation_table(c) + render_imp_and_participle(c),
            default_open=True,
        )

        # Verbal Noun (שם פעולה / מַצְדַר) + Categorized Derived Nouns & Adjectives
        der_html = ""
        d_cards = []
        for ms in v.get("masdar", []):
            tr_sub = f'<div class="card-sub tr">{e(ms["transliteration"])}</div>' if ms.get("transliteration") else ""
            d_cards.append(f"""<div class="card card-masdar">
  <div class="card-top"><span class="card-title">{e(ms['hebrew'])}</span><span class="badge badge-pat">שם פעולה (מַצְדַר)</span></div>
  <div class="card-ar" lang="ar">{e(ms['arabic'])}</div>{tr_sub}
</div>""")
        for d in v.get("derived_words", []):
            cls = d.get("badge_cls") or "badge-gzara"
            lbl = d.get("label") or d.get("relation") or ""
            rel_badge = f'<span class="badge {cls}">{e(lbl)}</span>' if lbl else ""
            tr_sub = f'<div class="card-sub tr">{e(d["transliteration"])}</div>' if d.get("transliteration") else ""
            d_cards.append(f"""<div class="card">
  <div class="card-top"><span class="card-title">{e(d['hebrew'])}</span>{rel_badge}</div>
  <div class="card-ar" lang="ar">{e(d['arabic'])}</div>{tr_sub}
</div>""")
        if d_cards:
            der_html = render_verb_section(
                "derivations",
                "שם פעולה ומילים גזורות",
                f'<div class="card-grid">{"".join(d_cards)}</div>',
                count=len(d_cards),
                default_open=False,
            )

        # Separate Synonyms & Antonyms (non-derivation semantic relations)
        syn_html = ""
        if v.get("syn_ant"):
            sa_cards = []
            for sa in v["syn_ant"]:
                bcls = "badge-reg" if sa["relation"] == "הפך" else "badge-gzara"
                tr_sub = f'<div class="card-sub tr">{e(sa["transliteration"])}</div>' if sa.get("transliteration") else ""
                inner = f"""<div class="card-top"><span class="card-title">{e(sa['hebrew'])}</span><span class="badge {bcls}">{e(sa['relation'])}</span></div>
  <div class="card-ar" lang="ar">{e(sa['arabic'])}</div>{tr_sub}"""
                if sa.get("verb_slug"):
                    sa_cards.append(f'<a class="card" href="{sa["verb_slug"]}.html">{inner}</a>')
                else:
                    sa_cards.append(f'<div class="card">{inner}</div>')
            syn_html = render_verb_section(
                "syn_ant",
                "מילים נרדפות והפכים",
                f'<div class="card-grid">{"".join(sa_cards)}</div>',
                count=len(sa_cards),
                default_open=False,
            )

        # Same-root sibling verbs across Binyanim
        sib_html = ""
        if v.get("related_verbs"):
            s_cards = []
            for s in v["related_verbs"]:
                sb_name = BINYAN_META[s["binyan"]]["name"]
                sv = by_slug.get(s["slug"])
                s_past = verb_past_ar(sv) if sv else s["arabic"]
                s_pres = verb_pres_ar(sv) if sv else s["present"]
                s_tr_html = (
                    f'<div class="card-sub tr">{e(sv["conjugation"]["past"]["3ms"]["tr"])} / {e(sv["conjugation"]["present"]["3ms"]["tr"])}</div>'
                    if sv else ""
                )
                s_cards.append(f"""<a class="card" href="{s['slug']}.html">
  <div class="card-top"><span class="card-title">{e(s['hebrew'])}</span><span class="badge badge-binyan">{e(sb_name)}</span></div>
  <div class="card-ar" lang="ar">{e(s_past)} / {e(s_pres)}</div>{s_tr_html}
</a>""")
            sib_html = render_verb_section(
                "siblings",
                f'פעלים נוספים מאותו שורש (<span class="ar" lang="ar">{e(v["root"])}</span>)',
                f'<div class="card-grid">{"".join(s_cards)}</div>',
                count=len(s_cards),
                default_open=False,
            )

        # Prev / Next verb along the unified frequency-ranked dictionary
        prev_v = (
            f'<a href="{verbs[pos - 1]["slug"]}.html"><span class="pager-dir">→ הפועל הקודם (#{pos})</span><span class="pager-title"><span class="ar" lang="ar">{e(verb_past_ar(verbs[pos - 1]))}</span> — {e(verbs[pos - 1]["hebrew"].split(",")[0])}</span></a>'
            if pos > 0 else f'<a href="index.html"><span class="pager-dir">→ חזרה</span><span class="pager-title">מילון הפעלים המלא ({total_verbs:,})</span></a>'
        )
        next_v = (
            f'<a class="pager-next" href="{verbs[pos + 1]["slug"]}.html"><span class="pager-dir">הפועל הבא (#{pos + 2}) ←</span><span class="pager-title"><span class="ar" lang="ar">{e(verb_past_ar(verbs[pos + 1]))}</span> — {e(verbs[pos + 1]["hebrew"].split(",")[0])}</span></a>'
            if pos + 1 < len(verbs) else f'<a class="pager-next" href="index.html"><span class="pager-dir">מילון מלא ←</span><span class="pager-title">כל {total_verbs:,} הפעלים</span></a>'
        )

        v_body = f"""<nav class="crumbs" aria-label="פירורי לחם">
  <a href="../index.html">דף הבית</a> <span aria-hidden="true">›</span>
  <a href="../binyan/{bm['file']}.html">{e(bm['name'])}</a> <span aria-hidden="true">›</span>
  <span lang="ar">{e(past_3ms)}</span>
</nav>

<section class="verb-hero">
  <div class="verb-forms-row">
    <div class="verb-form-pair">
      <span class="verb-form-label">עבר (הוּא)</span>
      <h1 class="verb-past" lang="ar">{e(past_3ms)}</h1>
      <span class="tr">{e(v['transliteration'])}</span>
    </div>
    <div class="verb-form-pair">
      <span class="verb-form-label">הווה (בִּـ)</span>
      <span class="verb-pres" lang="ar">{e(pres_3ms)}</span>
      <span class="tr">{e(c['present']['3ms']['tr'])}</span>
    </div>
    <div class="verb-form-pair verb-root-pair">
      <span class="verb-form-label">שורש</span>
      <span class="badge badge-root" lang="ar">{e(v['root'])}</span>
    </div>
  </div>
  <div class="verb-meaning">{e(v['hebrew'])}</div>
  {render_badges(v, "../", link_binyan=True)}
</section>

{info_html}

<div class="sec-toolbar">
  <button id="sec-toggle-all" class="btn-sec-all" type="button">הרחב הכל</button>
</div>
<div class="verb-sections">
{senses_html}
{conj_html}
{der_html}
{sib_html}
{syn_html}
</div>

<nav class="pager">{prev_v}{next_v}</nav>"""

        past_tr = v["transliteration"]
        pres_tr = c["present"]["3ms"]["tr"]
        he_short = v["hebrew"].split(",")[0].strip()
        verb_url = f"{SITE_URL}/verbs/{v['slug']}.html"
        verb_title = f"{past_3ms} ({past_tr}) — {he_short}" if past_tr else f"{past_3ms} ({he_short})"
        tr_pair = f"{past_tr} / {pres_tr} — " if past_tr and pres_tr else (f"{past_tr} — " if past_tr else "")
        verb_desc = (
            f"נטייה מלאה לפועל {past_3ms} / {pres_3ms} ({tr_pair}{v['hebrew']}) "
            f"בערבית פלסטינית מדוברת, {bm['name']}: 10 גופים בעבר, הווה, שלילה, עתיד, ציווי, בינוני, משמעויות ודוגמאות."
        )
        alt_names = [x for x in (past_tr, pres_tr, v["hebrew"]) if x]
        verb_ld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "DefinedTerm",
                    "name": f"{past_3ms} / {pres_3ms}",
                    "alternateName": alt_names,
                    "description": verb_desc,
                    "url": verb_url,
                    "inDefinedTermSet": {"@id": f"{verbs_index_url}#termset"},
                },
                _breadcrumb_ld([
                    ("דף הבית", f"{SITE_URL}/"),
                    (bm["name"], f"{SITE_URL}/binyan/{bm['file']}.html"),
                    (past_3ms, verb_url),
                ]),
            ],
        }

        verb_pages.append((SITE_DIR / "verbs" / f"{v['slug']}.html", render_shell(
            title=verb_title,
            base="../",
            active_key=f"binyan:{b}",
            body_html=v_body,
            guides_nav=guides_raw,
            binyan_counts=binyan_counts,
            total_verbs=total_verbs,
            description=verb_desc,
            canonical_path=f"verbs/{v['slug']}.html",
            report_title=f"תיקון לפועל {past_3ms} ({v['slug']})",
            json_ld=verb_ld,
        )))

    def _write_page(item: tuple[Path, str]) -> None:
        item[0].write_text(item[1], encoding="utf-8")

    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(_write_page, verb_pages))

    # -----------------------------------------------------------------------
    # 7. Generate sitemap.xml & robots.txt for Search Engine Indexing
    # -----------------------------------------------------------------------
    builder_file = HERE / "build_site.py"
    verbs_lastmod = _git_lastmod([
        DATA_DIR / "all_verbs.json",
        *sorted((DATA_DIR / "source").glob("*.json")),
        HERE / "conjugate.py",
        HERE / "derivations.py",
        builder_file,
    ])
    about_lastmod = _git_lastmod([CONTENT_DIR / "about.md", builder_file])
    guide_lastmods = {
        g["slug"]: _git_lastmod([GUIDES_DIR / f"{g['slug']}.md", builder_file])
        for g in guides_raw
    }
    site_lastmod = max([verbs_lastmod, about_lastmod, *guide_lastmods.values()])

    sitemap_entries: list[tuple[str, str]] = [
        (f"{SITE_URL}/", site_lastmod),
        (f"{SITE_URL}/verbs/index.html", verbs_lastmod),
        (f"{SITE_URL}/about.html", about_lastmod),
    ]
    for g in guides_raw:
        sitemap_entries.append((f"{SITE_URL}/guides/{g['slug']}.html", guide_lastmods[g["slug"]]))
    for b in BINYAN_ORDER:
        sitemap_entries.append((f"{SITE_URL}/binyan/{BINYAN_META[b]['file']}.html", verbs_lastmod))
    for v in verbs:
        sitemap_entries.append((f"{SITE_URL}/verbs/{v['slug']}.html", verbs_lastmod))

    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"  <url><loc>{e(u)}</loc><lastmod>{lm}</lastmod></url>" for u, lm in sitemap_entries)
        + "\n</urlset>\n"
    )
    (SITE_DIR / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")
    (SITE_DIR / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )

    dt = time.perf_counter() - t0
    total_pages = 1 + 1 + 1 + len(guides_raw) + len(BINYAN_ORDER) + 1 + len(verbs)
    print(f"Built {total_pages} HTML pages + sitemap.xml + search index into {SITE_DIR} in {dt:.2f}s")


if __name__ == "__main__":
    build_site()
