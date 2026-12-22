/* Admin area for the Canada CV Maroc website (served at /admin).
 * Talks to /admin/api/* on the same server. No external library.
 */
(function () {
  "use strict";

  var state = {
    version: "",
    username: "",
    settings: {},
    offers: [],
    emails: { templates: [], contacts: [], log: [] },
    smtpConfigured: false,
    visits: { summary: {}, entries: [], shown: 0, totalLogged: 0 },
  };

  var SETTINGS_FIELDS = [
    { key: "brandName", label: "Brand name" },
    { key: "whatsappDigits", label: "WhatsApp number (digits only, with country code)", hint: "Example: 212711996693" },
    { key: "whatsappDisplay", label: "WhatsApp number shown on the page", hint: "Example: +212 7 11996693" },
    { key: "prefilled", label: "WhatsApp pre-filled message" },
    { key: "heroBadge", label: "Badge text at the top of the home page" },
    { key: "paymentNote", label: "Payment note under the packs" },
    { key: "copyright", label: "Footer copyright line" },
    { key: "siteUrl", label: "Website address", hint: "Used in links and emails" },
  ];

  function $(id) { return document.getElementById(id); }

  function esc(text) {
    return String(text === undefined || text === null ? "" : text)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  function toast(message, ok) {
    var el = $("toast");
    el.textContent = message;
    el.style.background = ok === false ? "#9F0C24" : "#2E2420";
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
  }

  function selectTab(name) {
    ["offers", "settings", "emails", "admin"].forEach(function (tab) {
      $("tab-" + tab).hidden = tab !== name;
    });
    document.querySelectorAll("#adm-tabs button").forEach(function (btn) {
      btn.classList.toggle("active", btn.dataset.tab === name);
    });
  }

  // ---------- offers ----------

  function renderOffers() {
    var wrap = $("offers-list");
    wrap.innerHTML = state.offers.map(function (offer, index) {
      return '' +
        '<div class="adm-offer" data-i="' + index + '">' +
          '<div class="adm-offer-head">' +
            '<h3>Offer ' + (index + 1) + (offer.id ? ' · ' + esc(offer.id) : '') + '</h3>' +
            '<label class="adm-check"><input type="checkbox" data-f="featured"' + (offer.featured ? ' checked' : '') + ' /> Featured (highlighted card)</label>' +
          '</div>' +
          '<div class="adm-grid2">' +
            '<label class="adm-field">Name<input type="text" data-f="name" value="' + esc(offer.name) + '" /></label>' +
            '<label class="adm-field">Price<input type="text" data-f="price" value="' + esc(offer.price) + '" /></label>' +
            '<label class="adm-field">Currency<input type="text" data-f="currency" value="' + esc(offer.currency) + '" /></label>' +
            '<label class="adm-field">Ribbon / badge<input type="text" data-f="ribbon" value="' + esc(offer.ribbon) + '" placeholder="Example: Best-seller (empty = no ribbon)" /></label>' +
            '<label class="adm-field adm-span2">Button text<input type="text" data-f="cta" value="' + esc(offer.cta) + '" /></label>' +
            '<label class="adm-field adm-span2">Features (one per line)<textarea data-f="features" rows="4">' + esc((offer.features || []).join("\n")) + '</textarea></label>' +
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
        toast("Offers saved. The home page updates now.");
      })
      .catch(function (err) { toast(err.message, false); });
  }

  // ---------- settings ----------

  function renderSettings() {
    var wrap = $("settings-form");
    wrap.innerHTML = SETTINGS_FIELDS.map(function (field) {
      var value = state.settings[field.key] || "";
      var long = field.key === "paymentNote";
      var input = long
        ? '<textarea rows="2" data-key="' + field.key + '">' + esc(value) + '</textarea>'
        : '<input type="text" data-key="' + field.key + '" value="' + esc(value) + '" />';
      return '<label class="adm-field' + (long ? ' adm-span2' : '') + '">' + esc(field.label) + input +
        (field.hint ? '<span class="adm-muted">' + esc(field.hint) + '</span>' : '') + '</label>';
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
        toast("Settings saved. The home page updates now.");
      })
      .catch(function (err) { toast(err.message, false); });
  }

  // ---------- emails ----------

  function currentTemplate() {
    var id = $("tpl-select").value;
    return state.emails.templates.filter(function (t) { return t.id === id; })[0] || null;
  }

  function fillTemplateSelects() {
    var tplSelect = $("tpl-select");
    var sendSelect = $("send-template");
    var keepTpl = tplSelect.value;
    var keepSend = sendSelect.value;
    var html = state.emails.templates.map(function (t) {
      return '<option value="' + esc(t.id) + '">' + esc(t.name) + '</option>';
    }).join("");
    tplSelect.innerHTML = html;
    sendSelect.innerHTML = html;
    if (state.emails.templates.some(function (t) { return t.id === keepTpl; })) tplSelect.value = keepTpl;
    if (state.emails.templates.some(function (t) { return t.id === keepSend; })) sendSelect.value = keepSend;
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
        '<td><button class="adm-btn adm-btn-danger" type="button" data-del="' + index + '">Delete</button></td>' +
        '</tr>';
    }).join("") || '<tr><td colspan="5" class="adm-muted">No contacts yet.</td></tr>';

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
    }).join("") || '<tr><td colspan="4" class="adm-muted">No email sent yet.</td></tr>';
  }

  function renderEmails() {
    var smtp = $("smtp-status");
    if (state.smtpConfigured) {
      smtp.textContent = "SMTP is configured. You can send emails.";
      smtp.className = "adm-msg adm-ok";
    } else {
      smtp.textContent = "SMTP is not configured. Templates and contacts work, but sending is off.";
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
    persistEmails().then(function () { toast("Template saved."); });
  }

  function newTemplate() {
    state.emails.templates.push({
      id: "tpl-" + Date.now().toString(36),
      name: "New template",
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
    state.emails.templates = state.emails.templates.filter(function (t) { return t.id !== tpl.id; });
    persistEmails().then(function () {
      fillTemplateEditor();
      toast("Template deleted.");
    });
  }

  function addContact() {
    var email = $("ct-email").value.trim().toLowerCase();
    if (email.indexOf("@") < 1) { toast("Write a valid email address.", false); return; }
    if (state.emails.contacts.some(function (c) { return c.email === email; })) {
      toast("This email is already in the list.", false);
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
    persistEmails().then(function () { renderContacts(); toast("Contact added."); });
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
    if (!$("send-template").value) { result.className = "adm-msg adm-err"; result.textContent = "Choose a template first."; return; }
    if (!recipients.length) { result.className = "adm-msg adm-err"; result.textContent = "Add at least one recipient."; return; }

    $("send-btn").disabled = true;
    api("/admin/api/emails/send", { method: "POST", body: { templateId: $("send-template").value, to: recipients } })
      .then(function (data) {
        result.className = "adm-msg adm-ok";
        result.textContent = "Sent: " + data.sent.length + " · Failed: " + data.failed.length;
        return api("/admin/api/data").then(function (fresh) { state.emails = fresh.emails; renderLog(); });
      })
      .catch(function (err) {
        result.className = "adm-msg adm-err";
        result.textContent = err.message;
      })
      .then(function () { $("send-btn").disabled = false; });
  }

  // ---------- system ----------

  function renderVisitsAdmin() {
    var visits = state.visits || {};
    var summary = visits.summary || {};
    var entries = visits.entries || [];
    $("adm-visits-summary").textContent =
      "Visits: " + (summary.totalViews || 0) +
      " · Unique visitors: " + (summary.uniqueVisitors || 0) +
      " · Today (UTC): " + (summary.todayViews || 0);
    $("adm-visits-count").textContent =
      "Showing " + entries.length + " of " + (visits.totalLogged || entries.length) + " log lines.";
    $("adm-visits-list").innerHTML = entries.map(function (v) {
      var page = v.kind === "admin" ? "/admin" : ((v.path || "/") + (v.query ? "?" + v.query : ""));
      return '<tr><td>' + esc(v.at) + '</td><td>' + esc(v.kind === "admin" ? "admin" : "page") + '</td><td>' + esc(v.ip) +
        '</td><td>' + esc(page) + '</td><td>' + esc(v.referrer || "-") + '</td><td>' + esc(v.userAgent || "-") +
        '</td><td>' + esc(v.language || "-") + '</td></tr>';
    }).join("") || '<tr><td colspan="7" class="adm-muted">No visits logged yet.</td></tr>';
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

  function renderSystem() {
    var visits = state.visits || {};
    var summary = visits.summary || {};
    var info = [
      ["Version", "v" + state.version],
      ["Admin user", state.username],
      ["Offers", String(state.offers.length)],
      ["Email templates", String(state.emails.templates.length)],
      ["Contacts", String(state.emails.contacts.length)],
      ["SMTP sending", state.smtpConfigured ? "Configured" : "Not configured"],
      ["Visits (all time)", String(summary.totalViews || 0)],
      ["Unique visitors", String(summary.uniqueVisitors || 0)],
      ["Visits today (UTC)", String(summary.todayViews || 0)],
    ];
    $("sys-info").innerHTML = info.map(function (row) {
      return '<dt>' + esc(row[0]) + '</dt><dd>' + esc(row[1]) + '</dd>';
    }).join("");
  }

  function changePassword(event) {
    event.preventDefault();
    var msg = $("pass-msg");
    if ($("pass-new").value !== $("pass-repeat").value) {
      msg.hidden = false; msg.className = "adm-msg adm-err"; msg.textContent = "The two new passwords are different.";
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
