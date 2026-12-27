/* AllocateX app shell: navigation and event wiring. */
(function () {
  "use strict";
  var U = window.Utils, Api = window.Api;

  var TITLES = {
    dashboard: ["Dashboard", "Overview of seating, invigilation and relief operations"],
    seating: ["Exam Seating", "Generate the plan, find a seat, print for the notice board"],
    students: ["Students & Rooms", "Manage students and exam room capacity"],
    invigilators: ["Invigilators & Check-in", "Duty allocation and the exam-day FIFO queue"],
    relief: ["Flood Relief — Layyah", "Centres, inventory, villages, routes and MST"],
    dispatch: ["Dispatch", "Priority-queue relief dispatch and history"],
    reports: ["Reports", "Summary metrics and CSV exports"],
    visualizer: ["DSA Lab", "Module 03 — Core Data Structures, animated step by step"],
    ds: ["Data Structures", "Where each structure is used, with complexity"],
    about: ["About", "Developer, university and project overview"]
  };
  var loaded = {};

  function showApp() {
    U.$("#appView").hidden = false;
    var start = new URLSearchParams(window.location.search).get("view");
    switchView(TITLES[start] ? start : "dashboard", true);
  }

  function loadView(view) {
    if (view === "dashboard") return window.Dashboard.load();
    if (view === "seating") return window.Seating.loadPlan();
    if (view === "students") return Promise.all([window.Seating.loadStudents(), window.Seating.loadRooms()]);
    if (view === "invigilators") return Promise.all([
      window.Seating.loadInvigilators(), window.Seating.loadDuties(), window.Seating.loadCheckin()]);
    if (view === "relief") return window.Relief.loadRelief();
    if (view === "dispatch") return window.Relief.loadDispatch();
    if (view === "reports") return window.Dashboard.loadReports();
    if (view === "visualizer") return window.Visualizer.load();
    if (view === "ds") { window.Dashboard.renderDs(); return Promise.resolve(); }
    return Promise.resolve();
  }

  function switchView(view, force) {
    U.$$(".nav-btn").forEach(function (b) { b.classList.toggle("active", b.dataset.view === view); });
    U.$$(".view").forEach(function (s) { s.classList.toggle("active", s.id === "view-" + view); });
    var t = TITLES[view] || [view, ""];
    U.$("#pageTitle").textContent = t[0];
    var crumb = U.$("#crumbView"); if (crumb) crumb.textContent = t[0];
    U.$("#pageSub").textContent = t[1];
    closeSidebar();
    if (force || !loaded[view]) {
      loaded[view] = true;
      loadView(view);
    }
    U.applyRoleGating(document);
  }

  function closeSidebar() {
    U.$("#sidebar").classList.remove("open");
    U.$("#sidebarScrim").hidden = true;
  }

  function bind() {
    U.$$(".nav-btn").forEach(function (b) {
      b.addEventListener("click", function () { switchView(b.dataset.view); });
    });
    U.$("#menuBtn").addEventListener("click", function () {
      U.$("#sidebar").classList.add("open");
      U.$("#sidebarScrim").hidden = false;
    });
    U.$("#sidebarScrim").addEventListener("click", closeSidebar);

    U.$$("[data-goto]").forEach(function (b) {
      b.addEventListener("click", function () { switchView(b.dataset.goto); });
    });
    var gs = U.$("#globalSearch");
    if (gs) gs.addEventListener("keydown", function (e) {
      if (e.key !== "Enter") return;
      var q = gs.value.trim().toLowerCase(); if (!q) return;
      var map = [["seat","seating"],["student","students"],["room","students"],["invig","invigilators"],["check","invigilators"],
        ["relief","relief"],["village","relief"],["route","relief"],["dispatch","dispatch"],["report","reports"],
        ["visual","visualizer"],["lab","visualizer"],["dsa","visualizer"],["stack","visualizer"],["queue","visualizer"],["tree","visualizer"],["graph","visualizer"],
        ["hash","visualizer"],["bst","visualizer"],["dijkstra","visualizer"],["data","ds"],["about","about"],["developer","about"],["fouz","about"],["dash","dashboard"],["home","dashboard"]];
      for (var i = 0; i < map.length; i++) if (q.indexOf(map[i][0]) !== -1) { switchView(map[i][1]); gs.value=""; gs.blur(); return; }
      U.toast("No module matched — try seating, relief or DSA Lab.", "error");
    });

    U.$("#dashRefresh").addEventListener("click", function () { window.Dashboard.load(); });

    U.$("#generateBtn").addEventListener("click", function () {
      window.Seating.generate().then(function () { loaded.invigilators = false; });
    });
    U.$("#printPlanBtn").addEventListener("click", function () { window.print(); });
    U.$("#rollSearchForm").addEventListener("submit", function (e) {
      e.preventDefault();
      var roll = U.$("#rollSearchInput").value.trim();
      if (roll) window.Seating.searchRoll(roll);
    });

    var onSearch = U.debounce(function (value) {
      window.Seating.state.search = value;
      window.Seating.state.page = 1;
      window.Seating.loadStudents();
    }, 300);
    U.$("#studentSearch").addEventListener("input", function (e) { onSearch(e.target.value.trim()); });
    U.$("#studentSort").addEventListener("change", function (e) {
      window.Seating.state.sort = e.target.value;
      window.Seating.state.page = 1;
      window.Seating.loadStudents();
    });
    U.$("#studentsPrev").addEventListener("click", function () {
      if (window.Seating.state.page > 1) { window.Seating.state.page--; window.Seating.loadStudents(); }
    });
    U.$("#studentsNext").addEventListener("click", function () {
      window.Seating.state.page++; window.Seating.loadStudents();
    });
    U.$("#studentForm").addEventListener("submit", function (e) {
      e.preventDefault();
      window.Seating.createAndReload("/api/students", U.formData(e.target),
        window.Seating.loadStudents, "Student added.", e.target);
    });
    U.$("#roomForm").addEventListener("submit", function (e) {
      e.preventDefault();
      var room = U.formData(e.target);
      room.capacity = (Number(room.rows) || 0) * (Number(room.cols) || 0);
      window.Seating.createAndReload("/api/rooms", room,
        window.Seating.loadRooms, "Room added.", e.target);
    });
    U.$("#invigForm").addEventListener("submit", function (e) {
      e.preventDefault();
      window.Seating.createAndReload("/api/invigilators", U.formData(e.target),
        window.Seating.loadInvigilators, "Invigilator added.", e.target);
    });

    U.$("#allocateDutiesBtn").addEventListener("click", window.Seating.allocateDuties);
    U.$("#checkinNextBtn").addEventListener("click", window.Seating.checkinNext);
    U.$("#checkinResetBtn").addEventListener("click", window.Seating.checkinReset);

    U.$("#centerForm").addEventListener("submit", function (e) {
      e.preventDefault();
      window.Seating.createAndReload("/api/relief/centers", U.formData(e.target),
        window.Relief.loadCenters, "Relief centre added.", e.target);
    });
    U.$("#villageForm").addEventListener("submit", function (e) {
      e.preventDefault();
      window.Seating.createAndReload("/api/relief/villages", U.formData(e.target),
        window.Relief.loadVillages, "Village added.", e.target);
    });
    U.$("#routeForm").addEventListener("submit", function (e) {
      e.preventDefault();
      window.Relief.findRoute(U.$("#routeSource").value, U.$("#routeTarget").value);
    });

    U.$("#dispatchRefresh").addEventListener("click", function () { window.Relief.loadDispatch(); });

    U.$("#csvSeatingBtn").addEventListener("click", function () {
      Api.download("/api/reports/seating.csv", "allocatex-seating.csv")
        .then(function () { U.toast("Seating CSV downloaded.", "success"); })
        .catch(function (err) { U.toast(err.message, "error"); });
    });
    U.$("#csvDispatchBtn").addEventListener("click", function () {
      Api.download("/api/reports/dispatches.csv", "allocatex-dispatches.csv")
        .then(function () { U.toast("Dispatches CSV downloaded.", "success"); })
        .catch(function (err) { U.toast(err.message, "error"); });
    });
    U.$("#printReportBtn").addEventListener("click", function () { window.print(); });

    document.addEventListener("click", function (e) {
      var del = e.target.closest("[data-del]");
      if (del) {
        if (!window.confirm("Delete this record? This cannot be undone.")) return;
        var resource = del.dataset.del, id = del.dataset.delId;
        Api.del(resource + "/" + encodeURIComponent(id)).then(function () {
          U.toast("Record deleted.", "success");
          refreshAfterDelete(resource);
        }).catch(function (err) { U.toast(err.message, "error"); });
        return;
      }
      var disp = e.target.closest("[data-dispatch]");
      if (disp) window.Relief.dispatch(disp.dataset.dispatch, disp);
    });

    window.addEventListener("resize", U.debounce(function () {
      if (U.$("#view-dashboard").classList.contains("active")) {
        window.Dashboard.load();
      }
    }, 400));
  }

  function refreshAfterDelete(resource) {
    if (resource === "/api/students") window.Seating.loadStudents();
    else if (resource === "/api/rooms") window.Seating.loadRooms();
    else if (resource === "/api/invigilators") window.Seating.loadInvigilators();
    else if (resource === "/api/relief/centers") window.Relief.loadCenters();
    else if (resource === "/api/relief/villages") window.Relief.loadVillages();
  }

  /* Optional About photo; initials remain when none is present. */
  function loadDeveloperPhoto() {
    var avatar = U.$(".about-avatar");
    if (!avatar || !window.fetch) return;
    fetch("/api/developer-photo")
      .then(function (res) {
        if (res.status !== 200) return null;
        return res.blob();
      })
      .then(function (blob) {
        if (!blob) return;
        var img = document.createElement("img");
        img.src = URL.createObjectURL(blob);
        img.alt = "Muhammad Fouz Khan";
        img.onerror = function () { img.remove(); };
        avatar.appendChild(img);
      })
      .catch(function () {});
  }

  function init() {
    bind();
    showApp();
    loadDeveloperPhoto();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
