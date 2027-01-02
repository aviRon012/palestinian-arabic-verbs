/* Spoken Palestinian Arabic Verb Docs — Interactive Search, Filters & Theme */
(() => {
  const BASE = document.documentElement.dataset.base || "./";

  // 1. Theme selector (6 themes including WCAG AAA high-contrast; persisted + prefers-contrast aware)
  const VALID_THEMES = ["light", "dark", "sepia", "nord", "hc-light", "hc-dark"];
  const themeSelect = document.getElementById("theme-select");
  const sysDark = matchMedia("(prefers-color-scheme: dark)");
  const sysMoreContrast = matchMedia("(prefers-contrast: more)");
  const detectDefaultTheme = () => {
    if (sysMoreContrast.matches) return sysDark.matches ? "hc-dark" : "hc-light";
    return sysDark.matches ? "dark" : "light";
  };
  const activeTheme = () => {
    const cur = document.documentElement.dataset.theme;
    return VALID_THEMES.includes(cur) ? cur : detectDefaultTheme();
  };
  const syncThemeUI = () => {
    const t = activeTheme();
    if (themeSelect) themeSelect.value = t;
  };
  if (themeSelect) {
    themeSelect.onchange = () => {
      const next = themeSelect.value;
      if (!VALID_THEMES.includes(next)) return;
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem("verbs-docs-theme", next); } catch {}
    };
  }
  const onSysPrefChange = () => {
    let saved = null;
    try { saved = localStorage.getItem("verbs-docs-theme"); } catch {}
    if (!VALID_THEMES.includes(saved)) {
      document.documentElement.dataset.theme = detectDefaultTheme();
      syncThemeUI();
    }
  };
  sysDark.addEventListener?.("change", onSysPrefChange);
  sysMoreContrast.addEventListener?.("change", onSysPrefChange);
  syncThemeUI();

  // 2. Transliteration visibility toggle (persisted)
  const trBtn = document.getElementById("tr-toggle");
  const applyTr = (hide) => {
    document.body.classList.toggle("hide-tr", hide);
    if (trBtn) {
      trBtn.classList.toggle("on", !hide);
      trBtn.setAttribute("aria-pressed", hide ? "false" : "true");
      trBtn.textContent = hide ? "תעתיק: מוסתר" : "תעתיק: מוצג";
    }
  };
  let hideTr = false;
  try { hideTr = localStorage.getItem("verbs-docs-hide-tr") === "1"; } catch {}
  applyTr(hideTr);
  if (trBtn) {
    trBtn.onclick = () => {
      hideTr = !hideTr;
      try { localStorage.setItem("verbs-docs-hide-tr", hideTr ? "1" : "0"); } catch {}
      applyTr(hideTr);
    };
  }

  // 2b. Font size toggle (cycles normal -> lg -> xl; persisted in localStorage)
  const fontBtn = document.getElementById("font-toggle");
  const FONT_SIZES = ["", "lg", "xl"];
  const FONT_META = {
    "":   { label: "א+",  title: "הגדל כתב (114%)",  on: false },
    "lg": { label: "א++", title: "הגדל כתב עוד (128%)", on: true },
    "xl": { label: "א↺",  title: "החזר לגודל כתב רגיל", on: true },
  };
  let curFont = "";
  try {
    const savedFs = localStorage.getItem("verbs-docs-font-size");
    if (savedFs === "lg" || savedFs === "xl") curFont = savedFs;
  } catch {}
  const applyFont = (fs) => {
    if (fs) document.documentElement.dataset.fontSize = fs;
    else delete document.documentElement.dataset.fontSize;
    if (fontBtn) {
      const m = FONT_META[fs] || FONT_META[""];
      fontBtn.textContent = m.label;
      fontBtn.title = m.title;
      fontBtn.setAttribute("aria-label", m.title);
      fontBtn.setAttribute("aria-pressed", m.on ? "true" : "false");
      fontBtn.classList.toggle("on", m.on);
    }
  };
  applyFont(curFont);
  if (fontBtn) {
    fontBtn.onclick = () => {
      curFont = FONT_SIZES[(FONT_SIZES.indexOf(curFont) + 1) % FONT_SIZES.length];
      try { localStorage.setItem("verbs-docs-font-size", curFont); } catch {}
      applyFont(curFont);
    };
  }

  // 3. Mobile sidebar drawer
  const menuBtn = document.getElementById("menu-toggle");
  const sidebar = document.getElementById("sidebar");
  const backdrop = document.getElementById("backdrop");
  const closeMenu = () => {
    sidebar?.classList.remove("open");
    backdrop?.classList.remove("open");
    menuBtn?.setAttribute("aria-expanded", "false");
  };
  if (menuBtn) {
    menuBtn.onclick = () => {
      const open = !!sidebar?.classList.toggle("open");
      backdrop?.classList.toggle("open", open);
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    };
  }
  backdrop?.addEventListener("click", closeMenu);
  sidebar?.addEventListener("click", (e) => {
    if (e.target.closest("a.nav-link")) closeMenu();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && sidebar?.classList.contains("open")) {
      closeMenu();
      menuBtn?.focus();
    }
  });

  // 4. Text normalization & linguistic search engine (shared by Header Search + Verb Tables)
  const norm = (s) => (s || "")
    .normalize("NFC")
    .replace(/\u05BE/g, " ")
    .replace(/[/\-–—·,;:()[\]{}?!]/g, " ")
    .replace(/[\u0591-\u05C7\u064B-\u065F\u0670\u0640׳'״".]/g, "")
    .replace(/[أإآٱ]/g, "ا")
    .replace(/ؤ/g, "و")
    .replace(/ئ/g, "ي")
    .replace(/ة/g, "ه")
    .replace(/ى/g, "ي")
    .replace(/\s+/g, " ")
    .toLowerCase()
    .trim();

  // Loose Arabic: treats word-final ي/ى and ا identically (حكى / حكي / حكا, استنى / استنا)
  const normArLoose = (s) => s.replace(/ي(?=\s|$)/g, "ا");

  // Loose Hebrew: collapses ktiv male / ktiv haser internal י/ו (חיכה↔חכה, דיבר↔דבר, שירב↔שרב)
  const normHeWordLoose = (w) => {
    if (w.length < 3 || !/^[\u05D0-\u05EA]+$/.test(w)) return w;
    return w[0] + w.slice(1, -1).replace(/[יו]/g, "") + w[w.length - 1];
  };
  const normHeLoose = (s) => s.split(" ").map(normHeWordLoose).join(" ");

  const isArToken = (t) => /[\u0621-\u064A]/.test(t);
  const isHeToken = (t) => /[\u05D0-\u05EA]/.test(t);

  // Detect separated Arabic root queries: "ش.ر.ب", "ش ر ب", "ش-ر-ب"
  const parseRootQuery = (raw) => {
    const cleaned = (raw || "")
      .normalize("NFC")
      .replace(/[\u064B-\u065F\u0670\u0640]/g, "")
      .trim();
    if (/^[\u0621-\u064A](?:[\s.\-–—]+[\u0621-\u064A]){1,3}$/.test(cleaned)) {
      return norm(cleaned).replace(/\s+/g, "");
    }
    return "";
  };

  // Hebrew infinitive (שם פועל) -> 3ms past candidates
  const HE_INF_IRREG = {
    "ללכת": ["הלך"],
    "לתת": ["נתן"],
    "לקחת": ["לקח"],
    "לדעת": ["ידע"],
    "לצאת": ["יצא"],
    "לשבת": ["ישב"],
    "לרדת": ["ירד"],
    "לגעת": ["נגע"],
    "לגשת": ["ניגש", "נגש"],
    "לשאת": ["נשא"],
    "לומר": ["אמר"],
    "להגיד": ["אמר", "הגיד"],
    "לישון": ["ישן"],
    "ליפול": ["נפל"],
    "ליסוע": ["נסע"],
    "לנסוע": ["נסע"],
    "להיות": ["היה"],
    "לבוא": ["בא"],
    "להביא": ["הביא"],
    "לראות": ["ראה"],
    "לעלות": ["עלה"],
    "לעשות": ["עשה"],
    "לחיות": ["חיה"],
    "לשים": ["שם"],
    "לשיר": ["שר"],
    "לנוח": ["נח"],
    "לרוץ": ["רץ"],
    "לקום": ["קם"],
    "לגור": ["גר"],
    "לטוס": ["טס"],
    "למות": ["מת"],
    "לזוז": ["זז"],
    "לחוש": ["חש"],
    "לשוב": ["שב"],
    "ליצור": ["יצר"],
    "לירוק": ["ירק"],
  };

  const heInfinitiveCandidates = (tok) => {
    if (!/^ל[\u05D0-\u05EA]{2,}$/.test(tok)) return [];
    const out = new Set();
    if (HE_INF_IRREG[tok]) {
      for (const c of HE_INF_IRREG[tok]) out.add(c);
    }
    const stem = tok.slice(1);
    const base = [stem];
    // Lamed-He: לשתות -> שתה, לקנות -> קנה, להעלות -> העלה, להשתנות -> השתנה
    if (stem.endsWith("ות") && stem.length >= 4) {
      base.push(stem.slice(0, -2) + "ה");
    }
    // Nif'al: להיכנס/להכנס -> נכנס, להיראות -> נראה
    if (stem.startsWith("הי") && stem.length >= 4) {
      const nf = "נ" + stem.slice(2);
      base.push(nf);
      if (nf.endsWith("ות") && nf.length >= 4) base.push(nf.slice(0, -2) + "ה");
    } else if (stem.startsWith("ה") && stem.length >= 4) {
      const nf = "נ" + stem.slice(1);
      base.push(nf);
      if (nf.endsWith("ות") && nf.length >= 4) base.push(nf.slice(0, -2) + "ה");
    }
    // Pa'al C1C2וC3 -> C1C2C3 (לכתוב -> כתב, לאכול -> אכל, לשמוע -> שמע)
    if (stem.length >= 4 && stem[stem.length - 2] === "ו") {
      base.push(stem.slice(0, -2) + stem[stem.length - 1]);
    }
    // Ayin-Vav/Yod C1ו/יC2 -> C1C2
    if (stem.length === 3 && (stem[1] === "ו" || stem[1] === "י")) {
      base.push(stem[0] + stem[2]);
    }
    for (const c of base) {
      if (c.length >= 2) {
        out.add(c);
        // Pi'el ktiv male (לדבר -> דיבר, לחכות -> חיכה, לשלם -> שילם)
        if (c.length >= 3 && c.length <= 4 && c[0] !== "ה" && c[0] !== "נ" && c[1] !== "י") {
          out.add(c[0] + "י" + c.slice(1));
        }
      }
    }
    out.delete(tok);
    return [...out];
  };

  // Arabic spoken conjugation stemmer (مبشربش -> بشرب/شرب, يشرب -> بشرب/شرب, شفت -> شاف, حكيت -> حكي)
  const AR_STOPWORDS = new Set(["ما", "مش", "عم", "رح", "بدي", "بدك", "بده", "بدها", "بدنا", "بدكم", "بدهم"]);
  const arConjugationCandidates = (tok) => {
    if (!/^[\u0621-\u064A]{3,}$/.test(tok)) return [];
    const stage1 = new Set([tok]);
    // Circumfix negation مـ...ـش / ما...ـش / ...ـش
    if (tok.endsWith("ش") && tok.length >= 4) {
      const noSh = tok.slice(0, -1);
      stage1.add(noSh);
      if (noSh.startsWith("ما") && noSh.length >= 4) stage1.add(noSh.slice(2));
      if (noSh.startsWith("م") && noSh.length >= 3) stage1.add(noSh.slice(1));
    }
    // Strip common subject/object suffixes
    const stage2 = new Set();
    const addWithSuffixes = (s) => {
      stage2.add(s);
      for (const sfx of ["وا", "ين", "تو", "تن", "نا", "تي", "كم", "هم", "ها"]) {
        if (s.endsWith(sfx) && s.length - sfx.length >= 2) stage2.add(s.slice(0, -sfx.length));
      }
      if (s.endsWith("يت") && s.length >= 4) {
        const core = s.slice(0, -2);
        stage2.add(core + "ي");
        if (core.length >= 2) stage2.add(core);
      }
      if (s.endsWith("ت") && s.length >= 3) stage2.add(s.slice(0, -1));
      if (s.endsWith("ي") && s.length >= 4) stage2.add(s.slice(0, -1));
    };
    for (const s of stage1) addWithSuffixes(s);

    const out = new Set();
    for (const s of stage2) {
      if (s.length >= 2) out.add(s);
      // Hollow shortened past (شفت -> شاف, رحت -> راح, قلت -> قال, كنت -> كان)
      if (s.length === 2 && !stage1.has(s)) {
        out.add(s[0] + "ا" + s[1]);
      }
      // Present/subjunctive prefixes -> normalize to 3ms بِـ AND bare stem (with optional prosthetic ا)
      for (const pfx of ["بت", "بن", "بي", "ب", "ي", "ت", "ن", "ا"]) {
        if (s.startsWith(pfx) && s.length - pfx.length >= 2) {
          const rest = s.slice(pfx.length);
          if (pfx !== "ب") out.add("ب" + rest);
          if (rest.length >= 3) {
            out.add(rest);
            if (!rest.startsWith("ا")) out.add("ا" + rest);
          } else if (rest.length === 2) {
            out.add(rest[0] + "ا" + rest[1]);
          }
        }
      }
    }
    out.delete(tok);
    return [...out];
  };

  // Fast Damerau-Levenshtein <= 1 check (for typo tolerance fallback on len >= 4)
  const isEditDist1 = (a, b) => {
    const la = a.length, lb = b.length;
    if (Math.abs(la - lb) > 1 || la < 3 || lb < 3) return false;
    let i = 0, j = 0, diff = 0;
    while (i < la && j < lb) {
      if (a[i] === b[j]) { i++; j++; continue; }
      if (++diff > 1) return false;
      if (la === lb) {
        // Adjacent transposition counts as 1 edit
        if (i + 1 < la && a[i] === b[j + 1] && a[i + 1] === b[j]) { i += 2; j += 2; }
        else { i++; j++; }
      } else if (la > lb) {
        i++;
      } else {
        j++;
      }
    }
    return true;
  };

  // Word-boundary safe matching (prevents "בניין 1" from matching "בניין 10")
  const hasDigitEnd = (s) => /\d$/.test(s);
  const digitSafeAfter = (hay, endIdx, needle) => {
    if (!hasDigitEnd(needle)) return true;
    const ch = hay[endIdx];
    return !ch || ch < "0" || ch > "9";
  };

  // Returns match tier: 0 = exact, 1 = prefix, 2 = word-start, 3 = substring, -1 = no match
  const matchIn = (hay, needle) => {
    if (!hay || !needle) return -1;
    if (hay === needle) return 0;
    if (hay.startsWith(needle) && digitSafeAfter(hay, needle.length, needle)) return 1;
    const wNeedle = " " + needle;
    let idx = hay.indexOf(wNeedle);
    while (idx !== -1) {
      if (digitSafeAfter(hay, idx + wNeedle.length, needle)) return 2;
      idx = hay.indexOf(wNeedle, idx + 1);
    }
    idx = hay.indexOf(needle);
    while (idx !== -1) {
      if (digitSafeAfter(hay, idx + needle.length, needle)) return 3;
      idx = hay.indexOf(needle, idx + 1);
    }
    return -1;
  };

  const matchList = (arr, needle) => {
    let best = -1;
    for (let i = 0; i < arr.length; i++) {
      const m = matchIn(arr[i], needle);
      if (m !== -1 && (best === -1 || m < best)) {
        best = m;
        if (best === 0) return 0;
      }
    }
    return best;
  };

  // Pre-index SEARCH_INDEX lazily once
  let indexPrepared = false;
  const VERB_BY_SLUG = new Map();

  const prepareItem = (item) => {
    if (item._p) return item;
    if (item.k === "v") {
      const heParts = (item.t || "").split(",").map(s => norm(s)).filter(Boolean);
      const arParts = (item.a || "").split("/").map(s => norm(s)).filter(Boolean);
      const trParts = [item.tr, item.pt].map(s => norm(s)).filter(Boolean);
      const rootCompact = norm(item.r || "").replace(/\s+/g, "");
      const slug = (item.u || "").replace(/^verbs\//, "").replace(/\.html$/, "");
      const slugParts = slug.replace(/-\d+$/, "").split("-").filter(Boolean);
      const apRaw = Array.isArray(item.ap) ? item.ap : [];
      const apNorm = apRaw.map(s => norm(s)).filter(Boolean);
      const varEntries = (item.v || []).map(pair => {
        const arr = Array.isArray(pair) ? pair : [pair];
        const disp = arr[0] || "";
        const norms = arr.flatMap(x => x.split("/")).map(s => norm(s)).filter(Boolean);
        return {
          raw: disp,
          tr: arr[1] || "",
          n: norms,
          l: norms.map(s => isArToken(s) ? normArLoose(s) : normHeLoose(s)),
        };
      });
      const secEntries = (item.m || []).map(raw => {
        const n = norm(raw);
        return { raw, n, l: normHeLoose(n) };
      });
      item._p = {
        he: heParts,
        heL: heParts.map(normHeLoose),
        ar: arParts,
        arL: arParts.map(normArLoose),
        tr: trParts,
        trL: trParts.map(normHeLoose),
        r: rootCompact,
        rL: normArLoose(rootCompact),
        sl: slugParts,
        apRaw: apRaw[0] || "",
        apTr: apRaw[1] || "",
        ap: apNorm,
        apL: apNorm.map(s => isArToken(s) ? normArLoose(s) : normHeLoose(s)),
        vars: varEntries,
        secs: secEntries,
        b: norm(item.b || ""),
        fuzzyPool: [...heParts, ...arParts, ...trParts, ...slugParts],
      };
      if (slug) VERB_BY_SLUG.set(slug, item);
    } else {
      const tN = norm(item.t || "");
      const sN = norm(item.s || "");
      const aN = norm(item.a || "");
      const kwN = norm(item.kw || "");
      item._p = {
        t: tN,
        tL: normHeLoose(tN),
        s: sN,
        sL: normHeLoose(sN),
        a: aN,
        aL: normArLoose(aN),
        kw: kwN,
        kwL: normArLoose(normHeLoose(kwN)),
      };
    }
    return item;
  };

  const ensureIndexPrepared = () => {
    if (indexPrepared) return window.SEARCH_INDEX || [];
    const idx = window.SEARCH_INDEX || [];
    for (const item of idx) prepareItem(item);
    indexPrepared = true;
    return idx;
  };

  // Build token query specs once per query
  const buildQuerySpec = (rawQuery) => {
    const rootQ = parseRootQuery(rawQuery);
    const q = norm(rawQuery);
    if (!q) return null;
    let rawTokens = rootQ ? [rootQ] : q.split(" ").filter(Boolean);
    // Drop standalone Arabic particles ("ما", "عم", "رح", "مش") when paired with another token
    if (!rootQ && rawTokens.length > 1) {
      const filtered = rawTokens.filter(t => !AR_STOPWORDS.has(t));
      if (filtered.length) rawTokens = filtered;
    }
    const tokens = rawTokens.map(tok => {
      const ar = isArToken(tok);
      const he = isHeToken(tok);
      const infs = he ? heInfinitiveCandidates(tok) : [];
      const infsL = infs.map(normHeLoose);
      const conj = ar && !rootQ ? arConjugationCandidates(tok) : [];
      const conjL = conj.map(normArLoose);
      return {
        tok,
        ar,
        he,
        arL: ar ? normArLoose(tok) : "",
        heL: he ? normHeLoose(tok) : "",
        infs,
        infsL,
        conj,
        conjL,
      };
    });
    return { q, rootQ, tokens };
  };

  // Score a single token against a prepared item; returns { score, hint } or null
  const scoreToken = (item, tk, isRootQ) => {
    const p = item._p;
    const { tok, ar, he, arL, heL, infs, infsL, conj, conjL } = tk;
    let best = Infinity;
    let hint = null;
    const consider = (sc, h = null) => {
      if (sc < best) { best = sc; hint = h; }
    };

    if (item.k === "v") {
      // 1. Root query fast path ("ش.ر.ب" / "ش ر ب" / "ش-ر-ب")
      if (isRootQ) {
        if (p.r === tok) consider(0);
        else if (p.rL === arL) consider(2);
        else if (p.r.startsWith(tok)) consider(10);
        else if (p.r.includes(tok)) consider(26);
        return best < Infinity ? { score: best, hint } : null;
      }

      // 2. Primary Hebrew headline glosses
      const mHe = matchList(p.he, tok);
      if (mHe === 0) consider(0);
      else if (mHe === 1) consider(10);
      else if (mHe === 2) consider(14);
      else if (mHe === 3) consider(28);

      // 3. Primary Arabic past / present
      if (ar) {
        const mAr = matchList(p.ar, tok);
        if (mAr === 0) consider(0);
        else if (mAr === 1) consider(10);
        else if (mAr === 2) consider(14);
        else if (mAr === 3) consider(28);

        // Loose Arabic (حكا -> حكى, استنا -> استنى)
        if (best > 2) {
          const mArL = matchList(p.arL, arL);
          if (mArL === 0) consider(2);
          else if (mArL === 1) consider(14);
          else if (mArL === 3) consider(30);
        }

        // Arabic root
        if (p.r === tok) consider(5);
        else if (p.rL === arL) consider(6);
        else if (p.r.startsWith(tok)) consider(18);
        else if (p.r.includes(tok)) consider(28);
      }

      // 4. Transliteration (past + present)
      if (he) {
        const mTr = matchList(p.tr, tok);
        if (mTr === 0) consider(0);
        else if (mTr === 1) consider(10);
        else if (mTr === 2) consider(14);
        else if (mTr === 3) consider(28);

        // Loose Hebrew (ktiv male/haser: חכה -> חיכה, שירב -> שרב)
        if (best > 2 && heL && heL !== tok) {
          const mHeL = matchList(p.heL, heL);
          if (mHeL === 0) consider(2);
          else if (mHeL === 1) consider(14);
          else if (mHeL === 2) consider(17);
          const mTrL = matchList(p.trL, heL);
          if (mTrL === 0) consider(3);
          else if (mTrL === 1) consider(15);
        } else if (best > 2 && heL) {
          // Query itself is ktiv haser ("חכה", "דבר") matching ktiv male ("חיכה", "דיבר")
          const mHeL = matchList(p.heL, heL);
          if (mHeL === 0) consider(2);
          else if (mHeL === 1) consider(14);
          const mTrL = matchList(p.trL, heL);
          if (mTrL === 0) consider(3);
          else if (mTrL === 1) consider(15);
        }

        // Hebrew infinitive candidates (לשתות -> שתה, ללכת -> הלך, להבין -> הבין)
        if (infs.length && best > 2) {
          for (let i = 0; i < infs.length; i++) {
            const mi = matchList(p.he, infs[i]);
            if (mi === 0) consider(2);
            else if (mi === 1) consider(14);
            else if (mi === 2) consider(18);
            const mil = matchList(p.heL, infsL[i]);
            if (mil === 0) consider(3);
            else if (mil === 1) consider(15);
          }
        }
      }

      // 5. Latin slug (shirib, bishrab, daras, rah)
      if (!ar && !he) {
        const mSl = matchList(p.sl, tok);
        if (mSl === 0) consider(0);
        else if (mSl === 1) consider(10);
        else if (mSl === 3) consider(28);
      }

      // 6. Active participle (رايِح, شايِف, فاهِم)
      if (p.ap.length) {
        const mAp = matchList(p.ap, tok);
        const apHint = { type: "part", text: p.apRaw, tr: p.apTr };
        if (mAp === 0) consider(4, apHint);
        else if (mAp === 1) consider(18, apHint);
        else if (mAp === 3) consider(34, apHint);
        else if (ar || he) {
          const mApL = matchList(p.apL, ar ? arL : heL);
          if (mApL === 0) consider(6, apHint);
          else if (mApL === 1) consider(20, apHint);
        }
      }

      // 7. Curated spoken variants (عَطَى, ظَلّ, أَخَد, جيت)
      for (const vr of p.vars) {
        const mV = matchList(vr.n, tok);
        const vHint = { type: "var", text: vr.raw, tr: vr.tr };
        if (mV === 0) consider(4, vHint);
        else if (mV === 1) consider(18, vHint);
        else if (mV === 3) consider(34, vHint);
        else if (ar || he) {
          const mVL = matchList(vr.l, ar ? arL : heL);
          if (mVL === 0) consider(6, vHint);
          else if (mVL === 1) consider(20, vHint);
        }
      }

      // 8. Secondary Hebrew sense meanings (פגש -> شاف, הכין -> عِمِل)
      if (he && p.secs.length) {
        for (const sec of p.secs) {
          const sHint = { type: "sense", text: sec.raw };
          const mS = matchIn(sec.n, tok);
          if (mS === 0) consider(12, sHint);
          else if (mS === 1) consider(24, sHint);
          else if (mS === 2) consider(26, sHint);
          else if (mS === 3) consider(34, sHint);
          else if (heL) {
            const mSL = matchIn(sec.l, heL);
            if (mSL === 0) consider(13, sHint);
            else if (mSL === 1) consider(25, sHint);
          }
          if (infs.length && best > 14) {
            for (let i = 0; i < infs.length; i++) {
              const mi = matchIn(sec.n, infs[i]);
              if (mi === 0) consider(14, sHint);
              else if (mi === 1) consider(26, sHint);
            }
          }
        }
      }

      // 9. Binyan name ("בניין 1", "מרובע 1") — word-boundary safe!
      const mB = matchIn(p.b, tok);
      if (mB === 0 || mB === 1 || mB === 2) consider(32);

      // 10. Arabic spoken conjugation reverse-lookup (مبشربش, يشرب, شربت, شفت, حكيت)
      if (conj.length && best > 16) {
        const cHint = { type: "conj" };
        for (let i = 0; i < conj.length; i++) {
          const mc = matchList(p.ar, conj[i]);
          if (mc === 0) consider(16, cHint);
          else if (mc === 1) consider(36, cHint);
          const mcl = matchList(p.arL, conjL[i]);
          if (mcl === 0) consider(17, cHint);
          for (const vr of p.vars) {
            if (matchList(vr.n, conj[i]) === 0 || matchList(vr.l, conjL[i]) === 0) {
              consider(17, { type: "var", text: vr.raw, tr: vr.tr });
            }
          }
        }
      }
    } else {
      // Guide / Binyan / About page
      const mT = matchIn(p.t, tok);
      if (mT === 0) consider(0);
      else if (mT === 1) consider(8);
      else if (mT === 2) consider(12);
      else if (mT === 3) consider(26);

      if (he && best > 12) {
        const mTL = matchIn(p.tL, heL);
        if (mTL === 0) consider(2);
        else if (mTL === 1) consider(11);
        else if (mTL === 2) consider(15);
      }

      const mS = matchIn(p.s, tok);
      if (mS === 0) consider(12);
      else if (mS === 1 || mS === 2) consider(18);
      else if (mS === 3) consider(32);

      if (ar && p.a) {
        const mA = matchIn(p.a, tok);
        if (mA === 0) consider(6);
        else if (mA === 1) consider(16);
        else if (mA === 3) consider(30);
      }

      const mKw = matchIn(p.kw, tok);
      if (mKw === 0 || mKw === 1 || mKw === 2) consider(30);
      else if (mKw === 3) consider(36);
    }

    return best < Infinity ? { score: best, hint } : null;
  };

  // Full multi-token item matcher + optional typo fallback
  const scoreItem = (item, spec) => {
    const { q, rootQ, tokens } = spec;
    // Fast contiguous full-query check for multi-word phrases (e.g. "בניין 1", "אכל ארוחת בוקר")
    let bonus = 0;
    if (tokens.length > 1) {
      const p = item._p;
      if (item.k === "v") {
        if (matchList(p.he, q) === 0 || p.b === q) bonus = -8;
        else if (matchList(p.he, q) === 1 || matchIn(p.b, q) === 0) bonus = -5;
        else if (p.secs.some(sec => matchIn(sec.n, q) === 0)) bonus = -4;
      } else {
        const mt = matchIn(p.t, q);
        if (mt === 0) bonus = -8;
        else if (mt === 1 || mt === 2) bonus = -6;
        else if (matchIn(p.s, q) >= 0) bonus = -3;
      }
    }

    let total = 0;
    let hint = null;
    for (const tk of tokens) {
      const res = scoreToken(item, tk, !!rootQ);
      if (!res) return null;
      total += res.score;
      if (!hint && res.hint) hint = res.hint;
    }
    // Slight tie-breaker so exact guide title/binyan pages rank cleanly on guide queries (e.g. "בניין 1")
    const avg = total / tokens.length + bonus;
    // Suppress hint if the item also matched directly on its visible title/arabic/transliteration/root
    const finalScore = avg;
    return { score: finalScore, hint: finalScore >= 4 ? hint : null };
  };

  const runSearch = (rawQuery, subset = null) => {
    const spec = buildQuerySpec(rawQuery);
    if (!spec) return { hits: [], spec: null, fuzzy: false };
    const list = subset || ensureIndexPrepared();
    const hits = [];
    for (let i = 0; i < list.length; i++) {
      const item = prepareItem(list[i]);
      const res = scoreItem(item, spec);
      if (res) hits.push({ item, score: res.score, hint: res.hint, order: i });
    }
    let fuzzy = false;
    // Typo tolerance fallback (edit distance <= 1) when 0 exact hits and single token >= 4 chars
    if (!hits.length && spec.tokens.length === 1 && spec.tokens[0].tok.length >= 4 && !spec.rootQ) {
      const tk = spec.tokens[0];
      const probe = tk.tok;
      const probeL = tk.ar ? tk.arL : (tk.he ? tk.heL : probe);
      for (let i = 0; i < list.length; i++) {
        const item = list[i];
        if (item.k !== "v") continue;
        const pool = item._p.fuzzyPool;
        let matched = false;
        for (let j = 0; j < pool.length; j++) {
          const cand = pool[j];
          if (isEditDist1(probe, cand) || (probeL && isEditDist1(probeL, cand))) {
            matched = true;
            break;
          }
        }
        if (matched) hits.push({ item, score: 50, hint: { type: "fuzzy" }, order: i });
      }
      if (hits.length) fuzzy = true;
    }
    hits.sort((a, b) => a.score - b.score || a.order - b.order);
    return { hits, spec, fuzzy };
  };

  function esc(s) {
    return (s || "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  // Diacritic-aware safe text highlighter (keeps Hebrew niqqud & Arabic tashkeel attached to base letter)
  const DIACRITIC_RE = /^[\u0591-\u05C7\u064B-\u065F\u0670\u0640]$/;
  const SKIP_CHAR_RE = /^[׳'״".]$/;
  const SEP_CHAR_RE = /^[\u05BE/\-–—·,;:()[\]{}?!\s]$/;
  const mapNormChar = (ch) => {
    if (ch === "أ" || ch === "إ" || ch === "آ" || ch === "ٱ") return "ا";
    if (ch === "ؤ") return "و";
    if (ch === "ئ" || ch === "ى") return "ي";
    if (ch === "ة") return "ه";
    return ch.toLowerCase();
  };

  const highlight = (rawText, terms) => {
    const text = (rawText || "").normalize("NFC");
    if (!text || !terms || !terms.length) return esc(text);
    let nStr = "";
    const starts = [];
    const ends = [];
    let prevSpace = true;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      if (DIACRITIC_RE.test(ch)) {
        if (ends.length) ends[ends.length - 1] = i + 1;
        continue;
      }
      if (SKIP_CHAR_RE.test(ch)) continue;
      if (SEP_CHAR_RE.test(ch)) {
        if (!prevSpace) {
          nStr += " ";
          starts.push(i);
          ends.push(i + 1);
          prevSpace = true;
        }
        continue;
      }
      nStr += mapNormChar(ch);
      starts.push(i);
      ends.push(i + 1);
      prevSpace = false;
    }
    const nLoose = normArLoose(nStr);
    let bestStart = -1;
    let bestLen = 0;
    for (const term of terms) {
      if (!term) continue;
      const tryMatch = (hay, needle) => {
        let idx = hay.indexOf(needle);
        while (idx !== -1) {
          if (digitSafeAfter(hay, idx + needle.length, needle)) {
            if (bestStart === -1 || idx < bestStart || (idx === bestStart && needle.length > bestLen)) {
              bestStart = idx;
              bestLen = needle.length;
            }
            return;
          }
          idx = hay.indexOf(needle, idx + 1);
        }
      };
      tryMatch(nStr, term);
      if (bestStart === -1 && isArToken(term)) tryMatch(nLoose, normArLoose(term));
    }
    if (bestStart === -1 || !bestLen) return esc(text);
    const oStart = starts[bestStart];
    const oEnd = ends[bestStart + bestLen - 1];
    return `${esc(text.slice(0, oStart))}<mark class="sr-hl">${esc(text.slice(oStart, oEnd))}</mark>${esc(text.slice(oEnd))}`;
  };

  // Recent searches / visited verbs (persisted in localStorage, max 5)
  const RECENT_KEY = "verbs-docs-recent";
  const loadRecent = () => {
    try {
      const raw = JSON.parse(localStorage.getItem(RECENT_KEY) || "[]");
      return Array.isArray(raw) ? raw.filter(u => typeof u === "string").slice(0, 5) : [];
    } catch { return []; }
  };
  const saveRecent = (u) => {
    if (!u) return;
    try {
      const next = [u, ...loadRecent().filter(x => x !== u)].slice(0, 5);
      localStorage.setItem(RECENT_KEY, JSON.stringify(next));
    } catch {}
  };
  const clearRecent = () => {
    try { localStorage.removeItem(RECENT_KEY); } catch {}
  };

  // Record current verb page into recent list automatically
  const curVerbMatch = location.pathname.match(/(?:^|\/)(verbs\/[^/]+\.html)$/);
  if (curVerbMatch && curVerbMatch[1] !== "verbs/index.html") {
    saveRecent(curVerbMatch[1]);
  }

  // 5. Global Header Search (reads window.SEARCH_INDEX from search-data.js)
  const topbar = document.querySelector(".topbar");
  const searchWrap = document.querySelector(".search-wrap");
  const searchOpenBtn = document.getElementById("search-open");
  const searchCloseBtn = document.getElementById("search-close");
  const searchClearBtn = document.getElementById("search-clear");
  const qInput = document.getElementById("global-search");
  const srBox = document.getElementById("search-results");
  const srStatus = document.getElementById("search-status");
  const mobileSearchMq = matchMedia("(max-width: 640px)");
  const MAX_DROPDOWN_RESULTS = 12;
  let srActive = -1;

  const syncClearUI = () => {
    const hasVal = !!(qInput && qInput.value.length > 0);
    searchWrap?.classList.toggle("has-val", hasVal);
    if (searchClearBtn) searchClearBtn.hidden = !hasVal;
  };

  const announceStatus = (msg) => {
    if (srStatus) srStatus.textContent = msg;
  };

  const closeSearch = () => {
    if (!srBox) return;
    srBox.hidden = true;
    srActive = -1;
    qInput?.setAttribute("aria-expanded", "false");
    qInput?.removeAttribute("aria-activedescendant");
  };

  const openMobileSearch = () => {
    if (!topbar || !mobileSearchMq.matches) return;
    closeMenu();
    topbar.classList.add("search-open");
    searchOpenBtn?.setAttribute("aria-expanded", "true");
    qInput?.focus();
    if (qInput?.value.trim()) {
      qInput.select();
      renderSearch(qInput.value);
    } else {
      renderRecent();
    }
  };

  const closeMobileSearch = (restoreFocus = false) => {
    if (!topbar?.classList.contains("search-open")) return;
    closeSearch();
    topbar.classList.remove("search-open");
    searchOpenBtn?.setAttribute("aria-expanded", "false");
    if (restoreFocus) searchOpenBtn?.focus();
  };

  searchOpenBtn?.addEventListener("click", openMobileSearch);
  searchCloseBtn?.addEventListener("click", () => closeMobileSearch(true));
  mobileSearchMq.addEventListener?.("change", (e) => {
    if (!e.matches) closeMobileSearch(false);
  });

  const renderResultRow = (item, i, hlTerms, hint, isActive) => {
    let subHtml = "";
    let hintHtml = "";
    if (item.k === "v") {
      const trPart = item.tr
        ? `<span class="tr"> · ${highlight(item.tr, hlTerms)}</span>`
        : "";
      subHtml = `${highlight(item.b, hlTerms)}${trPart} · שורש: <span lang="ar">${highlight(item.r, hlTerms)}</span>`;
      if (hint) {
        if (hint.type === "sense") {
          hintHtml = `<div class="sr-hint">משמעות נוספת: ${highlight(hint.text, hlTerms)}</div>`;
        } else if (hint.type === "part") {
          hintHtml = `<div class="sr-hint">בינוני: <span lang="ar">${highlight(hint.text, hlTerms)}</span>${hint.tr ? `<span class="tr"> (${highlight(hint.tr, hlTerms)})</span>` : ""}</div>`;
        } else if (hint.type === "var") {
          hintHtml = `<div class="sr-hint">חלופה: <span lang="ar">${highlight(hint.text, hlTerms)}</span>${hint.tr ? `<span class="tr"> (${highlight(hint.tr, hlTerms)})</span>` : ""}</div>`;
        } else if (hint.type === "conj") {
          hintHtml = `<div class="sr-hint">זוהתה הטיה של הפועל</div>`;
        }
      }
    } else {
      subHtml = highlight(item.s || "", hlTerms);
    }
    const catPill = item.cat ? `<span class="sr-cat">${esc(item.cat)}</span>` : "";
    return `
      <a class="sr-item${isActive ? " active" : ""}" id="sr-opt-${i}" role="option" aria-selected="${isActive ? "true" : "false"}" data-u="${esc(item.u)}" href="${BASE}${item.u}">
        <div class="sr-main">
          <div class="sr-title">${catPill}${highlight(item.t, hlTerms)}</div>
          <div class="sr-sub">${subHtml}</div>
          ${hintHtml}
        </div>
        ${item.a ? `<div class="sr-ar" lang="ar">${highlight(item.a, hlTerms)}</div>` : ""}
      </a>
    `;
  };

  const renderRecent = () => {
    if (!srBox) return;
    const urls = loadRecent();
    if (!urls.length) { closeSearch(); srBox.innerHTML = ""; return; }
    const idx = ensureIndexPrepared();
    const byUrl = new Map(idx.map(it => [it.u, it]));
    const items = urls.map(u => byUrl.get(u)).filter(Boolean);
    if (!items.length) { closeSearch(); srBox.innerHTML = ""; return; }
    srActive = -1;
    qInput?.removeAttribute("aria-activedescendant");
    srBox.innerHTML = `
      <div class="sr-head">
        <span>נצפו לאחרונה</span>
        <button type="button" class="sr-clear-recent" id="sr-clear-recent">נקה</button>
      </div>
      ${items.map((item, i) => renderResultRow(item, i, [], null, false)).join("")}
    `;
    srBox.hidden = false;
    qInput?.setAttribute("aria-expanded", "true");
  };

  const renderSearch = (query) => {
    if (!srBox) return;
    const rawTrim = (query || "").trim();
    if (!rawTrim) {
      srBox.innerHTML = "";
      if (document.activeElement === qInput) renderRecent();
      else closeSearch();
      return;
    }
    const { hits, spec, fuzzy } = runSearch(rawTrim);
    if (!spec) {
      closeSearch();
      srBox.innerHTML = "";
      return;
    }
    if (!hits.length) {
      srActive = -1;
      qInput?.removeAttribute("aria-activedescendant");
      srBox.innerHTML = '<div class="sr-empty" role="status">לא נמצאו תוצאות תואמות — נסו שורש, עבר/הווה בערבית או משמעות בעברית</div>';
      srBox.hidden = false;
      qInput?.setAttribute("aria-expanded", "true");
      announceStatus("לא נמצאו תוצאות תואמות");
      return;
    }

    const hlTerms = [];
    if (spec.rootQ) {
      hlTerms.push(spec.rootQ);
    } else {
      for (const tk of spec.tokens) {
        if (tk.tok.length >= 2 || spec.tokens.length === 1) hlTerms.push(tk.tok);
        for (const inf of tk.infs) {
          if (inf.length >= 2) hlTerms.push(inf);
        }
      }
    }

    const top = hits.slice(0, MAX_DROPDOWN_RESULTS);
    const totalVerbHits = hits.filter(h => h.item.k === "v").length;
    const shownVerbHits = top.filter(h => h.item.k === "v").length;
    const showFooter = totalVerbHits > shownVerbHits || (totalVerbHits >= 4 && hits.length > 4);

    srActive = 0;
    const headHtml = fuzzy
      ? '<div class="sr-head"><span>תוצאות קרובות (התאמה משוערת)</span></div>'
      : "";
    const rowsHtml = top.map((h, i) => renderResultRow(h.item, i, hlTerms, h.hint, i === 0)).join("");
    const footerHtml = showFooter
      ? `<a class="sr-item sr-footer" id="sr-opt-${top.length}" role="option" aria-selected="false" href="${BASE}verbs/index.html?q=${encodeURIComponent(rawTrim)}">הצג את כל ${totalVerbHits.toLocaleString("en")} הפעלים התואמים במילון ←</a>`
      : "";

    srBox.innerHTML = headHtml + rowsHtml + footerHtml;
    srBox.hidden = false;
    qInput?.setAttribute("aria-expanded", "true");
    qInput?.setAttribute("aria-activedescendant", "sr-opt-0");
    announceStatus(`נמצאו ${hits.length} תוצאות`);
  };

  if (qInput && srBox) {
    let timer;
    const syncActiveOption = (items, scroll = true) => {
      items.forEach((el, i) => {
        const on = i === srActive;
        el.classList.toggle("active", on);
        el.setAttribute("aria-selected", on ? "true" : "false");
      });
      if (srActive >= 0 && items[srActive]) {
        qInput.setAttribute("aria-activedescendant", items[srActive].id);
        if (scroll) items[srActive].scrollIntoView({ block: "nearest" });
      } else {
        qInput.removeAttribute("aria-activedescendant");
      }
    };

    qInput.addEventListener("input", () => {
      syncClearUI();
      clearTimeout(timer);
      timer = setTimeout(() => renderSearch(qInput.value), 80);
    });
    qInput.addEventListener("focus", () => {
      searchWrap?.classList.add("focused");
      syncClearUI();
      if (qInput.value.trim()) renderSearch(qInput.value);
      else renderRecent();
    });
    qInput.addEventListener("blur", () => {
      searchWrap?.classList.remove("focused");
    });

    searchClearBtn?.addEventListener("click", () => {
      qInput.value = "";
      syncClearUI();
      qInput.focus();
      renderRecent();
    });

    // Keep mouse hover & keyboard selection in sync, and record clicked items in recent list
    srBox.addEventListener("mousemove", (e) => {
      const opt = e.target.closest(".sr-item");
      if (!opt) return;
      const items = [...srBox.querySelectorAll(".sr-item")];
      const idx = items.indexOf(opt);
      if (idx !== -1 && idx !== srActive) {
        srActive = idx;
        syncActiveOption(items, false);
      }
    });
    srBox.addEventListener("click", (e) => {
      if (e.target.closest("#sr-clear-recent")) {
        e.preventDefault();
        clearRecent();
        closeSearch();
        srBox.innerHTML = "";
        qInput.focus();
        return;
      }
      const opt = e.target.closest(".sr-item[data-u]");
      if (opt) saveRecent(opt.dataset.u);
    });

    qInput.addEventListener("keydown", (e) => {
      const items = [...srBox.querySelectorAll(".sr-item")];
      if (e.key === "Escape") {
        if (topbar?.classList.contains("search-open")) {
          closeMobileSearch(true);
        } else {
          closeSearch();
          qInput.blur();
        }
        return;
      }
      if (!items.length) return;
      if (e.key === "ArrowDown") {
        e.preventDefault();
        srActive = (srActive + 1) % items.length;
        syncActiveOption(items);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        srActive = (srActive <= 0 ? items.length - 1 : srActive - 1);
        syncActiveOption(items);
      } else if (e.key === "Enter") {
        e.preventDefault();
        const target = srActive >= 0 && items[srActive] ? items[srActive] : items[0];
        if (target?.dataset?.u) saveRecent(target.dataset.u);
        target?.click();
      }
    });

    document.addEventListener("click", (e) => {
      if (!e.target.closest(".search-wrap") && !e.target.closest("#search-open")) {
        closeSearch();
        closeMobileSearch(false);
      }
    });
    document.addEventListener("keydown", (e) => {
      // Ctrl+K / Cmd+K works across all OSes and Hebrew/Arabic/English keyboard layouts
      if ((e.ctrlKey || e.metaKey) && !e.altKey && (e.key === "k" || e.key === "K" || e.code === "KeyK")) {
        e.preventDefault();
        if (mobileSearchMq.matches) openMobileSearch();
        else { qInput.focus(); qInput.select(); }
        return;
      }
      // "/" or physical Slash key (so it also works on Hebrew keyboard layout)
      if (!e.ctrlKey && !e.metaKey && !e.altKey && (e.key === "/" || e.code === "Slash") && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || "")) {
        e.preventDefault();
        if (mobileSearchMq.matches) openMobileSearch();
        else qInput.focus();
      }
    });
    syncClearUI();
  }

  // 6. Interactive Filterable Verb Table (used on /verbs/index.html AND /binyan/<n>.html)
  const tableApp = document.getElementById("verb-table-app");
  if (tableApp && window.PAGE_VERBS) {
    const WORDS = window.PAGE_VERBS;
    const GROUPS = window.PAGE_GROUPS || [];
    const TIPS = window.TAG_TIPS || {};
    const VERB_PREFIX = tableApp.dataset.verbPrefix || "../verbs/";

    ensureIndexPrepared();
    for (const w of WORDS) {
      w._item = VERB_BY_SLUG.get(w.sl) || prepareItem({
        k: "v", u: `verbs/${w.sl}.html`, t: w.he, b: (w.tags || [])[0] || "",
        a: `${w.ar} / ${w.pr}`, tr: w.tr, r: w.rt,
      });
      w._g = GROUPS.map(([, tags]) => w.tags.filter(t => tags.includes(t)));
    }

    const ALL_LABELS = {
      "בניין": "כל הבניינים",
      "גזרה": "כל הגזרות",
      "משקל (בניין 1)": "כל המשקלים (בניין 1)",
      "משקל": "כל המשקלים",
    };
    const PARAM_KEYS = {
      "בניין": "binyan",
      "גזרה": "gzara",
      "משקל (בניין 1)": "pat",
      "משקל": "pat",
    };

    const selected = GROUPS.map(() => "");
    const qEl = document.getElementById("vt-q");
    const clearEl = document.getElementById("vt-clear");
    const groupsEl = document.getElementById("vt-groups");
    const countEl = document.getElementById("vt-count");
    const rowsEl = document.getElementById("vt-rows");

    const initParams = new URLSearchParams(location.search);
    if (qEl && initParams.get("q")) {
      qEl.value = initParams.get("q");
    }

    const controls = document.createElement("div");
    controls.className = "filter-controls";
    const selectEls = new Map();
    const binyanIdx = GROUPS.findIndex(([name]) => name === "בניין");
    const f1PatIdx = GROUPS.findIndex(([name]) => name === "משקל (בניין 1)");

    GROUPS.forEach(([label, tags], g) => {
      const sel = document.createElement("select");
      sel.className = "filter-select";
      sel.setAttribute("aria-label", label);
      const optAll = document.createElement("option");
      optAll.value = "";
      optAll.textContent = ALL_LABELS[label] || `הכל (${label})`;
      sel.append(optAll);
      for (const tag of tags) {
        const opt = document.createElement("option");
        opt.value = tag;
        opt.dataset.label = tag;
        opt.textContent = tag;
        sel.append(opt);
      }
      const pKey = PARAM_KEYS[label];
      const pVal = pKey ? initParams.get(pKey) : "";
      if (pVal && tags.includes(pVal)) {
        selected[g] = pVal;
        sel.value = pVal;
      }
      sel.onchange = () => {
        selected[g] = sel.value;
        // Hide/clear Form 1 pattern filter if a non-Form-1 binyan is chosen
        if (g === binyanIdx && f1PatIdx >= 0 && sel.value && sel.value !== "בניין 1") {
          selected[f1PatIdx] = "";
          const f1Sel = selectEls.get(f1PatIdx);
          if (f1Sel) f1Sel.value = "";
        }
        update();
      };
      selectEls.set(g, sel);
      controls.append(sel);
    });

    const syncUrl = () => {
      try {
        const params = new URLSearchParams();
        const rawQ = (qEl?.value || "").trim();
        if (rawQ) params.set("q", rawQ);
        GROUPS.forEach(([label], g) => {
          const pKey = PARAM_KEYS[label];
          if (pKey && selected[g]) params.set(pKey, selected[g]);
        });
        const qs = params.toString();
        const nextUrl = location.pathname + (qs ? `?${qs}` : "") + location.hash;
        if (nextUrl !== location.pathname + location.search + location.hash) {
          history.replaceState(null, "", nextUrl);
        }
      } catch {}
    };

    if (controls.childElementCount > 0) {
      groupsEl.append(controls);
    }

    const bindRowClick = (tr, href) => {
      tr.onclick = (e) => {
        if (e.target.closest("a, button")) return;
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
        if (window.getSelection?.().toString().trim()) return;
        location.href = href;
      };
    };

    // Hydrate pre-rendered static HTML rows when present (avoids re-parsing DOM on load)
    const hydrated = rowsEl.children.length === WORDS.length;
    if (hydrated) {
      const existingRows = [...rowsEl.children];
      WORDS.forEach((w, idx) => {
        w._tr = existingRows[idx];
        bindRowClick(w._tr, `${VERB_PREFIX}${w.sl}.html`);
      });
    }

    const makeRow = (w) => {
      if (w._tr) return w._tr;
      const tr = w._tr = document.createElement("tr");
      const href = `${VERB_PREFIX}${w.sl}.html`;
      tr.innerHTML = `
        <td class="v-num"></td>
        <td class="v-ar"><a class="ar-main" dir="rtl" lang="ar" href="${href}">${esc(w.ar)}</a>${w.tr ? `<span class="tr">${esc(w.tr)}</span>` : ""}</td>
        <td class="v-he">${esc(w.he)}</td>
        <td><div class="badges">${w.vis.map(([cls, txt]) => `<span class="badge ${cls}"${TIPS[txt] ? ` title="${esc(TIPS[txt])}"` : ""}>${esc(txt)}</span>`).join("")}</div></td>
      `;
      bindRowClick(tr, href);
      return tr;
    };

    let skipInitialRowsSwap = hydrated && !(qEl?.value || "").trim() && selected.every(v => !v);

    const update = () => {
      const rawQ = (qEl?.value || "").trim();

      // Show Form 1 pattern dropdown only when Binyan is "All" or "בניין 1";
      // always clear any stale/URL-hydrated Form 1 pattern when hidden.
      if (binyanIdx >= 0 && f1PatIdx >= 0) {
        const f1Sel = selectEls.get(f1PatIdx);
        const bVal = selected[binyanIdx];
        const hideF1 = !!(bVal && bVal !== "בניין 1");
        if (hideF1 && selected[f1PatIdx]) {
          selected[f1PatIdx] = "";
          if (f1Sel) f1Sel.value = "";
        }
        if (f1Sel) f1Sel.hidden = hideF1;
      }

      // Reuse the upgraded linguistic search engine (normalization, roots, infinitives,
      // conjugations, variants, participles, secondary senses, slugs, multi-token, typo fallback)
      let scoreByItem = null;
      if (rawQ) {
        const { hits, spec } = runSearch(rawQ, WORDS.map(w => w._item));
        if (spec) {
          scoreByItem = new Map();
          for (const h of hits) scoreByItem.set(h.item, h.score);
        }
      }

      const counts = GROUPS.map(() => new Map());
      const shown = [];
      for (let idx = 0; idx < WORDS.length; idx++) {
        const w = WORDS[idx];
        let qScore = 0;
        if (scoreByItem) {
          const sc = scoreByItem.get(w._item);
          if (sc === undefined) continue;
          qScore = sc;
        }
        const ok = GROUPS.map((_, g) => !selected[g] || w._g[g].includes(selected[g]));
        const fails = ok.filter(x => !x).length;
        if (!fails) shown.push({ w, score: qScore, order: idx });
        ok.forEach((pass, g) => {
          if (fails === 0 || (fails === 1 && !pass)) {
            for (const t of w._g[g]) counts[g].set(t, (counts[g].get(t) || 0) + 1);
          }
        });
      }
      if (scoreByItem) {
        shown.sort((a, b) => a.score - b.score || a.order - b.order);
      }

      for (const [g, sel] of selectEls) {
        sel.classList.toggle("active", !!selected[g]);
        for (const opt of sel.options) {
          if (!opt.value) continue;
          const c = counts[g].get(opt.value) || 0;
          opt.textContent = `${opt.dataset.label} (${c.toLocaleString("en")})`;
        }
      }

      countEl.textContent = shown.length === 0
        ? "לא נמצאו פעלים תואמים. נסו לנקות את הסינון."
        : `${shown.length.toLocaleString("en")} פעלים (לחצו על כל פועל לדף ההטיה המלא)`;
      if (skipInitialRowsSwap) {
        skipInitialRowsSwap = false;
      } else {
        rowsEl.replaceChildren(...shown.map(({ w }, i) => {
          const tr = makeRow(w);
          tr.firstElementChild.textContent = i + 1;
          return tr;
        }));
      }
      syncUrl();
    };

    let t;
    qEl?.addEventListener("input", () => { clearTimeout(t); t = setTimeout(update, 110); });
    clearEl?.addEventListener("click", () => {
      for (let g = 0; g < selected.length; g++) selected[g] = "";
      for (const sel of selectEls.values()) sel.value = "";
      if (qEl) qEl.value = "";
      update();
    });
    update();
  }

  // 7. Collapsible Verb Page Sections (persisted per-section open/closed state in localStorage)
  const verbSecs = [...document.querySelectorAll("details.verb-sec[data-sec]")];
  if (verbSecs.length) {
    const STORAGE_KEY = "verbs-docs-secs";
    let saved = {};
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      const parsed = raw ? JSON.parse(raw) : null;
      if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) saved = parsed;
    } catch {}

    const saveState = () => {
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(saved)); } catch {}
    };

    const toggleAllBtn = document.getElementById("sec-toggle-all");
    const syncAllBtn = () => {
      if (!toggleAllBtn) return;
      const allOpen = verbSecs.every(d => d.open);
      toggleAllBtn.textContent = allOpen ? "צמצם הכל" : "הרחב הכל";
    };

    for (const d of verbSecs) {
      const k = d.dataset.sec;
      if (Object.prototype.hasOwnProperty.call(saved, k)) {
        d.open = !!saved[k];
      }
      d.addEventListener("toggle", () => {
        saved[k] = d.open;
        saveState();
        syncAllBtn();
      });
    }

    if (toggleAllBtn) {
      toggleAllBtn.onclick = () => {
        const next = !verbSecs.every(d => d.open);
        for (const d of verbSecs) {
          d.open = next;
          saved[d.dataset.sec] = next;
        }
        saveState();
        syncAllBtn();
      };
    }
    syncAllBtn();
  }
})();
