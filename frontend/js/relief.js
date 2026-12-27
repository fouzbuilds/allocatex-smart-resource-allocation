/* AllocateX flood relief module — centres, villages, graph, Dijkstra route,
   Kruskal MST, priority dispatch. Global: window.Relief */
(function () {
  "use strict";
  var U = window.Utils, Api = window.Api, T = window.Tables;
  var cache = { centers: [], villages: [], nodes: [] };

  function itemsOf(data, keys) {
    if (Array.isArray(data)) return data;
    if (!data) return [];
    for (var i = 0; i < (keys || ["items"]).length; i++) {
      if (Array.isArray(data[keys[i]])) return data[keys[i]];
    }
    return [];
  }
  function idOf(x) { return U.pick(x, ["id", "village_id", "center_id", "centre_id"]); }
  function nameOf(x) { return U.pick(x, ["name", "village_name", "center_name", "centre_name"], "—"); }

  /* ---------- Centres + inventory ---------- */
  var STOCK_FIELDS = [
    ["food", "Food kits"], ["water", "Water (L)"], ["medicine", "Medicine kits"],
    ["tents", "Tents"], ["food_kits", "Food kits"], ["medicine_kits", "Medicine kits"],
    ["water_liters", "Water (L)"], ["blankets", "Blankets"]
  ];
  function stockRows(center, lowSet) {
    var inv = center.inventory || center.stock || center;
    var rows = STOCK_FIELDS.filter(function (f) { return inv[f[0]] !== undefined; });
    if (!rows.length && inv && typeof inv === "object") {
      rows = Object.keys(inv).filter(function (k) { return typeof inv[k] === "number"; })
        .map(function (k) { return [k, k.replace(/_/g, " ")]; });
    }
    if (!rows.length) return '<p class="muted">No inventory recorded.</p>';
    var max = Math.max.apply(null, rows.map(function (f) { return Number(inv[f[0]]) || 0; }).concat([1]));
    return rows.map(function (f) {
      var qty = Number(inv[f[0]]) || 0;
      var low = qty <= 20 || lowSet[nameOf(center) + ":" + f[0]] || lowSet[f[0] + ":" + nameOf(center)];
      return '<div class="inv-row"><span>' + U.esc(f[1]) + '</span>' +
        '<span class="inv-bar"><span class="inv-fill' + (low ? " low" : "") +
        '" style="display:block;width:' + Math.max(2, Math.round(qty / max * 100)) + '%"></span></span>' +
        "<strong>" + U.esc(U.fmt(qty)) + "</strong></div>";
    }).join("");
  }

  function renderCenters(centers, lowInventory) {
    cache.centers = centers;
    var lowSet = {};
    (lowInventory || []).forEach(function (item) {
      if (item && typeof item === "object") {
        lowSet[nameOf(item) + ":" + U.pick(item, ["item", "field", "resource"], "")] = 1;
      }
    });
    var wrap = U.$("#centersWrap");
    if (!centers.length) {
      wrap.innerHTML = '<div class="card">' + U.emptyHtml("No relief centres yet. Add one below.") + "</div>";
      return;
    }
    wrap.innerHTML = '<div class="grid-2">' + centers.map(function (c) {
      return '<div class="card"><div class="card-head"><h4>' + U.esc(nameOf(c)) + "</h4>" +
        T.deleteBtn("/api/relief/centers", idOf(c)) + "</div>" +
        (U.pick(c, ["location", "address"], "")
          ? '<p class="muted">📍 ' + U.esc(U.pick(c, ["location", "address"])) + "</p>" : "") +
        stockRows(c, lowSet) + "</div>";
    }).join("") + "</div>";
    U.applyRoleGating(wrap);
    fillRouteSelects();
  }

  function loadCenters() {
    var wrap = U.$("#centersWrap");
    wrap.innerHTML = U.skeletonHtml("Loading relief centres…");
    return Api.get("/api/inventory").then(function (data) {
      renderCenters(itemsOf(data, ["centers", "centres", "items"]), (data && data.low_inventory) || []);
    }).catch(function () {
      /* Fallback: plain centres CRUD list if inventory endpoint differs. */
      return Api.get("/api/relief/centers").then(function (data) {
        renderCenters(itemsOf(data, ["items", "centers", "centres"]), []);
      }).catch(function (err) { wrap.innerHTML = '<div class="card">' + U.errorHtml(err.message) + "</div>"; });
    });
  }

  /* ---------- Villages ---------- */
  function renderVillages(villages) {
    cache.villages = villages;
    U.$("#villagesCount").textContent = villages.length + " villages";
    U.$("#villagesTableWrap").innerHTML = T.renderTable([
      { label: "Village", render: function (v) { return "<strong>" + U.esc(nameOf(v)) + "</strong>"; } },
      { label: "Population", render: function (v) { return U.esc(U.fmt(U.pick(v, ["population", "people"], "—"))); } },
      { label: "Urgency", render: function (v) { return U.urgencyBadge(U.pick(v, ["urgency", "urgency_level", "priority"], "")); } },
      { label: "Needs (F/W/M/T)", render: function (v) {
          if (v.food_needed === undefined) return U.esc(U.pick(v, ["need", "primary_need", "needs"], "—"));
          return '<span class="mono">' + U.esc([v.food_needed, v.water_needed, v.medicine_needed, v.tents_needed]
            .map(function (x) { return x === undefined ? 0 : x; }).join(" / ")) + "</span>"; } },
      { label: "Status", render: function (v) { return v.status ? U.statusBadge(v.status) : "—"; } },
      { label: "", render: function (v) { return T.deleteBtn("/api/relief/villages", idOf(v)); } }
    ], villages, "No villages yet. Add an affected village below.");
    U.applyRoleGating(document);
    fillRouteSelects();
  }
  function loadVillages() {
    return U.section(U.$("#villagesTableWrap"), Api.get("/api/relief/villages"), function (data) {
      renderVillages(itemsOf(data, ["items", "villages"]));
      return U.$("#villagesTableWrap").innerHTML;
    });
  }

  /* ---------- Graph / route / MST ---------- */
  function nodeLabel(n) {
    if (typeof n === "string" || typeof n === "number") return String(n);
    return String(U.pick(n, ["name", "id", "label"], "—"));
  }
  function fillRouteSelects() {
    var sources = cache.centers.length ? cache.centers
      : cache.nodes.filter(function (n) { return !n.type || n.type === "center"; });
    var targets = cache.villages.length ? cache.villages
      : cache.nodes.filter(function (n) { return !n.type || n.type === "village"; });
    function valueOf(x) {
      return (typeof x === "object" && x) ? U.pick(x, ["name", "id"], nodeLabel(x)) : x;
    }
    function options(list, placeholder) {
      if (!list.length) return '<option value="">' + U.esc(placeholder) + "</option>";
      return list.map(function (x) {
        return '<option value="' + U.esc(valueOf(x)) + '">' + U.esc(nodeLabel(x)) + "</option>";
      }).join("");
    }
    function fill(select, list, placeholder, preferred) {
      if (!select) return;
      var current = select.value;
      select.innerHTML = options(list, placeholder);
      var values = list.map(valueOf);
      if (values.indexOf(current) !== -1) select.value = current;
      else if (values.indexOf(preferred) !== -1) select.value = preferred;
      else if (values.length) select.value = values[0];
    }
    fill(U.$("#routeSource"), sources, "No relief centre yet", "Layyah City");
    fill(U.$("#routeTarget"), targets, "No village yet", "Basti Ahmad Wala");
  }

  function loadGraph() {
    return U.section(U.$("#graphWrap"), Api.get("/api/relief/graph"), function (data) {
      data = data || {};
      cache.nodes = data.nodes || [];
      var edges = data.edges || [];
      U.$("#graphCount").textContent = cache.nodes.length + " nodes · " + edges.length + " roads";
      fillRouteSelects();
      var isolated = data.isolated_nodes || data.disconnected_nodes || [];
      var note = isolated.length
        ? '<p class="muted">Disconnected (no road yet): ' +
          U.esc(isolated.join(", ")) + "</p>" : "";
      return note + T.renderTable([
        { label: "From", render: function (e) { return "<strong>" + U.esc(nodeLabel(U.pick(e, ["source", "from", "u", "start"], "—"))) + "</strong>"; } },
        { label: "To", render: function (e) { return U.esc(nodeLabel(U.pick(e, ["target", "to", "v", "end"], "—"))); } },
        { label: "Distance", render: function (e) {
            var d = U.pick(e, ["distance", "weight", "km", "distance_km"], "—");
            return '<span class="mono">' + U.esc(d) + (d === "—" ? "" : " km") + "</span>"; } }
      ], edges, "No roads in the graph yet.");
    });
  }

  function findRoute(source, target) {
    var el = U.$("#routeResult");
    if (!source || !target) {
      el.innerHTML = U.emptyHtml("Select a relief centre and a village first.");
      return Promise.resolve();
    }
    el.innerHTML = U.skeletonHtml("Running Dijkstra…");
    var path = "/api/relief/route" + Api.query({ source: source, target: target });
    return Api.get(path).then(function (d) {
      d = d || {};
      var route = d.path || d.route || [];
      if (!route.length) {
        el.innerHTML = U.emptyHtml("No route found between these locations.");
        return;
      }
      var line = route.map(function (n, i) {
        var cls = (i === 0 || i === route.length - 1) ? "path-node end" : "path-node";
        return '<span class="' + cls + '">' + U.esc(nodeLabel(n)) + "</span>";
      }).join('<span class="path-arrow">→</span>');
      el.innerHTML = '<div class="result-box"><h5>Shortest Route (Dijkstra)</h5>' +
        '<div class="path-line">' + line + "</div>" +
        '<p>Total distance: <strong>' + U.esc(U.pick(d, ["distance", "total_distance", "total"], "—")) +
        " km</strong> · " + (route.length - 1) + " road segment(s)</p></div>";
    }).catch(function (err) {
      el.innerHTML = U.emptyHtml(err.message || "No road route found yet.");
    });
  }

  function loadMst() {
    return U.section(U.$("#mstWrap"), Api.get("/api/relief/mst"), function (data) {
      data = data || {};
      var edges = data.edges || data.mst || [];
      var total = U.pick(data, ["total_weight", "total", "total_distance"], null);
      if (total === null) {
        total = edges.reduce(function (s, e) {
          return s + (Number(U.pick(e, ["weight", "distance", "km"], 0)) || 0);
        }, 0);
      }
      var table = T.renderTable([
        { label: "From", render: function (e) { return U.esc(nodeLabel(U.pick(e, ["source", "from", "u", "start"], "—"))); } },
        { label: "To", render: function (e) { return U.esc(nodeLabel(U.pick(e, ["target", "to", "v", "end"], "—"))); } },
        { label: "km", render: function (e) { return '<span class="mono">' + U.esc(U.pick(e, ["weight", "distance", "km"], "—")) + "</span>"; } }
      ], edges, "MST not available yet.");
      var disconnected = data.disconnected_nodes || [];
      var summary = disconnected.length
        ? edges.length + " edge(s) connect the main network. Disconnected: " +
          U.esc(disconnected.join(", ")) + "."
        : edges.length + " edge(s) connect all locations.";
      return table + '<p style="margin-top:.7rem">Total network length: <strong>' +
        U.esc(U.fmt(total)) + " km</strong> · " + summary + "</p>";
    });
  }

  /* ---------- Dispatch ---------- */
  function renderPlan(items) {
    U.$("#dispatchPlanWrap").innerHTML = T.renderTable([
      { label: "#", render: function (v, i) { return ""; } },
      { label: "Village", render: function (v) { return "<strong>" + U.esc(nameOf(v)) + "</strong>"; } },
      { label: "Urgency", render: function (v) { return U.urgencyBadge(U.pick(v, ["urgency", "urgency_level"], "")); } },
      { label: "Population", render: function (v) { return U.esc(U.fmt(U.pick(v, ["population"], "—"))); } },
      { label: "Needs (F/W/M/T)", render: function (v) {
          if (v.food_needed === undefined) return U.esc(U.pick(v, ["need", "primary_need"], "—"));
          return '<span class="mono">' + U.esc([v.food_needed, v.water_needed, v.medicine_needed, v.tents_needed]
            .map(function (x) { return x === undefined ? 0 : x; }).join(" / ")) + "</span>"; } },
      { label: "From Centre", render: function (v) { return U.esc(U.pick(v, ["center_name", "centre_name", "nearest_center", "source"], "—")); } },
      { label: "Distance", render: function (v) {
          var d = U.pick(v, ["distance", "distance_km"], null);
          return d === null ? "—" : U.esc(d) + " km"; } },
      { label: "Action", render: function (v) {
          var id = U.pick(v, ["village_id", "id"]);
          if (id === undefined || id === null) return "—";
          return '<button type="button" class="btn btn-small btn-primary" data-write data-dispatch="' +
            U.esc(id) + '">Dispatch ➤</button>'; } }
    ], items, "Dispatch plan is empty — no villages waiting for relief.");
    /* Fill rank numbers (priority queue order) after render. */
    U.$$("#dispatchPlanWrap tbody tr").forEach(function (tr, i) {
      if (tr.cells[0]) tr.cells[0].innerHTML = '<span class="badge ' + (i === 0 ? "badge-danger" : "") + '">' + (i + 1) + "</span>";
    });
    U.applyRoleGating(document);
  }
  function loadDispatchPlan() {
    return U.section(U.$("#dispatchPlanWrap"), Api.get("/api/relief/dispatch/plan"), function (data) {
      renderPlan(itemsOf(data, ["items", "plan", "villages"]));
      return U.$("#dispatchPlanWrap").innerHTML;
    });
  }

  function renderHistory(items) {
    U.$("#dispatchCount").textContent = items.length + " dispatches";
    U.$("#dispatchHistoryWrap").innerHTML = T.renderTable([
      { label: "Village", render: function (d) { return "<strong>" + U.esc(U.pick(d, ["village_name", "village", "name"], "—")) + "</strong>"; } },
      { label: "From Centre", render: function (d) { return U.esc(U.pick(d, ["center_name", "centre_name", "center", "source"], "—")); } },
      { label: "Items Sent (F/W/M/T)", render: function (d) {
          if (d.food !== undefined) {
            return '<span class="mono">' + U.esc([d.food, d.water, d.medicine, d.tents]
              .map(function (x) { return x === undefined ? 0 : x; }).join(" / ")) + "</span>";
          }
          var items = U.pick(d, ["items", "quantity", "qty", "supplies"], null);
          if (items && typeof items === "object") {
            return U.esc(Object.keys(items).map(function (k) { return k.replace(/_/g, " ") + ": " + items[k]; }).join(", "));
          }
          return U.esc(items === null ? "—" : items); } },
      { label: "Distance", render: function (d) {
          var dist = U.pick(d, ["distance", "distance_km"], null);
          return dist === null ? "—" : U.esc(dist) + " km"; } },
      { label: "Status", render: function (d) { return U.statusBadge(U.pick(d, ["status"], "dispatched")); } },
      { label: "Date", render: function (d) {
          var t = U.pick(d, ["created_at", "dispatched_at", "date", "time"], "");
          return U.esc(t ? String(t).slice(0, 16).replace("T", " ") : "—"); } }
    ], items, "No dispatches yet. Dispatch to the top-priority village above.");
  }
  function loadDispatchHistory() {
    return U.section(U.$("#dispatchHistoryWrap"), Api.get("/api/relief/dispatches"), function (data) {
      renderHistory(itemsOf(data, ["items", "dispatches"]));
      return U.$("#dispatchHistoryWrap").innerHTML;
    });
  }

  function dispatch(villageId, btn) {
    if (btn) btn.disabled = true;
    var id = isNaN(Number(villageId)) ? villageId : Number(villageId);
    return Api.post("/api/relief/dispatch", { village_id: id }).then(function (data) {
      var d = (data && data.dispatch) || data || {};
      U.toast("Dispatched to " + U.pick(d, ["village_name", "village"], "village") + ".", "success");
      return Promise.all([loadDispatchPlan(), loadDispatchHistory(), loadCenters()]);
    }).catch(function (err) {
      U.toast(err.message, "error");
      if (btn) btn.disabled = false;
    });
  }

  function loadRelief() {
    return Promise.all([loadCenters(), loadVillages(), loadGraph(), loadMst()]);
  }
  function loadDispatch() {
    return Promise.all([loadDispatchPlan(), loadDispatchHistory(), loadCenters(), loadVillages()]);
  }

  window.Relief = {
    loadRelief: loadRelief, loadDispatch: loadDispatch, loadCenters: loadCenters,
    loadVillages: loadVillages, findRoute: findRoute, dispatch: dispatch
  };
})();
