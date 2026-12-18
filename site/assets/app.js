/* Open Ethiopian Bible — progressive enhancements.
   Pages work without this script; it adds reading settings, contents
   navigation, "continue reading", verse links and full-text search. */
(function () {
  "use strict";
  var doc = document.documentElement;
  var root = document.body.getAttribute("data-root") || "";
  var KEY_SET = "oeb:settings", KEY_LAST = "oeb:last", KEY_MARKS = "oeb:marks";

  function load(key, def) { try { return JSON.parse(localStorage.getItem(key)) || def; } catch (e) { return def; } }
  function save(key, val) { try { localStorage.setItem(key, JSON.stringify(val)); } catch (e) { /* private mode */ } }
  function $(sel, el) { return (el || document).querySelector(sel); }
  function $$(sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  // Bookmark colours; keep in sync with MARK_COLORS in tools/build_site.py.
  var MK_NAMES = ["red", "rust", "gold", "green", "teal", "blue", "indigo", "violet", "plum", "sepia"];
  function colorName(i) { return MK_NAMES[i] || "colour"; }

  var settings = load(KEY_SET, {});

  function applySettings() {
    if (settings.theme) doc.dataset.theme = settings.theme; else delete doc.dataset.theme;
    if (settings.size) doc.style.setProperty("--read-size", settings.size + "px");
    if (settings.font) doc.dataset.font = settings.font; else delete doc.dataset.font;
    if (settings.width) doc.dataset.width = settings.width; else delete doc.dataset.width;
    if (settings.verses === false) doc.dataset.verses = "off"; else delete doc.dataset.verses;
    $$(".seg[data-setting]").forEach(function (seg) {
      var name = seg.getAttribute("data-setting");
      var cur = name === "verses" ? (settings.verses === false ? "off" : "on")
        : (settings[name] || (name === "theme" ? currentTheme() : name === "font" ? "serif" : "narrow"));
      $$("button", seg).forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.value === cur)); });
    });
  }
  function currentTheme() {
    if (settings.theme) return settings.theme;
    return window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "parchment";
  }
  function toast(msg) {
    var t = $("#toast");
    if (!t) { t = document.createElement("div"); t.className = "toast"; t.id = "toast"; t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.textContent = msg; t.hidden = false;
    clearTimeout(toast._t); toast._t = setTimeout(function () { t.hidden = true; }, 1800);
  }

  // ---------------------------------------------------------------- header
  var head = $(".site-head");
  function measureHead() {
    var inner = $(".site-head-in");
    if (inner) doc.style.setProperty("--head-h", inner.offsetHeight + "px");
  }
  measureHead(); window.addEventListener("resize", measureHead);

  document.addEventListener("click", function (e) {
    var el = e.target.closest("[data-action]");
    if (!el) return;
    var act = el.getAttribute("data-action");
    if (act === "menu") {
      var nav = $("#site-nav"); var open = nav.classList.toggle("open");
      el.setAttribute("aria-expanded", String(open));
    } else if (act === "theme") {
      var order = ["parchment", "light", "dark"];
      settings.theme = order[(order.indexOf(currentTheme()) + 1) % order.length];
      save(KEY_SET, settings); applySettings(); toast("Theme: " + settings.theme);
    } else if (act === "contents") { openDrawer(); }
    else if (act === "close") { closeDrawer(); }
    else if (act === "settings") { togglePopover(el); }
    else if (act === "markpop") { toggleMarkPop(el); }
    else if (act === "marks-open") { closeMarkPop(); renderMarks(); openDrawer(marksDrawer); }
    else if (act === "size-down" || act === "size-up") {
      var cur = settings.size || parseFloat(getComputedStyle(doc).getPropertyValue("--read-size")) || 20;
      settings.size = Math.max(14, Math.min(30, cur + (act === "size-up" ? 1 : -1)));
      save(KEY_SET, settings); applySettings();
    } else if (act === "prev-ch") { stepChapter(-1); }
    else if (act === "next-ch") { stepChapter(1); }
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".seg[data-setting] button");
    if (!b) return;
    var name = b.parentNode.getAttribute("data-setting"), v = b.dataset.value;
    if (name === "verses") settings.verses = v === "on";
    else if ((name === "font" && v === "serif") || (name === "width" && v === "narrow")) delete settings[name];
    else settings[name] = v;
    save(KEY_SET, settings); applySettings();
  });
  applySettings();

  // ---------------------------------------------------------------- reader
  var reader = $(".reader");
  var drawer = $("#contents");
  var marksDrawer = $("#marks");
  var pop = $("#settings");
  var markpopEl = $("#markpop");
  var lastFocus = null;
  var openD = null;

  function openDrawer(el) {
    el = el || drawer;
    if (!el) return;
    if (openD && openD !== el) hideDrawer(openD);
    if (!el.hidden) return;
    openD = el;
    lastFocus = document.activeElement;
    el.hidden = false;
    var cur = $(".current", el); if (cur) cur.scrollIntoView({ block: "center" });
    var f = cur || $("[data-action=close]", el); if (f) f.focus();
    if (el === drawer) { var btn = $('[data-action="contents"]'); if (btn) btn.setAttribute("aria-expanded", "true"); }
  }
  function hideDrawer(el) {
    el.hidden = true;
    if (openD === el) openD = null;
    if (el === drawer) { var btn = $('[data-action="contents"]'); if (btn) btn.setAttribute("aria-expanded", "false"); }
  }
  function closeDrawer() {
    if (!openD) return;
    var el = openD; hideDrawer(el);
    if (lastFocus) lastFocus.focus();
  }
  function togglePopover(btn) {
    if (!pop) return;
    pop.hidden = !pop.hidden;
    btn.setAttribute("aria-expanded", String(!pop.hidden));
    if (!pop.hidden) { closeMarkPop(); var f = $("button", pop); if (f) f.focus(); }
  }
  function closeMarkPop() {
    if (!markpopEl || markpopEl.hidden) return;
    markpopEl.hidden = true;
    var b = $('[data-action="markpop"]'); if (b) b.setAttribute("aria-expanded", "false");
  }
  [drawer, marksDrawer].forEach(function (d) {
    if (!d) return;
    d.addEventListener("click", function (e) {
      if (e.target === d) closeDrawer();
      if (e.target.closest("a[href^='#']") || e.target.closest(".mark-ref")) closeDrawer();
    });
  });
  document.addEventListener("click", function (e) {
    if (pop && !pop.hidden && !e.target.closest("#settings") && !e.target.closest("[data-action=settings]")) {
      pop.hidden = true; var b = $("[data-action=settings]"); if (b) b.setAttribute("aria-expanded", "false");
    }
    if (markpopEl && !markpopEl.hidden && !e.target.closest("#markpop") && !e.target.closest("[data-action=markpop]")) {
      closeMarkPop();
    }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      closeDrawer();
      if (pop) { pop.hidden = true; var sb = $("[data-action=settings]"); if (sb) sb.setAttribute("aria-expanded", "false"); }
      closeMarkPop();
    }
    var typing = /input|textarea|select/i.test((e.target.tagName || "")) || e.target.isContentEditable;
    if (typing || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === "/") { e.preventDefault(); location.href = root + "search.html"; }
    if (!reader) return;
    if (e.key === "ArrowLeft" || e.key === "[") stepChapter(-1);
    if (e.key === "ArrowRight" || e.key === "]") stepChapter(1);
    if (e.key === "c") openDrawer();
    if (e.key === "b") { e.preventDefault(); toggleMarkPop($('[data-action="markpop"]')); }
  });

  var chapters = reader ? $$(".text section[id]") : [];
  var current = null;

  function chapterLabel(sec) {
    if (!sec) return "";
    var h = $("h2, h3", sec);
    if (!h) return "";
    var n = $(".ch-num", h);
    var w = $(".ch-word", h);
    if (n) return (w ? w.textContent + " " : "") + n.textContent;
    var st = $(".st", h);
    return (st ? st.textContent : h.textContent.slice(0, 40)).replace(/\.\s*$/, "");
  }
  function setCurrent(sec) {
    if (sec === current) return;
    current = sec;
    var id = sec ? sec.id : "";
    $$("[data-ch]").forEach(function (a) { a.classList.toggle("current", a.getAttribute("data-ch") === id); });
    var lab = $("#rb-ch"); if (lab) lab.textContent = chapterLabel(sec);
    if (reader && sec) {
      save(KEY_LAST, { book: reader.dataset.book, title: reader.dataset.title, id: id, label: chapterLabel(sec), t: Date.now() });
    }
  }
  function stepChapter(d) {
    if (!chapters.length) return;
    var i = chapters.indexOf(current);
    var next = chapters[Math.max(0, Math.min(chapters.length - 1, (i < 0 ? 0 : i) + d))];
    if (i + d < 0 || i + d >= chapters.length) {
      var link = $(d < 0 ? ".pager-prev" : ".pager-next");
      if (link && (i + d >= chapters.length || i + d < 0)) { toast(d < 0 ? "Start of the book" : "End of the book — next book below"); }
      if (i + d >= chapters.length && link) link.scrollIntoView({ behavior: "smooth", block: "center" });
      return;
    }
    location.hash = next.id;
  }
  if (reader) {
    var bar = $("#progress");
    var ticking = false;
    function onScroll() {
      ticking = false;
      var text = $("#text");
      var r = text.getBoundingClientRect();
      var total = r.height - innerHeight * 0.6;
      var done = Math.min(1, Math.max(0, (-r.top + innerHeight * 0.2) / Math.max(1, total)));
      if (bar) bar.style.width = (done * 100).toFixed(1) + "%";
      var probe = innerHeight * 0.25, best = null;
      for (var k = 0; k < chapters.length; k++) {
        if (chapters[k].getBoundingClientRect().top - probe <= 0) best = chapters[k]; else break;
      }
      setCurrent(best || chapters[0] || null);
    }
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; setTimeout(onScroll, 60); } }, { passive: true });
    window.addEventListener("load", onScroll);
    window.addEventListener("hashchange", function () { setTimeout(onScroll, 30); });
    onScroll();

    // Verse links: clicking a verse number copies a link to it.
    $("#text").addEventListener("click", function (e) {
      var a = e.target.closest("sup.v a");
      if (!a) return;
      e.preventDefault();
      var id = a.parentNode.id;
      history.replaceState(null, "", "#" + id);
      var url = location.href.split("#")[0] + "#" + id;
      var ref = reader.dataset.title + " " + (current && $(".ch-num", current) ? $(".ch-num", current).textContent + ":" : "") + a.textContent;
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(function () { toast("Link to " + ref + " copied"); }, function () { toast(ref); });
      else toast(ref);
    });

    // Highlight a search hit passed as ?hl=word
    var hl = new URLSearchParams(location.search).get("hl");
    if (hl && location.hash) {
      var target = document.getElementById(location.hash.slice(1));
      if (target) {
        var det = target.closest("details") ||
          (target.matches("aside") ? target.querySelector("details") : null);
        if (det && !det.open) { det.open = true; target.scrollIntoView({ block: "center" }); }
        var para = target.tagName === "P" ? target :
          target.closest("p, li, blockquote") || (target.matches("aside") ? target : null);
        if (para) markIn(para, hl);
      }
    }

    // Context side notes: open them in the margin on wide screens
    var mqWide = window.matchMedia("(min-width: 1100px)");
    function syncSidenotes() {
      if (!reader) return;
      if (mqWide.matches) {
        reader.classList.add("sn-wide");
        reader.querySelectorAll(".sidenote details").forEach(function (d) {
          if (!d.open) { d.open = true; d.dataset.autopen = "1"; }
        });
      } else {
        reader.classList.remove("sn-wide");
        reader.querySelectorAll(".sidenote details[data-autopen]").forEach(function (d) {
          d.open = false;
          delete d.dataset.autopen;
        });
      }
    }
    if (mqWide.addEventListener) mqWide.addEventListener("change", syncSidenotes);
    else if (mqWide.addListener) mqWide.addListener(syncSidenotes);
    syncSidenotes();
  }
  function markIn(el, term) {
    var words = term.toLowerCase().split(/\s+/).filter(function (w) { return w.length > 2; });
    if (!words.length) return;
    var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null);
    var nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(function (n) {
      var txt = n.nodeValue, low = txt.toLowerCase(), hit = -1, len = 0;
      words.forEach(function (w) { var i = low.indexOf(w); if (i >= 0 && (hit < 0 || i < hit)) { hit = i; len = w.length; } });
      if (hit < 0) return;
      var span = document.createElement("span"); span.className = "hl";
      var mid = n.splitText(hit); mid.splitText(len);
      span.textContent = mid.nodeValue; mid.parentNode.replaceChild(span, mid);
    });
  }

  // ---------------------------------------------------------------- book switcher
  // The picker atop the contents drawer jumps to any book, keeping the
  // chapter number when the target book has the same chapter.
  var jump = $("#book-jump");
  if (jump && reader) {
    jump.addEventListener("change", function () {
      var slug = jump.value;
      if (!slug || slug === reader.dataset.book) return;
      var url = root + "read/" + encodeURIComponent(slug) + ".html";
      var num = current && (current.id.match(/(\d+)$/) || [])[1];
      if (!num) { location.href = url; return; }
      fetch(root + "data/books.json").then(function (r) { return r.json(); }).then(function (list) {
        for (var i = 0; i < list.length; i++) {
          if (list[i].slug === slug && list[i].chapters && list[i].chapters["c" + num]) { url += "#c" + num; break; }
        }
        location.href = url;
      }).catch(function () { location.href = url; });
    });
  }

  // ---------------------------------------------------------------- bookmarks
  // Up to ten colours of bookmark on verses (or, where a book has no verse
  // numbers, on chapters). Kept on this device in localStorage; the pages
  // themselves need no JavaScript.
  var marks = load(KEY_MARKS, []);
  if (!Array.isArray(marks)) marks = [];
  marks = marks.filter(function (m) { return m && m.k && m.slug && typeof m.c === "number"; });

  function findMark(k) {
    for (var i = 0; i < marks.length; i++) if (marks[i].k === k) return marks[i];
    return null;
  }
  function verseAt() {
    if (!reader) return null;
    var probe = innerHeight * 0.3;
    var scope = current ? $$("sup.v", current) : $$("sup.v", $("#text"));
    var best = null;
    for (var i = 0; i < scope.length; i++) {
      if (scope[i].getBoundingClientRect().top - probe <= 0) best = scope[i]; else break;
    }
    return best;
  }
  function markTarget() {
    if (!reader) return null;
    var slug = reader.dataset.book, title = reader.dataset.title;
    var sup = verseAt();
    if (sup && sup.id) {
      var sec = sup.closest("section[id]");
      var chNum = "";
      if (sec) {
        var n = $(".ch-num", sec);
        chNum = n ? n.textContent.trim() : ((sec.id.match(/(\d+)$/) || [])[1] || "");
      }
      var vNum = sup.textContent.trim();
      // The verse's own text runs from its number up to the next verse number.
      var text = "", node = sup.nextSibling;
      while (node && !(node.nodeType === 1 && node.classList && node.classList.contains("v"))) {
        text += node.textContent;
        node = node.nextSibling;
      }
      text = text.trim().replace(/\s+/g, " ");
      if (text.length > 160) text = text.slice(0, 160) + "…";
      return { slug: slug, title: title, ch: sec ? sec.id : "", v: sup.id,
               ref: title + (chNum ? " " + chNum + ":" : "") + vNum, text: text, k: slug + "|" + sup.id };
    }
    var lab = current ? chapterLabel(current) : "";
    return { slug: slug, title: title, ch: current ? current.id : "", v: "",
             ref: title + (lab ? " · " + lab : ""), text: "", k: slug + "|" + (current ? current.id : "") };
  }
  var popTarget = null;
  function refreshMarkPop() {
    if (!markpopEl) return;
    popTarget = markTarget();
    var refEl = $("#markpop-ref"), stateEl = $("#markpop-state");
    $$(".mk-dot", markpopEl).forEach(function (d) { d.classList.remove("on"); });
    if (!refEl) return;
    if (!popTarget) {
      refEl.innerHTML = "<b>Nowhere to bookmark</b>";
      if (stateEl) stateEl.hidden = true;
      return;
    }
    var ex = findMark(popTarget.k);
    refEl.innerHTML = "<b>" + esc(popTarget.ref) + "</b>" +
      (popTarget.text ? '<span class="mark-snip">' + esc(popTarget.text) + "</span>" : "");
    if (ex) {
      var dot = $(".mk-dot.c" + ex.c, markpopEl); if (dot) dot.classList.add("on");
      if (stateEl) {
        stateEl.hidden = false;
        stateEl.textContent = "Bookmarked in " + colorName(ex.c) + ". Pick another colour to change it, or the same one to remove it.";
      }
    } else if (stateEl) stateEl.hidden = true;
  }
  function toggleMarkPop(btn) {
    if (!markpopEl) return;
    if (!markpopEl.hidden) { closeMarkPop(); return; }
    if (pop && !pop.hidden) {
      pop.hidden = true; var sb = $("[data-action=settings]"); if (sb) sb.setAttribute("aria-expanded", "false");
    }
    refreshMarkPop();
    markpopEl.hidden = false;
    if (btn) btn.setAttribute("aria-expanded", "true");
    var f = $(".mk-dot.on", markpopEl) || $(".mk-dot", markpopEl); if (f) f.focus();
  }
  function setMark(m) {
    var ex = findMark(m.k);
    if (ex) { ex.c = m.c; ex.t = Date.now(); if (m.text) ex.text = m.text; }
    else marks.push({ k: m.k, slug: m.slug, title: m.title, ch: m.ch, v: m.v, ref: m.ref, text: m.text, c: m.c, t: Date.now() });
    save(KEY_MARKS, marks);
  }
  function removeMark(k) {
    marks = marks.filter(function (m) { return m.k !== k; });
    save(KEY_MARKS, marks);
  }
  function updateBadge() {
    var b = $("#mark-badge");
    if (b) { b.hidden = !marks.length; b.textContent = marks.length > 9 ? "9+" : String(marks.length); }
    var c = $("#markpop-count"); if (c) c.textContent = marks.length ? "(" + marks.length + ")" : "";
  }
  function paintMarks() {
    if (!reader) return;
    $$(".text sup.v.marked").forEach(function (el) {
      el.classList.remove("marked");
      for (var i = 0; i < MK_NAMES.length; i++) el.classList.remove("c" + i);
    });
    var slug = reader.dataset.book;
    marks.forEach(function (m) {
      if (m.slug !== slug || !m.v) return;
      var el = document.getElementById(m.v);
      if (el && el.classList && el.classList.contains("v")) el.classList.add("marked", "c" + m.c);
    });
  }
  function renderMarks() {
    var listEl = $("#marks-list"), emptyEl = $("#marks-empty");
    if (!listEl) return;
    if (emptyEl) emptyEl.hidden = marks.length > 0;
    var sorted = marks.slice().sort(function (a, b) { return (b.t || 0) - (a.t || 0); });
    listEl.innerHTML = sorted.map(function (m) {
      var href = root + "read/" + encodeURIComponent(m.slug) + ".html#" + encodeURIComponent(m.v || m.ch || "");
      return '<div class="mark-row" data-k="' + esc(m.k) + '">' +
        '<button type="button" class="mk-dot row-dot c' + m.c + '" data-act="recolor" title="' + colorName(m.c) + '" aria-label="Bookmark colour ' + colorName(m.c) + '. Activate to change it." ></button>' +
        '<div class="mark-main"><a class="mark-ref" href="' + href + '">' + esc(m.ref) + "</a>" +
        (m.text ? '<span class="mark-snip">' + esc(m.text) + "</span>" : "") + "</div>" +
        '<button type="button" class="mark-del" data-act="del" aria-label="Remove the bookmark for ' + esc(m.ref) + '">×</button></div>';
    }).join("");
    updateBadge();
  }

  if (reader) {
    renderMarks(); paintMarks();
    var listEl = $("#marks-list");
    if (listEl) listEl.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-act]");
      if (!btn) return;
      var row = btn.closest(".mark-row"); if (!row) return;
      var m = findMark(row.getAttribute("data-k")); if (!m) return;
      if (btn.getAttribute("data-act") === "del") {
        removeMark(m.k);
        toast("Bookmark removed");
      } else if (btn.getAttribute("data-act") === "recolor") {
        m.c = (m.c + 1) % MK_NAMES.length; m.t = Date.now();
        save(KEY_MARKS, marks);
        toast("Colour: " + colorName(m.c));
      } else return;
      renderMarks(); paintMarks();
      if (markpopEl && !markpopEl.hidden) refreshMarkPop();
    });
    if (markpopEl) markpopEl.addEventListener("click", function (e) {
      var d = e.target.closest(".mk-dot");
      if (!d || !popTarget) return;
      var c = parseInt(d.getAttribute("data-c"), 10);
      var ex = findMark(popTarget.k);
      if (ex && ex.c === c) {
        removeMark(popTarget.k);
        toast("Bookmark removed");
      } else {
        setMark({ k: popTarget.k, slug: popTarget.slug, title: popTarget.title, ch: popTarget.ch, v: popTarget.v,
                  ref: popTarget.ref, text: popTarget.text, c: c });
        toast("Bookmarked " + popTarget.ref + " in " + colorName(c));
      }
      renderMarks(); paintMarks(); refreshMarkPop();
    });
  }

  // ---------------------------------------------------------------- home
  var cont = $("#continue");
  if (cont) {
    var last = load(KEY_LAST, null);
    if (last && last.book) {
      cont.innerHTML = '<div><span>Continue reading</span><a href="read/' + encodeURIComponent(last.book) + ".html#" +
        encodeURIComponent(last.id) + '"></a></div>';
      $("a", cont).textContent = last.title + (last.label ? " · " + last.label : "") + " →";
      cont.hidden = false;
    }
  }
  var filter = $("#book-filter");
  if (filter) {
    filter.addEventListener("input", function () {
      var q = filter.value.trim().toLowerCase(), any = false;
      $$(".lib-sec").forEach(function (sec) {
        var secAny = false;
        $$(".tiles", sec).forEach(function (grid) {
          var gridAny = false;
          $$(".tile", grid).forEach(function (t) {
            var ok = !q || t.dataset.name.indexOf(q) >= 0; t.hidden = !ok; if (ok) gridAny = true;
          });
          grid.hidden = !gridAny;
          var sub = grid.previousElementSibling;
          if (sub && sub.classList.contains("lib-sub")) sub.hidden = !gridAny;
          if (gridAny) secAny = true;
        });
        sec.hidden = !secAny; if (secAny) any = true;
      });
      $("#lib-empty").hidden = any;
    });
  }


  // ---------------------------------------------------------------- verse previews
  // Hovering or focusing a scripture reference shows the verse text.
  var tip = null, tipFor = null, cache = {};
  function verseText(slug, id) {
    var p = cache[slug] || (cache[slug] = fetch(root + "data/text/" + slug + ".json").then(function (r) { return r.json(); }));
    return p.then(function (rows) {
      for (var i = 0; i < rows.length; i++) if (rows[i][0] === id) return rows[i];
      return null;
    });
  }
  function showTip(a) {
    var m = /read\/([^\/]+)\.html#(.+)$/.exec(a.getAttribute("href") || "");
    if (!m || m[2].indexOf("v") < 0) return;
    tipFor = a;
    verseText(m[1], m[2]).then(function (row) {
      if (tipFor !== a || !row) return;
      if (!tip) { tip = document.createElement("div"); tip.className = "vtip"; tip.setAttribute("role", "tooltip"); document.body.appendChild(tip); }
      tip.textContent = "";
      var b = document.createElement("b"); b.textContent = a.textContent; tip.appendChild(b);
      tip.appendChild(document.createTextNode(row[2].length > 320 ? row[2].slice(0, 320) + "…" : row[2]));
      var r = a.getBoundingClientRect();
      tip.hidden = false;
      var w = tip.offsetWidth, h = tip.offsetHeight;
      var left = Math.max(8, Math.min(innerWidth - w - 8, r.left + r.width / 2 - w / 2));
      var top = r.top - h - 8 < 8 ? r.bottom + 8 : r.top - h - 8;
      tip.style.left = left + "px"; tip.style.top = (top + scrollY) + "px";
    }).catch(function () {});
  }
  function hideTip() { tipFor = null; if (tip) tip.hidden = true; }
  document.addEventListener("mouseover", function (e) { var a = e.target.closest("a.ref, .prose a[href*='read/']"); if (a && a !== tipFor) showTip(a); else if (!a && tipFor) hideTip(); });
  document.addEventListener("focusin", function (e) { var a = e.target.closest("a.ref, .prose a[href*='read/']"); if (a) showTip(a); else hideTip(); });
  document.addEventListener("scroll", hideTip, { passive: true });

  // ---------------------------------------------------------------- search
  var form = $("#search-form");
  if (form) initSearch();

  function initSearch() {
    var input = $("#q"), scope = $("#scope"), status = $("#search-status"), out = $("#search-results");
    var books = null, texts = {}, loading = null, run = 0;
    function getBooks() {
      if (books) return Promise.resolve(books);
      return fetch("data/books.json").then(function (r) { return r.json(); }).then(function (b) { books = b; return b; });
    }
    function loadAll(list) {
      if (loading) return loading;
      var queue = list.slice(), done = 0;
      loading = new Promise(function (resolve) {
        function next() {
          var b = queue.shift();
          if (!b) { if (done === list.length) resolve(); return; }
          fetch("data/text/" + b.slug + ".json").then(function (r) { return r.json(); }).then(function (t) {
            texts[b.slug] = t; done++;
            status.textContent = "Loading the text… " + Math.round(done / list.length * 100) + "%";
            if (done === list.length) resolve(); else next();
          }, function () { done++; next(); });
        }
        for (var i = 0; i < 6; i++) next();
      });
      return loading;
    }
    function escapeHtml(s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
    function norm(s) { return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }
    function parse(q) {
      var phrases = [], m, re = /"([^"]+)"/g;
      while ((m = re.exec(q))) phrases.push(norm(m[1]));
      var rest = q.replace(re, " ").split(/\s+/).map(norm).filter(function (w) { return w.length > 1; });
      return phrases.concat(rest);
    }
    function snippet(text, terms) {
      var low = norm(text), first = -1;
      terms.forEach(function (t) { var i = low.indexOf(t); if (i >= 0 && (first < 0 || i < first)) first = i; });
      var start = Math.max(0, first - 90), end = Math.min(text.length, start + 260);
      var s = (start > 0 ? "…" : "") + text.slice(start, end) + (end < text.length ? "…" : "");
      var h = escapeHtml(s);
      terms.forEach(function (t) {
        if (t.length < 2) return;
        var rx = new RegExp("(" + t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "gi");
        h = h.replace(rx, "<mark>$1</mark>");
      });
      return h;
    }
    function search() {
      var q = input.value.trim(), my = ++run;
      var params = new URLSearchParams(location.search);
      if (q) params.set("q", q); else params.delete("q");
      history.replaceState(null, "", location.pathname + (params.toString() ? "?" + params : ""));
      if (q.replace(/"/g, "").length < 3) { out.innerHTML = ""; status.textContent = "Type at least three letters. Search runs in your browser."; return; }
      var terms = parse(q);
      getBooks().then(function (list) {
        var sel = scope.value;
        var pool = list.filter(function (b) { return sel === "all" || b.section === sel; });
        return loadAll(list).then(function () { return pool; });
      }).then(function (pool) {
        if (my !== run) return;
        var html = [], total = 0, LIMIT = 400, shown = 0;
        pool.forEach(function (b) {
          var rows = texts[b.slug] || [], hits = [];
          for (var i = 0; i < rows.length; i++) {
            var low = norm(rows[i][2]);
            if (terms.every(function (t) { return low.indexOf(t) >= 0; })) hits.push(rows[i]);
          }
          if (!hits.length) return;
          total += hits.length;
          if (shown >= LIMIT) return;
          html.push('<h2 class="sr-book">' + escapeHtml(b.name) + " <span>" + hits.length + (hits.length === 1 ? " result" : " results") + "</span></h2>");
          hits.slice(0, Math.max(5, Math.min(60, LIMIT - shown))).forEach(function (h) {
            shown++;
            var label = h[1] ? "<b>" + escapeHtml(h[1]) + "</b>" : "";
            html.push('<a class="sr-hit" href="read/' + b.slug + ".html?hl=" + encodeURIComponent(terms.join(" ")) + "#" + h[0] + '">' + label + snippet(h[2], terms) + "</a>");
          });
          if (hits.length > 60) html.push('<p class="sr-more">' + (hits.length - 60) + " more in " + escapeHtml(b.name) + ". Add words to narrow the search.</p>");
        });
        out.innerHTML = html.join("");
        status.textContent = total ? total.toLocaleString() + (total === 1 ? " passage" : " passages") + " found." : "No passages found. Try fewer or different words.";
      });
    }
    var tmr;
    input.addEventListener("input", function () { clearTimeout(tmr); tmr = setTimeout(search, 220); });
    scope.addEventListener("change", search);
    var initial = new URLSearchParams(location.search).get("q");
    if (initial) { input.value = initial; search(); }
  }
})();
