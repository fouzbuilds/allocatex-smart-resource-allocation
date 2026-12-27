# AllocateX — Smart Resource Allocation System Using Data Structures

AllocateX is a full-stack web application that allocates limited resources
fairly and efficiently. It solves two practical allocation problems and
includes an animated laboratory for learning the core data structures from
the course.

## Developer

|  |  |
|---|---|
| **Name** | Muhammad Fouz Khan |
| **Roll No.** | BSAIM-A-25-48 |
| **Semester** | 3rd Semester (BSAI) |
| **University** | University of Layyah |
| **Department** | Department of Computer Science |
| **Course** | CS-511 Data Structures |
| **Submitted To** | Muhammad Arshad |

## Features

- **Exam Seating & Invigilation Allocation** — generates a seating plan that
  keeps same-section students apart, reports the clash count, and shows
  colour-coded room seat grids with a printable plan.
- **Find My Seat** — roll-number lookup through a hash map, showing the
  student's room, seat, hash bucket, and neighbours.
- **Student, Room & Invigilator Management** — search, sorting, pagination,
  add, edit, and delete records.
- **Invigilation Duties** — automatic chief and assistant allocation for
  every examination room using a priority queue.
- **Exam-Day Check-In** — a strict first-in, first-out queue for checking
  students in one by one.
- **Flood Relief Dispatch for Layyah** — relief centres, live inventory,
  low-stock alerts, affected villages, and urgency-based dispatch.
- **Shortest Route Finder** — Dijkstra's algorithm finds the shortest road
  route between a relief centre and a village.
- **Minimum Spanning Tree** — Kruskal's algorithm with union-find finds the
  cheapest road network connecting all centres and villages.
- **Dispatch History & Reports** — every dispatch deducts inventory and is
  recorded; summary reports and CSV exports are available.
- **DSA Lab** — animated, step-by-step visualisations of the core topics:
  Stack, Queue (Simple, Circular, and Priority tabs), Stack & Queue
  Implementation, Tree & Types of Tree, Binary Tree Traversal, Graph
  BFS/DFS, Minimum Spanning Tree, Hashing, Infix/Prefix/Postfix,
  Binary Search Tree, and Dijkstra. Tree and BST nodes can be inserted,
  searched, and removed live.
- **Full Stack** — Python FastAPI backend, SQLite database, and a separate
  HTML, CSS, and JavaScript frontend. The dashboard opens directly with no
  login required.
- **Tested** — 34 automated backend tests cover the data structures,
  seating, relief dispatch, and visualiser endpoints.

## Data Structures Used

| Structure | Where it is used | Complexity |
|---|---|---|
| Hash Map | Roll number to seat lookup | O(1) average search |
| Queue (FIFO) | Exam-day student check-in | O(1) enqueue / dequeue |
| Priority Queue (Min-Heap) | Urgent villages and invigilation duties first | O(log n) insert / extract |
| Graph (Adjacency List) | Layyah road network of centres and villages | O(V + E) space |
| Dijkstra's Algorithm | Shortest relief delivery route | O((V + E) log V) |
| Kruskal MST + Union-Find | Cheapest road network connecting all locations | O(E log E) |
| Binary Search Tree | Ordered records and DSA Lab tree operations | O(log n) average search |
| Stack (LIFO) | Recent activity and expression evaluation | O(1) push / pop |
| Trie (Prefix Tree) | Instant search by name or roll-number prefix | O(k), k = prefix length |
| Sorting (Merge / Quick) | Ordering students, villages, and dispatch plans | O(n log n) |
| 2D Array Grid | Room seat layout and neighbour checks | O(1) access |

Every structure above is hand-written in the backend and used by a real
feature, not only demonstrated in isolation.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript (no framework, no CDN) |
| Charts | Hand-written canvas charts |
| Tests | Pytest, 34 tests |

## Run Instructions

**Requirements:** Python 3.10 or newer.

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
uvicorn backend.main:app --reload --port 8000

# 4. Open the application
#    http://localhost:8000
```

The dashboard opens directly; no login, username, or password is needed.
On first run, the database is created and seeded with demo students, rooms,
invigilators, relief centres, villages, and the Layyah road network.

Docker is also supported:

```bash
docker compose up --build
```

## Testing

```bash
python3 -m pytest backend/tests -q
```

Expected result: **34 passed**.

## Project Structure

```
allocatex-smart-resource-allocation/
├── backend/        FastAPI application, database, data structures, tests
├── frontend/       HTML, CSS, and JavaScript user interface
├── docs/           Project report, features, and viva presentation guide
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```
