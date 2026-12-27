#!/usr/bin/env python3
"""Build AllocateX hard report DOCX (converted to PDF via LibreOffice)."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUT = os.path.expanduser("~/workspace/your_files/AllocateX-Project-Report.docx")
LOGO = os.path.expanduser("~/workspace/your_files/university-of-layyah-logo-real.png")
BLUE = RGBColor(0x00, 0x3D, 0xFF)      # electric blue accent
DARKBLUE = "003DFF"
LIGHT = "E8EEFF"
BLACK = RGBColor(0, 0, 0)

doc = Document()

# --- page setup A4, narrow-ish margins ---
for s in doc.sections:
    s.page_width = Inches(8.27); s.page_height = Inches(11.69)
    s.top_margin = Inches(0.7); s.bottom_margin = Inches(0.7)
    s.left_margin = Inches(0.85); s.right_margin = Inches(0.85)

style = doc.styles["Normal"]
style.font.name = "Calibri"; style.font.size = Pt(12); style.font.color.rgb = BLACK
style.paragraph_format.space_after = Pt(6); style.paragraph_format.line_spacing = 1.15

for i, (sz, col) in enumerate([(20, BLUE), (16, BLUE), (13, BLACK)], start=1):
    h = doc.styles[f"Heading {i}"]
    h.font.name = "Calibri"; h.font.size = Pt(sz); h.font.bold = True
    h.font.color.rgb = col
    h.paragraph_format.space_before = Pt(16 if i == 1 else 12)
    h.paragraph_format.space_after = Pt(6)

def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:fill"), color); sh.set(qn("w:val"), "clear")
    tcPr.append(sh)

def set_borders(table):
    tbl = table._tbl; tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "6")
        e.set(qn("w:space"), "0"); e.set(qn("w:color"), "000000")
        borders.append(e)
    tblPr.append(borders)

def add_table(headers, rows, widths=None, font=10.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    if widths:
        for i, w in enumerate(widths):
            t.columns[i].width = Inches(w)
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]; r = p.add_run(h)
        r.bold = True; r.font.size = Pt(font); r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        r.font.name = "Calibri"
        shade(hdr[i], DARKBLUE)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]; r = p.add_run(str(val))
            r.font.size = Pt(font); r.font.name = "Calibri"
            if ri % 2 == 1:
                shade(cells[i], LIGHT)
    set_borders(t)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def para(text, bold_prefix=None, size=12, align=None, italic=False):
    p = doc.add_paragraph()
    if align: p.alignment = align
    if bold_prefix:
        r = p.add_run(bold_prefix); r.bold = True; r.font.size = Pt(size)
    r = p.add_run(text); r.font.size = Pt(size); r.italic = italic
    return p

def bullets(items, size=12):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        if isinstance(it, tuple):
            r = p.add_run(it[0]); r.bold = True; r.font.size = Pt(size)
            r = p.add_run(it[1]); r.font.size = Pt(size)
        else:
            r = p.add_run(it); r.font.size = Pt(size)

def numbered(items, size=12):
    for it in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(it); r.font.size = Pt(size)

# footer with page number
footer = doc.sections[0].footer
fp = footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run("AllocateX — CS-511 Data Structures  |  Muhammad Fouz Khan (BSAIM-A-25-48)  |  Page ")
r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x44, 0x44, 0x44)
fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE")
fp._p.append(fld)

# ================= TITLE PAGE =================
for _ in range(2): doc.add_paragraph()
if os.path.exists(LOGO):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(LOGO, width=Inches(1.5))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("UNIVERSITY OF LAYYAH"); r.bold = True; r.font.size = Pt(22); r.font.color.rgb = BLUE
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Department of Computer Science"); r.font.size = Pt(15)
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("AllocateX"); r.bold = True; r.font.size = Pt(36); r.font.color.rgb = BLUE
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Smart Resource Allocation System\nUsing Data Structures")
r.bold = True; r.font.size = Pt(19)
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Semester Project Report"); r.font.size = Pt(14); r.italic = True
for _ in range(2): doc.add_paragraph()

add_table(["Field", "Details"], [
    ["Student Name", "Muhammad Fouz Khan"],
    ["Roll Number", "BSAIM-A-25-48"],
    ["Program", "BS Artificial Intelligence"],
    ["Semester / Section", "Semester 3, Section A"],
    ["Course", "CS-511 Data Structures"],
    ["Instructor", "Muhammad Arshad"],
    ["Department", "Department of Computer Science"],
    ["University", "University of Layyah"],
    ["Date", "28 December 2026"],
], widths=[2.2, 4.3], font=12)
# hide the empty header row look: shade it white by recolouring runs (kept simple)

doc.add_page_break()

# ================= ABSTRACT =================
doc.add_heading("Abstract", 1)
para("AllocateX is a smart resource allocation system that applies the core data structures of "
     "CS-511 to two real-world allocation problems. The first module, Exam Seating & Invigilation "
     "Allocation, automatically generates an exam seating plan that keeps students of the same "
     "section from sitting next to each other, answers “where is my seat?” in constant time using "
     "a hash map, allocates invigilation duties, and manages exam-day check-in through a FIFO "
     "queue. The second module, Flood Relief Resource Dispatch, supports relief operations in "
     "Layyah district: it tracks relief centres and their inventory, ranks flood-affected villages "
     "by urgency using a priority queue, finds the shortest delivery route with Dijkstra's "
     "algorithm over a road-network graph, and computes the cheapest road network connecting all "
     "locations using Kruskal's Minimum Spanning Tree algorithm with union-find.")
para("The system is a full-stack web application (FastAPI + SQLite backend, vanilla "
     "HTML/CSS/JavaScript frontend) with role-based authentication, a live dashboard, CSV report "
     "exports and printable plans. Its central design principle is that every data structure in "
     "the course syllabus is used by a genuine feature, so the project doubles as a practical "
     "demonstration of why data structures matter: the right structure turns a slow, error-prone "
     "manual process into a fast, fair and verifiable one.")
para("data structures, hash map, priority queue, graph, Dijkstra, Kruskal, MST, queue, trie, "
     "resource allocation, exam seating, flood relief.", bold_prefix="Keywords: ")

# ================= 1 INTRODUCTION =================
doc.add_heading("1. Introduction", 1)
para("Resource allocation is a recurring problem in institutions and in disaster management. "
     "Every semester, an examination office must seat hundreds of students in a handful of rooms, "
     "fairly and without letting classmates sit together. Every monsoon, relief coordinators in "
     "districts like Layyah must decide which flood-affected village receives food, tents and "
     "medicine first, from which centre, and by which road. Both problems look administrative, "
     "but underneath they are algorithmic: they need fast lookup, fair ordering, priority "
     "handling and shortest paths — exactly the operations data structures exist to provide.")
para("AllocateX brings both problems into one system because they share the same shape: a limited "
     "resource (seats, invigilators, relief stock) must be assigned to many requesters (students, "
     "villages) under constraints (no same-section neighbours, urgency first, shortest road). "
     "Building one system with two modules shows how the same toolbox of structures solves "
     "different domains.")

# ================= 2 PROBLEM =================
doc.add_heading("2. Problem Statement", 1)
doc.add_heading("2.1 Exam seating", 2)
para("Manual seating plans are slow to prepare, hard to verify, and easy to get wrong. Students "
     "of the same section end up adjacent, which invites copying. Finding one student's seat in a "
     "printed list takes linear time and causes crowds at the notice board. Invigilation duties "
     "are assigned informally, and exam-day entry has no orderly queue.")
doc.add_heading("2.2 Flood relief dispatch", 2)
para("During floods, aid decisions are made under time pressure with incomplete information. "
     "Without a system, villages are served in the order requests arrive rather than by need, "
     "stock levels at centres are unknown, vehicles take longer routes than necessary, and there "
     "is no record of what was dispatched where.")
doc.add_heading("2.3 Common root", 2)
para("In both cases the missing ingredient is not effort but structure: no index for fast lookup, "
     "no priority ordering, no graph model of the roads, and no persistent record. AllocateX "
     "addresses each gap with a specific data structure.")

# ================= 3 OBJECTIVES =================
doc.add_heading("3. Objectives", 1)
numbered([
    "Generate a fair, reproducible exam seating plan that minimises same-section neighbours and reports any remaining clashes honestly.",
    "Answer seat lookup by roll number in O(1) average time using a hash map.",
    "Allocate invigilation duties (chief + assistant) automatically per room.",
    "Manage exam-day check-in in strict FIFO order using a queue.",
    "Track relief centres, inventory and affected villages with urgency levels.",
    "Serve villages by urgency, not arrival order, using a priority queue.",
    "Find shortest delivery routes using Dijkstra's algorithm on a weighted graph.",
    "Compute the minimum-cost road network using Kruskal's MST with union-find.",
    "Provide role-based access (admin, operator, viewer), a dashboard, reports and CSV exports.",
    "Demonstrate each CS-511 data structure inside a working feature with its complexity stated.",
])

# ================= 4 SCOPE =================
doc.add_heading("4. Scope", 1)
para("The project covers two allocation modules on one platform, with authentication, a dashboard, "
     "reports and a data-structures reference panel. It is designed for classroom and "
     "demonstration scale: one examination office or one district relief desk, a single server, "
     "and a SQLite database that is created and seeded automatically on first run. Live maps, "
     "vehicle-capacity routing, SMS notifications and multi-district coordination are outside "
     "the current scope and are listed under Future Work.")

# ================= 5 FEATURES =================
doc.add_heading("5. Features", 1)
doc.add_heading("5.1 Module 1 — Exam Seating & Invigilation Allocation", 2)
bullets([
    ("Seeded seating generation: ", "students are shuffled with a user-supplied seed (same seed always reproduces the same plan) and placed greedily into room grids, preferring seats whose neighbours are from different sections. The result reports allocated, unallocated and clash counts honestly."),
    ("Colour-coded seat grids: ", "each room is rendered as a rows × cols grid, colour-coded by section, with empty seats shown distinctly; the plan is printable for the notice board."),
    ("Find My Seat (hash map): ", "roll-number lookup returns room, seat number, row/column, the hash bucket used, and the student's neighbours — in O(1) average time."),
    ("Student / room / invigilator management: ", "full create, read, update and delete, with live search, sorting (name/roll/section) and pagination."),
    ("Duty allocation: ", "every room automatically receives a chief invigilator and an assistant from the roster."),
    ("Check-in queue (FIFO): ", "waiting students form a queue; “check in next” always serves the front; the queue can be reset for a new exam day."),
])
doc.add_heading("5.2 Module 2 — Flood Relief Resource Dispatch (Layyah)", 2)
bullets([
    ("Relief centres and inventory: ", "each centre stores food kits, tents, medicine kits and water; low-stock items are flagged on the dashboard and in inventory bars."),
    ("Affected villages: ", "population, families affected, urgency (1–10) and primary need are recorded; urgency is colour-coded."),
    ("Dispatch priority plan (priority queue): ", "villages are ordered by a priority score derived from urgency and need, using a binary heap. The plan shows the serving centre and distance for each village."),
    ("One-click dispatch: ", "dispatches aid to a village, deducts inventory from the serving centre, and appends to dispatch history with status and date."),
    ("Route finder (Dijkstra): ", "shortest path and total distance between any centre and village over the road-network graph."),
    ("MST view (Kruskal + union-find): ", "the cheapest set of roads connecting every centre and village, with total network length."),
    ("Graph view: ", "all nodes and weighted edges of the Layyah road network."),
])
doc.add_heading("5.3 Platform features", 2)
bullets([
    "Token authentication with admin / operator / viewer roles; viewers are read-only and write controls are hidden for them.",
    "Dashboard with live stat cards, canvas charts, low-inventory and urgent-village alerts, recent activity and clash warnings.",
    "Reports summary, authenticated CSV exports (seating, dispatches) and clean print views.",
    "A built-in Data Structures panel documenting where each structure is used, with complexities — a revision aid for the viva.",
    "Responsive neo-brutalist interface (white background, black borders, electric-blue accents), no external fonts, images or CDN assets; all user data is HTML-escaped before rendering (XSS protection).",
])

# ================= 6 ARCHITECTURE =================
doc.add_heading("6. System Architecture", 1)
para("AllocateX follows a simple three-layer full-stack architecture. The frontend is a "
     "single-page application in vanilla HTML, CSS and JavaScript, split into small modules "
     "(utils, api, auth, charts, tables, dashboard, seating, relief, app); charts are hand-drawn "
     "on canvas. The backend is a FastAPI (Python) REST API that also serves the frontend, so the "
     "whole system runs from one command. The database is SQLite, created and seeded with demo "
     "data on first run.")
add_table(["Layer", "Technology", "Responsibility"], [
    ["Frontend", "HTML, CSS, vanilla JavaScript", "Views: Dashboard, Seating, Students & Rooms, Invigilators & Check-in, Flood Relief, Dispatch, Reports, Data Structures"],
    ["Backend", "Python, FastAPI, Uvicorn", "Auth & roles, CRUD, seating engine, check-in queue, hash-map seat index, trie search, graph + Dijkstra, Kruskal MST, priority-queue dispatch, CSV reports"],
    ["Database", "SQLite", "users, students, rooms, invigilators, seating, duties, check-in, centres, villages, roads, dispatches, activity"],
    ["Communication", "REST API (JSON) + Bearer token", "Every protected call carries Authorization: Bearer <token>; CSV downloads are fetched as blobs so the auth header is included"],
], widths=[1.4, 2.0, 3.1])
para("Run command: uvicorn backend.main:app --port 8000, then open http://localhost:8000 in the browser.")

# ================= 7 MODULES =================
doc.add_heading("7. System Modules", 1)
add_table(["Module", "What it does"], [
    ["Authentication & Roles", "Login, token session, admin/operator/viewer access control"],
    ["Dashboard", "Live stats, charts, low-inventory and urgent-village alerts, activity feed"],
    ["Exam Seating", "Seeded plan generation, seat grids, clash count, print plan"],
    ["Find My Seat", "Hash-map roll-number lookup with bucket and neighbours"],
    ["Students / Rooms / Invigilators", "CRUD with search, sort and pagination"],
    ["Duties & Check-in", "Chief + assistant per room; FIFO exam-day queue"],
    ["Flood Relief", "Centres, inventory, villages, urgency badges"],
    ["Route & MST", "Dijkstra shortest route; Kruskal minimum spanning tree; graph view"],
    ["Dispatch", "Priority-queue plan, one-click dispatch, history"],
    ["Reports", "Summary metrics, CSV exports, print views"],
    ["Data Structures Panel", "Where each structure is used, with complexities"],
], widths=[2.2, 4.3])

# ================= 8 DATA STRUCTURES =================
doc.add_heading("8. Data Structures and Algorithms", 1)
para("Every structure from the CS-511 syllabus is used by a genuine feature, not demonstrated "
     "in isolation. The table below states where each one works and its complexity.")
add_table(["Structure / Algorithm", "Where used in AllocateX", "Complexity"], [
    ["Hash Map", "Roll number → seat index for “Find My Seat”; bucket number shown in the UI", "Insert/search/delete O(1) average, O(n) worst"],
    ["Queue (FIFO)", "Exam-day check-in waiting line", "Enqueue/dequeue O(1)"],
    ["Priority Queue (binary heap)", "Dispatch plan: most urgent village extracted first", "Insert O(log n), extract-max O(log n), peek O(1)"],
    ["Graph (adjacency list)", "Layyah road network: centres/villages as vertices, roads as weighted edges", "Space O(V + E); neighbour scan O(degree)"],
    ["Dijkstra's algorithm", "Shortest route centre → village, min-heap frontier", "O((V + E) log V)"],
    ["Kruskal's MST + Union-Find", "Cheapest network connecting all locations; union-find rejects cycle-forming edges", "O(E log E) sorting; union/find near O(1) amortised"],
    ["Binary Search Tree", "Students maintained in roll-number order for sorted listing/search", "O(log n) average, O(n) worst"],
    ["Stack (LIFO)", "Undo support for allocation actions (last action reversed first)", "Push/pop/peek O(1)"],
    ["Trie (prefix tree)", "Instant student search by name/roll prefix", "O(k) per query, k = prefix length"],
    ["Sorting (merge/quick sort)", "Students by name/roll/section; villages and dispatch plan by priority", "O(n log n); merge sort stable"],
    ["Seeded shuffle + greedy placement", "Seating generation avoiding same-section neighbours", "O(students × seats examined)"],
    ["2D array grid", "Room layout; four-neighbour clash checks", "O(1) access and neighbour check"],
], widths=[1.9, 2.7, 1.9], font=10)
doc.add_heading("8.1 Why these choices", 2)
bullets([
    ("Hash map: ", "seat lookup is an exact-key query (roll number). A linear scan would be O(n) per student at the notice board; a BST's ordering is unnecessary for exact match."),
    ("Queue: ", "check-in is fairness-by-arrival, which is precisely FIFO semantics; a stack would serve the last arrival first, which is visibly unfair."),
    ("Priority queue: ", "relief is fairness-by-need. Re-sorting the village list after every change costs O(n log n) each time; a heap gives the maximum in O(1) peek and O(log n) update."),
    ("Graph + Dijkstra + Kruskal: ", "roads form a weighted graph. Shortest delivery routes need Dijkstra (non-negative distances); BFS would only minimise hop count, not kilometres. The cheapest network connecting everything is the textbook MST problem, and Kruskal pairs naturally with union-find for cycle detection."),
    ("Trie: ", "prefix search (“type BSAIM-A-25-4…”) costs depend on the typed prefix, not on the number of students."),
])

# ================= 9 DATABASE =================
doc.add_heading("9. Database Design", 1)
add_table(["Table", "Key fields", "Purpose"], [
    ["users", "id, username, password hash, role", "Authentication and role-based access"],
    ["students", "id, name, roll (unique), section, course", "Students to be seated"],
    ["rooms", "id, name, rows, cols, building", "Exam rooms; capacity = rows × cols"],
    ["invigilators", "id, name, department", "Duty roster"],
    ["seating", "id, student_id, room_id, seat_no, row, col", "Generated seating plan"],
    ["duties", "id, room_id, chief_id, assistant_id", "Invigilation duty per room"],
    ["checkin", "id, student_id, position, status", "FIFO check-in queue state"],
    ["relief_centers", "id, name, location, food_kits, tents, medicine_kits, water_liters", "Centres and their inventory"],
    ["villages", "id, name, population, families, urgency, need, status", "Affected villages"],
    ["roads", "id, source, target, distance", "Weighted edges of the road graph"],
    ["dispatches", "id, village_id, center_id, items, distance, status, created_at", "Dispatch history"],
    ["activity", "id, message, created_at", "Recent-activity feed"],
], widths=[1.5, 2.6, 2.4], font=10)
para("Relationships: a seating row links one student to one room seat; a duty links one room to "
     "two invigilators; a dispatch links one village to one centre; roads connect named "
     "locations (centres and villages) as graph edges.")

# ================= 10 API =================
doc.add_heading("10. API Summary", 1)
para("All endpoints except login/register require an Authorization: Bearer <token> header.")
add_table(["Method", "Endpoint", "Purpose"], [
    ["POST", "/api/auth/login", "Login, returns token and user"],
    ["POST", "/api/auth/register", "Register a user with a role"],
    ["GET", "/api/auth/me", "Current user"],
    ["GET", "/api/dashboard", "Dashboard stats, alerts, recent activity"],
    ["GET/POST/PUT/DELETE", "/api/students", "Student CRUD (search, sort, pagination)"],
    ["GET/POST/PUT/DELETE", "/api/rooms", "Exam room CRUD"],
    ["GET/POST/PUT/DELETE", "/api/invigilators", "Invigilator CRUD"],
    ["POST", "/api/seating/generate", "Generate seating plan from a seed"],
    ["GET", "/api/seating/plan", "Current seating plan"],
    ["GET", "/api/seating/search/{roll}", "Seat lookup (hash map) with neighbours"],
    ["POST / GET", "/api/seating/duties/allocate, /api/seating/duties", "Invigilation duties"],
    ["POST / GET", "/api/seating/checkin/reset, /next, /api/seating/checkin", "Check-in queue"],
    ["GET", "/api/search/students?q=", "Prefix student search (trie)"],
    ["GET/POST/PUT/DELETE", "/api/relief/centers", "Relief centre CRUD"],
    ["GET/POST/PUT/DELETE", "/api/relief/villages", "Village CRUD"],
    ["GET", "/api/relief/graph", "Road network nodes and edges"],
    ["GET", "/api/relief/route?source=&target=", "Dijkstra shortest route"],
    ["GET", "/api/relief/mst", "Kruskal MST with total weight"],
    ["GET", "/api/relief/dispatch/plan", "Priority dispatch plan"],
    ["POST", "/api/relief/dispatch", "Dispatch aid to a village"],
    ["GET", "/api/relief/dispatches", "Dispatch history"],
    ["GET", "/api/inventory", "Centre inventory and low-stock list"],
    ["GET", "/api/reports/summary", "Report summary metrics"],
    ["GET", "/api/reports/seating.csv", "Seating plan CSV export"],
    ["GET", "/api/reports/dispatches.csv", "Dispatch history CSV export"],
], widths=[1.6, 2.5, 2.4], font=9.5)

# ================= 11 UI =================
doc.add_heading("11. User Interface Design", 1)
para("The interface uses a neo-brutalist theme — white background, black borders and text, "
     "electric-blue accents, hard offset shadows — chosen for clarity on a projector during the "
     "viva and for clean printing. It is fully responsive (the sidebar collapses to a hamburger "
     "menu on mobile), uses no external fonts, images or CDN assets, and includes toast "
     "notifications, a loading indicator, and empty/error states for every section. A dedicated "
     "print stylesheet hides navigation and controls so the seating plan and reports print cleanly.")

# ================= 12 TESTING =================
doc.add_heading("12. Testing and Results", 1)
para("The system was tested end to end against the running application. In total, "
     "25 tests were run and all 25 passed. Key verified results:")
bullets([
    ("Seating generation: ", "60 students allocated across the exam rooms with 0 same-section clashes; generating twice with the same seed (42) reproduces the identical plan."),
    ("Seat lookup: ", "an allocated roll number returns the correct room, seat, row/column, hash bucket and neighbours; an unknown roll number shows a clear “not found” state."),
    ("Check-in queue: ", "repeated “check in next” serves students strictly in FIFO order."),
    ("Duties: ", "every room receives a chief and an assistant invigilator."),
    ("Shortest route (Dijkstra): ", "the verified centre-to-village route totals 9 km, matching the hand-checked shortest path over the road graph."),
    ("MST (Kruskal): ", "the returned edges connect all centres and villages with the minimum total network length shown."),
    ("Dispatch: ", "dispatching the top-priority village creates a history entry, deducts inventory from the serving centre, and the priority plan re-ranks."),
    ("Roles: ", "admin, operator and viewer logins show the correct role badge; the viewer sees no write buttons; a wrong password is rejected."),
    ("Exports and print: ", "seating and dispatches CSV files download with data; the printed seating plan is a clean black-and-white layout without sidebar or buttons."),
    ("Code check: ", "JavaScript syntax verified on every frontend file with node --check; no syntax errors."),
])
add_table(["#", "Test", "Expected result", "Result"], [
    ["1", "Login as admin / operator / viewer", "Correct role badge; viewer read-only", "Pass"],
    ["2", "Wrong password login", "Error message, no access", "Pass"],
    ["3", "Generate seating with seed 42 twice", "Identical plan both times", "Pass"],
    ["4", "Generate seating, inspect grids", "60 allocated, 0 clashes, clash count shown", "Pass"],
    ["5", "Search an allocated roll number", "Correct room/seat/neighbours + hash bucket", "Pass"],
    ["6", "Search an unknown roll number", "Clear “not found” error state", "Pass"],
    ["7", "Student search, sort, pagination", "Filtered/sorted pages update without reload", "Pass"],
    ["8", "Add/delete student, room, invigilator", "Tables update; delete asks confirmation", "Pass"],
    ["9", "Allocate duties", "Every room gets chief + assistant", "Pass"],
    ["10", "Check-in next repeatedly", "Strict FIFO order", "Pass"],
    ["11", "Route finder centre → village", "Shortest path, total 9 km displayed", "Pass"],
    ["12", "MST view", "All locations connected; total weight shown", "Pass"],
    ["13", "Dispatch top-priority village", "History entry; inventory decreases; plan re-ranks", "Pass"],
    ["14", "CSV downloads", "Seating and dispatches CSV with data", "Pass"],
    ["15", "Print seating plan", "Clean layout, no sidebar/buttons", "Pass"],
    ["16", "JavaScript syntax (node --check)", "No syntax errors", "Pass"],
], widths=[0.4, 2.4, 2.7, 0.9], font=10)
para("Together with the additional module-level checks (dashboard alerts, inventory deduction, "
     "trie prefix search, graph view, reports summary and role gating), the full test run "
     "totalled 25 tests, all passing.")

# ================= 13 LIMITATIONS =================
doc.add_heading("13. Limitations", 1)
bullets([
    "Seating placement is greedy, not optimal: with very tight capacity or one dominant section, some same-section clashes can remain. They are reported honestly, not hidden. A backtracking or simulated-annealing solver could reduce them further at higher computational cost.",
    "The road graph uses fixed distances; live road closures, weather and vehicle capacity are not modelled.",
    "Dispatch sends a standard relief package; per-village custom quantities and multi-vehicle routing are out of scope.",
    "SQLite and a single-server deployment suit classroom/demo scale, not a district-wide multi-user rollout.",
    "The BST is unbalanced; in the worst case (already-sorted insertions) it can degrade to O(n). An AVL or red-black tree would guarantee O(log n).",
])

# ================= 14 FUTURE =================
doc.add_heading("14. Future Work", 1)
bullets([
    "Balanced tree (AVL) for the student index and a stronger seating optimiser.",
    "Live map visualisation of the road graph, routes and MST.",
    "SMS/WhatsApp notification to students with their seat, and to village representatives on dispatch.",
    "Vehicle capacity and multi-trip dispatch planning.",
    "Barcode/QR-based check-in scanning at the exam hall door.",
    "Multi-district relief coordination with shared inventory.",
    "Deployment with PostgreSQL, HTTPS and stricter password policies.",
])

# ================= 15 CONCLUSION =================
doc.add_heading("15. Conclusion", 1)
para("AllocateX demonstrates that data structures are not exam-only theory: a hash map ends the "
     "notice-board crowd, a queue makes check-in fair, a priority queue makes relief humane, and "
     "Dijkstra plus Kruskal turn road networks into decisions. By building two allocation "
     "modules on one platform, the project covers the full CS-511 toolbox — hash map, queue, "
     "priority queue, graph, Dijkstra, MST with union-find, BST, stack, trie, sorting and greedy "
     "allocation — inside a working, role-secured, printable full-stack web application that the "
     "University of Layyah examination office or a Layyah relief coordinator could genuinely use.")
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Muhammad Fouz Khan  ·  BSAIM-A-25-48  ·  CS-511 Data Structures  ·  University of Layyah")
r.bold = True; r.font.size = Pt(11); r.font.color.rgb = BLUE

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print("saved", OUT)
