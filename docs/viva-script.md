# AllocateX — Viva Presentation Guide

> Presentation guide for the CS-511 project viva: a two-minute explanation, a demonstration sequence, and likely questions with concise answers.

## 1. Two-Minute Explanation

"Assalam-o-Alaikum, Sir. My project is **AllocateX — Smart Resource Allocation System Using Data Structures**.

Sir, this project solves two real allocation problems, and both are powered by the Data Structures from CS-511.

**The first module is Exam Seating and Invigilation.** Preparing a seating plan manually takes time, and students from the same section often sit together, which increases the chance of copying. AllocateX generates the seating plan in one click. Students are shuffled with a seed and placed so that same-section students do not become neighbours. If any clash remains, the system reports the clash count instead of hiding it. A student can find a seat by roll number through a **Hash Map** in O(1) average time, and the hash bucket is shown on screen. Invigilator duties are allocated automatically, with a Chief and an Assistant for every room. Exam-day check-in uses a **Queue**: first in, first out.

**The second module is Flood Relief Dispatch for Layyah.** During a flood, food, tents, and medicine must reach villages from relief centres. The key question is which village should be served first. In AllocateX, villages are held in a **Priority Queue** by urgency, so the most urgent village is served first. Roads are modelled as a **Graph**: centres and villages are nodes, and roads are weighted edges. **Dijkstra's algorithm** finds the shortest route from a centre to a village, and **Kruskal's MST** with **Union-Find** builds the lowest-cost road network connecting every location.

**The third module is the DSA Lab**, where the core Data Structures run live on screen with step-by-step animation: Stack, Queue, Tree, Graph, MST, Hashing, BST, and Dijkstra.

The system opens directly on the dashboard with no login, includes charts and CSV reports, and every structure is used in a real feature rather than shown only as theory. Thank you, Sir."

## 2. Thirty-Second Version

"Sir, AllocateX solves two allocation problems and visualises the structures behind them. Exam seating uses a seeded shuffle with clash prevention, Hash Map seat lookup in O(1) average time, and a FIFO Queue for check-in. Flood relief serves villages by urgency through a Priority Queue, finds shortest routes with Dijkstra, and builds the lowest-cost road network with Kruskal's MST. The DSA Lab animates every core structure step by step."

## 3. Demonstration Sequence

Start the server with `uvicorn backend.main:app --reload --port 8000`, then open `http://localhost:8000`. The dashboard opens directly; there is no login.

| Step | Action | Explanation |
|---|---|---|
| 1 | Open the project and show the dashboard | "Sir, the project opens directly on the dashboard." |
| 2 | Show the stat cards and charts | "This is the live dashboard: students, seats, rooms, centres, villages, and dispatches, with low-inventory and urgent-village alerts." |
| 3 | Open **Exam Seating** and click **Generate Seating** | "The complete plan is generated in one click. Colours show sections, and same-section students are not seated together. Allocated, unallocated, and clash counts are shown above." |
| 4 | Click Generate again with the same seed | "The same seed produces the same plan, so the result is reproducible." |
| 5 | Search roll number `BSAIM-A-25-48` in **Find My Seat** | "This is Hash Map lookup, O(1) average. Room, seat, row, column, hash bucket, and neighbours are shown, and the seat is highlighted." |
| 6 | Open **Students and Rooms**, search and sort | "Live search, sorting, and pagination are supported, along with add and delete." |
| 7 | Open **Invigilators and Check-in** and click **Allocate Duties** | "Every room receives a Chief and an Assistant invigilator automatically." |
| 8 | Reset the queue and click **Check In Next** two or three times | "This is a Queue: FIFO order is always maintained." |
| 9 | Open **Flood Relief** and show centre cards | "These are the Layyah relief centres with inventory bars. Low stock is shown in red." |
| 10 | Show the villages table and urgency badges | "Villages carry an urgency score from 1 to 10; 9 and 10 are critical." |
| 11 | Select a centre and village in the Route Finder | "This is Dijkstra: the shortest route and total distance in kilometres." |
| 12 | Show the MST card and total network length | "This is Kruskal's MST: the lowest-cost network connecting every location, with Union-Find preventing cycles." |
| 13 | Open **Dispatch** and show the priority plan | "This is a Priority Queue. Rank 1 is the most urgent village; urgency decides the order, not arrival time." |
| 14 | Dispatch the rank 1 village | "The dispatch is recorded in history and centre inventory is deducted automatically." |
| 15 | Open **Reports** and download a CSV | "Seating and dispatch data export to CSV and can be printed." |
| 16 | Open the **DSA Lab** and run Stack, Queue, BST, and Graph | "Sir, every core structure runs live here with step-by-step animation. In the BST, values can be inserted, searched, and deleted." |
| 17 | Open **About** | "Developer, university, and project overview are presented here." |

## 4. Likely Viva Questions

**Q1. What is AllocateX in one line?**
A smart resource allocation system that automates exam seating and flood relief dispatch using Data Structures, with a DSA Lab that animates each structure.

**Q2. Where is the Hash Map used, and why?**
In seat lookup. The roll number is the key and the seat is the value. Exact search is fastest with a Hash Map, O(1) average, compared with O(n) linear search.

**Q3. What is a hash collision, and how is it handled?**
A collision occurs when two keys fall into the same bucket. Chaining handles it by storing a list in that bucket, which is why the worst case is O(n) and the average is O(1).

**Q4. What is the difference between a Queue and a Priority Queue?**
A Queue is FIFO: the first arrival leaves first, as in check-in. In a Priority Queue, priority decides the order, as in relief dispatch. A Priority Queue is implemented with a heap.

**Q5. What is a heap?**
A complete binary tree with the heap property. In a min-heap the smallest element is at the root. Insert and extract are O(log n); peek is O(1).

**Q6. How does the seating algorithm work?**
Students are shuffled with a seed, then placed greedily where neighbours belong to different sections. Allocated, unallocated, and clash counts are reported at the end.

**Q7. Why use a seed?**
For reproducibility. The same seed produces the same plan, which the exam office may need again, and it also makes testing reliable.

**Q8. What is a clash, and why is it not always zero?**
A clash means two same-section students are neighbours. When one section is very large and seats are limited, some clashes are mathematically unavoidable. The system counts and reports them honestly.

**Q9. How is the road network modelled?**
Centres and villages are vertices, and roads are weighted edges whose weight is distance in kilometres. An adjacency list is used because the graph is sparse.

**Q10. Why not an adjacency matrix?**
A matrix uses O(V squared) space, while a list uses O(V + E). Roads are few compared with locations, so the list is more efficient.

**Q11. How does Dijkstra's algorithm work?**
Repeatedly take the unvisited node with the smallest known distance from a min-heap, then relax its neighbours. When the target is finalised, its distance is the shortest path.

**Q12. What is the complexity of Dijkstra?**
O(E log V) with a binary heap.

**Q13. Why does Dijkstra not work with negative weights?**
It is greedy: a finalised node's distance is treated as final. A negative edge could later provide a shorter path that would be missed. Road distances here are always positive, so it is safe.

**Q14. Why not use BFS for the shortest route?**
BFS counts hops, not kilometres. Road lengths differ, so a weighted algorithm is required.

**Q15. What is a Minimum Spanning Tree?**
A tree connecting all vertices without cycles, with the minimum total edge weight. N vertices require N minus 1 edges.

**Q16. How does Kruskal's algorithm work?**
Sort all edges by weight. Take edges from smallest to largest; add an edge if it does not form a cycle, otherwise skip it. Stop at N minus 1 edges.

**Q17. What does Union-Find do in Kruskal's algorithm?**
It reports whether two nodes are already connected. If both share the same root, the edge would form a cycle and is rejected. Path compression and union by rank make it nearly O(1).

**Q18. Kruskal or Prim: which is better here?**
Both are correct. Kruskal sorts edges and suits a sparse graph, and it also demonstrates Union-Find.

**Q19. Where is the BST used?**
Students are kept in roll-number order for search and insertion in average O(log n). A skewed tree degrades to O(n); a balanced BST is listed as future work.

**Q20. What is a Trie, and why use it in search?**
A prefix tree where each node holds one character. Typing a roll-number prefix returns matching students immediately. The cost depends on prefix length, O(k), not on the total number of students.

**Q21. Where is the Stack used?**
For undo and recent activity. The most recent action is reversed first, which is LIFO behaviour with O(1) push and pop.

**Q22. Which sorting algorithms are used?**
Quick, merge, and bubble sort are implemented and compared. Merge sort is stable at O(n log n).

**Q23. Why is there no login?**
Sir, this is a classroom demonstration system, so it opens directly on the dashboard to avoid wasting demonstration time. User data is HTML-escaped against XSS, and access control can be added for a real deployment.

**Q24. What is the technology stack?**
HTML, CSS, and JavaScript on the frontend; Python with FastAPI on the backend; SQLite for the database; REST APIs between them. It runs with one command and is covered by automated tests.

**Q25. What are the limitations and future work?**
Seating is greedy rather than optimal, so tight capacity can leave clashes. Live road conditions are not modelled. Future work includes a balanced BST, map visualisation, QR check-in, SMS notification, and vehicle capacity planning.

## 5. Structure, Feature, and Complexity Summary

| Structure | Feature | Complexity |
|---|---|---|
| Hash Map | Seat lookup by roll number | O(1) average |
| Queue | Exam-day check-in | O(1) enqueue and dequeue |
| Priority Queue (heap) | Relief dispatch order, invigilator duties | O(log n) insert and extract |
| Graph | Road network and seat adjacency | O(V + E) storage |
| Dijkstra | Shortest relief route | O(E log V) |
| Kruskal MST with Union-Find | Lowest-cost road network | O(E log E) |
| BST | Ordered student records | O(log n) average |
| Trie | Prefix search | O(k) |
| Stack | Undo and recent activity | O(1) push and pop |
| Sorting | Student and village ordering | O(n log n) |

Answer each question in this order: feature first, then the structure, then the complexity. For example: "Sir, seat lookup uses a Hash Map, O(1) average."
