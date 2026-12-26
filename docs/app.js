/* pyink-react docs — SPA shell: tree, routing, panel rendering.
   Pure vanilla JS, no dependencies, works from file:// and GitHub Pages. */
(function () {
  "use strict";

  var DATA = window.PYINK_DOCS;          // from content.js
  var byId = {};
  DATA.entries.forEach(function (e) { byId[e.id] = e; });

  var KIND_LABEL = {
    component: "component", hook: "hook", widget: "widget",
    overlay: "overlay", entry: "entry point", page: ""
  };

  // ---- tiny Python syntax highlighter (token-level, escaped) ---------------
  var PY_KW = /\b(def|class|return|if|elif|else|for|while|in|not|and|or|import|from|as|with|lambda|None|True|False|yield|try|except|finally|raise|pass|break|continue|global|nonlocal|assert|del|is)\b/;
  function esc(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
  function highlight(src) {
    var out = "";
    var lines = src.split("\n");
    for (var li = 0; li < lines.length; li++) {
      var line = lines[li];
      var i = 0, n = line.length;
      while (i < n) {
        var ch = line[i];
        // comment to EOL
        if (ch === "#") { out += '<span class="tok-com">' + esc(line.slice(i)) + "</span>"; break; }
        // strings
        if (ch === '"' || ch === "'") {
          var q = ch, j = i + 1, triple = (line.slice(i, i + 3) === q + q + q);
          if (triple) { j = i + 3; while (j < n && line.slice(j, j + 3) !== q + q + q) j++; j = Math.min(n, j + 3); }
          else { while (j < n && line[j] !== q) { if (line[j] === "\\") j++; j++; } j = Math.min(n, j + 1); }
          out += '<span class="tok-str">' + esc(line.slice(i, j)) + "</span>"; i = j; continue;
        }
        // decorator
        if (ch === "@" && (i === 0 || /\s/.test(line[i - 1]))) {
          var k = i + 1; while (k < n && /[\w.]/.test(line[k])) k++;
          out += '<span class="tok-dec">' + esc(line.slice(i, k)) + "</span>"; i = k; continue;
        }
        // word
        if (/[A-Za-z_]/.test(ch)) {
          var w = i; while (i < n && /[A-Za-z0-9_]/.test(line[i])) i++;
          var word = line.slice(w, i);
          var after = line[i];
          if (PY_KW.test(word)) out += '<span class="tok-kw">' + esc(word) + "</span>";
          else if (after === "(") out += '<span class="tok-fn">' + esc(word) + "</span>";
          else out += esc(word);
          continue;
        }
        // number
        if (/[0-9]/.test(ch)) {
          var d = i; while (i < n && /[0-9.]/.test(line[i])) i++;
          out += '<span class="tok-num">' + esc(line.slice(d, i)) + "</span>"; continue;
        }
        out += esc(ch); i++;
      }
      if (li < lines.length - 1) out += "\n";
    }
    return out;
  }

  // ---- builders ------------------------------------------------------------
  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  function codeBlock(src) {
    var wrap = el("div", "code-wrap");
    var pre = el("pre");
    pre.innerHTML = highlight(src);
    var btn = el("button", "copy-btn", "copy");
    btn.addEventListener("click", function () {
      navigator.clipboard && navigator.clipboard.writeText(src);
      btn.textContent = "copied ✓"; btn.classList.add("copied");
      setTimeout(function () { btn.textContent = "copy"; btn.classList.remove("copied"); }, 1400);
    });
    wrap.appendChild(btn); wrap.appendChild(pre);
    return wrap;
  }

  function propsTable(rows) {
    var t = el("table", "props");
    t.innerHTML = "<thead><tr><th>name</th><th>type</th><th>default</th><th>description</th></tr></thead>";
    var tb = el("tbody");
    rows.forEach(function (r) {
      var tr = el("tr");
      tr.innerHTML =
        '<td class="name">' + esc(r.name) + "</td>" +
        '<td class="type">' + esc(r.type || "") + "</td>" +
        '<td class="def">' + esc(r.def == null ? "—" : r.def) + "</td>" +
        '<td class="desc">' + (r.desc || "") + "</td>";
      tb.appendChild(tr);
    });
    t.appendChild(tb);
    return t;
  }

  function section(title, node) {
    var s = el("div", "entry-section");
    s.appendChild(el("h2", null, title));
    s.appendChild(node);
    return s;
  }

  // ---- panel render --------------------------------------------------------
  function renderOverview() {
    var p = document.getElementById("panel");
    p.innerHTML = "";
    var ov = DATA.overview;
    var hero = el("div", "hero");
    hero.innerHTML =
      "<h1>" + esc(ov.title) + "</h1>" +
      '<div class="tagline">' + esc(ov.tagline) + "</div>";
    p.appendChild(hero);

    ov.blocks.forEach(function (b) {
      if (b.type === "p") p.appendChild(el("div", "entry-desc", "<p>" + b.html + "</p>"));
      else if (b.type === "h2") { var h = el("div", "entry-section"); h.appendChild(el("h2", null, esc(b.text))); p.appendChild(h); }
      else if (b.type === "callout") p.appendChild(el("div", "callout", b.html));
      else if (b.type === "code") p.appendChild(codeBlock(b.src));
      else if (b.type === "pills") {
        var row = el("div", "pill-row");
        b.items.forEach(function (x) { row.appendChild(el("span", "pill", esc(x))); });
        p.appendChild(row);
      } else if (b.type === "cards") {
        var grid = el("div", "cards");
        b.items.forEach(function (c) {
          var a = el("a", "card");
          a.href = "#" + c.id;
          a.innerHTML = '<div class="card-t">' + esc(c.t) + '</div><div class="card-d">' + esc(c.d) + "</div>";
          grid.appendChild(a);
        });
        p.appendChild(grid);
      }
    });
    document.title = "pyink-react — docs";
    p.scrollTop = 0; p.focus();
  }

  function renderEntry(e) {
    var p = document.getElementById("panel");
    p.innerHTML = "";

    p.appendChild(el("span", "entry-kind kind-" + e.kind, KIND_LABEL[e.kind] || e.kind));
    p.appendChild(el("h1", "entry-name", esc(e.name)));
    if (e.summary) p.appendChild(el("p", "entry-summary", esc(e.summary)));
    if (e.sig) p.appendChild(el("div", "entry-sig", esc(e.sig)));

    if (e.desc) p.appendChild(section("Description", el("div", "entry-desc", e.desc)));
    if (e.props && e.props.length) p.appendChild(section(e.propsTitle || "Inputs / Props", propsTable(e.props)));
    if (e.outputs && e.outputs.length) p.appendChild(section("Outputs", propsTable(e.outputs)));
    if (e.notes) p.appendChild(section("Notes", el("div", "entry-desc", e.notes)));
    if (e.example) p.appendChild(section("Sample code", codeBlock(e.example)));

    // prev / next within the flat order
    var order = DATA.order;
    var idx = order.indexOf(e.id);
    var fn = el("div", "footer-nav");
    if (idx > 0) { var a = el("a", null, "← " + byId[order[idx - 1]].name); a.href = "#" + order[idx - 1]; fn.appendChild(a); }
    else fn.appendChild(el("span"));
    if (idx < order.length - 1) { var b = el("a", null, byId[order[idx + 1]].name + " →"); b.href = "#" + order[idx + 1]; fn.appendChild(b); }
    p.appendChild(fn);

    document.title = e.name + " — pyink-react";
    p.scrollTop = 0; p.focus();
  }

  // ---- tree ----------------------------------------------------------------
  function buildTree() {
    var tree = document.getElementById("tree");
    tree.innerHTML = "";
    DATA.groups.forEach(function (g) {
      var grp = el("div", "tree-group");
      grp.dataset.group = g.title;
      var head = el("div", "tree-group-head");
      head.innerHTML = '<span class="caret">▾</span>' + esc(g.title) +
        '<span class="tree-group-count">' + g.items.length + "</span>";
      head.addEventListener("click", function () { grp.classList.toggle("collapsed"); });
      grp.appendChild(head);
      var items = el("div", "tree-items");
      g.items.forEach(function (id) {
        var e = byId[id];
        var a = el("a", "tree-item");
        a.href = "#" + id;
        a.dataset.id = id;
        a.innerHTML = esc(e.name);
        items.appendChild(a);
      });
      grp.appendChild(items);
      tree.appendChild(grp);
    });
  }

  function setActive(id) {
    var items = document.querySelectorAll(".tree-item");
    items.forEach(function (a) {
      var on = a.dataset.id === id;
      a.classList.toggle("active", on);
      if (on) {
        var grp = a.closest(".tree-group");
        if (grp) grp.classList.remove("collapsed");
        a.scrollIntoView({ block: "nearest" });
      }
    });
  }

  // ---- search filter -------------------------------------------------------
  function applyFilter(q) {
    q = (q || "").trim().toLowerCase();
    document.querySelectorAll(".tree-group").forEach(function (grp) {
      var any = false;
      grp.querySelectorAll(".tree-item").forEach(function (a) {
        var e = byId[a.dataset.id];
        var hay = (e.name + " " + (e.summary || "")).toLowerCase();
        var match = !q || hay.indexOf(q) !== -1;
        a.classList.toggle("hidden", !match);
        if (match) any = true;
      });
      grp.classList.toggle("search-empty", q && !any);
      if (q) grp.classList.remove("collapsed");
    });
  }

  // ---- routing -------------------------------------------------------------
  function route() {
    var id = (location.hash || "#overview").slice(1);
    if (id === "overview" || !byId[id]) {
      if (id !== "overview" && !byId[id]) { location.replace("#overview"); return; }
      renderOverview(); setActive("overview");
    } else {
      renderEntry(byId[id]); setActive(id);
    }
    closeMobileMenu();
  }

  function closeMobileMenu() { document.getElementById("sidebar").classList.remove("open"); }

  // ---- init ----------------------------------------------------------------
  document.getElementById("brand-ver").textContent = "v" + DATA.version;
  buildTree();
  window.addEventListener("hashchange", route);
  document.getElementById("menu-toggle").addEventListener("click", function () {
    document.getElementById("sidebar").classList.toggle("open");
  });
  var search = document.getElementById("search");
  search.addEventListener("input", function () { applyFilter(search.value); });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "/" && document.activeElement !== search) { ev.preventDefault(); search.focus(); }
    if (ev.key === "Escape" && document.activeElement === search) { search.value = ""; applyFilter(""); search.blur(); }
  });
  route();
})();
