# AllocateX — Complete Feature List

> Feature reference for the CS-511 project demonstration: each feature, its location in the system, and the Data Structure used behind it.

## 1. Direct Access
- The project opens directly on the dashboard; no login, username, or password is required.
- All modules open directly from the sidebar and are ready for demonstration.

## 2. Dashboard
- Live totals for students, rooms, invigilators, relief centres, villages, and dispatches.
- Seat utilisation chart and system counts chart, drawn with hand-written canvas code.
- Low-inventory alerts showing which centre is short of which item.
- Urgent villages list with urgency badges.
- Recent activity and a clash warning when same-section neighbours remain in a seating plan.

## 3. Module 1 — Exam Seating
- **Generate Seating** in one click, with a seed (default 42).
- The same seed produces the same plan, so the result is reproducible.
- The algorithm prevents same-section students from becoming neighbours, which reduces copying.
- The clash count is reported honestly when capacity is tight.
- Unallocated students are counted when capacity is insufficient.
- Seat colours indicate section; empty seats use a striped pattern.
- Hovering a seat shows the student name, roll number, and section.
- **Print Plan** produces a clean black-and-white plan for the notice board.

## 4. Find My Seat (Hash Map)
- Enter a roll number to find the seat immediately through Hash Map lookup, O(1) average.
- The result shows student, roll number, section, room, seat number, row, and column.
- The hash bucket number is displayed, so hashing can be demonstrated live.
- Neighbouring students are listed, and the found seat is highlighted in the grid.

## 5. Students Management
- Live debounced search by name, roll number, and section.
- Sorting and pagination, 20 records per page.
- Add and delete students, with confirmation before deletion.

## 6. Rooms Management
- Add rooms by rows and columns; capacity is calculated automatically.
- Edit and delete rooms.

## 7. Invigilators and Duties
- **Allocate Duties** in one click: every room receives a Chief and an Assistant invigilator.
- Duties are shown in a room-wise table with a Chief badge.

## 8. Exam-Day Check-in Queue (Queue / FIFO)
- Waiting queue and checked-in list shown side by side.
- The front student is highlighted with a FRONT badge.
- **Check In Next** processes students in FIFO order.
- **Reset Queue** prepares the queue for a new exam day.

## 9. Module 2 — Flood Relief Centres and Inventory
- Relief centres with visual inventory bars; low stock is shown in red.
- Add and delete centres with their inventory.

## 10. Affected Villages
- Villages with population, urgency score, and required supplies.
- Add, edit, and delete villages.

## 11. Shortest Route Finder (Dijkstra)
- Select a source centre and a target village.
- Dijkstra's algorithm finds the shortest path on the road graph.
- The result shows the route and the total distance in kilometres.

## 12. Minimum Spanning Tree (Kruskal and Union-Find)
- The lowest-cost road network connecting all centres and villages.
- Total network length in kilometres.
- Union-Find is used for cycle detection.

## 13. Road Network Graph View
- Complete list of graph nodes and edges.

## 14. Dispatch Priority Plan (Priority Queue)
- Villages are ranked by urgency; the most urgent village is first.
- Each village shows its priority score, nearest centre, and distance.
- **Dispatch** sends aid in one click and deducts inventory automatically.
- This is not FIFO: a Priority Queue (heap) decides the order by urgency.

## 15. Dispatch History
- Every dispatch is recorded with village, centre, supplies, and time.
- A village cannot be dispatched twice.

## 16. Reports and Exports
- Summary metrics for seating, relief, and dispatches.
- Seating and dispatch CSV downloads.
- Print-friendly report view.

## 17. Data Structures Panel
- Each card states where the structure is used and its time and space complexity.
- A complete revision summary on one screen.

## 18. User Interface
- Self-contained design with no external CDN, font, or image dependency.
- Fully responsive; the sidebar becomes a hamburger menu on mobile.
- Toast notifications for actions, and a loading bar during requests.
- Empty states and error states in every section.
- Reduced-motion preference is respected.
- Print stylesheet hides navigation and buttons.
- All user data is HTML-escaped for XSS protection.
- Direct Access badge in the top bar.

## 19. Backend and API
- REST API with JSON responses and direct access.
- Server-side search, sorting, and pagination for students.
- SQLite database; demonstration data is seeded on first run.
- One dashboard aggregation endpoint returns the complete overview.

## 20. DSA Lab (Module 3)
- Main topics: Stack, Queue (one module with Simple, Circular, and Priority tabs), Stack and Queue Implementation, Tree and Types of Tree, Binary Tree Traversal, Graph BFS/DFS, MST Kruskal and Prim, Hashing, Infix/Prefix/Postfix, BST, and Dijkstra.
- Each topic has an animated stage, a status line, and a one-line complexity summary.
- Tree and BST topics use a real node-and-edge diagram with insert, search, and delete.
- Practice sessions are saved in SQLite.
