/* AllocateX DSA Lab — Module 03 (Learning).
   Simple UI: one card per topic; each workspace has one input (if needed),
   a few operation buttons, a clear stage, one status line and one
   complexity line. Vanilla JS, no external assets.
   Global: window.Visualizer = { load } — called from app.js loadView(). */
(function () {
  "use strict";
  var U = window.Utils;
  var esc = U.esc;

  /* ================= Topic catalogue ================= */
  var TOPICS = [
    /* Main topics — one card each. Queue types live in tabs inside Queue. */
    { id: "stack", group: "main", icon: "▦", title: "Stack",
      desc: "Last In, First Out (LIFO).",
      ops: [["push", "Push", "primary"], ["pop", "Pop", "danger"], ["peek", "Peek"]],
      value: true, defValue: 60 },
    { id: "queue", group: "main", icon: "➤", title: "Queue",
      desc: "Simple, Circular and Priority — in tabs.",
      ops: [["enqueue", "Enqueue", "primary"], ["dequeue", "Dequeue", "danger"], ["peek", "Peek"]],
      value: true, defValue: 70 },
    { id: "stack-queue-impl", group: "main", icon: "⌗", title: "Stack & Queue Implementation",
      desc: "Both side by side, with simple Python code.",
      ops: [["addBoth", "Push + Enqueue", "primary"], ["removeBoth", "Pop + Dequeue", "danger"], ["peekBoth", "Peek Both"]],
      value: true, defValue: 40 },
    { id: "tree-types", group: "main", icon: "🌳", title: "Tree & Types of Tree",
      desc: "Binary, complete, perfect, skewed and more.",
      ops: [], select: "treeType" },
    { id: "tree-traversal", group: "main", icon: "⌘", title: "Binary Tree + Traversal",
      desc: "Preorder, Inorder and Postorder walks.",
      ops: [["preorder", "Preorder", "primary"], ["inorder", "Inorder"], ["postorder", "Postorder"]] },
    { id: "graph", group: "main", icon: "◎", title: "Graph BFS / DFS",
      desc: "BFS uses a queue, DFS uses a stack.",
      ops: [["bfs", "BFS", "primary"], ["dfs", "DFS"]] },
    { id: "mst", group: "main", icon: "⬢", title: "MST — Kruskal & Prim",
      desc: "Cheapest network connecting every node.",
      ops: [["kruskal", "Kruskal", "primary"], ["prim", "Prim"]] },
    { id: "hashing", group: "main", icon: "#", title: "Hashing",
      desc: "h(k) = k mod 7, probing or chaining.",
      ops: [["insert", "Insert", "primary"], ["search", "Search"], ["modeToggle", "Mode: Probing"]],
      value: true, defValue: 24 },
    { id: "infix-postfix", group: "main", icon: "ƒx", title: "Infix / Prefix / Postfix",
      desc: "Convert and evaluate expressions with a stack.",
      ops: [["toPostfix", "Postfix", "primary"], ["toPrefix", "Prefix"], ["evaluate", "Evaluate"]],
      expr: true, defExpr: "3+4*2" },
    { id: "bst", group: "main", icon: "⑂", title: "Binary Search Tree (BST)",
      desc: "Left < root < right at every node.",
      ops: [["insert", "Insert", "primary"], ["search", "Search"], ["deleteValue", "Delete", "danger"]],
      value: true, defValue: 45 },
    { id: "dijkstra", group: "main", icon: "➜", title: "Dijkstra — Shortest Path",
      desc: "Cheapest route from A to F.",
      ops: [["dijkstra", "Run Dijkstra", "primary"]] },
    /* Extra topics — smaller cards. */
    { id: "array", group: "extra", icon: "▤", title: "Array",
      desc: "Index access and shifting.",
      ops: [["insertEnd", "Insert", "primary"], ["search", "Search"], ["deleteValue", "Delete", "danger"]],
      value: true, defValue: 30 },
    { id: "linked-list", group: "extra", icon: "⬡", title: "Linked List",
      desc: "Nodes joined by next pointers.",
      ops: [["insertHead", "Insert", "primary"], ["search", "Search"], ["deleteValue", "Delete", "danger"]],
      value: true, defValue: 35 },
    { id: "sorting", group: "extra", icon: "▥", title: "Sorting",
      desc: "Five sorts on the same bars.",
      ops: [["runSort", "Run Sort", "primary"]], select: "sortAlgo" },
    { id: "searching", group: "extra", icon: "⌕", title: "Searching",
      desc: "Linear vs binary search.",
      ops: [["linear", "Linear", "primary"], ["binary", "Binary"]],
      value: true, defValue: 47 }
  ];
  var TOPIC_BY_ID = {};
  TOPICS.forEach(function (t) { TOPIC_BY_ID[t.id] = t; });

  /* One complexity line per topic, shown at the bottom of the workspace. */
  var COMPLEXITY = {
    "stack": "Push / Pop / Peek: O(1)",
    "queue": "Enqueue / Dequeue / Peek: O(1)",
    "circular-queue": "Enqueue / Dequeue / Peek: O(1) · capacity 6",
    "priority-queue": "Insert / Extract Min: O(log n) · Peek Min: O(1)",
    "stack-queue-impl": "Stack and queue operations: O(1) each",
    "tree-types": "Traversal: O(n) · balanced height O(log n), skewed height O(n)",
    "tree-traversal": "Preorder / Inorder / Postorder: O(n)",
    "graph": "BFS / DFS: O(V + E)",
    "mst": "Kruskal: O(E log E) · Prim: O(E log V) · edges = n − 1",
    "hashing": "Insert / Search: O(1) average, O(n) worst",
    "infix-postfix": "Convert / Evaluate: O(n)",
    "bst": "Insert / Search / Delete: O(log n) average, O(n) worst",
    "dijkstra": "Dijkstra: O(E log V) · no negative weights",
    "array": "Access: O(1) · Search / Delete: O(n)",
    "linked-list": "Insert at head: O(1) · Search / Delete: O(n)",
    "sorting": "Bubble / Selection / Insertion: O(n²) · Merge / Quick: O(n log n) average",
    "searching": "Linear: O(n) · Binary: O(log n), sorted array only"
  };

  /* ================= Session state ================= */
  var root = null;              // #view-visualizer section
  var built = false;
  var current = null;           // open topic id, or null = home grid
  var S = null;                 // current topic's data state
  var operations = 0;           // operations run in this workspace
  var busy = false;
  var runToken = 0;             // invalidates in-flight animations on reset/switch
  var queueCache = {};          // queue tab id -> {state, operations}
  var STEP_MS = 550;            // fixed animation step

  function topic() { return QUEUE_TABS[current] || TOPIC_BY_ID[current]; }

  /* Backend topic slug for this frontend id (19 backend topics).
     Kept correct even though the simple UI has no save button. */
  function saveSlug(id) {
    var map = {
      "stack-queue-impl": "stack-queue-implementation",
      "tree-types": "tree-types",
      "infix-postfix": "infix-prefix-postfix",
      "mst": "mst",
      "dijkstra": "dijkstra"
    };
    return map[id] || id;
  }

  /* ================= Small helpers ================= */
  function sleep(ms) {
    return new Promise(function (res) { setTimeout(res, ms); });
  }
  /* One animation step; abort if superseded by reset / topic switch. */
  function tick(token, factor) {
    return sleep(Math.max(30, STEP_MS * (factor || 1))).then(function () {
      if (token !== runToken) throw { aborted: true };
    });
  }
  function clone(obj) { return JSON.parse(JSON.stringify(obj)); }

  function readValue() {
    var el = U.$("#vizValue", root);
    var raw = el ? el.value.trim() : "";
    if (raw === "" || !/^-?\d+$/.test(raw)) {
      log("Enter a whole number first (e.g. 42).", "warn");
      if (el) el.focus();
      return null;
    }
    var v = parseInt(raw, 10);
    if (v < -999 || v > 999) { log("Keep values between −999 and 999.", "warn"); return null; }
    return v;
  }
  function countOp() { operations++; }
  /* The stage status line explains each step. log() only surfaces
     warnings/errors there; normal steps already set the status line. */
  function log(msg, kind) {
    if (kind !== "warn" && kind !== "bad") return;
    var info = U.$("#vizStageInfo", root);
    if (info) info.textContent = String(msg);
  }

  /* ================= Home / workspace ================= */
  function build() {
    root.innerHTML =
      '<div class="viz-header"><p class="viz-eyebrow">Module 03 · Learning</p>' +
      '<h3>DSA Lab — Data Structures Visualizer</h3>' +
      '<p class="viz-sub">Pick a topic. Run an operation. Watch it step by step.</p></div>' +
      '<div id="vizHome"></div>' +
      '<div id="vizWorkspace" class="viz-workspace" hidden></div>';
    built = true;
    renderHome();
  }

  function renderHome() {
    var home = U.$("#vizHome", root);
    if (!home) return;
    function card(t) {
      return '<button type="button" class="viz-card' + (t.group === "extra" ? " extra" : "") +
        '" data-viz-topic="' + esc(t.id) + '">' +
        '<span class="viz-card-ico" aria-hidden="true">' + esc(t.icon) + "</span>" +
        "<h4>" + esc(t.title) + "</h4><p>" + esc(t.desc) + "</p></button>";
    }
    var main = TOPICS.filter(function (t) { return t.group === "main"; });
    var extra = TOPICS.filter(function (t) { return t.group === "extra"; });
    home.innerHTML =
      '<h4 class="viz-group-title">Main Topics</h4>' +
      '<div class="viz-grid">' + main.map(card).join("") + "</div>" +
      '<h4 class="viz-group-title">Extra Topics</h4>' +
      '<div class="viz-grid extra">' + extra.map(card).join("") + "</div>";
    U.$$("[data-viz-topic]", home).forEach(function (el) {
      el.addEventListener("click", function () { openTopic(el.dataset.vizTopic); });
    });
  }

  var SELECTS = {
    treeType: { label: "Tree type", options: [
      ["binary", "Binary Tree"], ["complete", "Complete"], ["strict", "Strict / Full"],
      ["perfect", "Perfect"], ["balanced", "Balanced"], ["skewed", "Skewed"], ["bst", "BST"]] },
    sortAlgo: { label: "Algorithm", options: [
      ["bubble", "Bubble Sort"], ["selection", "Selection Sort"], ["insertion", "Insertion Sort"],
      ["merge", "Merge Sort"], ["quick", "Quick Sort"]] }
  };

  function openTopic(id) {
    if (!TOPIC_BY_ID[id] && !QUEUE_TABS[id]) return;
    if (current && current !== id && QUEUE_TABS[current] && QUEUE_TABS[id]) {
      queueCache[current] = { state: S, operations: operations };
    }
    runToken++;
    busy = false;
    current = id;
    var cachedTab = QUEUE_TABS[id] ? queueCache[id] : null;
    S = cachedTab ? cachedTab.state : initialState(id);
    operations = cachedTab ? cachedTab.operations : 0;
    var t = topic();
    var ws = U.$("#vizWorkspace", root);
    U.$("#vizHome", root).hidden = true;
    ws.hidden = false;

    var controls = "";
    if (t.value) {
      controls += '<label class="viz-field">Value<input id="vizValue" type="number" step="1" value="' +
        esc(t.defValue) + '" aria-label="Value"></label>';
    }
    if (t.expr) {
      controls += '<label class="viz-field viz-field-wide">Expression' +
        '<input id="vizExpr" type="text" value="' + esc(t.defExpr || "") +
        '" aria-label="Infix expression" placeholder="e.g. 3+4*2"></label>';
    }
    if (t.select) {
      var sel = SELECTS[t.select];
      controls += '<label class="viz-field">' + esc(sel.label) +
        '<select id="vizSelect" aria-label="' + esc(sel.label) + '">' +
        sel.options.map(function (o) {
          return '<option value="' + esc(o[0]) + '">' + esc(o[1]) + "</option>";
        }).join("") + "</select></label>";
    }
    controls += t.ops.map(function (op) {
      var cls = op[2] === "primary" ? " primary" : op[2] === "danger" ? " danger" : "";
      return '<button type="button" class="viz-btn viz-op' + cls + '" data-viz-op="' + esc(op[0]) + '">' +
        esc(op[1]) + "</button>";
    }).join("");
    controls += '<button type="button" class="viz-btn viz-op small" data-viz-op="__reset">↺ Reset</button>';

    var tabsHtml = "";
    if (QUEUE_TABS[id]) {
      tabsHtml = '<div class="viz-tabs" role="tablist" aria-label="Queue type">' +
        Object.keys(QUEUE_TABS).map(function (tabId) {
          return '<button type="button" role="tab" aria-selected="' + (tabId === id) +
            '" class="viz-tab viz-op' + (tabId === id ? " active" : "") +
            '" data-viz-tab="' + tabId + '">' + esc(QUEUE_TABS[tabId].tabLabel) + "</button>";
        }).join("") + "</div>";
    }
    ws.innerHTML =
      '<div class="viz-ws-head">' +
        '<button type="button" class="viz-btn" id="vizBack">← All topics</button>' +
        '<div class="viz-ws-title"><h4>' + esc(t.title) + "</h4>" +
        "<p>" + esc(t.desc) + "</p></div>" +
      "</div>" +
      tabsHtml +
      '<div class="viz-controls">' + controls + "</div>" +
      '<div class="viz-stage" id="vizStage"></div>' +
      '<p class="viz-stage-info" id="vizStageInfo" aria-live="polite"></p>' +
      '<p class="viz-complexity-line">Complexity: ' + esc(COMPLEXITY[id] || "") + "</p>";

    U.$("#vizBack", ws).addEventListener("click", goHome);
    U.$$("[data-viz-tab]", ws).forEach(function (tab) {
      tab.addEventListener("click", function () {
        if (tab.dataset.vizTab !== current) openTopic(tab.dataset.vizTab);
      });
    });
    U.$$("[data-viz-op]", ws).forEach(function (btn) {
      btn.addEventListener("click", function () { runOp(btn.dataset.vizOp); });
    });
    var select = U.$("#vizSelect", ws);
    if (select && current === "tree-types") {
      select.value = S.type || "binary";
      select.addEventListener("change", function () { runOp("selectType"); });
    }
    ["#vizValue", "#vizExpr"].forEach(function (selId) {
      var input = U.$(selId, ws);
      if (input && t.ops.length) {
        input.addEventListener("keydown", function (e) {
          if (e.key === "Enter") { e.preventDefault(); runOp(t.ops[0][0]); }
        });
      }
    });

    renderStage({});
    updateHashModeButton();
  }

  function goHome() {
    runToken++;
    busy = false;
    current = null;
    S = null;
    U.$("#vizWorkspace", root).hidden = true;
    U.$("#vizHome", root).hidden = false;
    renderHome();
  }

  function setBusy(on) {
    busy = on;
    U.$$(".viz-op", root).forEach(function (b) { b.disabled = on; });
    var select = U.$("#vizSelect", root);
    if (select) select.disabled = on;
  }

  function runOp(opId) {
    if (busy || !current) return;
    if (opId === "__reset") {
      runToken++;
      S = initialState(current);
      operations = 0;
      var select = U.$("#vizSelect", root);
      if (select && current === "tree-types") select.value = S.type;
      renderStage({});
      updateHashModeButton();
      return;
    }
    var handler = (HANDLERS[current] || {})[opId];
    if (!handler) return;
    var token = ++runToken;
    setBusy(true);
    Promise.resolve()
      .then(function () { return handler(token); })
      .catch(function (err) {
        if (!err || !err.aborted) {
          log("Something went wrong: " + (err && err.message ? err.message : err), "bad");
        }
      })
      .then(function () {
        if (token === runToken) setBusy(false);
      });
  }

  /* ================= Initial states ================= */
  function bstNode(v) { return { v: v, l: null, r: null }; }
  function bstInsertPlain(node, v) {
    if (!node) return bstNode(v);
    if (v < node.v) node.l = bstInsertPlain(node.l, v);
    else if (v > node.v) node.r = bstInsertPlain(node.r, v);
    return node;
  }
  function treeFrom(values) {
    var rootNode = null;
    values.forEach(function (v) { rootNode = bstInsertPlain(rootNode, v); });
    return rootNode;
  }

  var GRAPH_NODES = { A: [80, 64], B: [225, 42], C: [370, 64], D: [150, 172], E: [300, 172], F: [445, 172], G: [265, 272] };
  var GRAPH_EDGES = [["A", "B"], ["A", "D"], ["B", "C"], ["B", "E"], ["C", "F"], ["D", "E"], ["E", "F"], ["E", "G"], ["F", "G"]];
  var W_NODES = { A: [72, 155], B: [195, 58], C: [195, 252], D: [335, 58], E: [335, 252], F: [462, 155] };
  var W_EDGES = [["A", "B", 4], ["A", "C", 2], ["B", "C", 1], ["B", "D", 5], ["C", "E", 10], ["D", "E", 2], ["D", "F", 6], ["E", "F", 3]];

  function adjacency(edges, weighted) {
    var adj = {};
    edges.forEach(function (e) {
      (adj[e[0]] = adj[e[0]] || []).push(weighted ? [e[1], e[2]] : e[1]);
      (adj[e[1]] = adj[e[1]] || []).push(weighted ? [e[0], e[2]] : e[0]);
    });
    Object.keys(adj).forEach(function (k) {
      adj[k].sort(function (a, b) {
        var x = weighted ? a[0] : a, y = weighted ? b[0] : b;
        return x < y ? -1 : x > y ? 1 : 0;
      });
    });
    return adj;
  }

  function initialState(id) {
    switch (id) {
      case "array": return { arr: [12, 25, 7, 40, 18] };
      case "linked-list": return { arr: [10, 20, 30, 40] };
      case "stack": return { arr: [10, 20, 30] };
      case "queue": return { arr: [10, 20, 30] };
      case "circular-queue": return { slots: [10, 20, 30, null, null, null], front: 0, rear: 2, count: 3, capacity: 6 };
      case "priority-queue": return { heap: [5, 12, 9, 20, 15] };
      case "tree-traversal": return { tree: [50, 30, 70, 20, 40, 60, 80] };
      case "bst": return { root: treeFrom([50, 30, 70, 20, 40, 60, 80]) };
      case "graph": return { start: "A" };
      case "stack-queue-impl": return { stack: [10, 20, 30], queue: [10, 20, 30] };
      case "tree-types": return { type: "binary" };
      case "mst": return {};
      case "dijkstra": return {};
      case "infix-postfix": return { expr: "", tokens: [], current: -1, stack: [], output: [], result: null };
      case "hashing": {
        var h = { mode: "probing", size: 7, keys: [10, 17, 31], slots: [], buckets: [] };
        rebuildHash(h);
        return h;
      }
      case "sorting": return { arr: [42, 17, 88, 5, 63, 29, 74, 11, 56, 33, 91, 24] };
      case "searching": return { arr: [4, 9, 15, 22, 31, 38, 47, 53, 60, 72, 85, 97] };
      default: return {};
    }
  }

  /* ================= Stage rendering ================= */
  function renderStage(hl) {
    var stage = U.$("#vizStage", root);
    if (!stage || !current) return;
    hl = hl || {};
    stage.innerHTML = (RENDER[current] || function () { return ""; })(hl);
    var info = U.$("#vizStageInfo", root);
    if (info) info.innerHTML = hl.info || defaultInfo();
  }
  function seqHtml(label, seq) {
    if (!seq || !seq.length) return esc(label);
    return esc(label) + ' <span class="viz-seq">' + seq.map(function (v) {
      return '<span class="viz-chip navy">' + esc(v) + "</span>";
    }).join("") + "</span>";
  }
  function defaultInfo() {
    switch (current) {
      case "array": return "Length " + S.arr.length + " · indexes 0…" + Math.max(0, S.arr.length - 1);
      case "linked-list": return S.arr.length ? "HEAD → " + S.arr[0] + " · " + S.arr.length + " node(s) · last node points to NULL" : "Empty list — HEAD is NULL";
      case "stack": return S.arr.length ? "TOP = " + S.arr[S.arr.length - 1] + " · size " + S.arr.length : "Empty stack";
      case "queue": return S.arr.length ? "FRONT = " + S.arr[0] + " · REAR = " + S.arr[S.arr.length - 1] + " · size " + S.arr.length : "Empty queue";
      case "circular-queue":
        return S.count === 0 ? "Empty · front = rear = −1 · capacity 6"
          : "front = " + S.front + " · rear = " + S.rear + " · count " + S.count + "/6 · next rear = (" + S.rear + " + 1) mod 6 = " + ((S.rear + 1) % 6);
      case "priority-queue": return S.heap.length ? "Min = " + S.heap[0] + " (root) · size " + S.heap.length + " · parent of i is ⌊(i−1)/2⌋" : "Empty heap";
      case "tree-traversal": return "Pick a traversal — visited order appears here step by step.";
      case "bst": return "Left < root < right, at every node.";
      case "graph": return "Start node: A. Neighbours are visited in alphabetical order.";
      case "stack-queue-impl": return "Both hold the same values. Stack removes the LAST value, queue removes the FIRST.";
      case "tree-types": return "Choose a tree type above. Root = top node · leaf = no children · height = longest root-to-leaf path.";
      case "mst": return "Edge labels are weights. MST = cheapest network touching all 6 nodes, exactly 5 edges.";
      case "dijkstra": return "Edge labels are weights. Find the cheapest route from A to F.";
      case "infix-postfix": return "Try 3+4*2 or (3+4)*2. Letters like A+B*C convert, but Evaluate needs numbers.";
      case "hashing": return (S.mode === "probing" ? "Linear probing" : "Chaining") +
        " · h(k) = k mod 7 · keys stored: " + S.keys.length + " · load factor α = " + (S.keys.length / 7).toFixed(2);
      case "sorting": return "12 bars. Gold = comparing · red = swapping/moving · green = final place.";
      case "searching": return "Sorted array of " + S.arr.length + ". Binary search needs sorted data; linear search does not.";
      default: return "";
    }
  }

  function cellClass(hl, i, base) {
    var cls = base || "viz-cell";
    if ((hl.found || []).indexOf(i) >= 0) cls += " found";
    else if ((hl.bad || []).indexOf(i) >= 0) cls += " bad";
    else if ((hl.active || []).indexOf(i) >= 0) cls += " active";
    else if ((hl.compare || []).indexOf(i) >= 0) cls += " compare";
    if ((hl.dim || []).indexOf(i) >= 0) cls += " dim";
    if (hl.newIdx === i) cls += " new";
    return cls;
  }
  /* Row of cells with index + optional marker labels (FRONT/REAR/low/mid/high…). */
  function cellsHtml(values, hl, opts) {
    opts = opts || {};
    if (!values.length) return '<div class="viz-empty">' + esc(opts.empty || "Empty — insert a value to begin.") + "</div>";
    return '<div class="viz-row">' + values.map(function (v, i) {
      var marker = (hl.markers && hl.markers[i]) || (opts.markers && opts.markers[i]) || "";
      var empty = v === null || v === undefined;
      return '<div class="viz-cell-wrap">' +
        '<div class="viz-marker' + (opts.markerNavy ? " navy" : "") + '">' + esc(marker) + "</div>" +
        '<div class="' + cellClass(hl, i) + (empty ? " empty-slot" : "") + '">' +
          (empty ? "·" : esc(v)) + "</div>" +
        '<div class="viz-idx">[' + i + "]</div></div>";
    }).join("") + "</div>";
  }

  /* --- SVG tree from a heap-style array (traversal + priority queue) --- */
  function arrayTreeSvg(values, hl) {
    if (!values.length) return '<div class="viz-empty">Empty tree.</div>';
    var depth = Math.floor(Math.log2(values.length)) + 1;
    var W = 640, H = depth * 82 + 16;
    function pos(i) {
      var d = Math.floor(Math.log2(i + 1));
      var slot = i - (Math.pow(2, d) - 1);
      return [(slot + 0.5) / Math.pow(2, d) * W, 38 + d * 82];
    }
    var edges = "", nodes = "";
    values.forEach(function (v, i) {
      var p = pos(i);
      [2 * i + 1, 2 * i + 2].forEach(function (c) {
        if (c < values.length) {
          var q = pos(c);
          edges += '<line class="viz-edge" x1="' + p[0] + '" y1="' + p[1] + '" x2="' + q[0] + '" y2="' + q[1] + '"/>';
        }
      });
      var cls = "viz-node";
      if ((hl.found || []).indexOf(i) >= 0) cls += " found";
      else if ((hl.active || []).indexOf(i) >= 0) cls += " active";
      else if ((hl.done || []).indexOf(i) >= 0) cls += " done";
      var light = cls.indexOf("done") >= 0 || cls.indexOf("found") >= 0;
      nodes += '<circle class="' + cls + '" cx="' + p[0] + '" cy="' + p[1] + '" r="25"/>' +
        '<text class="viz-node-text' + (light ? " light" : "") + '" x="' + p[0] + '" y="' + p[1] + '">' + esc(v) + "</text>" +
        '<text class="viz-node-sub" x="' + p[0] + '" y="' + (p[1] + 40) + '">[' + i + "]</text>";
    });
    return '<svg class="viz-svg" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Tree diagram">' + edges + nodes + "</svg>";
  }

  /* --- SVG tree from node objects (BST / tree types) --- */
  function objectTreeSvg(rootNode, hl) {
    if (!rootNode) return '<div class="viz-empty">Empty tree — insert a value to begin.</div>';
    var placed = [], counter = { x: 0 }, maxDepth = 0;
    (function walk(node, depth, parent) {
      if (!node) return;
      walk(node.l, depth + 1, node);
      node._x = counter.x++; node._d = depth; node._p = parent;
      maxDepth = Math.max(maxDepth, depth);
      placed.push(node);
      walk(node.r, depth + 1, node);
    })(rootNode, 0, null);
    var stepX = 74, W = Math.max(520, placed.length * stepX + 40), H = (maxDepth + 1) * 86 + 26;
    function px(n) { return 40 + n._x * stepX + (W - 80 - (placed.length - 1) * stepX) / 2; }
    function py(n) { return 40 + n._d * 86; }
    var edges = "", nodes = "";
    placed.forEach(function (n) {
      if (n._p) {
        edges += '<line class="viz-edge" x1="' + px(n._p) + '" y1="' + py(n._p) +
          '" x2="' + px(n) + '" y2="' + py(n) + '"/>';
      }
    });
    placed.forEach(function (n) {
      var cls = "viz-node";
      if ((hl.foundVals || []).indexOf(n.v) >= 0) cls += " found";
      else if ((hl.badVals || []).indexOf(n.v) >= 0) cls += " bad";
      else if ((hl.activeVals || []).indexOf(n.v) >= 0) cls += " active";
      else if ((hl.doneVals || []).indexOf(n.v) >= 0) cls += " done";
      var light = cls.indexOf("done") >= 0 || cls.indexOf("found") >= 0;
      nodes += '<circle class="' + cls + '" cx="' + px(n) + '" cy="' + py(n) + '" r="25"/>' +
        '<text class="viz-node-text' + (light ? " light" : "") + '" x="' + px(n) + '" y="' + py(n) + '">' + esc(n.v) + "</text>";
      delete n._x; delete n._d; delete n._p;
    });
    return '<svg class="viz-svg" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Tree diagram">' + edges + nodes + "</svg>";
  }

  /* --- SVG graph (BFS/DFS + Dijkstra/MST) --- */
  function edgeKey(a, b) { return a < b ? a + "-" + b : b + "-" + a; }
  function graphSvg(nodes, edges, hl, weighted) {
    var W = 540, H = weighted ? 320 : 330;
    var lines = "", labels = "", circles = "";
    edges.forEach(function (e) {
      var a = nodes[e[0]], b = nodes[e[1]];
      var state = (hl.edges && hl.edges[edgeKey(e[0], e[1])]) || "";
      lines += '<line class="viz-edge' + (state ? " " + state : "") + '" x1="' + a[0] + '" y1="' + a[1] +
        '" x2="' + b[0] + '" y2="' + b[1] + '"/>';
      if (weighted) {
        labels += '<text class="viz-weight" x="' + ((a[0] + b[0]) / 2) + '" y="' + ((a[1] + b[1]) / 2 - 5) + '">' + esc(e[2]) + "</text>";
      }
    });
    Object.keys(nodes).forEach(function (id) {
      var p = nodes[id];
      var state = (hl.nodes && hl.nodes[id]) || "";
      var cls = "viz-node" + (state ? " " + state : "");
      var light = state === "done" || state === "found";
      circles += '<circle class="' + cls + '" cx="' + p[0] + '" cy="' + p[1] + '" r="26"/>' +
        '<text class="viz-node-text' + (light ? " light" : "") + '" x="' + p[0] + '" y="' + p[1] + '">' + esc(id) + "</text>";
      if (hl.order && hl.order[id]) {
        circles += '<circle cx="' + (p[0] + 22) + '" cy="' + (p[1] - 22) + '" r="11" fill="#0f766e" stroke="#f5b544" stroke-width="2"/>' +
          '<text class="viz-order" x="' + (p[0] + 22) + '" y="' + (p[1] - 22) + '">' + esc(hl.order[id]) + "</text>";
      }
      if (hl.labels && hl.labels[id]) {
        circles += '<text class="viz-node-sub" x="' + p[0] + '" y="' + (p[1] + 44) + '">' + esc(hl.labels[id]) + "</text>";
      }
    });
    return '<svg class="viz-svg" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Graph diagram">' +
      lines + labels + circles + "</svg>";
  }

  /* --- Hashing structures --- */
  function hashOf(k, size) { return ((k % size) + size) % size; }
  function rebuildHash(h) {
    h.slots = Array.from({ length: h.size }, function () { return null; });
    h.buckets = Array.from({ length: h.size }, function () { return []; });
    h.keys.forEach(function (k) {
      if (h.mode === "chaining") { h.buckets[hashOf(k, h.size)].push(k); return; }
      var i = hashOf(k, h.size);
      while (h.slots[i] !== null) i = (i + 1) % h.size;
      h.slots[i] = k;
    });
  }

  var RENDER = {
    "array": function (hl) { return cellsHtml(S.arr, hl); },
    "linked-list": function (hl) {
      if (!S.arr.length) return '<div class="viz-empty">Empty list — HEAD → NULL. Insert a node to begin.</div>';
      var html = '<div class="viz-ll"><span class="viz-marker navy">HEAD&nbsp;→</span>';
      S.arr.forEach(function (v, i) {
        var cls = "viz-ll-node";
        if ((hl.found || []).indexOf(i) >= 0) cls += " found";
        else if ((hl.active || []).indexOf(i) >= 0) cls += " active";
        if (hl.newIdx === i) cls += " new";
        html += '<div class="viz-cell-wrap"><div class="' + cls + '">' +
          '<span class="viz-ll-val">' + esc(v) + '</span><span class="viz-ll-next">next</span></div>' +
          '<div class="viz-idx">node ' + i + "</div></div>" +
          '<span class="viz-ll-arrow">→</span>';
      });
      return html + '<span class="viz-ll-null">NULL</span></div>';
    },
    "stack": function (hl) {
      if (!S.arr.length) return '<div class="viz-empty">Empty stack.</div><div class="viz-stack-base"></div>';
      var html = '<div class="viz-stack"><span class="viz-stack-tag">▲ Top — push / pop here</span>';
      for (var i = S.arr.length - 1; i >= 0; i--) {
        var cls = "viz-stack-item" + (i === S.arr.length - 1 ? " top" : "");
        if ((hl.active || []).indexOf(i) >= 0) cls += " active";
        if ((hl.found || []).indexOf(i) >= 0) cls += " active";
        if (hl.newIdx === i) cls += " new";
        html += '<div class="' + cls + '">' + esc(S.arr[i]) + "</div>";
      }
      return html + '<div class="viz-stack-base"></div><span class="viz-idx">bottom</span></div>';
    },
    "queue": function (hl) {
      var markers = {};
      if (S.arr.length) { markers[0] = "FRONT ▼"; markers[S.arr.length - 1] = (markers[S.arr.length - 1] ? "FRONT · REAR ▼" : "REAR ▼"); }
      return cellsHtml(S.arr, hl, { markers: markers, empty: "Empty queue — enqueue a value." });
    },
    "circular-queue": function (hl) {
      var markers = {};
      if (S.count > 0) {
        markers[S.front] = "FRONT ▼";
        markers[S.rear] = markers[S.rear] ? "FRONT · REAR ▼" : "REAR ▼";
      }
      return cellsHtml(S.slots, hl, { markers: markers }) +
        '<p class="viz-note" style="text-align:center">Ring of 6: after slot 5 comes slot 0 again — (rear + 1) mod 6.</p>';
    },
    "priority-queue": function (hl) {
      if (!S.heap.length) return '<div class="viz-empty">Empty heap — insert a value.</div>';
      return arrayTreeSvg(S.heap, hl) +
        '<div><p class="viz-note" style="text-align:center;margin:0 0 .45rem">Same heap as an array — children of i live at 2i+1 and 2i+2:</p>' +
        cellsHtml(S.heap, hl) + "</div>";
    },
    "tree-traversal": function (hl) { return arrayTreeSvg(S.tree, hl); },
    "bst": function (hl) { return objectTreeSvg(S.root, hl); },
    "graph": function (hl) { return graphSvg(GRAPH_NODES, GRAPH_EDGES, hl, false); },
    "hashing": function (hl) {
      if (S.mode === "chaining") {
        return '<div class="viz-hash">' + S.buckets.map(function (bucket, i) {
          var bCls = "viz-hash-bucket";
          if ((hl.found || []).indexOf(i) >= 0) bCls += " found";
          else if ((hl.active || []).indexOf(i) >= 0) bCls += " active";
          var keys = bucket.length ? bucket.map(function (k, j) {
            var kCls = "viz-hash-key";
            if (hl.activeKey === k && hl.activeBucket === i) kCls += " active";
            if (hl.foundKey === k && hl.foundBucket === i) kCls += " found";
            if (hl.newKey === k && hl.newBucket === i && j === bucket.length - 1) kCls += " new";
            return '<span class="viz-ll-arrow">→</span><span class="' + kCls + '">' + esc(k) + "</span>";
          }).join("") + '<span class="viz-ll-arrow">→</span><span class="viz-hash-null">NULL</span>'
            : '<span class="viz-ll-arrow">→</span><span class="viz-hash-null">NULL</span>';
          return '<div class="viz-hash-row"><span class="' + bCls + '">[' + i + "]</span>" + keys + "</div>";
        }).join("") + "</div>";
      }
      return cellsHtml(S.slots, hl, { markers: hl.markers || {} });
    },
    "sorting": function (hl) {
      var arr = hl.arr || S.arr;
      var max = Math.max.apply(null, arr.concat([1]));
      return '<div class="viz-bars">' + arr.map(function (v, i) {
        var cls = "viz-bar";
        if ((hl.sorted || []).indexOf(i) >= 0) cls += " sorted";
        else if ((hl.swap || []).indexOf(i) >= 0) cls += " swap";
        else if ((hl.compare || []).indexOf(i) >= 0) cls += " compare";
        return '<div class="viz-bar-wrap"><span class="viz-bar-val">' + esc(v) + "</span>" +
          '<div class="' + cls + '" style="height:' + Math.max(8, Math.round(v / max * 170)) + 'px"></div></div>';
      }).join("") + "</div>";
    },
    "searching": function (hl) { return cellsHtml(S.arr, hl); }
  };

  /* ================= Operation handlers ================= */
  function full(what, cap) { log(what + " is full (capacity " + cap + " for this demo). Remove something first.", "warn"); }
  function empty(what) { log(what + " is empty — nothing to remove.", "warn"); }

  var HANDLERS = {
    /* ---------- Array ---------- */
    "array": {
      insertEnd: async function (token) {
        var v = readValue(); if (v === null) return;
        if (S.arr.length >= 12) return full("Array", 12);
        S.arr.push(v); countOp();
        renderStage({ newIdx: S.arr.length - 1, info: "Inserted " + v + " at index " + (S.arr.length - 1) + " — O(1), no shifting." });
        log("Insert " + v + " at end → index " + (S.arr.length - 1) + ". O(1).", "ok");
        await tick(token);
      },
      deleteValue: async function (token) {
        var v = readValue(); if (v === null) return;
        countOp();
        var idx = S.arr.indexOf(v);
        if (idx < 0) {
          renderStage({ info: v + " is not in the array — nothing deleted." });
          await tick(token);
          return;
        }
        renderStage({ bad: [idx], info: "Deleting " + v + " at index " + idx + "…" });
        await tick(token);
        S.arr.splice(idx, 1);
        renderStage({ info: "Deleted " + v + ". Elements after it shifted left — O(n)." });
        await tick(token);
      },
      search: async function (token) {
        var v = readValue(); if (v === null) return;
        countOp();
        for (var i = 0; i < S.arr.length; i++) {
          var hit = S.arr[i] === v;
          renderStage({ active: hit ? [] : [i], found: hit ? [i] : [], dim: range(0, i - 1),
            info: hit ? "Found " + v + " at index " + i + " after " + (i + 1) + " check(s)." : "Checking [" + i + "] = " + S.arr[i] + " ≠ " + v + "…" });
          await tick(token, 0.85);
          if (hit) { log("Search " + v + ": found at index " + i + " (" + (i + 1) + " comparisons).", "ok"); return; }
        }
        renderStage({ dim: range(0, S.arr.length - 1), info: v + " is not in the array — checked all " + S.arr.length + " elements." });
        log("Search " + v + ": not found after " + S.arr.length + " comparisons. O(n).", "warn");
      }
    },

    /* ---------- Linked List ---------- */
    "linked-list": {
      insertHead: async function (token) {
        var v = readValue(); if (v === null) return;
        if (S.arr.length >= 9) return full("Linked list", 9);
        S.arr.unshift(v); countOp();
        renderStage({ newIdx: 0, info: "New node " + v + " → old head. HEAD now points to " + v + ". O(1) — no traversal, no shifting." });
        log("Insert " + v + " at head: new.next = old head, HEAD = new. O(1).", "ok");
        await tick(token);
      },
      deleteValue: async function (token) {
        var v = readValue(); if (v === null) return;
        countOp();
        for (var i = 0; i < S.arr.length; i++) {
          var hit = S.arr[i] === v;
          renderStage({ active: hit ? [] : [i], bad: hit ? [i] : [],
            info: hit ? "Found " + v + " at node " + i + " — unlinking it…" : "Checking node " + S.arr[i] + "…" });
          await tick(token, 0.85);
          if (hit) {
            S.arr.splice(i, 1);
            renderStage({ info: "Deleted " + v + ". Previous node's next now skips it" + (i === 0 ? " (HEAD moved)" : "") + "." });
            log("Deleted " + v + " by rewiring one next pointer. Search cost O(n), unlink O(1).", "ok");
            return;
          }
        }
        renderStage({ info: v + " not found — reached NULL." });
        log("Delete " + v + ": not in the list (walked to NULL).", "warn");
      },
      search: async function (token) {
        var v = readValue(); if (v === null) return;
        countOp();
        for (var i = 0; i < S.arr.length; i++) {
          var hit = S.arr[i] === v;
          renderStage({ active: hit ? [] : [i], found: hit ? [i] : [],
            info: hit ? "Found " + v + " at node " + i + " after following " + i + " next pointer(s)." : "At node " + S.arr[i] + " — follow next →" });
          await tick(token, 0.85);
          if (hit) { log("Search " + v + ": found at node " + i + ". No direct index access in a linked list — O(n).", "ok"); return; }
        }
        renderStage({ info: v + " not found — reached NULL." });
        log("Search " + v + ": not found (walked to NULL). O(n).", "warn");
      }
    },

    /* ---------- Stack ---------- */
    "stack": {
      push: async function (token) {
        var v = readValue(); if (v === null) return;
        if (S.arr.length >= 8) return full("Stack", 8);
        S.arr.push(v); countOp();
        renderStage({ newIdx: S.arr.length - 1, info: "Pushed " + v + ". It is the new TOP — it will pop first (LIFO)." });
        log("Push " + v + " onto the top. O(1).", "ok");
        await tick(token);
      },
      pop: async function (token) {
        if (!S.arr.length) return empty("Stack");
        countOp();
        var top = S.arr[S.arr.length - 1];
        renderStage({ active: [S.arr.length - 1], info: "Popping TOP = " + top + "…" });
        await tick(token);
        S.arr.pop();
        renderStage({ info: "Popped " + top + "." + (S.arr.length ? " New TOP = " + S.arr[S.arr.length - 1] + "." : " Stack is now empty.") });
        log("Pop returned " + top + " (last pushed, first out). O(1).", "ok");
      },
      peek: async function (token) {
        if (!S.arr.length) return empty("Stack");
        countOp();
        var top = S.arr[S.arr.length - 1];
        renderStage({ found: [S.arr.length - 1], info: "Peek: TOP = " + top + " — looked, but not removed." });
        log("Peek → " + top + " (stack unchanged). O(1).", "ok");
        await tick(token);
      }
    },

    /* ---------- Queue ---------- */
    "queue": {
      enqueue: async function (token) {
        var v = readValue(); if (v === null) return;
        if (S.arr.length >= 10) return full("Queue", 10);
        S.arr.push(v); countOp();
        renderStage({ newIdx: S.arr.length - 1, info: "Enqueued " + v + " at the REAR. It waits behind " + (S.arr.length - 1) + " element(s)." });
        log("Enqueue " + v + " at rear. O(1).", "ok");
        await tick(token);
      },
      dequeue: async function (token) {
        if (!S.arr.length) return empty("Queue");
        countOp();
        var front = S.arr[0];
        renderStage({ active: [0], info: "Dequeuing FRONT = " + front + " (it waited longest — FIFO)…" });
        await tick(token);
        S.arr.shift();
        renderStage({ info: "Dequeued " + front + "." + (S.arr.length ? " New FRONT = " + S.arr[0] + "." : " Queue is now empty.") });
        log("Dequeue returned " + front + " (first in, first out). O(1) with front/rear pointers.", "ok");
      },
      peek: async function (token) {
        if (!S.arr.length) return empty("Queue");
        countOp();
        renderStage({ found: [0], info: "Peek: FRONT = " + S.arr[0] + " — next to leave, still in the queue." });
        log("Peek front → " + S.arr[0] + " (queue unchanged). O(1).", "ok");
        await tick(token);
      }
    },

    /* ---------- Circular Queue (capacity 6) ---------- */
    "circular-queue": {
      enqueue: async function (token) {
        var v = readValue(); if (v === null) return;
        if (S.count === S.capacity) {
          renderStage({ bad: range(0, 5), info: "Queue FULL — count = 6 = capacity. Dequeue before enqueueing." });
          log("Enqueue " + v + " rejected: circular queue is full (count = capacity = 6).", "bad");
          await tick(token); renderStage({});
          return;
        }
        countOp();
        var wrapped = S.count > 0 && S.rear === S.capacity - 1;
        if (S.count === 0) { S.front = 0; S.rear = 0; }
        else S.rear = (S.rear + 1) % S.capacity;
        S.slots[S.rear] = v; S.count++;
        renderStage({ newIdx: S.rear, found: [S.rear],
          info: "Enqueued " + v + " at slot " + S.rear + (wrapped ? " — rear WRAPPED from 5 back to 0 (mod 6)!" : "") +
            " front=" + S.front + ", rear=" + S.rear + ", count=" + S.count + "/6." });
        log("Enqueue " + v + " → rear = " + S.rear + (wrapped ? " (wrapped 5 → 0)" : "") + ", count = " + S.count + ". O(1).", "ok");
        await tick(token);
      },
      dequeue: async function (token) {
        if (S.count === 0) return empty("Circular queue");
        countOp();
        var idx = S.front, v = S.slots[idx];
        renderStage({ active: [idx], info: "Dequeuing " + v + " from front slot " + idx + "…" });
        await tick(token);
        S.slots[idx] = null; S.count--;
        var wrapped = false;
        if (S.count === 0) { S.front = -1; S.rear = -1; }
        else { wrapped = idx === S.capacity - 1; S.front = (S.front + 1) % S.capacity; }
        renderStage({ info: "Dequeued " + v + ". " + (S.count === 0 ? "Queue empty — front = rear = −1."
          : "front moved to " + S.front + (wrapped ? " (wrapped 5 → 0)" : "") + ", count = " + S.count + "/6. Slot " + idx + " is free for reuse.") });
        log("Dequeue returned " + v + " from slot " + idx + "; front = " + S.front + ", count = " + S.count + ". O(1).", "ok");
      },
      peek: async function (token) {
        if (S.count === 0) return empty("Circular queue");
        countOp();
        renderStage({ found: [S.front], info: "Peek: front slot " + S.front + " holds " + S.slots[S.front] + " — next to leave." });
        log("Peek front → " + S.slots[S.front] + " at slot " + S.front + ". O(1).", "ok");
        await tick(token);
      }
    },

    /* ---------- Priority Queue (min-heap) ---------- */
    "priority-queue": {
      insert: async function (token) {
        var v = readValue(); if (v === null) return;
        if (S.heap.length >= 15) return full("Heap", 15);
        countOp();
        S.heap.push(v);
        var i = S.heap.length - 1;
        renderStage({ active: [i], info: "Inserted " + v + " at leaf [" + i + "]. Now bubble up while parent > child…" });
        log("Insert " + v + " at index " + i + ", then bubble up.");
        await tick(token);
        while (i > 0) {
          var p = Math.floor((i - 1) / 2);
          renderStage({ compare: [p, i], info: "Compare parent [" + p + "]=" + S.heap[p] + " with child [" + i + "]=" + S.heap[i] + "…" });
          await tick(token, 0.9);
          if (S.heap[p] <= S.heap[i]) {
            renderStage({ found: [i], info: "Parent " + S.heap[p] + " ≤ " + S.heap[i] + " — heap property restored. Min is still " + S.heap[0] + "." });
            log("Bubble up stopped at index " + i + " (parent ≤ child). Insert O(log n).", "ok");
            return;
          }
          swap(S.heap, p, i);
          renderStage({ active: [p, i], info: "Parent was bigger — swapped. " + v + " rises to [" + p + "]." });
          log("Swap [" + p + "] ↔ [" + i + "] — " + v + " bubbles up.");
          i = p;
          await tick(token, 0.9);
        }
        renderStage({ found: [0], info: v + " bubbled all the way to the root — it is the new minimum." });
        log(v + " reached the root: new minimum. Insert O(log n).", "ok");
      },
      extractMin: async function (token) {
        if (!S.heap.length) return empty("Priority queue");
        countOp();
        var min = S.heap[0], last = S.heap.pop();
        renderStage({ bad: [0], info: "Extracting min = " + min + " from the root…" });
        await tick(token);
        if (S.heap.length) {
          S.heap[0] = last;
          renderStage({ active: [0], info: "Last leaf " + last + " moved to the root. Now bubble down…" });
          log("Extract min " + min + "; moved last element " + last + " to root, bubbling down.");
          await tick(token);
          var i = 0;
          for (;;) {
            var l = 2 * i + 1, r = 2 * i + 2, smallest = i;
            if (l < S.heap.length && S.heap[l] < S.heap[smallest]) smallest = l;
            if (r < S.heap.length && S.heap[r] < S.heap[smallest]) smallest = r;
            if (smallest === i) break;
            renderStage({ compare: [i, smallest], info: "Smaller child is [" + smallest + "]=" + S.heap[smallest] + " < " + S.heap[i] + " — swap down." });
            await tick(token, 0.9);
            swap(S.heap, i, smallest);
            renderStage({ active: [i, smallest], info: "Swapped [" + i + "] ↔ [" + smallest + "]." });
            log("Bubble down: swap [" + i + "] ↔ [" + smallest + "].");
            i = smallest;
            await tick(token, 0.9);
          }
          renderStage({ found: [0], info: "Extracted " + min + ". New min = " + S.heap[0] + " at the root." });
        } else {
          renderStage({ info: "Extracted " + min + ". Heap is now empty." });
        }
        log("Extract min returned " + min + ". O(log n).", "ok");
      },
      peek: async function (token) {
        if (!S.heap.length) return empty("Priority queue");
        countOp();
        renderStage({ found: [0], info: "Peek: minimum = " + S.heap[0] + " — always at the root, O(1)." });
        log("Peek min → " + S.heap[0] + " (root). O(1).", "ok");
        await tick(token);
      }
    },

    /* ---------- Tree Traversal ---------- */
    "tree-traversal": {
      preorder: function (token) { return traverse(token, "Preorder (Root → Left → Right)", "pre"); },
      inorder: function (token) { return traverse(token, "Inorder (Left → Root → Right)", "in"); },
      postorder: function (token) { return traverse(token, "Postorder (Left → Right → Root)", "post"); }
    },

    /* ---------- BST ---------- */
    "bst": {
      insert: async function (token) {
        var v = readValue(); if (v === null) return;
        if (countNodes(S.root) >= 15) return full("BST", 15);
        countOp();
        var path = bstPath(S.root, v);
        for (var i = 0; i < path.length; i++) {
          var n = path[i];
          renderStage({ activeVals: [n.v], doneVals: path.slice(0, i).map(function (x) { return x.v; }),
            info: v === n.v ? v + " already exists — BSTs here store each value once."
              : v + (v < n.v ? " < " + n.v + " → go LEFT" : " > " + n.v + " → go RIGHT") });
          await tick(token, 0.9);
          if (v === n.v) { log("Insert " + v + ": duplicate rejected.", "warn"); return; }
        }
        S.root = bstInsertPlain(S.root, v);
        renderStage({ foundVals: [v], doneVals: path.map(function (x) { return x.v; }),
          info: "Inserted " + v + " as a leaf after " + path.length + " comparison(s)." });
        log("Inserted " + v + " after " + path.length + " comparison(s). Average O(log n).", "ok");
        await tick(token);
      },
      search: function (token) { return treeSearch(token, "BST"); },
      deleteValue: async function (token) {
        var v = readValue(); if (v === null) return;
        countOp();
        var path = bstPath(S.root, v);
        var foundNode = path.length && path[path.length - 1].v === v ? path[path.length - 1] : null;
        for (var i = 0; i < path.length; i++) {
          renderStage({ activeVals: [path[i].v], doneVals: path.slice(0, i).map(function (x) { return x.v; }),
            info: "Searching for " + v + "… at " + path[i].v });
          await tick(token, 0.85);
        }
        if (!foundNode) {
          renderStage({ info: v + " is not in the tree — nothing deleted." });
          log("Delete " + v + ": not found.", "warn");
          return;
        }
        var caseText = !foundNode.l && !foundNode.r ? "leaf — simply remove it"
          : (!foundNode.l || !foundNode.r) ? "one child — child takes its place"
          : "two children — replace with inorder predecessor (largest in left subtree = " + maxValue(foundNode.l) + "), then delete that predecessor";
        renderStage({ badVals: [v], info: "Deleting " + v + ": " + caseText + "." });
        log("Delete " + v + " (" + caseText + ").");
        await tick(token, 1.2);
        S.root = bstDelete(S.root, v);
        renderStage({ info: "Deleted " + v + ". BST order preserved — inorder is still sorted." });
        log("Deleted " + v + ". Average O(log n).", "ok");
      }
    },

  };

  function range(a, b) {
    var out = [];
    for (var i = a; i <= b; i++) out.push(i);
    return out;
  }
  function swap(arr, i, j) { var t = arr[i]; arr[i] = arr[j]; arr[j] = t; }
  function countNodes(node) { return node ? 1 + countNodes(node.l) + countNodes(node.r) : 0; }
  function minValue(node) { while (node.l) node = node.l; return node.v; }
  function maxValue(node) { while (node.r) node = node.r; return node.v; }
  function bstPath(rootNode, v) {
    var path = [], node = rootNode;
    while (node) {
      path.push(node);
      if (v === node.v) break;
      node = v < node.v ? node.l : node.r;
    }
    return path;
  }
  function bstDelete(node, v) {
    if (!node) return null;
    if (v < node.v) node.l = bstDelete(node.l, v);
    else if (v > node.v) node.r = bstDelete(node.r, v);
    else {
      if (!node.l) return node.r;
      if (!node.r) return node.l;
      node.v = maxValue(node.l);
      node.l = bstDelete(node.l, node.v);
    }
    return node;
  }
  async function treeSearch(token, label) {
    var v = readValue(); if (v === null) return;
    countOp();
    var path = bstPath(S.root, v);
    for (var i = 0; i < path.length; i++) {
      var n = path[i], hit = n.v === v;
      renderStage({ activeVals: hit ? [] : [n.v], foundVals: hit ? [n.v] : [],
        doneVals: path.slice(0, i).map(function (x) { return x.v; }),
        info: hit ? "Found " + v + " after " + (i + 1) + " comparison(s) — each step discarded half the tree."
          : v + (v < n.v ? " < " + n.v + " → go LEFT (right subtree discarded)" : " > " + n.v + " → go RIGHT (left subtree discarded)") });
      await tick(token, 0.95);
      if (hit) { log(label + " search " + v + ": found in " + (i + 1) + " comparison(s). O(log n) when balanced.", "ok"); return; }
    }
    renderStage({ doneVals: path.map(function (x) { return x.v; }),
      info: v + " not found — fell off the tree at a NULL child after " + path.length + " comparison(s)." });
    log(label + " search " + v + ": not found (" + path.length + " comparisons).", "warn");
  }
  async function traverse(token, label, kind) {
    countOp();
    var order = [];
    (function walk(i) {
      if (i >= S.tree.length) return;
      if (kind === "pre") order.push(i);
      walk(2 * i + 1);
      if (kind === "in") order.push(i);
      walk(2 * i + 2);
      if (kind === "post") order.push(i);
    })(0);
    log(label + " started.");
    var visitedIdx = [], seq = [];
    for (var s = 0; s < order.length; s++) {
      var i = order[s];
      seq.push(S.tree[i]);
      renderStage({ active: [i], done: visitedIdx.slice(),
        info: seqHtml(label + ":", seq) });
      await tick(token, 1);
      visitedIdx.push(i);
    }
    renderStage({ done: visitedIdx, info: seqHtml(label + " =", seq) });
    log(label + " = " + seq.join(" → ") + ". Visits every node once: O(n).", "ok");
  }

  /* ---------- Graph BFS / DFS ---------- */
  HANDLERS["graph"] = {
    bfs: async function (token) {
      countOp();
      var adj = adjacency(GRAPH_EDGES, false);
      var start = S.start, seen = {}, order = {}, seq = [], edges = {}, nodes = {};
      var queue = [start]; seen[start] = true;
      log("BFS from " + start + ": queue starts as [" + start + "].");
      while (queue.length) {
        var u = queue.shift();
        seq.push(u); order[u] = seq.length; nodes[u] = "active";
        renderStage({ nodes: clone(nodes), edges: clone(edges), order: clone(order),
          info: seqHtml("BFS visited:", seq) + ' &nbsp; Queue: [' + esc(queue.join(", ") || "empty") + "]" });
        await tick(token, 1.1);
        nodes[u] = "done";
        adj[u].forEach(function (w) {
          if (!seen[w]) {
            seen[w] = true; queue.push(w);
            edges[edgeKey(u, w)] = "done";
            log("BFS: " + u + " discovers " + w + " → enqueue " + w + ". Queue: [" + queue.join(", ") + "]");
          }
        });
        renderStage({ nodes: clone(nodes), edges: clone(edges), order: clone(order),
          info: seqHtml("BFS visited:", seq) + ' &nbsp; Queue: [' + esc(queue.join(", ") || "empty") + "]" });
        await tick(token, 0.8);
      }
      renderStage({ nodes: nodes, edges: edges, order: order, info: seqHtml("BFS order from " + start + ":", seq) });
      log("BFS order: " + seq.join(" → ") + ". Level by level, using a queue. O(V + E).", "ok");
    },
    dfs: async function (token) {
      countOp();
      var adj = adjacency(GRAPH_EDGES, false);
      var start = S.start, seen = {}, order = {}, seq = [], edges = {}, nodes = {};
      log("DFS from " + start + ": dive deep first, backtrack when stuck — it uses a stack.");
      async function dfs(u) {
        seen[u] = true; seq.push(u); order[u] = seq.length; nodes[u] = "active";
        renderStage({ nodes: clone(nodes), edges: clone(edges), order: clone(order),
          info: seqHtml("DFS visited:", seq) });
        await tick(token, 1.1);
        for (var i = 0; i < adj[u].length; i++) {
          var w = adj[u][i];
          if (!seen[w]) {
            edges[edgeKey(u, w)] = "done";
            log("DFS: " + u + " → " + w + " (go deeper).");
            await dfs(w);
            nodes[u] = "active";
            renderStage({ nodes: clone(nodes), edges: clone(edges), order: clone(order),
              info: seqHtml("DFS visited:", seq) + " &nbsp; Backtracked to " + esc(u) + "." });
            await tick(token, 0.7);
          }
        }
        nodes[u] = "done";
      }
      await dfs(start);
      renderStage({ nodes: nodes, edges: edges, order: order, info: seqHtml("DFS order from " + start + ":", seq) });
      log("DFS order: " + seq.join(" → ") + ". Deep first, using a stack. O(V + E).", "ok");
    }
  };

  /* ---------- Dijkstra / Kruskal (shared weighted graph) ---------- */
  var WEIGHTED = {
    dijkstra: async function (token) {
      countOp();
      var adj = adjacency(W_EDGES, true);
      var dist = {}, prev = {}, settled = {}, nodes = {}, edges = {}, labels = {};
      Object.keys(W_NODES).forEach(function (n) { dist[n] = Infinity; labels[n] = "dist ∞"; });
      dist.A = 0; labels.A = "dist 0";
      log("Dijkstra from A: dist[A]=0, everything else ∞. Repeatedly settle the closest unsettled node.");
      renderStage({ nodes: {}, edges: {}, labels: clone(labels), info: "Start: dist[A] = 0, all others ∞." });
      await tick(token, 1.1);
      for (;;) {
        var u = null, best = Infinity;
        Object.keys(W_NODES).forEach(function (n) {
          if (!settled[n] && dist[n] < best) { best = dist[n]; u = n; }
        });
        if (u === null) break;
        settled[u] = true; nodes[u] = "active";
        renderStage({ nodes: clone(nodes), edges: clone(edges), labels: clone(labels),
          info: "Settle " + u + " — its shortest distance " + dist[u] + " is now final. Relaxing its edges…" });
        log("Settle " + u + " (dist " + dist[u] + " final).");
        await tick(token, 1.15);
        for (var i = 0; i < adj[u].length; i++) {
          var w = adj[u][i][0], weight = adj[u][i][1];
          if (settled[w]) continue;
          edges[edgeKey(u, w)] = "active";
          var nd = dist[u] + weight;
          if (nd < dist[w]) {
            log("Relax " + u + "→" + w + ": " + dist[u] + " + " + weight + " = " + nd +
              " < " + (dist[w] === Infinity ? "∞" : dist[w]) + " → dist[" + w + "] = " + nd + ".");
            dist[w] = nd; prev[w] = u; labels[w] = "dist " + nd;
          } else {
            log("Relax " + u + "→" + w + ": " + dist[u] + " + " + weight + " = " + nd +
              " ≥ " + dist[w] + " → keep dist[" + w + "] = " + dist[w] + ".");
          }
          renderStage({ nodes: clone(nodes), edges: clone(edges), labels: clone(labels),
            info: "Relaxing edge " + u + "–" + w + " (weight " + weight + ")…" });
          await tick(token, 0.85);
          delete edges[edgeKey(u, w)];
        }
        nodes[u] = "done";
      }
      var path = [], cur = "F";
      while (cur) { path.unshift(cur); cur = prev[cur]; }
      for (var j = 0; j + 1 < path.length; j++) edges[edgeKey(path[j], path[j + 1])] = "done";
      nodes.F = "found";
      renderStage({ nodes: nodes, edges: edges, labels: labels,
        info: seqHtml("Shortest route A → F:", path) + " &nbsp; Total = <strong>" + dist.F + " km</strong>" });
      log("Shortest A→F route: " + path.join(" → ") + " = " + dist.F + " km. Dijkstra O(E log V); no negative weights allowed.", "ok");
      await tick(token);
    },
    kruskal: async function (token) {
      countOp();
      var sorted = W_EDGES.slice().sort(function (a, b) { return a[2] - b[2]; });
      var parent = {};
      Object.keys(W_NODES).forEach(function (n) { parent[n] = n; });
      function find(x) { while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; }
      var edges = {}, nodes = {}, total = 0, taken = [];
      log("Kruskal: sort edges by weight — " +
        sorted.map(function (e) { return e[0] + e[1] + "(" + e[2] + ")"; }).join(", ") +
        ". Take an edge unless it forms a cycle.");
      renderStage({ nodes: {}, edges: {}, info: "Edges sorted cheapest first. Union-Find rejects any edge that would form a cycle." });
      await tick(token, 1.2);
      for (var i = 0; i < sorted.length && taken.length < 5; i++) {
        var e = sorted[i], key = edgeKey(e[0], e[1]);
        edges[key] = "active";
        renderStage({ nodes: clone(nodes), edges: clone(edges),
          info: "Considering " + e[0] + "–" + e[1] + " (weight " + e[2] + ")…" });
        await tick(token, 1);
        if (find(e[0]) !== find(e[1])) {
          parent[find(e[0])] = find(e[1]);
          edges[key] = "done"; nodes[e[0]] = "done"; nodes[e[1]] = "done";
          total += e[2]; taken.push(e[0] + "–" + e[1]);
          log("Take " + e[0] + "–" + e[1] + " (" + e[2] + ") — connects two separate groups. Running total " + total + ".", "ok");
          renderStage({ nodes: clone(nodes), edges: clone(edges),
            info: "Accepted " + e[0] + "–" + e[1] + ". MST so far: " + esc(taken.join(", ")) + " · total " + total + "." });
        } else {
          edges[key] = "rejected";
          log("Skip " + e[0] + "–" + e[1] + " (" + e[2] + ") — " + e[0] + " and " + e[1] + " are already connected; it would form a cycle.", "warn");
          renderStage({ nodes: clone(nodes), edges: clone(edges),
            info: "Rejected " + e[0] + "–" + e[1] + " — would form a cycle." });
        }
        await tick(token, 1);
      }
      Object.keys(W_NODES).forEach(function (n) { nodes[n] = "done"; });
      renderStage({ nodes: nodes, edges: edges,
        info: "MST edges: <strong>" + esc(taken.join(", ")) + "</strong> · total weight = <strong>" + total +
          "</strong> · " + taken.length + " edges for 6 nodes (always n−1)." });
      log("MST complete: " + taken.join(", ") + " — total " + total + ". Cheapest network touching every node. Kruskal O(E log E).", "ok");
      await tick(token);
    }
  };

  /* ---------- Hashing (size 7) ---------- */
  HANDLERS["hashing"] = {
    modeToggle: async function (token) {
      await setHashMode(token, S.mode === "probing" ? "chaining" : "probing");
    },
    insert: async function (token) {
      var v = readValue(); if (v === null) return;
      if (S.keys.indexOf(v) >= 0) {
        log("Insert " + v + ": already in the table — keys are unique.", "warn");
        return;
      }
      if (S.keys.length >= 7) return full("Hash table", 7);
      countOp();
      var home = hashOf(v, S.size);
      log("h(" + v + ") = " + v + " mod 7 = " + home + ".");
      if (S.mode === "chaining") {
        renderStage({ active: [home], info: "h(" + v + ") = " + home + " → bucket [" + home + "]" +
          (S.buckets[home].length ? " already holds " + S.buckets[home].join(", ") + " — collision! Chaining just appends to the list." : " is empty.") });
        await tick(token, 1.1);
        S.buckets[home].push(v); S.keys.push(v);
        renderStage({ found: [home], newKey: v, newBucket: home,
          info: "Inserted " + v + " into bucket [" + home + "] chain (length " + S.buckets[home].length + ")." });
        log("Inserted " + v + " at bucket " + home + " (chaining). Average O(1).", "ok");
        await tick(token);
        return;
      }
      var i = home, probes = 0;
      while (S.slots[i] !== null) {
        probes++;
        renderStage({ compare: [i], markers: markerAt(home, "h(k) ▼"),
          info: "Slot [" + i + "] holds " + S.slots[i] + " — collision!" +
            " Probe next: (" + i + " + 1) mod 7 = " + ((i + 1) % 7) + "." });
        log("Probe slot " + i + ": occupied by " + S.slots[i] + " → try " + ((i + 1) % 7) + ".");
        await tick(token, 0.95);
        i = (i + 1) % S.size;
        if (probes > S.size) break;
      }
      S.slots[i] = v; S.keys.push(v);
      renderStage({ newIdx: i, found: [i], markers: markerAt(home, "h(k) ▼"),
        info: "Inserted " + v + " at slot [" + i + "] after " + probes + " probe(s)." });
      log("Inserted " + v + " at slot " + i + " (" + probes + " collision probe(s)). Average O(1), worst O(n).", "ok");
      await tick(token);
    },
    search: async function (token) {
      var v = readValue(); if (v === null) return;
      countOp();
      var home = hashOf(v, S.size);
      log("Search " + v + ": h(" + v + ") = " + home + ".");
      if (S.mode === "chaining") {
        var bucket = S.buckets[home];
        renderStage({ active: [home], info: "Bucket [" + home + "] chain: " + (bucket.join(" → ") || "empty") + ". Walking it…" });
        await tick(token);
        for (var j = 0; j < bucket.length; j++) {
          var hitC = bucket[j] === v;
          renderStage({ active: [home], activeKey: hitC ? null : bucket[j], activeBucket: home,
            found: hitC ? [home] : [], foundKey: hitC ? v : null, foundBucket: home,
            info: hitC ? "Found " + v + " in bucket [" + home + "] after " + (j + 1) + " check(s)."
              : bucket[j] + " ≠ " + v + " — follow next →" });
          await tick(token, 0.9);
          if (hitC) { log("Search " + v + ": found in bucket " + home + " (" + (j + 1) + " checks).", "ok"); return; }
        }
        renderStage({ active: [home], info: v + " not found — bucket [" + home + "] chain ended at NULL." });
        log("Search " + v + ": not found (bucket " + home + " exhausted).", "warn");
        return;
      }
      var i = home, probes = 0;
      while (probes <= S.size) {
        probes++;
        var slot = S.slots[i];
        if (slot === v) {
          renderStage({ found: [i], markers: markerAt(home, "h(k) ▼"),
            info: "Found " + v + " at slot [" + i + "] after " + probes + " probe(s)." });
          log("Search " + v + ": found at slot " + i + " (" + probes + " probes).", "ok");
          await tick(token);
          return;
        }
        if (slot === null) {
          renderStage({ bad: [i], markers: markerAt(home, "h(k) ▼"),
            info: "Slot [" + i + "] is empty → " + v + " cannot be beyond here. Not found (" + probes + " probes)." });
          log("Search " + v + ": empty slot " + i + " stops the probe — not found.", "warn");
          await tick(token);
          return;
        }
        renderStage({ compare: [i], markers: markerAt(home, "h(k) ▼"),
          info: "Slot [" + i + "] = " + slot + " ≠ " + v +
            " → probe " + ((i + 1) % 7) + "." });
        await tick(token, 0.9);
        i = (i + 1) % S.size;
      }
      log("Search " + v + ": table full of other keys — not found.", "warn");
    }
  };
  function markerAt(i, label) { var m = {}; m[i] = label; return m; }
  async function setHashMode(token, mode) {
    S.mode = mode;
    rebuildHash(S);
    renderStage({ info: "Switched to " + (mode === "probing" ? "linear probing" : "chaining") +
      " — all " + S.keys.length + " key(s) rehashed: [" + S.keys.join(", ") + "]." });
    updateHashModeButton();
    await tick(token, 0.6);
  }
  function updateHashModeButton() {
    var btn = U.$('[data-viz-op="modeToggle"]', root);
    if (btn && S) btn.textContent = "Mode: " + (S.mode === "probing" ? "Probing" : "Chaining");
  }

  /* ---------- Sorting ---------- */
  HANDLERS["sorting"] = {
    runSort: function (token) {
      var select = U.$("#vizSelect", root);
      var algo = select ? select.value : "bubble";
      return (HANDLERS["sorting"][algo] || HANDLERS["sorting"].bubble)(token);
    },
    bubble: function (token) { return playSort(token, "Bubble Sort", sortBubble); },
    selection: function (token) { return playSort(token, "Selection Sort", sortSelection); },
    insertion: function (token) { return playSort(token, "Insertion Sort", sortInsertion); },
    merge: function (token) { return playSort(token, "Merge Sort", sortMerge); },
    quick: function (token) { return playSort(token, "Quick Sort", sortQuick); }
  };
  function stepRecorder(arr) {
    var steps = [], stats = { comparisons: 0, swaps: 0 };
    return {
      steps: steps, stats: stats,
      push: function (compare, swapIdx, sorted) {
        steps.push({ arr: arr.slice(), compare: compare || [], swap: swapIdx || [], sorted: (sorted || []).slice() });
      }
    };
  }
  function sortBubble(a) {
    var r = stepRecorder(a), n = a.length, sorted = [];
    for (var i = 0; i < n - 1; i++) {
      var swapped = false;
      for (var j = 0; j < n - 1 - i; j++) {
        r.stats.comparisons++;
        r.push([j, j + 1], [], sorted);
        if (a[j] > a[j + 1]) { swap(a, j, j + 1); r.stats.swaps++; swapped = true; r.push([], [j, j + 1], sorted); }
      }
      sorted.push(n - 1 - i);
      r.push([], [], sorted);
      if (!swapped) break;
    }
    return r;
  }
  function sortSelection(a) {
    var r = stepRecorder(a), n = a.length, sorted = [];
    for (var i = 0; i < n - 1; i++) {
      var min = i;
      for (var j = i + 1; j < n; j++) {
        r.stats.comparisons++;
        r.push([min, j], [], sorted);
        if (a[j] < a[min]) min = j;
      }
      if (min !== i) { swap(a, i, min); r.stats.swaps++; r.push([], [i, min], sorted); }
      sorted.push(i);
      r.push([], [], sorted);
    }
    return r;
  }
  function sortInsertion(a) {
    var r = stepRecorder(a), n = a.length;
    for (var i = 1; i < n; i++) {
      var key = a[i], j = i - 1;
      r.push([i], [], range(0, i - 1));
      while (j >= 0) {
        r.stats.comparisons++;
        r.push([j, j + 1], [], range(0, i - 1));
        if (a[j] <= key) break;
        a[j + 1] = a[j]; r.stats.swaps++;
        r.push([], [j, j + 1], range(0, i - 1));
        j--;
      }
      a[j + 1] = key;
      r.push([], [j + 1], range(0, i));
    }
    return r;
  }
  function sortMerge(a) {
    var r = stepRecorder(a);
    function merge(lo, mid, hi) {
      var left = a.slice(lo, mid + 1), right = a.slice(mid + 1, hi + 1);
      var i = 0, j = 0, k = lo;
      while (i < left.length && j < right.length) {
        r.stats.comparisons++;
        r.push([lo + i, mid + 1 + j], [], []);
        if (left[i] <= right[j]) a[k] = left[i++];
        else a[k] = right[j++];
        r.stats.swaps++;
        r.push([], [k], []);
        k++;
      }
      while (i < left.length) { a[k] = left[i++]; r.stats.swaps++; r.push([], [k], []); k++; }
      while (j < right.length) { a[k] = right[j++]; r.stats.swaps++; r.push([], [k], []); k++; }
    }
    (function ms(lo, hi) {
      if (lo >= hi) return;
      var mid = Math.floor((lo + hi) / 2);
      ms(lo, mid); ms(mid + 1, hi); merge(lo, mid, hi);
    })(0, a.length - 1);
    return r;
  }
  function sortQuick(a) {
    var r = stepRecorder(a), sorted = [];
    function qs(lo, hi) {
      if (lo > hi) return;
      if (lo === hi) { sorted.push(lo); r.push([], [], sorted); return; }
      var pivot = a[hi], i = lo;
      r.push([hi], [], sorted);
      for (var j = lo; j < hi; j++) {
        r.stats.comparisons++;
        r.push([j, hi], [], sorted);
        if (a[j] < pivot) {
          if (i !== j) { swap(a, i, j); r.stats.swaps++; r.push([], [i, j], sorted); }
          i++;
        }
      }
      swap(a, i, hi); r.stats.swaps++;
      sorted.push(i);
      r.push([], [i, hi], sorted);
      qs(lo, i - 1); qs(i + 1, hi);
    }
    qs(0, a.length - 1);
    return r;
  }
  async function playSort(token, label, algorithm) {
    countOp();
    var working = S.arr.slice();
    var result = algorithm(working);
    var steps = result.steps;
    log(label + " started on [" + S.arr.join(", ") + "].");
    var perStep = Math.max(35, Math.min(STEP_MS * 0.55, 7000 / Math.max(1, steps.length)));
    for (var s = 0; s < steps.length; s++) {
      var st = steps[s];
      renderStage({ arr: st.arr, compare: st.compare, swap: st.swap, sorted: st.sorted,
        info: label + " — step " + (s + 1) + "/" + steps.length +
          (st.swap.length ? " · swapping/moving" : st.compare.length ? " · comparing" : "") });
      await sleep(perStep);
      if (token !== runToken) throw { aborted: true };
    }
    S.arr = working;
    renderStage({ sorted: range(0, S.arr.length - 1),
      info: label + " finished: [" + S.arr.join(", ") + "] · " + result.stats.comparisons +
        " comparisons, " + result.stats.swaps + " swaps/moves." });
    log(label + " done in " + result.stats.comparisons + " comparisons and " + result.stats.swaps +
      " swaps/moves. Reset restores the bars.", "ok");
  }

  /* ---------- Searching ---------- */
  HANDLERS["searching"] = {
    linear: async function (token) {
      var v = readValue(); if (v === null) return;
      countOp();
      log("Linear search for " + v + " — check every element in order (works on unsorted data too).");
      for (var i = 0; i < S.arr.length; i++) {
        var hit = S.arr[i] === v;
        renderStage({ active: hit ? [] : [i], found: hit ? [i] : [], dim: range(0, i - 1),
          markers: markerAt(i, "checking ▼"),
          info: hit ? "Found " + v + " at index " + i + " after " + (i + 1) + " check(s)."
            : "[" + i + "] = " + S.arr[i] + " ≠ " + v + " — move on…" });
        await tick(token, 0.85);
        if (hit) { log("Linear search: found " + v + " at index " + i + " (" + (i + 1) + " checks). O(n).", "ok"); return; }
      }
      renderStage({ dim: range(0, S.arr.length - 1), info: v + " not found — checked all " + S.arr.length + " elements." });
      log("Linear search: " + v + " not found (" + S.arr.length + " checks). O(n).", "warn");
    },
    binary: async function (token) {
      var v = readValue(); if (v === null) return;
      countOp();
      var lo = 0, hi = S.arr.length - 1, checks = 0;
      log("Binary search for " + v + " — array is sorted, so each check halves the range.");
      while (lo <= hi) {
        var mid = Math.floor((lo + hi) / 2);
        checks++;
        var markers = {};
        markers[lo] = "low ▼"; markers[hi] = markers[hi] ? "low·high ▼" : "high ▼";
        markers[mid] = (markers[mid] ? markers[mid].replace(" ▼", "") + "·" : "") + "mid ▼";
        var dim = range(0, lo - 1).concat(range(hi + 1, S.arr.length - 1));
        var hit = S.arr[mid] === v;
        renderStage({ active: hit ? [] : [mid], found: hit ? [mid] : [], dim: dim, markers: markers,
          info: "low=" + lo + ", mid=" + mid + ", high=" + hi + " → arr[mid]=" + S.arr[mid] +
            (hit ? " = " + v + " — found!" : v < S.arr[mid] ? " > " + v + " → search LEFT half (high = mid−1)"
              : " < " + v + " → search RIGHT half (low = mid+1)") });
        await tick(token, 1.15);
        if (hit) {
          log("Binary search: found " + v + " at index " + mid + " in only " + checks +
            " check(s) — linear could need " + S.arr.length + ". O(log n).", "ok");
          return;
        }
        if (v < S.arr[mid]) hi = mid - 1; else lo = mid + 1;
      }
      renderStage({ dim: range(0, S.arr.length - 1),
        info: v + " not found — low (" + lo + ") passed high (" + hi + "), range is empty after " + checks + " check(s)." });
      log("Binary search: " + v + " not found (" + checks + " checks). O(log n).", "warn");
    }
  };

  /* ================= Extra workspaces ================= */
  /* ---------- Stack & Queue Implementation ---------- */
  var STACK_CODE = "class Stack:\n    def __init__(self): self.items = []\n    def push(self, x): self.items.append(x)   # O(1)\n    def pop(self):     return self.items.pop() # O(1)\n    def peek(self):    return self.items[-1]";
  var QUEUE_CODE = "from collections import deque\nclass Queue:\n    def __init__(self): self.items = deque()\n    def enqueue(self, x): self.items.append(x)    # O(1)\n    def dequeue(self):    return self.items.popleft() # O(1)\n    def peek(self):       return self.items[0]";
  RENDER["stack-queue-impl"] = function (hl) {
    var stackHtml = S.stack.length
      ? '<div class="viz-stack"><span class="viz-stack-tag">▲ Top</span>' +
        S.stack.slice().reverse().map(function (v, ri) {
          var i = S.stack.length - 1 - ri;
          var cls = "viz-stack-item" + (i === S.stack.length - 1 ? " top" : "") +
            (hl.activeStack && i === S.stack.length - 1 ? " active" : "") +
            (hl.newStack && i === S.stack.length - 1 ? " new" : "");
          return '<div class="' + cls + '">' + esc(v) + "</div>";
        }).join("") + '<div class="viz-stack-base"></div></div>'
      : '<div class="viz-empty">Empty stack</div>';
    var markers = {};
    if (S.queue.length) { markers[0] = "FRONT ▼"; markers[S.queue.length - 1] = S.queue.length === 1 ? "FRONT · REAR ▼" : "REAR ▼"; }
    var queueHl = { markers: markers };
    if (hl.activeQueue && S.queue.length) queueHl.active = [0];
    if (hl.newQueue && S.queue.length) queueHl.newIdx = S.queue.length - 1;
    return '<div class="viz-impl">' +
      '<div class="viz-impl-col"><h6>Stack — LIFO</h6>' + stackHtml +
        '<pre class="viz-code">' + esc(STACK_CODE) + "</pre></div>" +
      '<div class="viz-impl-col"><h6>Queue — FIFO</h6>' +
        cellsHtml(S.queue, queueHl, { empty: "Empty queue" }) +
        '<pre class="viz-code">' + esc(QUEUE_CODE) + "</pre></div>" +
      "</div>";
  };
  HANDLERS["stack-queue-impl"] = {
    addBoth: async function (token) {
      var v = readValue(); if (v === null) return;
      if (S.stack.length >= 7 || S.queue.length >= 7) return full("Stack/Queue demo", 7);
      S.stack.push(v); S.queue.push(v); countOp();
      renderStage({ newStack: true, newQueue: true,
        info: v + " pushed on the stack TOP and enqueued at the queue REAR — same entry, different exit." });
      log("push(" + v + ") + enqueue(" + v + "). Both O(1).", "ok");
      await tick(token);
    },
    removeBoth: async function (token) {
      if (!S.stack.length && !S.queue.length) return empty("Stack and queue");
      countOp();
      renderStage({ activeStack: true, activeQueue: true,
        info: "Removing once from each: stack pops its TOP, queue dequeues its FRONT…" });
      await tick(token, 1.1);
      var popped = S.stack.length ? S.stack.pop() : null;
      var dequeued = S.queue.length ? S.queue.shift() : null;
      renderStage({ info: "Stack popped <strong>" + esc(popped === null ? "—" : popped) +
        "</strong> (last in) · Queue dequeued <strong>" + esc(dequeued === null ? "—" : dequeued) +
        "</strong> (first in)." + (popped !== dequeued ? " Different values — LIFO vs FIFO in one click." : "") });
      log("pop() → " + popped + " (LIFO) vs dequeue() → " + dequeued + " (FIFO). This contrast is the viva answer.", "ok");
      await tick(token);
    },
    peekBoth: async function (token) {
      if (!S.stack.length && !S.queue.length) return empty("Stack and queue");
      countOp();
      renderStage({ activeStack: true, activeQueue: true,
        info: "Stack peek (top) = <strong>" + esc(S.stack.length ? S.stack[S.stack.length - 1] : "—") +
          "</strong> · Queue peek (front) = <strong>" + esc(S.queue.length ? S.queue[0] : "—") + "</strong>. Nothing removed." });
      log("peek: stack top vs queue front — the next value each structure would give.", "ok");
      await tick(token);
    }
  };

  /* ---------- Tree & Types of Tree ---------- */
  function skewedTree() {
    var rootNode = bstNode(10), cur = rootNode;
    [20, 30, 40, 50].forEach(function (v) { cur.r = bstNode(v); cur = cur.r; });
    return rootNode;
  }
  var TREE_TYPES = {
    binary: { title: "Binary Tree", values: [50, 30, 70, 20],
      def: "Every node has at most 2 children (left and right). Root = 50, leaves = 20 and 70, height = 3." },
    complete: { title: "Complete Binary Tree", values: [10, 20, 30, 40, 50, 60],
      def: "All levels full except possibly the last, which fills left to right with no gaps. This is the shape a heap keeps." },
    strict: { title: "Strict / Full Binary Tree", values: [50, 30, 70, 20, 40],
      def: "Every internal node has exactly 0 or 2 children — never just 1. Here 30 has two children, 70 is a leaf." },
    perfect: { title: "Perfect Binary Tree", values: [50, 30, 70, 20, 40, 60, 80],
      def: "Complete + strict: all internal nodes have 2 children and all leaves sit at the same level. Height 3 → 2³−1 = 7 nodes." },
    balanced: { title: "Balanced Binary Tree", values: [50, 30, 70, 20, 40, 60],
      def: "At every node, left and right subtree heights differ by at most 1 — so height stays O(log n) and search stays fast." },
    skewed: { title: "Skewed Tree", object: skewedTree,
      def: "Every node has only one child (right-skewed here). It behaves like a linked list: height = n, search = O(n). Balanced trees exist to prevent exactly this." },
    bst: { title: "Binary Search Tree (BST)", object: function () { return treeFrom([50, 30, 70, 20, 40, 60, 80]); },
      def: "Binary tree + ordering rule: left subtree < root < right subtree, at every node. Inorder traversal gives sorted order." },
  };
  RENDER["tree-types"] = function (hl) {
    var info = TREE_TYPES[S.type] || TREE_TYPES.binary;
    if (info.object) {
      var tree = info.object();
      return objectTreeSvg(tree, { foundVals: [tree.v] });
    }
    return arrayTreeSvg(info.values, { found: [0] });
  };
  function treeTypeHandler(key) {
    return async function (token) {
      S.type = key; countOp();
      var info = TREE_TYPES[key];
      renderStage({ info: "<strong>" + esc(info.title) + ":</strong> " + esc(info.def) });
      log(info.title + " — " + info.def, "ok");
      await tick(token, 0.6);
    };
  }
  HANDLERS["tree-types"] = {
    selectType: function (token) {
      var select = U.$("#vizSelect", root);
      return treeTypeHandler(select ? select.value : "binary")(token);
    }
  };

  /* ---------- MST (Kruskal reuse + Prim) / Dijkstra split ---------- */
  RENDER["mst"] = function (hl) { return graphSvg(W_NODES, W_EDGES, hl, true); };
  RENDER["dijkstra"] = function (hl) { return graphSvg(W_NODES, W_EDGES, hl, true); };
  HANDLERS["dijkstra"] = { dijkstra: WEIGHTED.dijkstra };
  HANDLERS["mst"] = {
    kruskal: WEIGHTED.kruskal,
    prim: async function (token) {
      countOp();
      var inTree = { A: true }, edges = {}, nodes = { A: "done" }, total = 0, taken = [];
      log("Prim from A: grow ONE tree — repeatedly add the cheapest edge from inside the tree to outside it.");
      renderStage({ nodes: clone(nodes), edges: {},
        info: "Start inside the tree: {A}. Find the cheapest edge leaving {A}…" });
      await tick(token, 1.2);
      while (Object.keys(inTree).length < 6) {
        var crossing = W_EDGES.filter(function (e) { return !!inTree[e[0]] !== !!inTree[e[1]]; })
          .sort(function (a, b) { return a[2] - b[2]; });
        var best = crossing[0];
        log("Crossing edges: " + crossing.map(function (e) { return e[0] + "–" + e[1] + "(" + e[2] + ")"; }).join(", ") +
          " → cheapest is " + best[0] + "–" + best[1] + " (" + best[2] + ").");
        edges[edgeKey(best[0], best[1])] = "active";
        renderStage({ nodes: clone(nodes), edges: clone(edges),
          info: "Cheapest crossing edge: <strong>" + best[0] + "–" + best[1] + " (" + best[2] +
            ")</strong> — add it and bring the new node into the tree." });
        await tick(token, 1.2);
        edges[edgeKey(best[0], best[1])] = "done";
        inTree[best[0]] = true; inTree[best[1]] = true;
        nodes[best[0]] = "done"; nodes[best[1]] = "done";
        total += best[2]; taken.push(best[0] + "–" + best[1]);
        renderStage({ nodes: clone(nodes), edges: clone(edges),
          info: "Tree now holds {" + esc(Object.keys(inTree).sort().join(", ")) + "} · MST so far: " +
            esc(taken.join(", ")) + " · total " + total + "." });
        await tick(token, 1);
      }
      renderStage({ nodes: nodes, edges: edges,
        info: "Prim MST: <strong>" + esc(taken.join(", ")) + "</strong> · total weight = <strong>" + total +
          "</strong> — same total as Kruskal, grown from A instead of sorted globally." });
      log("Prim complete: " + taken.join(", ") + " — total " + total + ". Prim O(E log V) with a priority queue.", "ok");
      await tick(token);
    }
  };

  /* ---------- Infix / Prefix / Postfix ---------- */
  var PRECEDENCE = { "+": 1, "-": 1, "*": 2, "/": 2, "^": 3 };
  function tokenizeExpr(expr) {
    var tokens = [], i = 0, s = String(expr || "").replace(/\s+/g, "");
    if (!s || s.length > 40) return null;
    while (i < s.length) {
      var ch = s[i];
      if (/[0-9]/.test(ch)) {
        var num = "";
        while (i < s.length && /[0-9.]/.test(s[i])) num += s[i++];
        if (!/^\d+(\.\d+)?$/.test(num)) return null;
        tokens.push(num);
      } else if (/[A-Za-z]/.test(ch)) { tokens.push(ch.toUpperCase()); i++; }
      else if ("+-*/^()".indexOf(ch) >= 0) { tokens.push(ch); i++; }
      else return null;
    }
    var operands = tokens.filter(function (t) { return /^[0-9A-Za-z]/.test(t); }).length;
    var operators = tokens.filter(function (t) { return PRECEDENCE[t]; }).length;
    if (!operands || operators !== operands - 1) return null;
    return tokens;
  }
  /* Shunting-yard with recorded steps for animation. */
  function shuntingYard(tokens, prefixMode) {
    var output = [], stack = [], steps = [];
    function snap(token, action) {
      steps.push({ token: token, action: action, stack: stack.slice(), output: output.slice() });
    }
    for (var i = 0; i < tokens.length; i++) {
      var t = tokens[i];
      if (/^[0-9A-Za-z]/.test(t)) {
        output.push(t);
        snap(t, "Operand " + t + " goes straight to output.");
      } else if (t === "(") {
        stack.push(t);
        snap(t, "'(' pushed — it fences off everything until ')'.");
      } else if (t === ")") {
        var closed = false;
        while (stack.length) {
          var top = stack.pop();
          if (top === "(") { closed = true; break; }
          output.push(top);
        }
        if (!closed) return null;
        snap(t, "')' — pop operators to output until '(' is discarded.");
      } else {
        while (stack.length && PRECEDENCE[stack[stack.length - 1]] &&
               (PRECEDENCE[stack[stack.length - 1]] > PRECEDENCE[t] ||
                (PRECEDENCE[stack[stack.length - 1]] === PRECEDENCE[t] && (prefixMode ? t === "^" : t !== "^")))) {
          output.push(stack.pop());
        }
        stack.push(t);
        snap(t, "Operator " + t + " (precedence " + PRECEDENCE[t] + "): pop higher/equal precedence first, then push " + t + ".");
      }
    }
    while (stack.length) {
      var rest = stack.pop();
      if (rest === "(") return null;
      output.push(rest);
    }
    snap("end", "Input finished — pop every remaining operator to output.");
    return { output: output, steps: steps };
  }
  RENDER["infix-postfix"] = function () {
    var tokenRow = S.tokens.length
      ? '<div class="viz-token-row">' + S.tokens.map(function (t, i) {
          var cls = "viz-token" + (i === S.current ? " current" : i < S.current ? " done" : "");
          return '<span class="' + cls + '">' + esc(t) + "</span>";
        }).join("") + "</div>"
      : '<div class="viz-empty">Enter an infix expression and choose a conversion.</div>';
    var stackHtml = S.stack.length
      ? '<div class="viz-frames"><span class="viz-stack-tag">▲ Stack top</span>' +
        S.stack.slice().reverse().map(function (v, ri) {
          return '<div class="viz-frame' + (ri === 0 ? " top" : "") + '">' + esc(v) + "</div>";
        }).join("") + '<div class="viz-stack-base"></div></div>'
      : '<p class="viz-note" style="text-align:center">Stack is empty.</p>';
    var outputHtml = S.output.length
      ? seqHtml("Output:", S.output)
      : '<span class="viz-note">Output is empty so far.</span>';
    return tokenRow + stackHtml + '<div style="text-align:center">' + outputHtml + "</div>";
  };
  function readExpr() {
    var el = U.$("#vizExpr", root);
    var tokens = tokenizeExpr(el ? el.value : "");
    if (!tokens) {
      log("Enter a valid expression first — numbers or letters with + − * / ^ and brackets, e.g. 3+4*2 or A+B*C.", "warn");
      if (el) el.focus();
      return null;
    }
    return tokens;
  }
  async function animateConversion(token, tokens, label, prefixMode) {
    var result = shuntingYard(tokens, prefixMode);
    if (!result) { log("Brackets do not balance — check the expression.", "bad"); return null; }
    S.tokens = tokens; S.stack = []; S.output = []; S.current = -1; S.result = null;
    renderStage({ info: label + " — scan left to right with an operator stack." });
    await tick(token, 1);
    for (var i = 0; i < result.steps.length; i++) {
      var step = result.steps[i];
      S.current = step.token === "end" ? tokens.length : tokens.indexOf(step.token, Math.max(0, S.current));
      if (step.token !== "end" && S.current < 0) S.current = i;
      S.stack = step.stack; S.output = step.output;
      renderStage({ info: esc(step.action) });
      log(step.action);
      await tick(token, 1.05);
    }
    S.current = tokens.length;
    return result.output;
  }
  HANDLERS["infix-postfix"] = {
    toPostfix: async function (token) {
      var tokens = readExpr(); if (!tokens) return;
      countOp();
      log("Infix → Postfix: " + tokens.join(" ") + " (shunting-yard).");
      var output = await animateConversion(token, tokens, "Infix → Postfix");
      if (!output) return;
      renderStage({ info: "Postfix: <strong>" + esc(output.join(" ")) + "</strong> — operators after their operands, no brackets needed." });
      log("Postfix = " + output.join(" ") + ".", "ok");
      await tick(token);
    },
    toPrefix: async function (token) {
      var tokens = readExpr(); if (!tokens) return;
      countOp();
      var reversed = tokens.slice().reverse().map(function (t) {
        return t === "(" ? ")" : t === ")" ? "(" : t;
      });
      log("Infix → Prefix trick: 1) reverse + swap brackets → " + reversed.join(" ") +
        "  2) convert to postfix  3) reverse the result.");
      var output = await animateConversion(token, reversed, "Prefix step 2 — postfix of the reversed expression", true);
      if (!output) return;
      var prefix = output.slice().reverse();
      S.output = prefix;
      renderStage({ info: "Reverse that output → Prefix: <strong>" + esc(prefix.join(" ")) +
        "</strong> — operators before their operands." });
      log("Prefix = " + prefix.join(" ") + " (reverse of " + output.join(" ") + ").", "ok");
      await tick(token);
    },
    evaluate: async function (token) {
      var tokens = readExpr(); if (!tokens) return;
      if (tokens.some(function (t) { return /^[A-Za-z]$/.test(t); })) {
        log("Evaluate needs numbers — change letters to values, e.g. 3+4*2.", "warn");
        return;
      }
      countOp();
      var converted = shuntingYard(tokens);
      if (!converted) { log("Brackets do not balance — check the expression.", "bad"); return; }
      var postfix = converted.output;
      log("Evaluate: infix " + tokens.join(" ") + " → postfix " + postfix.join(" ") + ", then scan with a value stack.");
      S.tokens = postfix; S.stack = []; S.output = []; S.current = -1;
      renderStage({ info: "Postfix to evaluate: <strong>" + esc(postfix.join(" ")) + "</strong>. Number → push. Operator → pop b, pop a, push a op b." });
      await tick(token, 1.2);
      for (var i = 0; i < postfix.length; i++) {
        var t = postfix[i];
        S.current = i;
        if (!PRECEDENCE[t]) {
          S.stack.push(Number(t));
          renderStage({ info: "Operand " + esc(t) + " → push. Stack: [" + esc(S.stack.join(", ")) + "]" });
          log("Push " + t + ".");
        } else {
          var b = S.stack.pop(), a = S.stack.pop();
          if (a === undefined || b === undefined) { log("Invalid postfix — not enough operands.", "bad"); return; }
          if (t === "/" && b === 0) { log("Division by zero — cannot evaluate.", "bad"); return; }
          var r = t === "+" ? a + b : t === "-" ? a - b : t === "*" ? a * b : t === "/" ? a / b : Math.pow(a, b);
          r = Math.round(r * 10000) / 10000;
          S.stack.push(r);
          S.output = [String(r)];
          renderStage({ info: "Operator " + esc(t) + ": pop b=" + esc(b) + ", pop a=" + esc(a) +
            " → " + esc(a) + " " + esc(t) + " " + esc(b) + " = <strong>" + esc(r) + "</strong> → push." });
          log(a + " " + t + " " + b + " = " + r + " → push " + r + ".");
        }
        await tick(token, 1.1);
      }
      S.current = postfix.length;
      S.result = S.stack[0];
      renderStage({ info: "Answer: <strong>" + esc(S.result) + "</strong> — the one value left on the stack." });
      log("Evaluation complete: " + tokens.join(" ") + " = " + S.result + ".", "ok");
      await tick(token);
    }
  };

  /* One Queue module, three tabs: Simple / Circular / Priority. */
  var QUEUE_TABS = {
    "queue": { id: "queue", icon: "➤", tabLabel: "Simple Queue", title: "Queue — Simple Queue",
      desc: "First In, First Out (FIFO).",
      ops: [["enqueue", "Enqueue", "primary"], ["dequeue", "Dequeue", "danger"], ["peek", "Peek"]],
      value: true, defValue: 70 },
    "circular-queue": { id: "circular-queue", icon: "↻", tabLabel: "Circular Queue", title: "Queue — Circular Queue",
      desc: "A ring of 6 slots — front and rear wrap around.",
      ops: [["enqueue", "Enqueue", "primary"], ["dequeue", "Dequeue", "danger"], ["peek", "Peek"]],
      value: true, defValue: 80 },
    "priority-queue": { id: "priority-queue", icon: "▲", tabLabel: "Priority Queue", title: "Queue — Priority Queue",
      desc: "Smallest value leaves first (min-heap).",
      ops: [["insert", "Insert", "primary"], ["extractMin", "Extract Min", "danger"], ["peek", "Peek"]],
      value: true, defValue: 15 }
  };

  /* ================= Entry point (app.js loadView) ================= */
  function load() {
    root = U.$("#view-visualizer");
    if (!root) return Promise.resolve();
    if (!built) build();
    else if (!current) renderHome();
    return Promise.resolve();
  }

  window.Visualizer = { load: load };
})();
