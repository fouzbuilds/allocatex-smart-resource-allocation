/* AllocateX seating module. Global: window.Seating */
(function () {
  "use strict";
  var U = window.Utils, Api = window.Api, T = window.Tables;
  var state = { page: 1, pageSize: 20, search: "", sort: "", total: 0, highlightRoll: "" };

  function sectionClass(section, map) {
    if (!section) return "";
    if (!(section in map)) map[section] = Object.keys(map).length % 6;
    return "sec-" + map[section];
  }

  function renderPlan(data) {
    data = data || {};
    var rooms = data.rooms || [];
    var allocated = U.pick(data, ["allocated", "seats_filled"], null);
    var unallocated = U.pick(data, ["unallocated"], null);
    var clashes = U.pick(data, ["clashes"], null);
    var totalSeats = rooms.reduce(function (sum, r) {
      return sum + (Number(r.rows) || 0) * (Number(r.cols) || 0);
    }, 0);
    if (allocated === null) {
      allocated = rooms.reduce(function (sum, r) {
        return sum + (r.seats || []).filter(function (s) { return s && (s.roll || s.name); }).length;
      }, 0);
    }
    U.$("#seatingSummary").innerHTML =
      U.statCard("Allocated", allocated, "students seated", "accent") +
      U.statCard("Unallocated", unallocated === null ? 0 : unallocated, "no seat available",
        Number(unallocated) > 0 ? "alert" : "") +
      U.statCard("Clashes", clashes === null ? 0 : clashes, "same-section neighbours",
        Number(clashes) > 0 ? "alert" : "") +
      U.statCard("Rooms Used", rooms.length, totalSeats + " total seats", "dark");

    var wrap = U.$("#roomGrids");
    if (!rooms.length) {
      wrap.innerHTML = '<div class="card">' + U.emptyHtml("No seating plan yet. Click “Generate Seating”.") + "</div>";
      return data;
    }
    var secMap = {};
    var legendSections = {};
    rooms.forEach(function (r) {
      (r.seats || []).forEach(function (s) { if (s && s.section) legendSections[s.section] = 1; });
    });
    var legend = '<div class="legend">' + Object.keys(legendSections).sort().map(function (sec) {
      return '<span class="seat ' + sectionClass(sec, secMap) + '">Section ' + U.esc(sec) + "</span>";
    }).join("") + '<span class="seat empty">Empty seat</span></div>';

    wrap.innerHTML = legend + rooms.map(function (room) {
      var rows = Number(room.rows) || 0, cols = Number(room.cols) || 0;
      var byPos = {};
      (room.seats || []).forEach(function (s) {
        if (s) byPos[(Number(s.row) || 0) + ":" + (Number(s.col) || 0)] = s;
      });
      var cells = "";
      for (var r = 1; r <= rows; r++) {
        for (var c = 1; c <= cols; c++) {
          var s = byPos[r + ":" + c] || byPos[(r - 1) + ":" + (c - 1)] || null;
          if (!s || (!s.roll && !s.name)) {
            cells += '<div class="seat empty"><span class="seat-no">—</span>' +
              '<span class="seat-name">Empty</span><span class="seat-roll">R' + r + " C" + c + "</span></div>";
          } else {
            var hl = state.highlightRoll && String(s.roll).toLowerCase() === state.highlightRoll.toLowerCase()
              ? " highlight" : "";
            cells += '<div class="seat ' + sectionClass(s.section, secMap) + hl + '" title="' +
              U.esc((s.name || "") + " · " + (s.roll || "") + " · Section " + (s.section || "")) + '">' +
              '<span class="seat-no">' + U.esc(U.pick(s, ["seat_no", "seat"], "R" + r + "C" + c)) + "</span>" +
              '<span class="seat-name">' + U.esc(s.name || "—") + "</span>" +
              '<span class="seat-roll">' + U.esc(s.roll || "") + "</span></div>";
          }
        }
      }
      var filled = (room.seats || []).filter(function (s) { return s && (s.roll || s.name); }).length;
      return '<div class="room-block"><div class="card-head"><h4>' +
        U.esc(U.pick(room, ["room_name", "name"], "Room")) + "</h4>" +
        '<span class="badge badge-soft">' + filled + " / " + (rows * cols) + " seats · " +
        rows + "×" + cols + '</span></div><div class="board">BOARD / FRONT</div>' +
        '<div class="seat-grid" style="grid-template-columns:repeat(' + Math.max(cols, 1) + ',minmax(74px,1fr))">' +
        cells + "</div></div>";
    }).join("");
    return data;
  }

  function loadPlan() {
    var wrap = U.$("#roomGrids");
    wrap.innerHTML = U.skeletonHtml("Loading seating plan…");
    return Api.get("/api/seating/plan").then(renderPlan).catch(function (err) {
      wrap.innerHTML = '<div class="card">' + U.emptyHtml("No seating plan yet. Click “Generate Seating”.") + "</div>";
      U.$("#seatingSummary").innerHTML = "";
      return null;
    });
  }

  function generate() {
    var seed = Number(U.$("#seedInput").value);
    if (isNaN(seed)) seed = 42;
    var btn = U.$("#generateBtn");
    btn.disabled = true;
    U.$("#roomGrids").innerHTML = U.skeletonHtml("Generating seating plan (seed " + seed + ")…");
    return Api.post("/api/seating/generate", { seed: seed }).then(function (data) {
      renderPlan(data);
      U.toast("Seating generated: " + U.fmt(U.pick(data, ["allocated"], "?")) + " allocated, " +
        U.fmt(U.pick(data, ["clashes"], 0)) + " clash(es).", "success");
      if (data && data.duties) renderDuties({ duties: data.duties });
    }).catch(function (err) {
      U.$("#roomGrids").innerHTML = '<div class="card">' + U.errorHtml(err.message) + "</div>";
      U.toast(err.message, "error");
    }).finally(function () { btn.disabled = false; U.applyRoleGating(document); });
  }

  function searchRoll(roll) {
    var el = U.$("#rollResult");
    el.innerHTML = U.skeletonHtml("Hashing roll number…");
    return Api.get("/api/seating/search/" + encodeURIComponent(roll)).then(function (d) {
      d = d || {};
      var st = d.student || {};
      state.highlightRoll = U.pick(st, ["roll", "roll_no"], roll);
      var nbRaw = d.neighbours || d.neighbors || [];
      var neighbours = Array.isArray(nbRaw) ? nbRaw
        : Object.keys(nbRaw).filter(function (k) { return nbRaw[k]; })
            .map(function (k) { var n = nbRaw[k]; n.direction = k; return n; });
      var nbHtml = neighbours.length
        ? '<ul class="mini-list">' + neighbours.map(function (n) {
            if (!n) return "";
            return "<li><span>" + U.esc(U.pick(n, ["name"], "—")) +
              '<span class="sub">' + U.esc(U.pick(n, ["roll", "roll_no"], "")) +
              (n.section ? " · Section " + U.esc(n.section) : "") + "</span></span>" +
              '<span class="badge">' + U.esc(U.pick(n, ["seat_no", "position", "direction"], "neighbour")) + "</span></li>";
          }).join("") + "</ul>"
        : U.emptyHtml("No neighbours — corner/edge seat or empty adjacent seats.");
      el.innerHTML = '<div class="result-box"><h5>✓ Seat Found</h5><div class="kv">' +
        "<div><small>Student</small><strong>" + U.esc(U.pick(st, ["name"], "—")) + "</strong></div>" +
        "<div><small>Roll</small><strong class=\"mono\">" + U.esc(state.highlightRoll) + "</strong></div>" +
        "<div><small>Section</small><strong>" + U.esc(U.pick(st, ["section"], "—")) + "</strong></div>" +
        "<div><small>Room</small><strong>" + U.esc(U.pick(d, ["room_name", "room"], "—")) + "</strong></div>" +
        "<div><small>Seat No</small><strong>" + U.esc(U.pick(d, ["seat_no", "seat"], "—")) + "</strong></div>" +
        "<div><small>Row / Col</small><strong>" + U.esc(U.pick(d, ["row"], "—")) + " / " +
          U.esc(U.pick(d, ["col", "column"], "—")) + "</strong></div>" +
        "<div><small>Hash Bucket</small><strong class=\"mono\">" +
          U.esc(U.pick(d, ["hash_bucket", "bucket"], "—")) + "</strong></div>" +
        "</div><h5>Neighbours</h5>" + nbHtml + "</div>";
      loadPlan();
    }).catch(function (err) {
      el.innerHTML = U.errorHtml(err.message);
    });
  }

  function itemsOf(data) {
    if (Array.isArray(data)) return { items: data, total: data.length };
    return { items: (data && data.items) || [], total: (data && data.total) || ((data && data.items) || []).length };
  }

  function loadStudents() {
    var wrap = U.$("#studentsTableWrap");
    var path = "/api/students" + Api.query({
      search: state.search, sort: state.sort, page: state.page, page_size: state.pageSize
    });
    return U.section(wrap, Api.get(path), function (data) {
      var res = itemsOf(data);
      state.total = res.total;
      var pages = Math.max(1, Math.ceil(state.total / state.pageSize));
      if (state.page > pages) state.page = pages;
      U.$("#studentsCount").textContent = state.total + " students";
      U.$("#studentsPageInfo").textContent = "Page " + state.page + " of " + pages;
      U.$("#studentsPrev").disabled = state.page <= 1;
      U.$("#studentsNext").disabled = state.page >= pages;
      return T.renderTable([
        { label: "Name", render: function (s) { return "<strong>" + U.esc(U.pick(s, ["name"], "—")) + "</strong>"; } },
        { label: "Roll", render: function (s) { return '<span class="mono">' + U.esc(U.pick(s, ["roll", "roll_no"], "—")) + "</span>"; } },
        { label: "Section", render: function (s) { return '<span class="badge badge-soft">' + U.esc(U.pick(s, ["section"], "—")) + "</span>"; } },
        { label: "Program", render: function (s) { return U.esc(U.pick(s, ["program", "course", "subject"], "—")); } },
        { label: "", render: function (s) { return T.deleteBtn("/api/students", s.id); } }
      ], res.items, "No students match. Add students or clear the search.");
    });
  }

  function loadRooms() {
    return U.section(U.$("#roomsTableWrap"), Api.get("/api/rooms"), function (data) {
      var res = itemsOf(data);
      U.$("#roomsCount").textContent = res.total + " rooms";
      return T.renderTable([
        { label: "Room", render: function (r) { return "<strong>" + U.esc(U.pick(r, ["name", "room_name"], "—")) + "</strong>"; } },
        { label: "Grid", render: function (r) { return U.esc((r.rows || "?") + " × " + (r.cols || "?")); } },
        { label: "Capacity", render: function (r) {
            return U.esc(U.pick(r, ["capacity"], (Number(r.rows) || 0) * (Number(r.cols) || 0) || "—")); } },
        { label: "Building", render: function (r) { return U.esc(U.pick(r, ["building", "location"], "—")); } },
        { label: "", render: function (r) { return T.deleteBtn("/api/rooms", r.id); } }
      ], res.items, "No rooms yet. Add an exam room below.");
    });
  }

  function loadInvigilators() {
    return U.section(U.$("#invigTableWrap"), Api.get("/api/invigilators"), function (data) {
      var res = itemsOf(data);
      U.$("#invigCount").textContent = res.total + " invigilators";
      return T.renderTable([
        { label: "Name", render: function (p) { return "<strong>" + U.esc(U.pick(p, ["name"], "—")) + "</strong>"; } },
        { label: "Department", render: function (p) { return U.esc(U.pick(p, ["department", "dept"], "—")); } },
        { label: "Experience", render: function (p) { return U.esc(U.pick(p, ["experience"], "—")) + " yrs"; } },
        { label: "Duties Done", render: function (p) { return U.esc(U.pick(p, ["duties"], "—")); } },
        { label: "", render: function (p) { return T.deleteBtn("/api/invigilators", p.id); } }
      ], res.items, "No invigilators yet. Add one below.");
    });
  }

  function createAndReload(path, payload, reload, successMsg, form) {
    return Api.post(path, payload).then(function () {
      U.toast(successMsg, "success");
      if (form) form.reset();
      return reload();
    }).catch(function (err) { U.toast(err.message, "error"); });
  }

  function personName(p) {
    if (!p) return "—";
    if (typeof p === "string") return p;
    return U.pick(p, ["name", "invigilator_name"], "—");
  }
  function renderDuties(data) {
    var duties = (data && data.duties) || (Array.isArray(data) ? data : []);
    U.$("#dutiesWrap").innerHTML = T.renderTable([
      { label: "Room", render: function (d) { return "<strong>" + U.esc(U.pick(d, ["room_name", "room"], "—")) + "</strong>"; } },
      { label: "Chief Invigilator", render: function (d) {
          return '<span class="badge badge-blue">Chief</span> ' + U.esc(personName(d.chief)); } },
      { label: "Assistant", render: function (d) { return U.esc(personName(d.assistant)); } }
    ], duties, "No duties allocated yet. Click “Allocate Duties”.");
    U.applyRoleGating(document);
  }
  function loadDuties() {
    return U.section(U.$("#dutiesWrap"), Api.get("/api/seating/duties"), function (data) {
      renderDuties(data);
      return U.$("#dutiesWrap").innerHTML;
    });
  }
  function allocateDuties() {
    return Api.post("/api/seating/duties/allocate", {}).then(function (data) {
      if (data && (data.duties || Array.isArray(data))) renderDuties(data);
      else loadDuties();
      U.toast("Invigilation duties allocated.", "success");
    }).catch(function (err) { U.toast(err.message, "error"); });
  }

  function personLine(p, front) {
    var name = typeof p === "string" ? p : U.pick(p, ["name"], "—");
    var roll = typeof p === "object" && p ? U.pick(p, ["roll", "roll_no"], "") : "";
    var seat = typeof p === "object" && p ? U.pick(p, ["seat_no", "room_name", "room"], "") : "";
    return '<li class="' + (front ? "front" : "") + '"><span>' + U.esc(name) +
      (roll ? '<span class="sub mono">' + U.esc(roll) + "</span>" : "") + "</span>" +
      (front ? '<span class="badge badge-dark">FRONT →</span>'
             : (seat ? '<span class="badge">' + U.esc(seat) + "</span>" : "")) + "</li>";
  }
  function renderCheckin(data) {
    data = data || {};
    var waiting = data.waiting || [], checked = data.checked || [];
    U.$("#waitingCount").textContent = waiting.length + " waiting";
    U.$("#checkedCount").textContent = checked.length + " checked in";
    U.$("#waitingList").innerHTML = T.miniList(waiting, function (p, i) {
      return personLine(p, i === 0);
    }, "Queue is empty — everyone is checked in.");
    U.$("#checkedList").innerHTML = T.miniList(checked, function (p) {
      return personLine(p, false);
    }, "Nobody checked in yet.");
    U.applyRoleGating(document);
  }
  function loadCheckin() {
    return Api.get("/api/seating/checkin").then(function (data) {
      /* Initialise an empty check-in queue on first load. */
      var waiting = (data && data.waiting) || [];
      var checked = (data && data.checked) || [];
      if (!waiting.length && !checked.length) {
        return Api.post("/api/seating/checkin/reset", {}).then(renderCheckin);
      }
      renderCheckin(data);
    }).catch(function (err) {
      U.$("#waitingList").innerHTML = U.errorHtml(err.message);
    });
  }
  function checkinNext() {
    return Api.post("/api/seating/checkin/next", {}).then(function (data) {
      if (data && (data.waiting || data.checked)) renderCheckin(data);
      else loadCheckin();
      var who = data && U.pick(data, ["checked_student", "checked_in", "student", "next"], null);
      if (who) U.toast("Checked in: " + personName(who), "success");
      else U.toast("Queue is empty — nobody left to check in.", "error");
    }).catch(function (err) { U.toast(err.message, "error"); });
  }
  function checkinReset() {
    return Api.post("/api/seating/checkin/reset", {}).then(function (data) {
      if (data && (data.waiting || data.checked)) renderCheckin(data);
      else loadCheckin();
      U.toast("Check-in queue reset.", "success");
    }).catch(function (err) { U.toast(err.message, "error"); });
  }

  window.Seating = {
    state: state, loadPlan: loadPlan, generate: generate, searchRoll: searchRoll,
    loadStudents: loadStudents, loadRooms: loadRooms, loadInvigilators: loadInvigilators,
    createAndReload: createAndReload, loadDuties: loadDuties, allocateDuties: allocateDuties,
    loadCheckin: loadCheckin, checkinNext: checkinNext, checkinReset: checkinReset
  };
})();
