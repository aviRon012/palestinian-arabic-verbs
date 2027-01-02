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

  // 4. Text normalization for Hebrew + Arabic diacritic-insensitive search
  const norm = (s) => (s || "")
    .normalize("NFC")
    .replace(/\u05BE(?=\S)(?![,;:])/g, " ")
    .replace(/[\u0591-\u05C7\u064B-\u065F\u0670\u0640׳'״".]/g, "")
    .replace(/[أإآٱ]/g, "ا")
    .replace(/ى/g, "ي")
    .replace(/\s+/g, " ")
    .toLowerCase()
    .trim();

  // 5. Global Header Search (reads window.SEARCH_INDEX from search-data.js)
  const topbar = document.querySelector(".topbar");
  const searchOpenBtn = document.getElementById("search-open");
  const searchCloseBtn = document.getElementById("search-close");
  const qInput = document.getElementById("global-search");
  const srBox = document.getElementById("search-results");
  const mobileSearchMq = matchMedia("(max-width: 640px)");
  let srActive = -1;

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

  const renderSearch = (query) => {
    if (!srBox) return;
    const idx = window.SEARCH_INDEX || [];
    const q = norm(query);
    if (!q) { closeSearch(); srBox.innerHTML = ""; return; }

    const hits = [];
    for (const item of idx) {
      if (!item._n) {
        item._n = norm([item.t, item.a, item.p, item.tr, item.r, item.s].join(" "));
      }
      const pos = item._n.indexOf(q);
      if (pos !== -1) {
        // Prefer exact prefix matches & guide items (verbs preserve corpus frequency order)
        const score = (pos === 0 ? 0 : 10) + (item.k === "g" ? -2 : 0);
        hits.push({ item, score });
      }
    }
    hits.sort((a, b) => a.score - b.score);
    const top = hits.slice(0, 14);
    srActive = -1;
    qInput?.removeAttribute("aria-activedescendant");
    if (!top.length) {
      srBox.innerHTML = '<div class="sr-empty" role="status">לא נמצאו תוצאות תואמות</div>';
      srBox.hidden = false;
      qInput?.setAttribute("aria-expanded", "true");
      return;
    }
    srBox.innerHTML = top.map(({ item }, i) => `
      <a class="sr-item" id="sr-opt-${i}" role="option" aria-selected="false" href="${BASE}${item.u}">
        <div class="sr-main">
          <div class="sr-title">${esc(item.t)}</div>
          <div class="sr-sub">${esc(item.s)}</div>
        </div>
        ${item.a ? `<div class="sr-ar" lang="ar">${esc(item.a)}</div>` : ""}
      </a>
    `).join("");
    srBox.hidden = false;
    qInput?.setAttribute("aria-expanded", "true");
  };

  function esc(s) {
    return (s || "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  if (qInput && srBox) {
    let timer;
    qInput.addEventListener("input", () => {
      clearTimeout(timer);
      timer = setTimeout(() => renderSearch(qInput.value), 90);
    });
    qInput.addEventListener("focus", () => { if (qInput.value.trim()) renderSearch(qInput.value); });
    const syncActiveOption = (items) => {
      items.forEach((el, i) => {
        const on = i === srActive;
        el.classList.toggle("active", on);
        el.setAttribute("aria-selected", on ? "true" : "false");
      });
      if (srActive >= 0 && items[srActive]) {
        qInput.setAttribute("aria-activedescendant", items[srActive].id);
        items[srActive].scrollIntoView({ block: "nearest" });
      }
    };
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
        srActive = (srActive - 1 + items.length) % items.length;
        syncActiveOption(items);
      } else if (e.key === "Enter" && srActive >= 0) {
        e.preventDefault();
        items[srActive].click();
      }
    });
    document.addEventListener("click", (e) => {
      if (!e.target.closest(".search-wrap") && !e.target.closest("#search-open")) {
        closeSearch();
        closeMobileSearch(false);
      }
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "/" && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || "")) {
        e.preventDefault();
        if (mobileSearchMq.matches) openMobileSearch();
        else qInput.focus();
      }
    });
  }

  // 6. Interactive Filterable Verb Table (used on /verbs/index.html AND /binyan/<n>.html)
  const tableApp = document.getElementById("verb-table-app");
  if (tableApp && window.PAGE_VERBS) {
    const WORDS = window.PAGE_VERBS;
    const GROUPS = window.PAGE_GROUPS || [];
    const TIPS = window.TAG_TIPS || {};
    const VERB_PREFIX = tableApp.dataset.verbPrefix || "../verbs/";

    for (const w of WORDS) {
      w._s = norm([w.he, w.ar, w.pr, w.tr, w.rt].join(" "));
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
      const q = norm(qEl?.value || "");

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

      const counts = GROUPS.map(() => new Map());
      const shown = [];
      for (const w of WORDS) {
        if (q && !w._s.includes(q)) continue;
        const ok = GROUPS.map((_, g) => !selected[g] || w._g[g].includes(selected[g]));
        const fails = ok.filter(x => !x).length;
        if (!fails) shown.push(w);
        ok.forEach((pass, g) => {
          if (fails === 0 || (fails === 1 && !pass)) {
            for (const t of w._g[g]) counts[g].set(t, (counts[g].get(t) || 0) + 1);
          }
        });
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
        rowsEl.replaceChildren(...shown.map((w, i) => {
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
