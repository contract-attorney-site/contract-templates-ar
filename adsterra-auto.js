/* Adsterra banners — template-level loader.
   Include ONCE in the shared <head> partial of the site. Every page and every
   new language path gets the ads automatically; nothing to add per page.
   Banners only: 728x90 (top of content), 300x250 (mid content), 320x50 (above footer).
   Safe to include on pages that should not carry ads: it exits unless the page
   has a <body> and at least one <main>/.content element. */
(function () {
  if (window.__adsterraLoaded) return;
  window.__adsterraLoaded = true;

  var ZONES = {
    "arabiccontracts.com":          { top: "c99a212313848e0f01f04359f3098c60", mid: "305d789d46382ab3a92ec44cad3b49c7", foot: "cfa94c2efe5d62d17c16b58a83c382a6" },
    "en.arabiccontracts.com":       { top: "5201539f0fca853be6ea7b7c861737c9", mid: "83e57ae2fe9e026693c67dbef10a6c67", foot: "91ccfacb86a07d1cec19dd6ed7909053" },
    "articles.arabiccontracts.com": { top: "b639f5c7a700f998bf0cff548fbc6a79", mid: "4ca1443b981ec6d9164446962dc410c9", foot: "c63001fa4aecde0b86c29c7f35ba5f45" },
    "guides.arabiccontracts.com":   { top: "3cedbf9e3462e407a39342862f7e498d", mid: "d8b24f6533186bd497c4bcc15f4473ee", foot: "3a5767b1fb241047738bb552dadb86b6" }
  };

  var host = location.hostname.replace(/^www\./, "");
  var keys = ZONES[host];
  if (!keys) return;

  /* /en/ pages: ads off. Owner order 2026-12-14: a content-farm creative
     (Chrome logo + fake earnings) was serving on the English store. The
     reserved placeholder is collapsed so the page keeps no empty gap. */
  function hideSlots() {
    var els = document.querySelectorAll('[data-adsterra], .adsterra-slot');
    for (var i = 0; i < els.length; i++) { els[i].style.display = 'none'; }
  }
  var p = location.pathname;
  if (p === '/en' || p.indexOf('/en/') === 0) {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', hideSlots);
    } else { hideSlots(); }
    return;
  }

  var SIZES = {
    top:  { w: 728, h: 90 },
    mid:  { w: 300, h: 250 },
    foot: { w: 320, h: 50 }
  };

  function slot(name) {
    var d = document.createElement("div");
    d.className = "adsterra-slot adsterra-" + name;
    d.setAttribute("data-adsterra", name);
    var s = SIZES[name];
    d.style.cssText = "margin:16px auto;text-align:center;max-width:" + s.w + "px;min-height:" + s.h + "px;overflow:hidden";
    return d;
  }

  function fill(el, key) {
    var s = SIZES[el.getAttribute("data-adsterra")];
    window.atOptions = { key: key, format: "iframe", height: s.h, width: s.w, params: {} };
    var sc = document.createElement("script");
    sc.type = "text/javascript";
    sc.src = "https://bauval.org/22/" + key;
    el.appendChild(sc);
  }

  function mount() {
    var main = document.querySelector("main, .content, #content, article");
    if (!main) return;
    /* Site rule (owner): one visible unit per width, placed under the breadcrumb
       (before the content). Adsterra fills only one key per page load, so only the
       unit the current width can show is built: 320x50 on phones, 300x250 above.
       The page carries a static placeholder (data-adsterra="auto"): the space is
       reserved in the HTML before this script runs, which is what keeps CLS down. */
    var phone = window.innerWidth <= 820;
    var name = phone ? "foot" : "mid";
    var el = document.querySelector('[data-adsterra="auto"]') ||
             document.querySelector('[data-adsterra="mid"], [data-adsterra="foot"]');
    if (el) {
      el.setAttribute("data-adsterra", name);
      el.className = "adsterra-slot adsterra-auto adsterra-" + name;
    } else {
      el = slot(name);
      var crumb = document.querySelector(".crumbs");
      if (crumb && crumb.parentNode) crumb.parentNode.insertBefore(el, crumb.nextSibling);
      else if (main.children.length > 1) main.insertBefore(el, main.children[1]);
      else main.insertBefore(el, main.firstChild);
    }
    fill(el, keys[name]);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
