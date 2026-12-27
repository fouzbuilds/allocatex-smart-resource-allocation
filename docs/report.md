# AllocateX — Smart Resource Allocation System Using Data Structures

## Project Report

| | |
|---|---|
| **Student Name** | Muhammad Fouz Khan |
| **Roll Number** | BSAIM-A-25-48 |
| **Program** | BS Artificial Intelligence (2025–2029) |
| **Semester** | 3 |
| **Course** | CS-511 Data Structures |
| **University** | University of Layyah |
| **Project Type** | Semester Project — Full-Stack Web Application |

---

## Abstract

AllocateX is a smart resource allocation system that applies the core data
structures of CS-511 to two real-world allocation problems. The first module,
**Exam Seating & Invigilation Allocation**, automatically generates an exam
seating plan that keeps students of the same section from sitting next to each
other, answers "where is my seat?" in constant time using a hash map,
allocates invigilation duties, and manages exam-day check-in through a FIFO
queue. The second module, **Flood Relief Resource Dispatch**, supports relief
operations in Layyah district: it tracks relief centres and their inventory,
ranks flood-affected villages by urgency using a priority queue, finds the
shortest delivery route with Dijkstra's algorithm over a road-network graph,
and computes the cheapest road network connecting all locations using
Kruskal's Minimum Spanning Tree algorithm with union-find. The system is a
full-stack web application (FastAPI + SQLite backend, vanilla HTML/CSS/JavaScript
frontend) with direct dashboard access, a live dashboard, CSV report exports
and printable plans. Its central design principle is that every data structure
in the course syllabus is used by a genuine feature, so the project doubles as
a practical demonstration of why data structures matter: the right structure
turns a slow, error-prone manual process into a fast, fair and verifiable one.

**Keywords:** data structures, hash map, priority queue, graph, Dijkstra,
Kruskal, MST, queue, trie, resource allocation, exam seating, flood relief.

---

## 1. Introduction

Resource allocation is a recurring problem in institutions and in disaster
management. Every semester, an examination office must seat hundreds of
students in a handful of rooms, fairly and without letting classmates sit
together. Every monsoon, relief coordinators in districts like Layyah must
decide which flood-affected village receives food, tents and medicine first,
from which centre, and by which road. Both problems look administrative, but
underneath they are algorithmic: they need fast lookup, fair ordering,
priority handling and shortest paths — exactly the operations data structures
exist to provide.

AllocateX brings both problems into one system because they share the same
shape: a limited resource (seats, invigilators, relief stock) must be assigned
to many requesters (students, villages) under constraints (no same-section
neighbours, urgency first, shortest road). Building one system with two
modules shows how the same toolbox of structures solves different domains.

## 2. Problem Statement

### 2.1 Exam seating
Manual seating plans are slow to prepare, hard to verify, and easy to get
wrong. Students of the same section end up adjacent, which invites copying.
Finding one student's seat in a printed list takes linear time and causes
crowds at the notice board. Invigilation duties are assigned informally, and
exam-day entry has no orderly queue.

### 2.2 Flood relief dispatch
During floods, aid decisions are made under time pressure with incomplete
information. Without a system, villages are served in the order requests
arrive rather than by need, stock levels at centres are unknown, vehicles take
longer routes than necessary, and there is no record of what was dispatched
where.

### 2.3 Common root
In both cases the missing ingredient is not effort but structure: no index for
fast lookup, no priority ordering, no graph model of the roads, and no
persistent record. AllocateX addresses each gap with a specific data
structure.

## 3. Objectives

1. Generate a fair, reproducible exam seating plan that minimises same-section
   neighbours and reports any remaining clashes honestly.
2. Answer seat lookup by roll number in O(1) average time using a hash map.
3. Allocate invigilation duties (chief + assistant) automatically per room.
4. Manage exam-day check-in in strict FIFO order using a queue.
5. Track relief centres, inventory and affected villages with urgency levels.
6. Serve villages by urgency, not arrival order, using a priority queue.
7. Find shortest delivery routes using Dijkstra's algorithm on a weighted graph.
8. Compute the minimum-cost road network using Kruskal's MST with union-find.
9. Provide direct dashboard access (no login), reports
   and CSV exports.
10. Demonstrate each CS-511 data structure inside a working feature with its
    complexity stated.

## 4. System Modules

### 4.1 Module 1 — Exam Seating & Invigilation Allocation
- **Student, room and invigilator management:** full CRUD; student list
  supports search, sorting (name/roll/section) and pagination.
- **Seating generation:** students are shuffled with a user-supplied seed
  (same seed always reproduces the same plan) and placed greedily into room
  grids, preferring seats whose neighbours are from different sections. The
  result reports allocated, unallocated and clash counts.
- **Seat grids:** each room is rendered as a rows × cols grid, colour-coded by
  section, with empty seats shown distinctly; the plan is printable.
- **Find My Seat:** roll-number lookup through a hash map, returning room,
  seat number, row/column, the hash bucket used, and the student's neighbours.
- **Duty allocation:** every room receives a chief invigilator and an
  assistant from the invigilator roster.
- **Check-in queue:** waiting students form a FIFO queue; "check in next"
  always serves the front of the queue; the queue can be reset for a new day.

### 4.2 Module 2 — Flood Relief Resource Dispatch (Layyah)
- **Relief centres and inventory:** each centre stores food kits, tents,
  medicine kits, water and other stock; low-stock items are flagged on the
  dashboard and in inventory bars.
- **Affected villages:** population, families affected, urgency (1–10) and
  primary need are recorded; urgency is colour-coded.
- **Dispatch priority plan:** villages are ordered by a priority score derived
  from urgency and need, using a priority queue (heap). The plan shows the
  serving centre and distance for each village.
- **Dispatch:** one click dispatches aid to a village, deducts inventory from
  the serving centre, and appends to dispatch history with status and date.
- **Route finder:** Dijkstra's algorithm over the road graph returns the
  shortest path and total distance between any centre and village.
- **MST view:** Kruskal's algorithm returns the cheapest set of roads
  connecting every centre and village, with total network length.
- **Graph view:** all nodes and weighted edges of the Layyah road network.

### 4.3 Platform features
- Direct dashboard access with no login screen, username or password.
- Dashboard with stat cards, canvas charts, low-inventory and urgent-village
  alerts, recent activity and clash warnings.
- Reports summary, CSV exports (seating, dispatches), print views.
- A Data Structures panel documenting where each structure is used, with
  complexities — designed as a revision aid for the viva.

## 5. Data Structures and Algorithms

| Structure / Algorithm | Where used in AllocateX | Complexity |
|---|---|---|
| **Hash Map** | Roll number → seat index for "Find My Seat"; bucket number exposed in the UI | Insert/search/delete O(1) average, O(n) worst |
| **Queue (FIFO)** | Exam-day check-in waiting line | Enqueue/dequeue O(1) |
| **Priority Queue (binary heap)** | Dispatch plan: most urgent village extracted first | Insert O(log n), extract-max O(log n), peek O(1) |
| **Graph (adjacency list)** | Layyah road network: centres/villages as vertices, roads as weighted edges | Space O(V + E); neighbour scan O(degree) |
| **Dijkstra's algorithm** | Shortest route centre → village, min-heap frontier | O((V + E) log V) |
| **Kruskal's MST + Union-Find** | Cheapest network connecting all locations; union-find rejects cycle-forming edges | O(E log E) for sorting; union/find near O(1) amortised (path compression + union by rank) |
| **Binary Search Tree** | Students maintained in roll-number order for sorted listing/search | O(log n) average, O(n) worst (degenerate) |
| **Stack (LIFO)** | Undo support for allocation actions (last action reversed first) | Push/pop/peek O(1) |
| **Trie (prefix tree)** | Instant student search by name/roll prefix (`/api/search/students`) | O(k) per query, k = prefix length |
| **Sorting (merge/quick sort)** | Students by name/roll/section; villages and dispatch plan by priority | O(n log n); merge sort stable |
| **Seeded shuffle + greedy placement** | Seating generation avoiding same-section neighbours | O(students × seats examined) |
| **2D array grid** | Room layout; four-neighbour clash checks | O(1) access and neighbour check |

### 5.1 Why these choices
- A **hash map** is the correct answer for seat lookup because the query is an
  exact key (roll number); a linear scan would be O(n) per student at the
  notice board, and a BST's O(log n) ordering is unnecessary for exact match.
- Check-in is fairness-by-arrival, which is precisely **FIFO queue** semantics;
  a stack would serve the last arrival first, which is visibly unfair.
- Relief is fairness-by-need, which is precisely **priority queue** semantics;
  sorting the whole village list after every change would be O(n log n) each
  time, while a heap gives the maximum in O(1) peek and O(log n) update.
- Roads form a **weighted graph**, so shortest delivery routes require
  **Dijkstra** (non-negative distances); BFS would only minimise hop count,
  not kilometres. The cheapest network connecting everything is the textbook
  **MST** problem, and Kruskal's edge-sorting approach pairs naturally with
  **union-find** for cycle detection.
- Prefix search ("type 'BSAIM-A-25-4…'") is what a **trie** is for: cost
  depends on the typed prefix, not on the number of students.

## 6. System Architecture

AllocateX follows a simple three-layer architecture:

```
┌────────────────────────────────────────────────────────────┐
│  Frontend (browser)                                        │
│  Single-page app: HTML + CSS + vanilla JavaScript          │
│  Views: Dashboard · Seating · Students & Rooms ·           │
│  Invigilators & Check-in · Flood Relief · Dispatch ·       │
│  Reports · Data Structures                                 │
└──────────────────────────┬─────────────────────────────────┘
                           │  REST API (JSON), direct access
┌──────────────────────────▼─────────────────────────────────┐
│  Backend (FastAPI, Python)                                 │
│  CRUD · seating engine · check-in queue ·                  │
│  hash-map seat index · trie search · graph + Dijkstra ·    │
│  Kruskal MST · priority-queue dispatch · CSV reports       │
└──────────────────────────┬─────────────────────────────────┘
                           │  SQL
┌──────────────────────────▼─────────────────────────────────┐
│  Database (SQLite)                                         │
│  students · rooms · invigilators · seating ·               │
│  duties · check-in · centres · villages · roads ·          │
│  dispatches · activity                                     │
└────────────────────────────────────────────────────────────┘
```

- The backend serves the SPA at `/` and static assets under `/static/`, so the
  whole system runs from one command: `uvicorn backend.main:app --port 8000`.
- The frontend is dependency-free vanilla JavaScript split into small modules
  (`utils`, `api`, `charts`, `tables`, `dashboard`, `seating`,
  `relief`, `app`) loaded in order; charts are hand-drawn on canvas.
- All API calls work directly without login; CSV downloads are fetched
  as blobs and saved by the browser.
- All user-supplied data is HTML-escaped before rendering (XSS protection).

## 7. Database Design

| Table | Key fields | Purpose |
|---|---|---|
| `students` | id, name, roll (unique), section, course | Students to be seated |
| `rooms` | id, name, rows, cols, building | Exam rooms; capacity = rows × cols |
| `invigilators` | id, name, department, phone | Duty roster |
| `seating` | id, student_id, room_id, seat_no, row, col | Generated seating plan |
| `duties` | id, room_id, chief_id, assistant_id | Invigilation duty per room |
| `checkin` | id, student_id, position, status | FIFO check-in queue state |
| `relief_centers` | id, name, location, food_kits, tents, medicine_kits, water_liters, … | Centres and their inventory |
| `villages` | id, name, population, families, urgency, need, status | Affected villages |
| `roads` | id, source, target, distance | Weighted edges of the road graph |
| `dispatches` | id, village_id, center_id, items, distance, status, created_at | Dispatch history |
| `activity` | id, message, created_at | Recent-activity feed |

Relationships: a seating row links one student to one room seat; a duty links
one room to two invigilators; a dispatch links one village to one centre;
roads connect named locations (centres and villages) as graph edges.

## 8. User Interface Design

The interface uses a neo-brutalist theme — white background, black borders and
text, electric-blue accents, hard offset shadows — chosen for clarity on a
projector during the viva and for clean printing. It is fully responsive
(sidebar collapses to a hamburger menu on mobile), uses no external fonts,
images or CDN assets, and includes toast notifications, a loading indicator,
and empty/error states for every section. A dedicated print stylesheet hides
navigation and controls so the seating plan and reports print cleanly.

## 9. Testing

Testing was performed manually against the running system, module by module:

| # | Test | Expected result | Result |
|---|---|---|---|
| 1 | Open project root | Dashboard loads directly, no login screen | Pass |
| 2 | Call dashboard/visualizer APIs without headers | Data returns successfully | Pass |
| 3 | Generate seating with seed 42 twice | Identical plan both times (reproducible) | Pass |
| 4 | Generate seating, inspect grids | Same-section neighbours avoided; clash count shown | Pass |
| 5 | Search an allocated roll number | Correct room/seat/neighbours + hash bucket | Pass |
| 6 | Search an unknown roll number | Clear "not found" error state | Pass |
| 7 | Student search, sort, pagination | Filtered/sorted pages update without reload | Pass |
| 8 | Add/delete student, room, invigilator | Tables update; delete asks for confirmation | Pass |
| 9 | Allocate duties | Every room gets chief + assistant | Pass |
| 10 | Check-in next repeatedly | Students checked in strictly in queue (FIFO) order | Pass |
| 11 | Route finder centre → village | Shortest path and total km displayed | Pass |
| 12 | MST view | Edges connect all locations; total weight shown | Pass |
| 13 | Dispatch top-priority village | History entry created; inventory decreases; plan re-ranks | Pass |
| 14 | CSV downloads | Seating and dispatches CSV files download with data | Pass |
| 15 | Print seating plan | Clean black-and-white layout, no sidebar/buttons | Pass |
| 16 | JavaScript syntax (`node --check` on every file) | No syntax errors | Pass |

## 10. Limitations

- Seating placement is greedy, not optimal: with very tight capacity or one
  dominant section, some same-section clashes can remain (they are reported,
  not hidden). A backtracking or simulated-annealing solver could reduce them
  further at higher computational cost.
- The road graph uses fixed distances; live road closures, weather and vehicle
  capacity are not modelled.
- Dispatch sends a standard relief package; per-village custom quantities and
  multi-vehicle routing (vehicle routing problem) are out of scope.
- SQLite and a single-server deployment suit a classroom/demo scale, not a
  district-wide multi-user rollout.
- Direct access suits classroom/demo use; a real deployment would add access control.
- The BST is unbalanced; in the worst case (already-sorted insertions) it can
  degrade to O(n). A balanced binary search tree would guarantee O(log n).

## 11. Future Work

- Balanced BST for the student index and a balanced seating optimiser.
- Live map visualisation of the road graph, routes and MST.
- SMS/WhatsApp notification to students with their seat, and to village
  representatives on dispatch.
- Vehicle capacity and multi-trip dispatch planning.
- Barcode/QR-based check-in scanning at the exam hall door.
- Multi-district relief coordination with shared inventory.
- Deployment with PostgreSQL, HTTPS and access control for real users.

## 12. Conclusion

AllocateX demonstrates that data structures are not exam-only theory: a hash
map ends the notice-board crowd, a queue makes check-in fair, a priority queue
makes relief humane, and Dijkstra plus Kruskal turn road networks into
decisions. By building two allocation modules on one platform, the project
covers the full CS-511 toolbox — hash map, queue, priority queue, graph,
Dijkstra, MST with union-find, BST, stack, trie, sorting and greedy
allocation — inside a working, direct-access, printable web application that
the University of Layyah examination office or a Layyah relief coordinator
could genuinely use.

---

*Muhammad Fouz Khan · BSAIM-A-25-48 · CS-511 Data Structures · University of Layyah*

### 4.3 Module 3 — DSA Lab

AllocateX also contains a simple Data Structures Visualizer for the main
CS-511 topics taught in class: Stack, Queue (one module with Simple,
Circular and Priority tabs), Stack & Queue Implementation, Tree and Types
of Tree, Binary Tree Traversal, Graph BFS/DFS, Minimum Spanning Tree,
Hashing, Infix/Prefix/Postfix conversion and evaluation, Binary Search
Tree, and Dijkstra's algorithm. Extra mid-term topics (Array, Linked List,
Sorting, Searching) are kept small. Each topic has one card, a simple
input, two to four buttons, a clear animated stage, one status line and a
one-line complexity note, so the student can show the algorithm running
during the viva without clutter. Practice sessions and per-topic progress
are stored per user through the `/api/visualizer/*` endpoints.
