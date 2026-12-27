# AllocateX — Smart Resource Allocation System Using Data Structures

AllocateX is a full-stack web application that solves two real resource-allocation
problems and includes a simple Data Structures Visualizer for learning with classic data structures, built as the CS-511 (Data Structures)
semester project at the University of Layyah.

1. **Exam Seating & Invigilation Allocation** — generates a fair seating plan
   that keeps same-section students apart, finds any student's seat in O(1),
   allocates invigilation duties, and runs an exam-day check-in queue.
2. **Flood Relief Resource Dispatch (Layyah)** — tracks relief centres and
   inventory, prioritises affected villages by urgency, finds the shortest
   delivery route, computes the cheapest road network, and dispatches aid.
3. **DS Visualizer** — simple animated cards for the main CS-511 topics:
   Stack, Queue (Simple/Circular/Priority tabs), Stack & Queue Implementation,
   Tree & Types, Binary Tree Traversal, Graph BFS/DFS, MST, Hashing,
   Infix/Prefix/Postfix, BST and Dijkstra. One input, a few buttons,
   clear animation and one-line complexity per topic.

The point of the project is simple: **every data structure from the course is
used by a real feature**, not just demonstrated in isolation.

---

## Features

### Module 1 — Exam Seating & Invigilation
- Seeded seating generation (same seed → same plan, reproducible for the exam office)
- Same-section neighbour avoidance with an honest **clash count**
- Colour-coded room seat grids (rows × cols) with a printable plan
- **Find My Seat**: roll-number lookup via a hash map, showing the hash bucket and neighbours
- Student / room / invigilator management (search, sort, pagination, add, delete)
- Automatic invigilation duty allocation (chief + assistant per room)
- Exam-day check-in queue (strict FIFO) with reset / check-in-next

### Module 2 — Flood Relief Dispatch (Layyah)
- Relief centres with live inventory bars and low-stock alerts
- Affected villages with urgency badges (1–10)
- **Dispatch priority plan**: a priority queue serves the most urgent village first
- One-click dispatch that deducts stock and records dispatch history
- **Shortest route finder** (Dijkstra) between any centre and village
- **Minimum Spanning Tree** (Kruskal + union-find): cheapest road network connecting all locations
- Road-network graph view (nodes and weighted edges)

### Module 3 — DSA Lab
- One card per main topic; Queue is one module with Simple / Circular / Priority tabs
- Simple input, 2–4 buttons, animated stage, one status line, one-line complexity
- Extra/mid topics kept small: Array, Linked List, Sorting, Searching
- Practice sessions/progress saved via `/api/visualizer/*` endpoints

### Platform
- Direct dashboard access — no login, username or password needed
- Dashboard with live stat cards, canvas charts, low-inventory and urgent-village alerts
- Reports summary with CSV exports (seating, dispatches) and print views
- Built-in **Data Structures panel** and **DS Visualizer** with animated main topics
- Responsive neo-brutalist UI (white / black / electric blue), no external CDN assets

---

## Data Structures Used

| Structure | Where it is used | Complexity |
|---|---|---|
| Hash Map | Roll number → seat lookup ("Find My Seat") | O(1) average search |
| Queue (FIFO) | Exam-day student check-in | O(1) enqueue/dequeue |
| Priority Queue (Heap) | Relief dispatch: most urgent village first | O(log n) insert/extract |
| Graph (Adjacency List) | Layyah road network (centres, villages, roads) | O(V + E) space |
| Dijkstra's Algorithm | Shortest delivery route centre → village | O((V + E) log V) |
| MST — Kruskal + Union-Find | Cheapest network connecting all locations | O(E log E) |
| Binary Search Tree | Students ordered by roll number | O(log n) average search |
| Stack (LIFO) | Undo support for allocation actions | O(1) push/pop |
| Trie (Prefix Tree) | Instant student search by name/roll prefix | O(k), k = prefix length |
| Sorting (Merge/Quick) | Students, villages and dispatch plan ordering | O(n log n) |
| Greedy + Seeded Shuffle | Seating placement avoiding same-section neighbours | O(students × seats checked) |
| 2D Array Grid | Room seat layout and neighbour checks | O(1) access |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| Database | SQLite |
| Access | Direct dashboard access (no login) |
| Frontend | Vanilla HTML, CSS, JavaScript (no framework, no CDN) |
| Charts | Hand-written canvas bar charts |

---

## Project Structure

```
allocatex-smart-resource-allocation/
├── backend/                 # FastAPI application (API, database, DS logic)
│   └── main.py              # App entry point: uvicorn backend.main:app
├── frontend/
│   ├── index.html           # Single-page app shell (served at /)
│   ├── css/
│   │   ├── theme.css        # Colours, buttons, forms, badges
│   │   ├── layout.css       # Sidebar, topbar, responsive grids
│   │   ├── components.css   # Cards, tables, seat grids, toasts
│   │   └── print.css        # Print styles for seating plan & reports
│   └── js/                  # Served at /static/js/ (load order matters)
│       ├── utils.js         # DOM helpers, escaping, toasts
│       ├── api.js           # API client, CSV blob download
│       ├── charts.js        # Canvas bar charts
│       ├── tables.js        # Safe generic table renderer
│       ├── dashboard.js     # Dashboard, reports, DS panel
│       ├── seating.js       # Seating plan, CRUD, duties, check-in
│       ├── relief.js        # Centres, villages, graph, route, MST, dispatch
│       ├── visualizer.js    # Simple DS Visualizer (main topics, Queue tabs)
│       └── app.js           # Navigation and event wiring
├── docs/
│   ├── report.md            # Full project report
│   ├── viva-script.md       # Viva explanation script and Q&A
│   └── features.md          # Complete feature list
├── requirements.txt
└── README.md
```

The backend serves `frontend/index.html` at `/` and the frontend assets under
`/static/` (for example `/static/css/theme.css`, `/static/js/app.js`).

---

## Setup & Run

**Requirements:** Python 3.10+

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the server
uvicorn backend.main:app --reload --port 8000

# 3. Open the app
#    http://localhost:8000
```

On first run the database is created and seeded with demo students, rooms,
invigilators, relief centres, villages and the Layyah road network.

### Direct Access

Open `http://localhost:8000` and the dashboard loads immediately — there is
no login screen and no username/password to enter.

---

## API Overview

All endpoints work directly without login or an authorization header.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/dashboard` | Dashboard stats, alerts, recent activity |
| GET/POST/PUT/DELETE | `/api/students` | Student CRUD (`?search=&sort=&page=&page_size=`) |
| GET/POST/PUT/DELETE | `/api/rooms` | Exam room CRUD |
| GET/POST/PUT/DELETE | `/api/invigilators` | Invigilator CRUD |
| POST | `/api/seating/generate` | Generate seating plan `{seed}` |
| GET | `/api/seating/plan` | Current seating plan |
| GET | `/api/seating/search/{roll}` | Seat lookup (hash map) + neighbours |
| POST / GET | `/api/seating/duties/allocate`, `/api/seating/duties` | Invigilation duties |
| POST / GET | `/api/seating/checkin/reset`, `/next`, `/api/seating/checkin` | Check-in queue |
| GET | `/api/search/students?q=` | Prefix student search (trie) |
| GET/POST/PUT/DELETE | `/api/relief/centers` | Relief centre CRUD |
| GET/POST/PUT/DELETE | `/api/relief/villages` | Village CRUD |
| GET | `/api/relief/graph` | Road network nodes + edges |
| GET | `/api/relief/route?source=&target=` | Dijkstra shortest route |
| GET | `/api/relief/mst` | Kruskal MST + total weight |
| GET | `/api/relief/dispatch/plan` | Priority dispatch plan |
| POST | `/api/relief/dispatch` | Dispatch aid `{village_id}` |
| GET | `/api/relief/dispatches` | Dispatch history |
| GET | `/api/inventory` | Centre inventory + low-stock list |
| GET | `/api/reports/summary` | Report summary metrics |
| GET | `/api/reports/seating.csv` | Seating plan CSV export |
| GET | `/api/reports/dispatches.csv` | Dispatch history CSV export |
| GET | `/api/visualizer/topics` | Visualizer topics (19) |
| GET | `/api/visualizer/complexity` | Complexity rows (`?topic=bst` for one) |
| POST/GET | `/api/visualizer/sessions` | Save/list practice sessions |
| GET | `/api/visualizer/progress` | Per-topic practice progress |

---

## Testing

1. Start the server and open `http://localhost:8000`.
2. Confirm the dashboard opens directly, with no login screen.
3. **Seating:** Exam Seating → Generate Seating (seed 42) → verify colour-coded
   grids, clash count, then search a roll number under "Find My Seat".
4. **Check-in:** Invigilators & Check-in → Allocate Duties → Reset Queue →
   Check In Next a few times and confirm FIFO order.
5. **Relief:** Flood Relief → find a route (Dijkstra), check the MST total.
6. **Dispatch:** Dispatch → dispatch the top-priority village → confirm it
   appears in Dispatch History and inventory decreases.
7. **DS Visualizer:** open Learning → DS Visualizer, try Stack push/pop, Queue tabs, BST insert, Dijkstra run.
8. **Reports:** download both CSVs and print the seating plan.
9. Confirm every module opens directly from the sidebar.

JavaScript syntax check:

```bash
for f in frontend/js/*.js; do node --check "$f"; done
```

---

## Screenshots

> _Screenshots to be added: dashboard, seating plan, flood relief, dispatch._

| Dashboard | Seating Plan | Flood Relief |
|---|---|---|
| _(placeholder)_ | _(placeholder)_ | _(placeholder)_ |

---

## Author

**Muhammad Fouz Khan**
Roll No: BSAIM-A-25-48
BS Artificial Intelligence, Semester 3
CS-511 Data Structures — University of Layyah
