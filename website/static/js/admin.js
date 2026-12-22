/* Admin area for the Canada CV Maroc website (served at /admin).
 * Talks to /admin/api/* on the same server. No external library.
 * Languages: ar, fr, en, ar-en, ar-fr (same 5 choices as the home page).
 */
(function () {
  "use strict";

  var html = document.documentElement;
  var LANG_KEY = "ccm-admin-lang";
  var LANGUAGES = ["ar", "fr", "en", "ar-en", "ar-fr"];

  var state = {
    version: "",
    username: "",
    settings: {},
    offers: [],
    emails: { templates: [], contacts: [], log: [] },
    smtpConfigured: false,
    visits: { summary: {}, entries: [], shown: 0, totalLogged: 0 },
    stats: null,
  };

  var SETTINGS_FIELDS = [
    { key: "brandName", label: "a.set.brandName", en: "Brand name" },
    { key: "whatsappDigits", label: "a.set.whatsappDigits", en: "WhatsApp number (digits only, with country code)", hintLabel: "a.set.whatsappDigitsHint", hintEn: "Example: 212711996693" },
    { key: "whatsappDisplay", label: "a.set.whatsappDisplay", en: "WhatsApp number shown on the page", hintLabel: "a.set.whatsappDisplayHint", hintEn: "Example: +212 7 11996693" },
    { key: "prefilled", label: "a.set.prefilled", en: "WhatsApp pre-filled message" },
    { key: "heroBadge", label: "a.set.heroBadge", en: "Badge text at the top of the home page" },
    { key: "paymentNote", label: "a.set.paymentNote", en: "Payment note under the packs", long: true },
    { key: "copyright", label: "a.set.copyright", en: "Footer copyright line" },
    { key: "siteUrl", label: "a.set.siteUrl", en: "Website address", hintLabel: "a.set.siteUrlHint", hintEn: "Used in links and emails" },
  ];

  function $(id) { return document.getElementById(id); }

  function esc(text) {
    return String(text === undefined || text === null ? "" : text)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  // ---------- translations ----------

  function translateNode(key, lang, fallback) {
    if (lang === "en") return fallback;
    var dict = (window.ADMIN_I18N && window.ADMIN_I18N[lang]) || {};
    var value = dict[key];
    return value === undefined ? fallback : value;
  }

  // Text in the current language (primary language in duo modes).
  function t(key, fallback) {
    return translateNode(key, html.lang || "en", fallback);
  }

  // Text with {placeholders}.
  function tf(key, fallback, vars) {
    var text = t(key, fallback);
    Object.keys(vars).forEach(function (name) {
      text = text.replace("{" + name + "}", String(vars[name]));
    });
    return text;
  }

  function applyAdminLanguage(id) {
    if (LANGUAGES.indexOf(id) < 0) id = "en";
    var parts = id.split("-");
    var primary = parts[0];

    html.dataset.lang = id;
    html.lang = primary;
    html.dir = parts.length === 1 && primary === "ar" ? "rtl" : "ltr";

    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var key = el.dataset.i18n;
      if (el.dataset.en === undefined) el.dataset.en = el.innerHTML.trim();
      if (parts.length === 1) {
        el.classList.remove("is-duo");
        el.innerHTML = translateNode(key, primary, el.dataset.en);
        return;
      }
      el.classList.add("is-duo");
      el.innerHTML = parts.map(function (lang) {
        var dir = lang === "ar" ? "rtl" : "ltr";
        return '<span class="duo-part" lang="' + lang + '" dir="' + dir + '">' + translateNode(key, lang, el.dataset.en) + "</span>";
      }).join("");
    });

    document.querySelectorAll("[data-i18n-placeholder]").forEach(function (el) {
      var key = el.dataset.i18nPlaceholder;
      if (el.dataset.enPlaceholder === undefined) el.dataset.enPlaceholder = el.getAttribute("placeholder") || "";
      el.setAttribute("placeholder", translateNode(key, primary, el.dataset.enPlaceholder));
    });

    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) {
      var key = el.dataset.i18nAria;
      if (el.dataset.enAria === undefined) el.dataset.enAria = el.getAttribute("aria-label") || "";
      el.setAttribute("aria-label", translateNode(key, primary, el.dataset.enAria));
    });

    if (!$("app-view").hidden) {
      renderOffers();
      renderSettings();
      renderEmails();
      renderSystem();
      renderVisitsAdmin();
      renderStats();
    }

    var select = $("adm-lang");
    if (select && select.value !== id) select.value = id;
    try { localStorage.setItem(LANG_KEY, id); } catch (e) { /* private mode */ }
  }

  function initLanguage() {
    var saved = null;
    try { saved = localStorage.getItem(LANG_KEY); } catch (e) { /* ignore */ }
    var start = LANGUAGES.indexOf(saved) >= 0 ? saved : "en";
    applyAdminLanguage(start);
    $("adm-lang").addEventListener("change", function () {
      applyAdminLanguage(this.value);
    });
  }

  // ---------- helpers ----------

  function toast(message, ok) {
    var el = $("toast");
    el.textContent = message;
    el.style.background = ok === false ? "#7F1D1D" : "#115E59";
    el.hidden = false;
    clearTimeout(toast._t);
    toast._t = setTimeout(function () { el.hidden = true; }, 3200);
  }

  function api(path, options) {
    var opts = options || {};
    return fetch(path, {
      method: opts.method || "GET",
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
      body: opts.body ? JSON.stringify(opts.body) : undefined,
    }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (data) {
        if (!res.ok) {
          if (res.status === 401 && path !== "/admin/api/login") showLogin();
          throw new Error(data.error || ("Request failed (" + res.status + ")"));
        }
        return data;
      });
    });
  }

  // ---------- views ----------

  function showLogin() {
    $("login-view").hidden = false;
    $("app-view").hidden = true;
    $("btn-logout").hidden = true;
  }

  function showApp(data) {
    state.version = data.version;
    state.username = data.username;
    state.settings = data.settings || {};
    state.offers = data.offers || [];
    state.emails = data.emails || { templates: [], contacts: [], log: [] };
    state.smtpConfigured = !!data.smtpConfigured;
    var visitsData = data.visits || {};
    state.visits = { summary: visitsData.summary || {}, entries: visitsData.recent || [], shown: 0, totalLogged: 0 };

    $("adm-version").textContent = "v" + data.version;
    $("login-view").hidden = true;
    $("app-view").hidden = false;
    $("btn-logout").hidden = false;

    renderOffers();
    renderSettings();
    renderEmails();
    renderSystem();
    loadVisits();
    state.stats = null;
    loadStats();
  }

  function selectTab(name) {
    ["offers", "settings", "emails", "visitors", "admin"].forEach(function (tab) {
      $("tab-" + tab).hidden = tab !== name;
    });
    document.querySelectorAll("#adm-tabs button").forEach(function (btn) {
      btn.classList.toggle("active", btn.dataset.tab === name);
    });
    if (name === "admin" && state.username) loadStats();
  }

  // ---------- offers ----------

  function renderOffers() {
    var wrap = $("offers-list");
    wrap.innerHTML = state.offers.map(function (offer, index) {
      var heading = t("a.offer.label", "Offer") + " " + (index + 1) + (offer.id ? " · " + offer.id : "");
      return '' +
        '<div class="adm-offer" data-i="' + index + '">' +
          '<div class="adm-offer-head">' +
            '<h3>' + esc(heading) + '</h3>' +
            '<label class="adm-check"><input type="checkbox" data-f="featured"' + (offer.featured ? ' checked' : '') + ' /> ' + esc(t("a.offer.featured", "Featured (highlighted card)")) + '</label>' +
          '</div>' +
          '<div class="adm-grid2">' +
            '<label class="adm-field">' + esc(t("a.offer.name", "Name")) + '<input type="text" data-f="name" value="' + esc(offer.name) + '" /></label>' +
            '<label class="adm-field">' + esc(t("a.offer.price", "Price")) + '<input type="text" data-f="price" value="' + esc(offer.price) + '" /></label>' +
            '<label class="adm-field">' + esc(t("a.offer.currency", "Currency")) + '<input type="text" data-f="currency" value="' + esc(offer.currency) + '" /></label>' +
            '<label class="adm-field">' + esc(t("a.offer.ribbon", "Ribbon / badge")) + '<input type="text" data-f="ribbon" value="' + esc(offer.ribbon) + '" placeholder="' + esc(t("a.offer.ribbonPh", "Example: Best-seller (empty = no ribbon)")) + '" /></label>' +
            '<label class="adm-field adm-span2">' + esc(t("a.offer.cta", "Button text")) + '<input type="text" data-f="cta" value="' + esc(offer.cta) + '" /></label>' +
            '<label class="adm-field adm-span2">' + esc(t("a.offer.features", "Features (one per line)")) + '<textarea data-f="features" rows="4">' + esc((offer.features || []).join("\n")) + '</textarea></label>' +
          '</div>' +
        '</div>';
    }).join("");

    wrap.querySelectorAll(".adm-offer").forEach(function (card) {
      var index = Number(card.dataset.i);
      card.querySelectorAll("[data-f]").forEach(function (input) {
        input.addEventListener("input", function () {
          var field = input.dataset.f;
          if (field === "features") {
            state.offers[index].features = input.value.split("\n").map(function (line) { return line.trim(); }).filter(Boolean);
          } else if (field === "featured") {
            state.offers[index].featured = input.checked;
          } else {
            state.offers[index][field] = input.value;
          }
        });
        if (input.type === "checkbox") {
          input.addEventListener("change", function () {
            state.offers[index].featured = input.checked;
          });
        }
      });
    });
  }

  function saveOffers() {
    api("/admin/api/offers", { method: "PUT", body: { offers: state.offers } })
      .then(function (data) {
        state.offers = data.offers;
        renderOffers();
        toast(t("a.toast.offersSaved", "Offers saved. The home page updates now."));
      })
      .catch(function (err) { toast(err.message, false); });
  }

  // ---------- settings ----------

  function renderSettings() {
    var wrap = $("settings-form");
    wrap.innerHTML = SETTINGS_FIELDS.map(function (field) {
      var value = state.settings[field.key] || "";
      var label = esc(t(field.label, field.en));
      var input = field.long
        ? '<textarea rows="2" data-key="' + field.key + '">' + esc(value) + '</textarea>'
        : '<input type="text" data-key="' + field.key + '" value="' + esc(value) + '" />';
      var hint = field.hintLabel ? '<span class="adm-muted">' + esc(t(field.hintLabel, field.hintEn)) + '</span>' : "";
      return '<label class="adm-field' + (field.long ? ' adm-span2' : '') + '">' + label + input + hint + '</label>';
    }).join("");

    wrap.querySelectorAll("[data-key]").forEach(function (input) {
      input.addEventListener("input", function () {
        state.settings[input.dataset.key] = input.value;
      });
    });
  }

  function saveSettings() {
    api("/admin/api/settings", { method: "PUT", body: { settings: state.settings } })
      .then(function (data) {
        state.settings = data.settings;
        renderSettings();
        toast(t("a.toast.settingsSaved", "Settings saved. The home page updates now."));
      })
      .catch(function (err) { toast(err.message, false); });
  }

  // ---------- emails ----------

  function currentTemplate() {
    var id = $("tpl-select").value;
    return state.emails.templates.filter(function (tpl) { return tpl.id === id; })[0] || null;
  }

  function fillTemplateSelects() {
    var tplSelect = $("tpl-select");
    var sendSelect = $("send-template");
    var keepTpl = tplSelect.value;
    var keepSend = sendSelect.value;
    var markup = state.emails.templates.map(function (tpl) {
      return '<option value="' + esc(tpl.id) + '">' + esc(tpl.name) + '</option>';
    }).join("");
    tplSelect.innerHTML = markup;
    sendSelect.innerHTML = markup;
    if (state.emails.templates.some(function (tpl) { return tpl.id === keepTpl; })) tplSelect.value = keepTpl;
    if (state.emails.templates.some(function (tpl) { return tpl.id === keepSend; })) sendSelect.value = keepSend;
    fillTemplateEditor();
  }

  function fillTemplateEditor() {
    var tpl = currentTemplate();
    $("tpl-name").value = tpl ? tpl.name : "";
    $("tpl-subject").value = tpl ? tpl.subject : "";
    $("tpl-body").value = tpl ? tpl.body : "";
  }

  function renderContacts() {
    $("ct-list").innerHTML = state.emails.contacts.map(function (c, index) {
      return '<tr>' +
        '<td>' + esc(c.email) + '</td><td>' + esc(c.name) + '</td><td>' + esc(c.note) + '</td><td>' + esc(c.added) + '</td>' +
        '<td><button class="adm-btn adm-btn-danger" type="button" data-del="' + index + '">' + esc(t("a.tpl.delete", "Delete")) + '</button></td>' +
        '</tr>';
    }).join("") || '<tr><td colspan="5" class="adm-muted">' + esc(t("a.ct.empty", "No contacts yet.")) + '</td></tr>';

    $("ct-list").querySelectorAll("[data-del]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        state.emails.contacts.splice(Number(btn.dataset.del), 1);
        persistEmails().then(renderContacts);
      });
    });
  }

  function renderLog() {
    var log = state.emails.log || [];
    $("log-list").innerHTML = log.map(function (item) {
      return '<tr><td>' + esc(item.at) + '</td><td>' + esc(item.email) + '</td><td>' + esc(item.template) +
        '</td><td>' + esc(item.status) + '</td></tr>';
    }).join("") || '<tr><td colspan="4" class="adm-muted">' + esc(t("a.log.empty", "No email sent yet.")) + '</td></tr>';
  }

  function renderEmails() {
    var smtp = $("smtp-status");
    if (state.smtpConfigured) {
      smtp.textContent = t("a.emails.smtpOn", "SMTP is configured. You can send emails.");
      smtp.className = "adm-msg adm-ok";
    } else {
      smtp.textContent = t("a.emails.smtpOff", "SMTP is not configured. Templates and contacts work, but sending is off.");
      smtp.className = "adm-msg adm-err";
    }
    fillTemplateSelects();
    renderContacts();
    renderLog();
  }

  function persistEmails() {
    return api("/admin/api/emails", {
      method: "PUT",
      body: { templates: state.emails.templates, contacts: state.emails.contacts },
    }).then(function (data) {
      state.emails = data.emails;
      fillTemplateSelects();
    }).catch(function (err) { toast(err.message, false); });
  }

  function saveTemplate() {
    var tpl = currentTemplate();
    if (!tpl) return;
    tpl.name = $("tpl-name").value.trim() || tpl.name;
    tpl.subject = $("tpl-subject").value.trim();
    tpl.body = $("tpl-body").value;
    persistEmails().then(function () { toast(t("a.toast.tplSaved", "Template saved.")); });
  }

  function newTemplate() {
    state.emails.templates.push({
      id: "tpl-" + Date.now().toString(36),
      name: t("a.tpl.defaultName", "New template"),
      subject: "",
      body: "",
    });
    persistEmails().then(function () {
      $("tpl-select").value = state.emails.templates[state.emails.templates.length - 1].id;
      $("send-template").value = $("tpl-select").value;
      fillTemplateEditor();
      $("tpl-name").focus();
    });
  }

  function deleteTemplate() {
    var tpl = currentTemplate();
    if (!tpl) return;
    state.emails.templates = state.emails.templates.filter(function (item) { return item.id !== tpl.id; });
    persistEmails().then(function () {
      fillTemplateEditor();
      toast(t("a.toast.tplDeleted", "Template deleted."));
    });
  }

  function addContact() {
    var email = $("ct-email").value.trim().toLowerCase();
    if (email.indexOf("@") < 1) { toast(t("a.toast.badEmail", "Write a valid email address."), false); return; }
    if (state.emails.contacts.some(function (c) { return c.email === email; })) {
      toast(t("a.toast.dupEmail", "This email is already in the list."), false);
      return;
    }
    state.emails.contacts.push({
      id: "c-" + Date.now().toString(36),
      email: email,
      name: $("ct-name").value.trim(),
      note: $("ct-note").value.trim(),
      added: new Date().toISOString().slice(0, 19).replace("T", " "),
    });
    $("ct-email").value = "";
    $("ct-name").value = "";
    $("ct-note").value = "";
    persistEmails().then(function () { renderContacts(); toast(t("a.toast.ctAdded", "Contact added.")); });
  }

  function sendNow() {
    var result = $("send-result");
    var recipients = [];
    if ($("send-all").checked) {
      recipients = state.emails.contacts.map(function (c) { return c.email; });
    }
    $("send-extra").value.split(/[\s,;]+/).forEach(function (part) {
      if (part.indexOf("@") > 0) recipients.push(part.trim().toLowerCase());
    });
    recipients = recipients.filter(function (v, i, a) { return a.indexOf(v) === i; });

    result.hidden = false;
    if (!$("send-template").value) { result.className = "adm-msg adm-err"; result.textContent = t("a.toast.chooseTpl", "Choose a template first."); return; }
    if (!recipients.length) { result.className = "adm-msg adm-err"; result.textContent = t("a.toast.addRecipient", "Add at least one recipient."); return; }

    $("send-btn").disabled = true;
    api("/admin/api/emails/send", { method: "POST", body: { templateId: $("send-template").value, to: recipients } })
      .then(function (data) {
        result.className = "adm-msg adm-ok";
        result.textContent = tf("a.send.sent", "Sent: {sent} · Failed: {failed}", { sent: data.sent.length, failed: data.failed.length });
        return api("/admin/api/data").then(function (fresh) { state.emails = fresh.emails; renderLog(); });
      })
      .catch(function (err) {
        result.className = "adm-msg adm-err";
        result.textContent = err.message;
      })
      .then(function () { $("send-btn").disabled = false; });
  }

  // ---------- visitors ----------

  function renderVisitsAdmin() {
    var visits = state.visits || {};
    var summary = visits.summary || {};
    var entries = visits.entries || [];
    $("adm-visits-summary").textContent = tf("a.visits.summary", "Visits: {v} · Unique visitors: {u} · Today (UTC): {t}", {
      v: summary.totalViews || 0,
      u: summary.uniqueVisitors || 0,
      t: summary.todayViews || 0,
    });
    $("adm-visits-count").textContent = tf("a.visits.count", "Showing {shown} of {total} log lines.", {
      shown: entries.length,
      total: visits.totalLogged || entries.length,
    });
    var kindPage = t("a.kind.page", "page");
    var kindAdmin = t("a.kind.admin", "admin");
    $("adm-visits-list").innerHTML = entries.map(function (v) {
      var page = v.kind === "admin" ? "/admin" : ((v.path || "/") + (v.query ? "?" + v.query : ""));
      return '<tr><td>' + esc(v.at) + '</td><td>' + esc(v.kind === "admin" ? kindAdmin : kindPage) + '</td><td>' + esc(v.ip) +
        '</td><td>' + esc(page) + '</td><td>' + esc(v.referrer || "-") + '</td><td>' + esc(v.userAgent || "-") +
        '</td><td>' + esc(v.language || "-") + '</td></tr>';
    }).join("") || '<tr><td colspan="7" class="adm-muted">' + esc(t("a.visits.none", "No visits logged yet.")) + '</td></tr>';
  }

  function loadVisits() {
    var sel = $("visits-limit");
    var limit = sel ? sel.value : "100";
    return api("/admin/api/visits?limit=" + encodeURIComponent(limit))
      .then(function (data) {
        state.visits = {
          summary: data.summary || {},
          entries: data.entries || [],
          shown: data.shown || 0,
          totalLogged: data.totalLogged || 0,
        };
        renderVisitsAdmin();
        renderSystem();
      })
      .catch(function (err) { toast(err.message, false); });
  }

  // ---------- activity statistics (Admin tab) ----------

  function statsCard(value, label, amber) {
    return '<div class="stats-card' + (amber ? ' is-amber' : '') + '"><b>' + esc(value) + '</b><span>' + esc(label) + '</span></div>';
  }

  function hbars(items, emptyText) {
    if (!items || !items.length) return '<p class="adm-muted">' + esc(emptyText) + '</p>';
    var max = 1;
    items.forEach(function (item) { if (item.count > max) max = item.count; });
    return items.map(function (item) {
      var pct = Math.round((item.count / max) * 100);
      var name = item.name === "direct" ? t("a.stats.direct", "direct") : item.name;
      return '<div class="stats-hbar"><span class="stats-hbar-name" title="' + esc(name) + '">' + esc(name) +
        '</span><span class="stats-hbar-track"><span class="stats-hbar-fill" style="width:' + pct + '%;display:block;"></span></span>' +
        '<span class="stats-hbar-val">' + esc(item.count) + '</span></div>';
    }).join("");
  }

  function barChart(days) {
    var W = 720, H = 230, left = 34, right = 10, top = 14, bottom = 30;
    var plotW = W - left - right, plotH = H - top - bottom;
    var max = 1;
    days.forEach(function (d) { max = Math.max(max, d.visits || 0, d.requests || 0, d.emails || 0); });
    var step = Math.max(1, Math.ceil(max / 4));
    max = step * 4;
    var parts = [];
    for (var g = 0; g <= 4; g++) {
      var val = step * g;
      var y = top + plotH - (val / max) * plotH;
      parts.push('<line x1="' + left + '" y1="' + y + '" x2="' + (W - right) + '" y2="' + y + '" stroke="rgba(230,238,245,0.12)" stroke-width="1"/>');
      parts.push('<text x="' + (left - 6) + '" y="' + (y + 3) + '" text-anchor="end" font-size="10" fill="rgba(230,238,245,0.6)">' + val + '</text>');
    }
    var series = [
      { key: "visits", label: t("a.stats.sVisits", "Visits"), color: "#2DD4BF" },
      { key: "requests", label: t("a.stats.sRequests", "Requests"), color: "#F59E0B" },
      { key: "emails", label: t("a.stats.sEmails", "Emails sent"), color: "#A78BFA" }
    ];
    var groupW = plotW / Math.max(1, days.length);
    var barW = Math.min(10, (groupW - 8) / series.length);
    days.forEach(function (d, i) {
      var gx = left + groupW * i;
      var inner = barW * series.length + (series.length - 1);
      var startX = gx + (groupW - inner) / 2;
      series.forEach(function (s, si) {
        var val = d[s.key] || 0;
        var h = (val / max) * plotH;
        var x = startX + si * (barW + 1);
        parts.push('<rect x="' + x.toFixed(1) + '" y="' + (top + plotH - h).toFixed(1) + '" width="' + barW.toFixed(1) + '" height="' + h.toFixed(1) + '" rx="2" fill="' + s.color + '"><title>' + esc(d.date + " · " + s.label + ": " + val) + '</title></rect>');
      });
      var label = d.date.slice(8, 10) + "/" + d.date.slice(5, 7);
      parts.push('<text x="' + (gx + groupW / 2).toFixed(1) + '" y="' + (H - 10) + '" text-anchor="middle" font-size="10" fill="rgba(230,238,245,0.65)">' + label + '</text>');
    });
    return '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(t("a.stats.title", "Activity statistics")) + '">' + parts.join("") + '</svg>';
  }

  function renderStats() {
    if (!$("stats-cards")) return;
    var none = t("a.stats.none", "No data yet.");
    var stats = state.stats;
    if (!stats) {
      $("stats-cards").innerHTML = "";
      $("stats-chart").innerHTML = '<p class="adm-muted">' + esc(none) + '</p>';
      $("stats-languages").innerHTML = "";
      $("stats-referrers").innerHTML = "";
      return;
    }
    var summary = stats.summary || {};
    var totals = stats.totals || {};
    $("stats-cards").innerHTML = [
      statsCard(summary.totalViews || 0, t("a.stats.kVisits", "Visits (all time)")),
      statsCard(summary.uniqueVisitors || 0, t("a.stats.kUnique", "Unique visitors")),
      statsCard(summary.todayViews || 0, t("a.stats.kToday", "Visits today (UTC)")),
      statsCard(totals.adminVisits || 0, t("a.stats.kAdmin", "Admin visits")),
      statsCard(totals.requests || 0, t("a.stats.kRequests", "Requests received"), true),
      statsCard(totals.emailsSent || 0, t("a.stats.kEmails", "Emails sent (log)"), true),
      statsCard(totals.contacts || 0, t("a.stats.kContacts", "Contacts")),
      statsCard(totals.offers || 0, t("a.stats.kOffers", "Offers"))
    ].join("");
    var db = $("stats-db");
    if (stats.database === false) {
      db.hidden = false;
      db.textContent = t("a.stats.dbDown", "Requests: the database is not available.");
    } else {
      db.hidden = true;
    }
    $("stats-chart").innerHTML = barChart(stats.days || []);
    $("stats-languages").innerHTML = hbars(stats.languages, none);
    $("stats-referrers").innerHTML = hbars(stats.referrers, none);
  }

  function loadStats() {
    if (!state.username) return Promise.resolve();
    return api("/admin/api/stats").then(function (data) {
      state.stats = data;
      renderStats();
    }).catch(function () { /* the other admin parts keep working */ });
  }

  // ---------- system ----------

  function renderSystem() {
    var visits = state.visits || {};
    var summary = visits.summary || {};
    var info = [
      [t("a.sys.version", "Version"), "v" + state.version],
      [t("a.sys.user", "Admin user"), state.username],
      [t("a.sys.offers", "Offers"), String(state.offers.length)],
      [t("a.sys.templates", "Email templates"), String(state.emails.templates.length)],
      [t("a.sys.contacts", "Contacts"), String(state.emails.contacts.length)],
      [t("a.sys.smtp", "SMTP sending"), state.smtpConfigured ? t("a.sys.configured", "Configured") : t("a.sys.notConfigured", "Not configured")],
      [t("a.sys.visits", "Visits (all time)"), String(summary.totalViews || 0)],
      [t("a.sys.unique", "Unique visitors"), String(summary.uniqueVisitors || 0)],
      [t("a.sys.today", "Visits today (UTC)"), String(summary.todayViews || 0)],
    ];
    $("sys-info").innerHTML = info.map(function (row) {
      return '<dt>' + esc(row[0]) + '</dt><dd>' + esc(row[1]) + '</dd>';
    }).join("");
  }

  function changePassword(event) {
    event.preventDefault();
    var msg = $("pass-msg");
    if ($("pass-new").value !== $("pass-repeat").value) {
      msg.hidden = false; msg.className = "adm-msg adm-err";
      msg.textContent = t("a.pass.mismatch", "The two new passwords are different.");
      return;
    }
    api("/admin/api/password", {
      method: "POST",
      body: { current: $("pass-current").value, new: $("pass-new").value },
    }).then(function (data) {
      msg.hidden = false; msg.className = "adm-msg adm-ok"; msg.textContent = data.message || "Password changed.";
      $("pass-form").reset();
      setTimeout(showLogin, 1200);
    }).catch(function (err) {
      msg.hidden = false; msg.className = "adm-msg adm-err"; msg.textContent = err.message;
    });
  }

  // ---------- start ----------

  function start() {
    initLanguage();

    document.querySelectorAll("#adm-tabs button").forEach(function (btn) {
      btn.addEventListener("click", function () { selectTab(btn.dataset.tab); });
    });
    $("offers-save").addEventListener("click", saveOffers);
    $("offers-reload").addEventListener("click", function () { loadData(); });
    $("settings-save").addEventListener("click", saveSettings);
    $("settings-reload").addEventListener("click", function () { loadData(); });
    $("tpl-select").addEventListener("change", fillTemplateEditor);
    $("tpl-save").addEventListener("click", saveTemplate);
    $("tpl-new").addEventListener("click", newTemplate);
    $("tpl-delete").addEventListener("click", deleteTemplate);
    $("ct-add").addEventListener("click", addContact);
    $("send-btn").addEventListener("click", sendNow);
    $("pass-form").addEventListener("submit", changePassword);
    $("visits-reload").addEventListener("click", function () { loadVisits(); });
    $("stats-reload").addEventListener("click", function () { loadStats(); });
    $("visits-limit").addEventListener("change", function () { loadVisits(); });
    $("btn-logout").addEventListener("click", function () {
      api("/admin/api/logout", { method: "POST" }).then(showLogin).catch(showLogin);
    });
    $("login-form").addEventListener("submit", function (event) {
      event.preventDefault();
      var err = $("login-error");
      err.hidden = true;
      api("/admin/api/login", {
        method: "POST",
        body: { username: $("login-user").value.trim(), password: $("login-pass").value },
      }).then(function () {
        $("login-pass").value = "";
        selectTab("offers");
        loadData();
      }).catch(function (e) {
        err.hidden = false;
        err.textContent = e.message;
      });
    });

    api("/admin/api/session").then(function (session) {
      $("adm-version").textContent = "v" + session.version;
      if (session.loggedIn) {
        selectTab("offers");
        loadData();
      } else {
        showLogin();
      }
    }).catch(function () { showLogin(); });
  }

  function loadData() {
    api("/admin/api/data").then(showApp).catch(function (err) { toast(err.message, false); });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
})();
