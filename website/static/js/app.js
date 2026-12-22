/* Language switcher + WhatsApp links.
 *
 * Five choices: ar, fr, en, ar-en, ar-fr.
 * English text is written directly in index.html.
 * French and Arabic translations live in i18n.js.
 */
(function () {
  "use strict";

  // Edit these 3 lines to change the contact.
  var CONFIG = {
    whatsapp: "212711996693",
    whatsappDisplay: "+212 7 11996693",
    prefilled: "Canada",
  };

  var LANGUAGES = [
    { id: "ar", label: "العربية", title: "Canada CV Maroc — سيرة ذاتية كندية ATS + إرسال إلى 200+ شركة" },
    { id: "fr", label: "Français", title: "Canada CV Maroc — CV canadien ATS + envoi à 200+ entreprises" },
    { id: "en", label: "English", title: "Canada CV Maroc — Canadian ATS CV + sending to 200+ companies" },
    { id: "ar-en", label: "العربية + English", title: "Canada CV Maroc — سيرة ذاتية كندية ATS / Canadian ATS CV" },
    { id: "ar-fr", label: "العربية + Français", title: "Canada CV Maroc — سيرة ذاتية كندية ATS / CV canadien ATS" },
  ];

  var STORAGE_KEY = "ccm-lang";
  var html = document.documentElement;

  function dict(lang) {
    return (window.I18N && window.I18N[lang]) || {};
  }

  function translate(key, lang, fallback) {
    if (lang === "en") return fallback;
    var value = dict(lang)[key];
    return value === undefined ? fallback : value;
  }

  function applyLanguage(id) {
    var conf = LANGUAGES.filter(function (l) { return l.id === id; })[0] || LANGUAGES[2];
    var parts = conf.id.split("-");
    var primary = parts[0];

    html.dataset.lang = conf.id;
    html.lang = primary;
    html.dir = parts.length === 1 && primary === "ar" ? "rtl" : "ltr";
    document.title = conf.title;

    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var key = el.dataset.i18n;
      if (el.dataset.en === undefined) el.dataset.en = el.innerHTML.trim();

      if (parts.length === 1) {
        el.classList.remove("is-duo");
        el.innerHTML = translate(key, primary, el.dataset.en);
        return;
      }

      el.classList.add("is-duo");
      el.innerHTML = parts
        .map(function (lang) {
          var dir = lang === "ar" ? "rtl" : "ltr";
          var text = translate(key, lang, el.dataset.en);
          return '<span class="duo-part" lang="' + lang + '" dir="' + dir + '">' + text + "</span>";
        })
        .join("");
    });

    document.querySelectorAll("[data-lang-option]").forEach(function (btn) {
      btn.classList.toggle("active", btn.dataset.langOption === conf.id);
    });

    var label = document.getElementById("lang-label");
    if (label) label.textContent = conf.label;

    try {
      localStorage.setItem(STORAGE_KEY, conf.id);
    } catch (e) {
      /* private mode: ignore */
    }
  }

  function wireWhatsApp() {
    var link = "https://wa.me/" + CONFIG.whatsapp + "?text=" + encodeURIComponent(CONFIG.prefilled);
    document.querySelectorAll("[data-wa]").forEach(function (a) {
      a.href = link;
      a.target = "_blank";
      a.rel = "noopener";
    });
    document.querySelectorAll("[data-wa-number]").forEach(function (el) {
      el.textContent = CONFIG.whatsappDisplay;
    });
  }

  function init() {
    wireWhatsApp();

    document.querySelectorAll("[data-lang-option]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        applyLanguage(btn.dataset.langOption);
        if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
      });
    });

    var saved = null;
    try {
      saved = localStorage.getItem(STORAGE_KEY);
    } catch (e) {
      /* ignore */
    }
    var start = LANGUAGES.some(function (l) { return l.id === saved; }) ? saved : "en";

    // ?lang=ar-fr in the URL wins (useful for sharing a language version).
    var param = new URLSearchParams(window.location.search).get("lang");
    if (param && LANGUAGES.some(function (l) { return l.id === param; })) start = param;

    applyLanguage(start);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
