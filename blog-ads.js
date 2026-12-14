/* Blog network ad loader — one file for every blog.
   Owner rule (2026-12-14): use the two ad slots already in each template
   ([data-ad-size="728x90"] and [data-ad-size="300x250"]) before adding anything
   new. Keys are filled by the ads agent; an empty key leaves the reserved space
   empty and shows nothing. Extra slots stay off until EXTRA is switched on. */
(function () {
  var EXTRA = false; /* turn on only after the owner approves the 6-slot layout */

  var SIZE = {
    top:    { w: 728, h: 90  },
    inpost: { w: 300, h: 250 },
    side1:  { w: 300, h: 600 },
    side2:  { w: 300, h: 250 },
    footer: { w: 728, h: 90  },
    sticky: { w: 320, h: 50  }
  };

  /* hostname -> keys. Fill from the Adsterra panel; "" reserves only. */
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

  function fill(el, key, name) {
    if (!key) return;
    var s = SIZE[name];
    window.atOptions = { key: key, format: "iframe", height: s.h, width: s.w, params: {} };
    var sc = document.createElement("script");
    sc.type = "text/javascript";
    sc.src = "https://bauval.org/22/" + key;
    el.appendChild(sc);
  }

  /* the two slots already in every template */
  function fillExisting() {
    var els = document.querySelectorAll("[data-ad-size]");
    for (var i = 0; i < els.length; i++) {
      var size = els[i].getAttribute("data-ad-size");
      var name = size === "728x90" ? "top" : (size === "300x250" ? "inpost" : null);
      if (!name) continue;
      fill(els[i], cfg[name], name);
    }
  }

  /* optional extra slots, off until EXTRA is switched on */
  function reserve(name) {
    var s = SIZE[name];
    var d = document.createElement("div");
    d.className = "adslot adslot-" + name;
    d.setAttribute("data-adslot", name);
    d.style.cssText = "margin:16px auto;text-align:center;max-width:" + s.w + "px;min-height:" + s.h + "px;overflow:hidden";
    return d;
  }

  function addExtra() {
    var first = document.querySelector(".post-outer, .post, article");
    var sidebar = document.querySelector(".sidebar .widget, #sidebar .widget, .sidebar");
    var footer = document.querySelector("footer, .footer, #footer");
    function place(name, before) {
      if (!before || !before.parentNode) return;
      var el = reserve(name);
      before.parentNode.insertBefore(el, before);
      fill(el, cfg[name], name);
    }
    if (first) {
      if (!document.querySelector('[data-ad-size="728x90"]')) place("top", first);
      place("inpost", first.nextSibling || null);
    }
    if (sidebar && sidebar.parentNode) {
      var s1 = reserve("side1"), s2 = reserve("side2");
      sidebar.parentNode.appendChild(s1);
      sidebar.parentNode.appendChild(s2);
      fill(s1, cfg.side1, "side1");
      fill(s2, cfg.side2, "side2");
    }
    if (footer) place("footer", footer);
    if (window.innerWidth <= 820) {
      var st = reserve("sticky");
      st.style.cssText += ";position:fixed;left:0;right:0;bottom:0;z-index:9990;background:#fff";
      document.body.appendChild(st);
      fill(st, cfg.sticky, "sticky");
    }
  }

  function mount() {
    fillExisting();
    if (EXTRA) addExtra();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
