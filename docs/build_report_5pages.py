#!/usr/bin/env python3
"""Build the exact 5-page AllocateX hard report DOCX.

Convert to PDF with LibreOffice after running this script.
Page plan:
  1 title + abstract
  2 problem/objectives/features
  3 architecture/modules/database/API
  4 data structures
  5 testing/limitations/future/conclusion
"""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
import os

OUT = os.path.expanduser("~/workspace/your_files/AllocateX-Project-Report.docx")
LOGO = os.path.expanduser("~/workspace/your_files/university-of-layyah-logo-real.png")
BLUE = RGBColor(0x00, 0x3D, 0xFF)
BLUE_HEX = "003DFF"
LIGHT = "E8EEFF"
BLACK = RGBColor(0, 0, 0)
GREY = RGBColor(0x44, 0x44, 0x44)

doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.27)
section.page_height = Inches(11.69)
section.top_margin = Inches(0.48)
section.bottom_margin = Inches(0.48)
section.left_margin = Inches(0.65)
section.right_margin = Inches(0.65)
section.footer_distance = Inches(0.25)

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
normal.font.color.rgb = BLACK
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.06

for level, size, before, after in [(1, 16, 0, 6), (2, 12.5, 8, 4), (3, 11.5, 6, 3)]:
    style = doc.styles[f"Heading {level}"]
    style.font.name = "Calibri"
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = BLUE if level < 3 else BLACK
    style.paragraph_format.space_before = Pt(before)
    style.paragraph_format.space_after = Pt(after)
    style.paragraph_format.keep_with_next = True

for name in ("List Bullet", "List Number"):
    style = doc.styles[name]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    style.paragraph_format.space_after = Pt(2.5)
    style.paragraph_format.line_spacing = 1.05


def shade(cell, color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    shd.set(qn("w:val"), "clear")
    tc_pr.append(shd)


def set_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "6")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "000000")
        borders.append(element)
    tbl_pr.append(borders)


def set_cell_margins(table, top=45, bottom=45, left=80, right=80):
    tbl_pr = table._tbl.tblPr
    margins = OxmlElement("w:tblCellMar")
    for edge, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:w"), str(value))
        element.set(qn("w:type"), "dxa")
        margins.append(element)
    tbl_pr.append(margins)


def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    element = OxmlElement("w:tblHeader")
    element.set(qn("w:val"), "true")
    tr_pr.append(element)


def add_table(headers, rows, widths, font=9.8, header=True):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, width in enumerate(widths):
        table.columns[i].width = Inches(width)

    if header:
        repeat_header(table.rows[0])
        for i, text in enumerate(headers):
            cell = table.rows[0].cells[i]
            cell.width = Inches(widths[i])
            cell.text = ""
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(1)
            paragraph.paragraph_format.line_spacing = 1.0
            run = paragraph.add_run(text)
            run.bold = True
            run.font.name = "Calibri"
            run.font.size = Pt(font)
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            shade(cell, BLUE_HEX)
    else:
        # Remove the initial empty row when a header is not wanted.
        table._tbl.remove(table.rows[0]._tr)

    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cell = cells[i]
            cell.width = Inches(widths[i])
            cell.text = ""
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(1)
            paragraph.paragraph_format.line_spacing = 1.0
            run = paragraph.add_run(str(value))
            run.font.name = "Calibri"
            run.font.size = Pt(font)
            run.font.color.rgb = BLACK
            if i == 0 and len(headers) > 1:
                run.bold = True
            if row_index % 2 == 1:
                shade(cell, LIGHT)

    set_table_borders(table)
    set_cell_margins(table)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(1)
    spacer.add_run("").font.size = Pt(2)
    return table


def para(text, bold_prefix=None, size=11, align=None, italic=False, after=5):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(after)
    if align:
        paragraph.alignment = align
    if bold_prefix:
        run = paragraph.add_run(bold_prefix)
        run.bold = True
        run.font.size = Pt(size)
    run = paragraph.add_run(text)
    run.font.size = Pt(size)
    run.italic = italic
    return paragraph


def bullets(items, size=11):
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.space_after = Pt(2.5)
        if isinstance(item, tuple):
            run = paragraph.add_run(item[0])
            run.bold = True
            run.font.size = Pt(size)
            run = paragraph.add_run(item[1])
            run.font.size = Pt(size)
        else:
            run = paragraph.add_run(item)
            run.font.size = Pt(size)


def centered(text, size, bold=False, color=BLACK, italic=False, after=4):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(after)
    run = paragraph.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.color.rgb = color
    return paragraph


# Footer
footer_paragraph = section.footer.paragraphs[0]
footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer_paragraph.paragraph_format.space_after = Pt(0)
run = footer_paragraph.add_run(
    "AllocateX | Muhammad Fouz Khan (BSAIM-A-25-48) | CS-511 Data Structures | Page "
)
run.font.name = "Calibri"
run.font.size = Pt(8.5)
run.font.color.rgb = GREY
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
footer_paragraph._p.append(field)
run = footer_paragraph.add_run(" of 5")
run.font.name = "Calibri"
run.font.size = Pt(8.5)
run.font.color.rgb = GREY

# ================= PAGE 1: TITLE + ABSTRACT =================
if os.path.exists(LOGO):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.add_run().add_picture(LOGO, width=Inches(1.08))

centered("UNIVERSITY OF LAYYAH", 21, bold=True, color=BLUE, after=2)
centered("Department of Computer Science", 14, after=12)
centered("AllocateX", 34, bold=True, color=BLUE, after=2)
centered("Smart Resource Allocation System\nUsing Data Structures", 18, bold=True, after=6)
centered("Semester Project Report", 13, italic=True, after=12)

add_table(
    ["Field", "Details"],
    [
        ["Student", "Muhammad Fouz Khan"],
        ["Roll Number", "BSAIM-A-25-48"],
        ["Program", "BS Artificial Intelligence, Semester 3, Section A"],
        ["Course", "CS-511 Data Structures"],
        ["Instructor", "Muhammad Arshad"],
        ["Department", "Department of Computer Science, University of Layyah"],
        ["Date", "28 December 2026"],
    ],
    widths=[1.75, 5.22],
    font=10.8,
)

doc.add_heading("Abstract", 1)
para(
    "AllocateX is a full-stack resource allocation system that applies CS-511 data structures to "
    "two real problems. Its Exam Seating & Invigilation module generates clash-aware seating plans, "
    "finds a student's seat by roll number through a hash map, allocates invigilation duties, and "
    "manages exam-day check-in in FIFO order. Its Flood Relief Dispatch module tracks Layyah relief "
    "centres, inventory and affected villages; ranks urgent villages with a priority queue; finds "
    "shortest delivery routes using Dijkstra's algorithm; and computes the cheapest connecting road "
    "network using Kruskal's Minimum Spanning Tree algorithm. Built with FastAPI, SQLite and a "
    "separate frontend, AllocateX includes role-based login, dashboards, reports, CSV exports and "
    "printable plans. Every major structure performs a genuine task, making the project both a "
    "useful system and a practical demonstration of why data structures matter."
)
para(
    "hash map, queue, priority queue, graph, Dijkstra, Kruskal MST, trie, exam seating, flood relief.",
    bold_prefix="Keywords: ",
    size=10.5,
    after=0,
)

doc.add_page_break()

# ================= PAGE 2: PROBLEM / OBJECTIVES / FEATURES =================
doc.add_heading("1. Problem, Objectives and Features", 1)
doc.add_heading("1.1 Problem statement", 2)
para(
    "Manual exam seating is slow and error-prone: students from the same section may sit together, "
    "seat lookup from printed lists is slow, duties are assigned informally, and entry queues become "
    "disorganised. Flood relief has a similar problem under greater pressure: villages may be served "
    "by request order instead of need, centre stock is unclear, vehicles may take long routes, and "
    "dispatch records are incomplete. Both problems need fast lookup, fair ordering, priority "
    "handling, graph routes and persistent records."
)

doc.add_heading("1.2 Objectives", 2)
bullets([
    "Generate a reproducible seating plan that minimises same-section neighbours and reports clashes honestly.",
    "Find any student's seat by roll number in O(1) average time.",
    "Allocate chief and assistant invigilators automatically and manage check-in fairly.",
    "Track relief centres, inventory, villages and urgency in one system.",
    "Dispatch aid by urgency and shortest route, while recording inventory changes.",
    "Demonstrate CS-511 structures inside working features with stated complexities.",
])

doc.add_heading("1.3 Module 1 — Exam Seating & Invigilation", 2)
bullets([
    ("Seating generation: ", "seeded shuffle and greedy placement into room grids; allocated, unallocated and clash counts are shown."),
    ("Seat grids and print: ", "colour-coded rows × columns for each room with a clean printable plan."),
    ("Find My Seat: ", "roll-number search returns room, seat, row/column, hash bucket and neighbours."),
    ("Management: ", "students, rooms and invigilators can be added, edited, deleted, searched, sorted and paginated."),
    ("Duties and check-in: ", "each room receives a chief and assistant; waiting students are checked in strictly FIFO."),
])

doc.add_heading("1.4 Module 2 — Flood Relief Dispatch", 2)
bullets([
    ("Centres and inventory: ", "food kits, tents, medicine and water are tracked, with low-stock alerts."),
    ("Villages: ", "population, affected families, urgency and primary need are recorded."),
    ("Priority dispatch: ", "a binary-heap priority queue places the most urgent village first."),
    ("Routes and network: ", "Dijkstra finds the shortest delivery route; Kruskal MST finds the cheapest road network."),
    ("Dispatch record: ", "one-click dispatch deducts inventory, updates village status and saves history."),
])
para(
    "Platform features include admin/operator/viewer roles, a live dashboard, charts, alerts, "
    "activity history, reports, CSV exports and a built-in Data Structures panel.",
    bold_prefix="Platform: ",
    after=0,
)

doc.add_page_break()

# ================= PAGE 3: ARCHITECTURE / MODULES / DB / API =================
doc.add_heading("2. Architecture, Modules, Database and API", 1)
para(
    "AllocateX is a real full-stack application, not a single HTML file. The frontend, backend, "
    "database, data-structure modules, services, routers and tests are separated into 83 source files."
)
add_table(
    ["Layer", "Technology", "Responsibility"],
    [
        ["Frontend", "HTML, CSS, vanilla JavaScript", "Dashboard, seating, relief, dispatch, reports and print views; responsive neo white/black/blue interface"],
        ["Backend", "Python, FastAPI, Uvicorn", "Authentication, roles, CRUD, allocation engines, graph algorithms, reports and CSV exports"],
        ["Database", "SQLite", "Persistent users, students, rooms, seating, duties, centres, villages, roads, dispatches and activity"],
        ["Communication", "REST API, JSON, Bearer token", "Protected endpoints require login; frontend sends the token with each request"],
    ],
    widths=[1.35, 2.05, 3.57],
    font=9.8,
)

doc.add_heading("2.1 System modules", 2)
add_table(
    ["Module", "Main work"],
    [
        ["Authentication & Roles", "Login and admin/operator/viewer access control"],
        ["Dashboard", "Totals, charts, urgent villages, low-stock alerts and recent activity"],
        ["Exam Seating", "Plan generation, seat grids, clash count, Find My Seat and printing"],
        ["Duties & Check-in", "Invigilator allocation and FIFO exam-day queue"],
        ["Flood Relief", "Centres, inventory, villages and urgency management"],
        ["Route, MST & Dispatch", "Dijkstra route, Kruskal network, priority plan and dispatch history"],
        ["Reports", "Summary metrics, printable views and CSV downloads"],
    ],
    widths=[2.15, 4.82],
    font=9.8,
)

doc.add_heading("2.2 Database design", 2)
para(
    "The SQLite database contains 12 main tables: users, students, rooms, invigilators, seating, "
    "duties, check-in, relief centres, villages, roads, dispatches and activity. A seating record "
    "links a student to a room and seat; a duty links a room with two invigilators; a dispatch links "
    "a village with a relief centre; road records store weighted graph edges between locations. "
    "Demo data is seeded automatically on first run."
)

doc.add_heading("2.3 API summary", 2)
add_table(
    ["Area", "Representative endpoints"],
    [
        ["Auth & dashboard", "POST /api/auth/login · GET /api/auth/me · GET /api/dashboard"],
        ["Exam", "CRUD /api/students, /api/rooms, /api/invigilators · POST /api/seating/generate · GET /api/seating/search/{roll}"],
        ["Duties & queue", "POST /api/seating/duties/allocate · POST /api/seating/checkin/next"],
        ["Relief", "CRUD /api/relief/centers, /api/relief/villages · GET /api/relief/graph"],
        ["Algorithms", "GET /api/relief/route · GET /api/relief/mst · GET /api/relief/dispatch/plan"],
        ["Reports", "GET /api/reports/summary · /api/reports/seating.csv · /api/reports/dispatches.csv"],
    ],
    widths=[1.65, 5.32],
    font=9.5,
)
para(
    "Run with: uvicorn backend.main:app --port 8000, then open http://localhost:8000.",
    bold_prefix="Execution: ",
    size=10.5,
    after=0,
)

doc.add_page_break()

# ================= PAGE 4: DATA STRUCTURES =================
doc.add_heading("3. Data Structures and Algorithms", 1)
para(
    "Each structure below is implemented in the backend and used by a real feature. The table states "
    "where it works and the complexity that makes it suitable."
)
add_table(
    ["Structure / Algorithm", "Where used in AllocateX", "Complexity"],
    [
        ["Hash Map", "Roll number → seat lookup; hash bucket shown to the user", "O(1) average search"],
        ["Queue (FIFO)", "Exam-day check-in waiting line", "O(1) enqueue/dequeue"],
        ["Priority Queue", "Urgent villages and invigilator duty allocation", "O(log n) insert/extract"],
        ["Graph", "Road network and seat-neighbour relationships", "O(V + E) space"],
        ["Dijkstra", "Shortest relief route from centre to village", "O((V + E) log V)"],
        ["Kruskal MST + Union-Find", "Cheapest road network connecting all locations", "O(E log E)"],
        ["Binary Search Tree", "Ordered student records and leaderboard-style listing", "O(log n) average"],
        ["Stack (LIFO)", "Recent activity and undo-style action history", "O(1) push/pop"],
        ["Trie", "Student prefix search by name or roll number", "O(k), k = prefix length"],
        ["Sorting", "Students, villages and reports ordered by selected fields", "O(n log n)"],
        ["Seeded Shuffle + Greedy", "Reproducible seating placement avoiding same-section neighbours", "O(students × seats checked)"],
        ["2D Array Grid", "Room layout and four-neighbour clash checking", "O(1) access/check"],
    ],
    widths=[1.95, 3.25, 1.77],
    font=9.6,
)

doc.add_heading("3.1 Why these choices?", 2)
bullets([
    ("Hash map: ", "seat lookup is an exact roll-number query, so average O(1) access is better than scanning a list."),
    ("Queue and priority queue: ", "check-in needs fairness by arrival, while relief needs fairness by urgency; the two queues model those different rules."),
    ("Graph algorithms: ", "roads have distances, so Dijkstra minimises kilometres rather than road hops; Kruskal with union-find builds the minimum network without cycles."),
    ("Trie: ", "prefix search cost depends on the typed prefix, not the total number of students."),
])

doc.add_page_break()

# ================= PAGE 5: TESTING / LIMITATIONS / FUTURE / CONCLUSION =================
doc.add_heading("4. Testing, Limitations and Conclusion", 1)
doc.add_heading("4.1 Testing and results", 2)
para("The complete system was tested through automated tests and live API checks. All 25 tests passed.")
add_table(
    ["Test area", "Verified result"],
    [
        ["Automated test suite", "25 tests run; 25 passed"],
        ["Seating generation", "60 students allocated across 3 rooms; 0 same-section clashes"],
        ["Seat search", "Roll-number lookup returned the correct room, seat, neighbours and hash bucket"],
        ["Duties and check-in", "Chief and assistant allocated per room; check-in followed strict FIFO order"],
        ["Shortest route", "Dijkstra route from Layyah City to Basti Ahmad Wala verified at 9 km"],
        ["MST and dispatch", "Kruskal network returned; dispatch deducted inventory and saved history"],
        ["Roles and reports", "Admin/operator/viewer access checked; CSV and print views worked"],
        ["Frontend code", "All JavaScript files passed syntax checking; main pages and assets loaded successfully"],
    ],
    widths=[2.15, 4.82],
    font=9.8,
)

doc.add_heading("4.2 Limitations", 2)
bullets([
    "Greedy seating is fast and effective but not mathematically optimal; difficult capacity or section imbalance may leave clashes, which are reported honestly.",
    "Road distances are fixed; live closures, weather and vehicle capacity are not modelled.",
    "SQLite and one server suit university/demo scale, not a province-wide multi-user deployment.",
    "The BST is unbalanced, so sorted insertions can degrade search toward O(n).",
])

doc.add_heading("4.3 Future work", 2)
bullets([
    "Use an AVL tree and a stronger seating optimiser for guaranteed balance and fewer difficult-case clashes.",
    "Add live maps, road-closure updates, vehicle capacity and multi-trip dispatch.",
    "Send seat and dispatch notifications through SMS or WhatsApp and add QR-based check-in.",
    "Deploy with PostgreSQL, HTTPS and stricter account security for real institutional use.",
])

doc.add_heading("4.4 Conclusion", 2)
para(
    "AllocateX shows that data structures solve real allocation problems: a hash map ends slow seat "
    "search, queues make entry and dispatch fair, priority queues put urgent need first, and graph "
    "algorithms turn road networks into clear decisions. By combining exam seating and flood relief "
    "in one full-stack platform, the project covers the central CS-511 toolbox in a working, "
    "role-secured and printable system that a university examination office or Layyah relief "
    "coordinator could genuinely use."
)
centered(
    "Muhammad Fouz Khan · BSAIM-A-25-48 · CS-511 Data Structures · University of Layyah",
    10.5,
    bold=True,
    color=BLUE,
    after=0,
)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print(f"saved {OUT}")
