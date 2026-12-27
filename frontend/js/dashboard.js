/* AllocateX dashboard + reports + Data Structures panel. Global: window.Dashboard */
(function () {
  "use strict";
  var U = window.Utils, Api = window.Api, T = window.Tables;
  var lastData = null;

  function nameOf(item) {
    if (typeof item === "string") return item;
    return U.pick(item, ["name", "village_name", "center_name", "centre_name", "item", "title", "message", "action"], "—");
  }
  function subOf(item, keys) {
    if (!item || typeof item !== "object") return "";
    var parts = keys.map(function (k) { return item[k]; })
      .filter(function (v) { return v !== undefined && v !== null && v !== ""; });
    return parts.length ? '<span class="sub">' + U.esc(parts.join(" · ")) + "</span>" : "";
  }

  function render(d) {
    lastData = d || {};
    var filled = Number(d.seats_filled) || 0;
    var total = Number(d.seats_total) || 0;
    var pct = total ? Math.round(filled / total * 100) : 0;

    U.$("#dashStats").innerHTML =
      U.statCard("Students", d.students, "registered for exam", "accent") +
      U.statCard("Seats Filled", filled + " / " + total, pct + "% utilised", "dark") +
      U.statCard("Exam Rooms", d.rooms, "available halls") +
      U.statCard("Invigilators", d.invigilators, "on duty roster") +
      U.statCard("Relief Centres", d.relief_centers, "Layyah district") +
      U.statCard("Villages", d.villages, "affected areas") +
      U.statCard("Dispatches", d.dispatches, "relief sent") +
      U.statCard("Clashes", d.clashes, "same-section neighbours", Number(d.clashes) > 0 ? "alert" : "");

    window.Charts.barChart(U.$("#seatsChart"), [
      { label: "Filled", value: filled, color: "#2dd4bf" },
      { label: "Empty", value: Math.max(0, total - filled), color: "rgba(148,184,178,.45)" },
      { label: "Students", value: Number(d.students) || 0, color: "#f5b544" }
    ]);
    U.$("#seatsChartNote").textContent = total
      ? filled + " of " + total + " seats allocated (" + pct + "%)."
      : "Generate a seating plan to see utilisation.";
    window.Charts.barChart(U.$("#countsChart"), [
      { label: "Students", value: Number(d.students) || 0 },
      { label: "Rooms", value: Number(d.rooms) || 0 },
      { label: "Invigilators", value: Number(d.invigilators) || 0 },
      { label: "Centres", value: Number(d.relief_centers) || 0 },
      { label: "Villages", value: Number(d.villages) || 0 },
      { label: "Dispatches", value: Number(d.dispatches) || 0 }
    ]);

    U.$("#lowStockList").innerHTML = T.miniList(d.low_inventory, function (item) {
      var qty = U.pick(item, ["quantity", "qty", "stock", "remaining", "level"]);
      var label = item && item.item ? String(item.item) : nameOf(item);
      return "<li><span>" + U.esc(label) + subOf(item, ["center", "center_name", "centre_name", "location"]) + "</span>" +
        '<span class="badge badge-danger">' + U.esc(qty === undefined ? "LOW" : qty + " left") + "</span></li>";
    }, "All inventory levels are healthy.");

    U.$("#urgentVillages").innerHTML = T.miniList(d.urgent_villages, function (v) {
      return "<li><span>" + U.esc(nameOf(v)) +
        (v && v.population !== undefined ? '<span class="sub">Population ' + U.esc(U.fmt(v.population)) + "</span>" : "") + "</span>" +
        U.urgencyBadge(U.pick(v, ["urgency", "priority", "urgency_level"], "")) + "</li>";
    }, "No urgent villages right now.");

    U.$("#recentActivity").innerHTML = T.miniList(d.recent_activity, function (a) {
      var when = U.pick(a, ["time", "timestamp", "created_at", "at"], "");
      var detail = (a && typeof a === "object") ? U.pick(a, ["detail", "message"], "") : "";
      return "<li><span>" + U.esc(detail || nameOf(a)) + "</span>" +
        (when ? '<span class="badge">' + U.esc(String(when).slice(0, 16).replace("T", " ")) + "</span>" : "") + "</li>";
    }, "No recent activity.");

    var clashEl = U.$("#dashClashes");
    if (Number(d.clashes) > 0) {
      clashEl.innerHTML = '<div class="card"><div class="card-head"><h4>⚠ Seating Clashes</h4>' +
        '<span class="badge badge-danger">' + U.esc(d.clashes) + "</span></div>" +
        '<p class="muted">' + U.esc(d.clashes) + " same-section neighbour pair(s) remain. " +
        "Add rooms or regenerate with a different seed to reduce clashes.</p></div>";
    } else {
      clashEl.innerHTML = "";
    }
  }

  function load() {
    var stats = U.$("#dashStats");
    if (stats && !lastData) stats.innerHTML = U.skeletonHtml("Loading dashboard…");
    return Api.get("/api/dashboard").then(render).catch(function (err) {
      if (stats) stats.innerHTML = U.errorHtml(err.message);
      U.toast(err.message, "error");
    });
  }

  /* ---------------- Reports ---------------- */
  function renderSummary(d) {
    d = d || {};
    var skip = { recent_activity: 1, low_inventory: 1, urgent_villages: 1 };
    var cards = "", rows = [];
    Object.keys(d).forEach(function (k) {
      var v = d[k];
      if (skip[k] || v === null || typeof v === "object") return;
      var label = k.replace(/_/g, " ").replace(/\b\w/g, function (c) { return c.toUpperCase(); });
      cards += U.statCard(label, v, "");
      rows.push({ metric: label, value: v });
    });
    U.$("#reportStats").innerHTML = cards || U.emptyHtml("No summary metrics returned.");
    U.$("#reportDetail").innerHTML = T.renderTable(
      [{ label: "Metric", key: "metric" }, { label: "Value", key: "value" }],
      rows, "No summary detail available.");
    U.applyRoleGating(document);
  }

  function loadReports() {
    var el = U.$("#reportStats");
    el.innerHTML = U.skeletonHtml("Loading report summary…");
    return Api.get("/api/reports/summary").then(renderSummary).catch(function (err) {
      el.innerHTML = U.errorHtml(err.message);
      U.$("#reportDetail").innerHTML = "";
    });
  }

  /* ---------------- Data Structures panel ---------------- */
  var DS = [
    { name: "Hash Map", where: "Roll-number → seat lookup (“Find My Seat”). The hash bucket is shown in the result so the hashing is visible, not hidden.",
      complexity: "Insert / Search / Delete: O(1) average, O(n) worst" },
    { name: "Queue (FIFO)", where: "Exam-day check-in: students enter the waiting queue and are checked in strictly first-in, first-out.",
      complexity: "Enqueue / Dequeue: O(1)" },
    { name: "Priority Queue (Heap)", where: "Flood relief dispatch: the most urgent village is always served first, regardless of arrival order.",
      complexity: "Insert: O(log n) · Extract-max: O(log n)" },
    { name: "Graph (Adjacency List)", where: "Layyah road network: relief centres and villages are vertices, roads with distances are weighted edges.",
      complexity: "Space: O(V + E) · Neighbours: O(degree)" },
    { name: "Dijkstra's Algorithm", where: "Shortest route from a relief centre to a village, using a min-heap over the road graph.",
      complexity: "O((V + E) log V) with binary heap" },
    { name: "MST — Kruskal + Union-Find", where: "Cheapest road network connecting every centre and village; union-find rejects edges that form cycles.",
      complexity: "O(E log E) sort + near O(1) union/find" },
    { name: "Binary Search Tree", where: "Students kept ordered by roll number for sorted listing and range-style searching.",
      complexity: "Search / Insert: O(log n) average, O(n) worst" },
    { name: "Stack (LIFO)", where: "Undo support for allocation actions — the last action taken is the first one reversed.",
      complexity: "Push / Pop / Peek: O(1)" },
    { name: "Trie (Prefix Tree)", where: "Instant student search: typing a name or roll prefix walks the trie instead of scanning every student.",
      complexity: "Search: O(k) where k = prefix length" },
    { name: "Sorting (Merge / Quick Sort)", where: "Students by name/roll/section, villages by urgency, dispatch plan by priority score.",
      complexity: "Merge sort O(n log n) stable · Quick sort O(n log n) average" },
    { name: "Greedy Allocation + Shuffle", where: "Seating generation: seeded shuffle, then greedy placement avoiding same-section neighbours; clash count reported honestly.",
      complexity: "O(students × seats checked) placement" },
    { name: "Arrays / 2D Grid", where: "Each exam room is a rows × cols seat grid; neighbour checks read the four adjacent cells.",
      complexity: "Access: O(1) · Neighbour check: O(1)" }
  ];

  function renderDs() {
    var grid = U.$("#dsGrid");
    if (!grid || grid.dataset.done) return;
    grid.dataset.done = "1";
    grid.innerHTML = DS.map(function (d) {
      return '<article class="ds-card"><h4><span>◆</span> ' + U.esc(d.name) + "</h4>" +
        '<p class="where"><strong>Where used:</strong> ' + U.esc(d.where) + "</p>" +
        '<div class="complexity">' + U.esc(d.complexity) + "</div></article>";
    }).join("");
  }

  window.Dashboard = { load: load, loadReports: loadReports, renderDs: renderDs };
})();
