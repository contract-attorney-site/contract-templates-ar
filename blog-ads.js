/* Unified blog ad slots — one loader for every blog in the network.
   Owner rule (2026-12-14): the same 6 slots on every blog, fixed sizes,
   space reserved so the layout never jumps. Keys are filled by the ads agent;
   an empty key keeps the reserved space and shows nothing. */
(function () {
  var SIZE = {
    top:    { w: 728, h: 90  },
    inpost: { w: 300, h: 250 },
    side1:  { w: 300, h: 600 },
    side2:  { w: 300, h: 250 },
    footer: { w: 728, h: 90  },
    sticky: { w: 320, h: 50  }
  };

  /* hostname -> six keys. Fill from the Adsterra panel; leave "" to reserve only. */
  var NETWORK = {
    "mobile-accessories-egypt.blogspot.com": { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "pawswhiskersguide-ar.blogspot.com":     { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "baby-essentials-egypt.blogspot.com":    { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "anaqat-alrajul.blogspot.com":           { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "otor-w-tajmil.blogspot.com":            { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "ahazat-albayt-eg.blogspot.com":         { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "mawqieka.blogspot.com":                 { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "furryfamilyguide.blogspot.com":         { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "contract-attorney1.blogspot.com":       { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "wardpetaljournal-de.blogspot.com":      { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "wardpetaljournal-es.blogspot.com":      { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "articles.arabiccontracts.com":          { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" },
    "guides.arabiccontracts.com":            { top: "", inpost: "", side1: "", side2: "", footer: "", sticky: "" }
  };

  var cfg = NETWORK[(location.hostname || "").replace(/^www\./, "")];
  if (!cfg) return;

  function phone() { return window.innerWidth <= 820; }

  function reserve(name) {
    var s = SIZE[name];
    var small = phone() && (name === "top" || name === "footer");
    var w = small ? 320 : s.w;
    var h = small ? 50 : s.h;
    var d = document.createElement("div");
    d.className = "adslot adslot-" + name;
    d.setAttribute("data-adslot", name);
    d.style.cssText = "margin:16px auto;text-align:center;max-width:" + w + "px;min-height:" + h + "px;overflow:hidden";
    return d;
  }

  function fill(el, key) {
    if (!key) return;
    var s = SIZE[el.getAttribute("data-adslot")];
    window.atOptions = { key: key, format: "iframe", height: s.h, width: s.w, params: {} };
    var sc = document.createElement("script");
    sc.type = "text/javascript";
    sc.src = "https://bauval.org/22/" + key;
    el.appendChild(sc);
  }

  function add(name, before) {
    if (!before || !before.parentNode) return null;
    var el = reserve(name);
    before.parentNode.insertBefore(el, before);
    fill(el, cfg[name]);
    return el;
  }

  function mount() {
    var first = document.querySelector(".post-outer, .post, article");
    var sidebar = document.querySelector(".sidebar .widget, #sidebar .widget, .sidebar");
    var footer = document.querySelector("footer, .footer, #footer");

    if (first) {
      add("top", first);
      add("inpost", first.nextSibling || null);
    }
    if (sidebar && sidebar.parentNode) {
      var s1 = reserve("side1"), s2 = reserve("side2");
      sidebar.parentNode.appendChild(s1);
      sidebar.parentNode.appendChild(s2);
      fill(s1, cfg.side1);
      fill(s2, cfg.side2);
    }
    if (footer) add("footer", footer);
    if (phone()) {
      var st = reserve("sticky");
      st.style.cssText += ";position:fixed;left:0;right:0;bottom:0;z-index:9990;background:#fff";
      document.body.appendChild(st);
      fill(st, cfg.sticky);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
