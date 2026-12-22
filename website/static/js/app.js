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

  // Values written by the admin area (/admin) override these texts in all languages.
  var OVERRIDES = {};

  var SETTINGS_DEFAULTS = {
    brandName: "Canada CV Maroc",
    whatsappDigits: "212711996693",
    whatsappDisplay: "+212 7 11996693",
    prefilled: "Canada",
    heroBadge: "Canadian ATS CV · Delivered in under 24 h",
    paymentNote: "Payment: CIH Bank, Attijari, Cash Plus, WafaCash, Orange Money. Delivery in under 24 h after payment.",
    copyright: "© 2026 Canada CV Maroc",
  };

  // English texts of the packs in index.html (default offer data).
  var PACK_META = [
    {
      id: "basic", name: "Basic", price: "149", currency: "DH", ribbon: "", featured: false,
      cta: "Choose Basic", ctaKey: "b.cta", ribbonKey: "", featureKeys: ["b.f1", "b.f2", "b.f3"],
      features: ["1-page Canadian ATS CV in French", "Clean layout, ready for job posts", "Delivered in under 24 h"],
    },
    {
      id: "gold", name: "Gold", price: "349", currency: "DH", ribbon: "Best-seller", featured: true,
      cta: "Choose Gold", ctaKey: "g.cta", ribbonKey: "g.badge", featureKeys: ["g.f1", "g.f2", "g.f3"],
      features: ["Everything in Basic", "Cover letter (Lettre de motivation) in French", "Your CV sent to 200+ Canadian companies"],
    },
    {
      id: "vip", name: "VIP", price: "599", currency: "DH", ribbon: "", featured: false,
      cta: "Choose VIP", ctaKey: "v.cta", ribbonKey: "", featureKeys: ["v.f1", "v.f2", "v.f3", "v.f4"],
      features: ["Everything in Gold", "Personal follow-up", "30 days of edits", "Interview preparation"],
    },
  ];

  function setText(id, value) {
    var el = document.getElementById(id);
    if (el) el.textContent = String(value);
  }

  function renderVisits(recent) {
    var body = document.getElementById("visits-list");
    if (!body) return;
    if (!recent.length) {
      var empty = translate("visits.none", html.lang || "en", "No visits yet.");
      body.innerHTML = '<tr><td colspan="6" class="visits-empty">' + escapeHtml(empty) + "</td></tr>";
      return;
    }
    body.innerHTML = recent.map(function (v) {
      var page = v.kind === "admin" ? "/admin" : ((v.path || "/") + (v.query ? "?" + v.query : ""));
      return "<tr>" +
        "<td>" + escapeHtml(v.at || "") + "</td>" +
        "<td>" + escapeHtml(v.ip || "-") + "</td>" +
        "<td>" + escapeHtml(page) + "</td>" +
        '<td title="' + escapeHtml(v.referrer || "") + '">' + escapeHtml(v.referrer || "-") + "</td>" +
        '<td title="' + escapeHtml(v.userAgent || "") + '">' + escapeHtml(v.userAgent || "-") + "</td>" +
        "<td>" + escapeHtml(v.language || "-") + "</td>" +
        "</tr>";
    }).join("");
  }

  function wireVisitsModal() {
    var modal = document.getElementById("visits-modal");
    var badge = document.getElementById("visits-badge");
    if (!modal || !badge) return;
    function close() { modal.hidden = true; }
    badge.addEventListener("click", function () { modal.hidden = false; });
    var closeBtn = document.getElementById("visits-close");
    if (closeBtn) closeBtn.addEventListener("click", close);
    modal.addEventListener("click", function (event) {
      if (event.target === modal) close();
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && !modal.hidden) close();
    });
  }

  function escapeHtml(text) {
    return String(text === undefined || text === null ? "" : text)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  function dict(lang) {
    return (window.I18N && window.I18N[lang]) || {};
  }

  function translate(key, lang, fallback) {
    if (Object.prototype.hasOwnProperty.call(OVERRIDES, key)) return OVERRIDES[key];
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

  // Apply the settings and offers saved in the admin area (/admin).
  function applySite(site) {
    if (!site) return;
    var s = site.settings || {};
    var changed = false;
    var waChanged = false;

    if (site.visits) {
      var summary = site.visits.summary || site.visits;
      setText("visit-count", summary.totalViews || 0);
      setText("vs-total", summary.totalViews || 0);
      setText("vs-unique", summary.uniqueVisitors || 0);
      setText("vs-today", summary.todayViews || 0);
      renderVisits(site.visits.recent || []);
    }

    if (s.whatsappDigits && s.whatsappDigits !== CONFIG.whatsapp) { CONFIG.whatsapp = s.whatsappDigits; waChanged = true; }
    if (s.whatsappDisplay && s.whatsappDisplay !== CONFIG.whatsappDisplay) { CONFIG.whatsappDisplay = s.whatsappDisplay; waChanged = true; }
    if (s.prefilled && s.prefilled !== CONFIG.prefilled) { CONFIG.prefilled = s.prefilled; waChanged = true; }
    if (waChanged) wireWhatsApp();

    if (s.brandName && s.brandName !== SETTINGS_DEFAULTS.brandName) {
      document.querySelectorAll(".brand-name").forEach(function (el) { el.textContent = s.brandName; });
      var footerBrand = document.getElementById("footer-brand");
      if (footerBrand) footerBrand.textContent = s.brandName;
    }
    if (s.copyright && s.copyright !== SETTINGS_DEFAULTS.copyright) {
      var copy = document.getElementById("copyright");
      if (copy) copy.textContent = s.copyright;
    }
    if (s.heroBadge && s.heroBadge !== SETTINGS_DEFAULTS.heroBadge) {
      OVERRIDES["hero.badge"] = s.heroBadge;
      changed = true;
    }
    if (s.paymentNote && s.paymentNote !== SETTINGS_DEFAULTS.paymentNote) {
      OVERRIDES["packs.pay"] = s.paymentNote;
      changed = true;
    }

    var cards = document.querySelectorAll("#packs .pack");
    (site.offers || []).forEach(function (offer, index) {
      var card = cards[index];
      var def = PACK_META[index];
      if (!card || !def || !offer) return;

      if (offer.name && offer.name !== def.name) {
        var nameEl = card.querySelector(".pack-name");
        if (nameEl) nameEl.textContent = offer.name;
      }

      var price = offer.price === undefined ? def.price : String(offer.price);
      var currency = offer.currency || def.currency;
      if (price !== def.price || currency !== def.currency) {
        var priceEl = card.querySelector(".pack-price");
        if (priceEl) priceEl.innerHTML = escapeHtml(price) + " <span>" + escapeHtml(currency) + "</span>";
      }

      if (!!offer.featured !== !!def.featured) {
        card.classList.toggle("pack-featured", !!offer.featured);
        var hotPrice = card.querySelector(".pack-price");
        if (hotPrice) hotPrice.classList.toggle("pack-price-hot", !!offer.featured);
      }

      var ribbon = offer.ribbon || "";
      if (ribbon !== def.ribbon) {
        var ribbonEl = card.querySelector(".pack-ribbon");
        if (ribbon) {
          if (!ribbonEl) {
            ribbonEl = document.createElement("div");
            ribbonEl.className = "pack-ribbon";
            card.insertBefore(ribbonEl, card.firstChild);
          }
          ribbonEl.textContent = ribbon;
          if (def.ribbonKey) {
            OVERRIDES[def.ribbonKey] = ribbon;
            changed = true;
          }
        } else if (ribbonEl) {
          ribbonEl.parentNode.removeChild(ribbonEl);
        }
      }

      var features = offer.features || [];
      var list = card.querySelector(".pack-list");
      if (list) {
        var items = list.querySelectorAll("li");
        if (features.length !== items.length) {
          list.innerHTML = features.map(function (text, n) {
            var key = def.id + ".f" + (n + 1);
            OVERRIDES[key] = text;
            changed = true;
            return '<li class="pack-feature"><span class="tick"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" aria-hidden="true"><path d="M5 12l5 5 9-10"/></svg></span><span data-i18n="' + key + '">' + escapeHtml(text) + "</span></li>";
          }).join("");
        } else {
          features.forEach(function (text, n) {
            var defText = def.features[n];
            if (text && text !== defText) {
              OVERRIDES[def.featureKeys[n] || (def.id + ".f" + (n + 1))] = text;
              changed = true;
            }
          });
        }
      }

      if (offer.cta && offer.cta !== def.cta) {
        OVERRIDES[def.ctaKey] = offer.cta;
        changed = true;
      }
    });

    if (changed) applyLanguage(html.dataset.lang || "en");
  }

  function init() {
    wireWhatsApp();
    wireVisitsModal();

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

    // Settings and offers saved in /admin (ignored when the API is not there).
    fetch("/api/site")
      .then(function (res) { return res.ok ? res.json() : null; })
      .then(applySite)
      .catch(function () { /* static hosting: keep the page as it is */ });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
