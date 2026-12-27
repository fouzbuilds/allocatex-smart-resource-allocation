/* AllocateX utils — DOM helpers, escaping, toasts, direct access. Global: window.Utils */
(function () {
  "use strict";

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.from((root || document).querySelectorAll(sel)); }

  /* Escape every piece of user/API data before it enters innerHTML. */
  function esc(value) {
    if (value === null || value === undefined) return "";
    return String(value)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  function fmt(value) {
    if (value === null || value === undefined || value === "") return "—";
    var n = Number(value);
    return isNaN(n) ? String(value) : n.toLocaleString("en-PK");
  }

  /* First defined field among several possible API names. */
  function pick(obj, keys, fallback) {
    if (!obj) return fallback;
    for (var i = 0; i < keys.length; i++) {
      if (obj[keys[i]] !== undefined && obj[keys[i]] !== null && obj[keys[i]] !== "") return obj[keys[i]];
    }
    return fallback;
  }

  function debounce(fn, ms) {
    var t = null;
    return function () {
      var args = arguments, self = this;
      clearTimeout(t);
      t = setTimeout(function () { fn.apply(self, args); }, ms || 300);
    };
  }

  function toast(message, type) {
    var wrap = $("#toastWrap");
    if (!wrap) return;
    var el = document.createElement("div");
    el.className = "toast" + (type ? " " + type : "");
    el.textContent = message;
    wrap.appendChild(el);
    setTimeout(function () {
      el.classList.add("leaving");
      setTimeout(function () { el.remove(); }, 280);
    }, 3400);
  }

  var loadingCount = 0;
  function loading(on) {
    loadingCount = Math.max(0, loadingCount + (on ? 1 : -1));
    var bar = $("#loadingBar");
    if (bar) bar.hidden = loadingCount === 0;
  }

  function emptyHtml(message) {
    return '<div class="empty-state"><span class="big">○</span>' + esc(message || "Nothing here yet.") + "</div>";
  }
  function errorHtml(message) {
    return '<div class="error-state"><span class="big">⚠</span>' + esc(message || "Something went wrong.") + "</div>";
  }
  function skeletonHtml(message) {
    return '<div class="skeleton">' + esc(message || "Loading…") + "</div>";
  }

  /* Render an async section with loading / empty / error states handled. */
  function section(el, promise, render, emptyMessage) {
    if (!el) return Promise.resolve();
    el.innerHTML = skeletonHtml();
    return promise.then(function (data) {
      var html = render(data);
      el.innerHTML = html || emptyHtml(emptyMessage);
      applyRoleGating(el);
      return data;
    }).catch(function (err) {
      el.innerHTML = errorHtml(err && err.message ? err.message : "Request failed.");
      return null;
    });
  }

  function canWrite() { return true; }

  /* Direct access: every control is available, no login/roles. */
  function applyRoleGating(root) {
    $$("[data-write]", root || document).forEach(function (el) {
      el.hidden = false;
      if ("disabled" in el) el.disabled = false;
    });
  }

  function urgencyBadge(urgency) {
    var u = urgency;
    if (typeof u === "string") {
      var s = u.toLowerCase();
      if (s.indexOf("crit") >= 0 || s.indexOf("high") >= 0) return '<span class="badge badge-danger">' + esc(u) + "</span>";
      if (s.indexOf("med") >= 0) return '<span class="badge badge-warn">' + esc(u) + "</span>";
      return '<span class="badge badge-ok">' + esc(u) + "</span>";
    }
    var n = Number(u) || 0;
    var label = "Urgency " + n + "/10";
    if (n >= 9) return '<span class="badge badge-danger">' + label + " · Critical</span>";
    if (n >= 7) return '<span class="badge badge-danger">' + label + "</span>";
    if (n >= 4) return '<span class="badge badge-warn">' + label + "</span>";
    return '<span class="badge badge-ok">' + label + "</span>";
  }

  function statusBadge(status) {
    if (!status) return '<span class="badge">—</span>';
    var s = String(status).toLowerCase();
    var cls = "badge";
    if (s.indexOf("deliver") >= 0 || s.indexOf("done") >= 0 || s.indexOf("complete") >= 0) cls += " badge-ok";
    else if (s.indexOf("dispatch") >= 0 || s.indexOf("transit") >= 0 || s.indexOf("sent") >= 0) cls += " badge-blue";
    else if (s.indexOf("pend") >= 0 || s.indexOf("wait") >= 0) cls += " badge-warn";
    else if (s.indexOf("fail") >= 0 || s.indexOf("cancel") >= 0) cls += " badge-danger";
    return '<span class="' + cls + '">' + esc(status) + "</span>";
  }

  var STAT_ICONS = { Students:"🎓", "Seats Filled":"▤", "Exam Rooms":"🏫", Invigilators:"✓",
    "Relief Centres":"◎", Villages:"⌂", Dispatches:"➤", Clashes:"⚠" };
  function statCard(label, value, note, cls) {
    return '<div class="stat-card ' + (cls || "") + '">' +
      '<span class="stat-ico" aria-hidden="true">' + (STAT_ICONS[label] || "◆") + "</span>" +
      '<div class="stat-label">' + esc(label) + "</div>" +
      '<div class="stat-value">' + esc(fmt(value)) + "</div>" +
      (note ? '<div class="stat-note">' + esc(note) + "</div>" : "") + "</div>";
  }

  function formData(form) {
    var out = {};
    new FormData(form).forEach(function (v, k) {
      var val = typeof v === "string" ? v.trim() : v;
      if (val === "") return;
      var input = form.elements[k];
      if (input && input.type === "number") val = Number(val);
      out[k] = val;
    });
    return out;
  }

  window.Utils = {
    $: $, $$: $$, esc: esc, fmt: fmt, pick: pick, debounce: debounce,
    toast: toast, loading: loading, emptyHtml: emptyHtml, errorHtml: errorHtml,
    skeletonHtml: skeletonHtml, section: section, canWrite: canWrite,
    applyRoleGating: applyRoleGating, urgencyBadge: urgencyBadge,
    statusBadge: statusBadge, statCard: statCard, formData: formData
  };
})();
