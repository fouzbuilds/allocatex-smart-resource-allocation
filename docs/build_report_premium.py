#!/usr/bin/env python3
"""AllocateX premium 5-page report: neo white/black/electric-blue, diagrams, filled pages."""
import os
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.expanduser("~/workspace/allocatex-smart-resource-allocation")
OUT = os.path.expanduser("~/workspace/your_files")
IMG = "/tmp/allocatex-report-img"
os.makedirs(IMG, exist_ok=True)
LOGO = os.path.expanduser("~/workspace/your_files/university-of-layyah-logo-real.png")

BLACK = "0A0A0A"; BLUE = "0057FF"; LBLUE = "E8F0FF"; MBLUE = "BFD6FF"
GREY = "F2F2F2"; WHITE = "FFFFFF"; DARK = "1A1A2E"
FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(sz, bold=True):
    return ImageFont.truetype(FD if bold else FR, sz)

def rr(d, box, fill, outline="#0A0A0A", w=5, r=26):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=w)

def center(d, box, text, f, fill="#0A0A0A", spacing=6):
    x0,y0,x1,y1 = box
    lines = text.split("\n")
    heights = [d.textbbox((0,0), l, font=f)[3] for l in lines]
    total = sum(heights) + spacing*(len(lines)-1)
    y = y0 + (y1-y0-total)/2
    for l,h in zip(lines,heights):
        w = d.textbbox((0,0), l, font=f)[2]
        d.text((x0+(x1-x0-w)/2, y), l, font=f, fill=fill)
        y += h + spacing

def arrow(d, x0, y, x1):
    d.line([(x0,y),(x1-18,y)], fill="#0057FF", width=9)
    d.polygon([(x1-22,y-17),(x1,y),(x1-22,y+17)], fill="#0057FF")

# ---------- Diagram 1: architecture ----------
def diag_arch():
    W,H = 1800,430
    im = Image.new("RGB",(W,H),"white"); d = ImageDraw.Draw(im)
    boxes = [
        ("FRONTEND\nHTML · CSS · JS\n14 files","#FFFFFF"),
        ("REST API\nFastAPI Routers\n25 endpoints","#E8F0FF"),
        ("SERVICES + DS\nSeating · Relief\n12 structures","#0057FF"),
        ("DATABASE\nSQLite\n12 tables","#0A0A0A"),
    ]
    bw,bh,gap,y = 380,240,70,70
    x = 35
    for i,(t,fill) in enumerate(boxes):
        # hard shadow
        rr(d,(x+12,y+12,x+bw+12,y+bh+12),"#0A0A0A",outline="#0A0A0A")
        rr(d,(x,y,x+bw,y+bh),fill)
        center(d,(x,y,x+bw,y+bh),t,font(40),fill="white" if fill in ("#0057FF","#0A0A0A") else "#0A0A0A",spacing=10)
        if i<3: arrow(d,x+bw+8,y+bh//2,x+bw+gap-8)
        x += bw+gap
    center(d,(0,345,W,425),"Browser  →  Bearer-token auth + RBAC  →  hand-written data structures  →  persistent data",font(34,False),fill="#333333")
    p=f"{IMG}/arch.png"; im.save(p); return p

# ---------- Diagram 2: seating grid ----------
def diag_seat():
    W,H = 1800,520
    im = Image.new("RGB",(W,H),"white"); d = ImageDraw.Draw(im)
    rr(d,(35,25,1765,95),"#0A0A0A"); center(d,(35,25,1765,95),"LEC ROOM 6/7  —  BOARD / FRONT",font(38),fill="white")
    secs = [("A","#0057FF","white"),("B","#FFFFFF","#0A0A0A"),("C","#0A0A0A","white")]
    pattern = [[0,1,2,0,1,2],[1,2,0,1,2,0],[2,0,1,2,0,1],[0,1,2,0,1,2]]
    cw,ch,gx,gy,x0,y0 = 265,82,18,16,55,125
    seat=1
    for r,row in enumerate(pattern):
        for c,s in enumerate(row):
            label,fill,tc = secs[s]
            x=x0+c*(cw+gx); y=y0+r*(ch+gy)
            rr(d,(x+7,y+7,x+cw+7,y+ch+7),"#0A0A0A",outline="#0A0A0A",r=16)
            rr(d,(x,y,x+cw,y+ch),fill,r=16)
            center(d,(x,y,x+cw,y+ch),f"Seat {seat} · {label}",font(36),fill=tc)
            seat+=1
    center(d,(0,478,W,520),"Graph adjacency check: no same-section student sits left / right / front / back  →  0 clashes",font(32,False),fill="#0057FF")
    p=f"{IMG}/seat.png"; im.save(p); return p

# ---------- Diagram 3: relief graph ----------
def diag_relief():
    W,H = 1800,560
    im = Image.new("RGB",(W,H),"white"); d = ImageDraw.Draw(im)
    nodes = {
        "Layyah City\nCENTRE":(250,280,"#0057FF","white"),
        "Kot Sultan\nCENTRE":(620,130,"#FFFFFF","#0A0A0A"),
        "Chaubara\nCENTRE":(620,430,"#FFFFFF","#0A0A0A"),
        "Basti Ahmad Wala\nUrgency 9":(1120,180,"#0A0A0A","white"),
        "Village B\nUrgency 7":(1120,420,"#E8F0FF","#0A0A0A"),
        "Karor Lal Esan\nCENTRE":(1520,300,"#FFFFFF","#0A0A0A"),
    }
    edges = [("Layyah City\nCENTRE","Kot Sultan\nCENTRE","6 km",False),
             ("Layyah City\nCENTRE","Chaubara\nCENTRE","8 km",False),
             ("Kot Sultan\nCENTRE","Basti Ahmad Wala\nUrgency 9","3 km",True),
             ("Layyah City\nCENTRE","Basti Ahmad Wala\nUrgency 9","12 km",False),
             ("Chaubara\nCENTRE","Village B\nUrgency 7","4 km",True),
             ("Basti Ahmad Wala\nUrgency 9","Karor Lal Esan\nCENTRE","7 km",False),
             ("Village B\nUrgency 7","Karor Lal Esan\nCENTRE","5 km",True)]
    for a,b,w,hot in edges:
        x0,y0 = nodes[a][0],nodes[a][1]; x1,y1 = nodes[b][0],nodes[b][1]
        d.line([(x0,y0),(x1,y1)],fill="#0057FF" if hot else "#999999",width=11 if hot else 5)
        mx,my=(x0+x1)//2,(y0+y1)//2
        rr(d,(mx-62,my-30,mx+62,my+30),"white",outline="#0057FF" if hot else "#999999",w=4,r=14)
        center(d,(mx-62,my-30,mx+62,my+30),w,font(32),fill="#0057FF" if hot else "#555555")
    for name,(x,y,fill,tc) in nodes.items():
        w,h = (360,130) if "VILLAGE" in name or "Urgency" in name else (300,120)
        rr(d,(x-w//2+10,y-h//2+10,x+w//2+10,y+h//2+10),"#0A0A0A",outline="#0A0A0A",r=22)
        rr(d,(x-w//2,y-h//2,x+w//2,y+h//2),fill,r=22)
        center(d,(x-w//2,y-h//2,x+w//2,y+h//2),name,font(29),fill=tc,spacing=4)
    p=f"{IMG}/relief.png"; im.save(p); return p

# ---------- Diagram 4: workflow ----------
def diag_flow():
    W,H = 1800,300
    im = Image.new("RGB",(W,H),"white"); d = ImageDraw.Draw(im)
    steps = ["1\nLOGIN\nroles","2\nADD DATA\nCRUD","3\nGENERATE\nplan","4\nDS ENGINE\nheap · graph","5\nREPORT\nprint · CSV"]
    bw,bh,gap,y = 315,200,45,35
    x=25
    for i,t in enumerate(steps):
        fill = "#0057FF" if i==3 else ("#0A0A0A" if i==4 else "#FFFFFF")
        rr(d,(x+10,y+10,x+bw+10,y+bh+10),"#0A0A0A",outline="#0A0A0A",r=22)
        rr(d,(x,y,x+bw,y+bh),fill,r=22)
        center(d,(x,y,x+bw,y+bh),t,font(36),fill="white" if fill!="#FFFFFF" else "#0A0A0A",spacing=6)
        if i<4: arrow(d,x+bw+4,y+bh//2,x+bw+gap-4)
        x += bw+gap
    center(d,(0,250,W,300),"Every action is saved in SQLite and written to the activity log (Stack)",font(32,False),fill="#333333")
    p=f"{IMG}/flow.png"; im.save(p); return p

ARCH, SEAT, RELIEF, FLOW = diag_arch(), diag_seat(), diag_relief(), diag_flow()

# ---------- DOCX helpers ----------
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(1.05)
sec.left_margin = sec.right_margin = Cm(1.25)
sec.header_distance = Cm(0.6); sec.footer_distance = Cm(0.6)

style = doc.styles["Normal"]
style.font.name = "Arial"; style.font.size = Pt(10); style.font.color.rgb = RGBColor(0x0A,0x0A,0x0A)
style.paragraph_format.space_after = Pt(4); style.paragraph_format.line_spacing = 1.05

def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:fill"), color); sh.set(qn("w:val"), "clear")
    tcPr.append(sh)

def borders(table, color="0A0A0A", sz="12"):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top","left","bottom","right","insideH","insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"),"single"); e.set(qn("w:sz"),sz); e.set(qn("w:color"),color); e.set(qn("w:space"),"0")
        b.append(e)
    tblPr.append(b)

def cell_text(cell, text, size=9.5, bold=False, color="0A0A0A", align=WD_ALIGN_PARAGRAPH.LEFT, italic=False):
    cell.vertical_alignment = 1
    p = cell.paragraphs[0]; p.alignment = align
    p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.line_spacing = 1.02
    r = p.add_run(text); r.font.name="Arial"; r.font.size=Pt(size); r.bold=bold; r.italic=italic
    r.font.color.rgb = RGBColor.from_string(color)
    return p

def para(text, size=10, bold=False, color="0A0A0A", align=WD_ALIGN_PARAGRAPH.LEFT, after=4, italic=False):
    p = doc.add_paragraph(); p.alignment = align
    p.paragraph_format.space_after = Pt(after); p.paragraph_format.space_before = Pt(0)
    r = p.add_run(text); r.font.name="Arial"; r.font.size=Pt(size); r.bold=bold; r.italic=italic
    r.font.color.rgb = RGBColor.from_string(color)
    return p

def rich(parts, size=10, align=WD_ALIGN_PARAGRAPH.LEFT, after=4):
    p = doc.add_paragraph(); p.alignment=align
    p.paragraph_format.space_after=Pt(after); p.paragraph_format.line_spacing=1.05
    for text,bold,color in parts:
        r=p.add_run(text); r.font.name="Arial"; r.font.size=Pt(size); r.bold=bold
        r.font.color.rgb=RGBColor.from_string(color)
    return p

def heading(num, text):
    t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False; t.columns[0].width=Cm(1.5); t.columns[1].width=Cm(17.0)
    c0,c1 = t.rows[0].cells
    shade(c0, BLUE); shade(c1, BLACK)
    cell_text(c0, num, 13, True, WHITE, WD_ALIGN_PARAGRAPH.CENTER)
    cell_text(c1, "  " + text.upper(), 12.5, True, WHITE)
    borders(t, BLACK, "12")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

def table(headers, rows, widths=None, size=9.3, header_color=BLACK):
    t = doc.add_table(rows=1, cols=len(headers)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    if widths:
        for i,w in enumerate(widths): t.columns[i].width = Cm(w)
    for i,h in enumerate(headers):
        shade(t.rows[0].cells[i], header_color)
        cell_text(t.rows[0].cells[i], h, size, True, WHITE, WD_ALIGN_PARAGRAPH.CENTER)
    for ri,row in enumerate(rows):
        cells = t.add_row().cells
        for i,val in enumerate(row):
            if ri % 2 == 1: shade(cells[i], LBLUE)
            bold = (i == 0)
            cell_text(cells[i], str(val), size, bold)
    borders(t, BLACK, "8")
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(2)
    return t

def caption(text):
    para(text, 8.5, True, BLUE, WD_ALIGN_PARAGRAPH.CENTER, after=6)

def image(path, width=18.3):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
    p.add_run().add_picture(path, width=Cm(width))

def footer():
    f = sec.footer.paragraphs[0]; f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = f.add_run("AllocateX  |  Muhammad Fouz Khan  ·  BSAIM-A-25-48  |  CS-511 Data Structures  |  Page ")
    r.font.name="Arial"; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string("555555")
    fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE")
    f._p.append(fld)
    r2 = f.add_run(" of 5"); r2.font.name="Arial"; r2.font.size=Pt(8)
    r2.font.color.rgb=RGBColor.from_string("555555")

footer()

# ================= PAGE 1 — COVER =================
t = doc.add_table(rows=1, cols=1); shade(t.rows[0].cells[0], BLACK); borders(t, BLACK, "18")
cell_text(t.rows[0].cells[0], "UNIVERSITY OF LAYYAH  ·  DEPARTMENT OF COMPUTER SCIENCE", 11, True, WHITE, WD_ALIGN_PARAGRAPH.CENTER)

t = doc.add_table(rows=1, cols=2); t.autofit=False
t.columns[0].width=Cm(4.2); t.columns[1].width=Cm(14.3)
c0,c1 = t.rows[0].cells; shade(c1, LBLUE)
p = c0.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
if os.path.exists(LOGO):
    p.add_run().add_picture(LOGO, width=Cm(3.4))
cell_text(c1, "CS-511  DATA STRUCTURES\nFinal Project Report", 17, True, BLACK, WD_ALIGN_PARAGRAPH.CENTER)
borders(t, BLACK, "12")

para("AllocateX", 46, True, BLACK, WD_ALIGN_PARAGRAPH.CENTER, after=0)
para("SMART RESOURCE ALLOCATION SYSTEM", 16, True, BLUE, WD_ALIGN_PARAGRAPH.CENTER, after=1)
para("Using Data Structures  ·  Exam Seating  +  Flood Relief Dispatch", 11.5, True, BLACK, WD_ALIGN_PARAGRAPH.CENTER, after=7)

# stat chips 3x2
stats = [("83","source files"),("2","working modules"),("12","data structures"),
         ("25 / 25","tests passed"),("60","students allocated"),("0","seating clashes")]
t = doc.add_table(rows=2, cols=3); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
for i in range(3): t.columns[i].width=Cm(6.15)
for idx,(num,label) in enumerate(stats):
    cell = t.rows[idx//3].cells[idx%3]
    shade(cell, BLUE if idx%2==0 else BLACK)
    p = cell.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after=Pt(1); p.paragraph_format.space_before=Pt(3)
    r=p.add_run(num+"\n"); r.font.name="Arial"; r.font.size=Pt(19); r.bold=True; r.font.color.rgb=RGBColor.from_string(WHITE)
    r=p.add_run(label.upper()); r.font.name="Arial"; r.font.size=Pt(8.5); r.bold=True; r.font.color.rgb=RGBColor.from_string(WHITE)
borders(t, BLACK, "14")
sp=doc.add_paragraph(); sp.paragraph_format.space_after=Pt(3)

table(["Student", "Muhammad Fouz Khan"], [
    ["Roll Number", "BSAIM-A-25-48"],
    ["Program", "BS Artificial Intelligence — Semester 3, Section A"],
    ["Course / Instructor", "CS-511 Data Structures  ·  Muhammad Arshad"],
    ["Date", "28 December 2026"],
], widths=[5.2,13.3], size=10.5)

heading("★", "Abstract")
rich([("AllocateX is a full-stack system that solves two real allocation problems with one data-structure engine. ",
       False, BLACK),
      ("Module 1", True, BLUE),
      (" generates clash-free exam seating plans, finds any student's seat by roll number, allocates invigilator duties and runs exam-day check-in. ",
       False, BLACK),
      ("Module 2", True, BLUE),
      (" dispatches flood-relief aid in Layyah: it tracks centre inventory, ranks villages by urgency, finds the shortest road route and plans the cheapest connecting network. The frontend, FastAPI backend and SQLite database are separate layers; every data structure is hand-written in the backend and does real work — nothing is decorative. The system ships with role-based login, 25 REST endpoints, CSV/print reports and 25 passing automated tests.",
       False, BLACK)], size=10.3, after=5)
rich([("Keywords:  ", True, BLUE),
      ("hash map · priority queue · graph · Dijkstra · Kruskal MST · trie · BST · full-stack · FastAPI · SQLite", False, BLACK)], size=9.5, after=7)
table(["MODULE 1 — EXAM SEATING", "MODULE 2 — FLOOD RELIEF"], [
    ["Clash-free seating · Find-My-Seat · invigilator duties · check-in queue · print plan",
     "Inventory · urgency ranking · Dijkstra route · Kruskal network · priority dispatch"],
], widths=[9.25,9.25], size=10)
para("CONTENTS   1 Problem & Objectives   ·   2 Features   ·   3 Architecture   ·   4 Users, Database & API   ·   5 Data Structures   ·   6 Testing   ·   7 Security & Future   ·   8 Conclusion",
     9, True, BLUE, WD_ALIGN_PARAGRAPH.CENTER, after=0)
doc.add_page_break()

# ================= PAGE 2 — PROBLEM + FEATURES =================
heading("1", "Problem Statement & Objectives")
rich([("Exam offices still make seating plans by hand: same-section students end up side by side, invigilator duties are uneven, and finding one student's seat wastes exam-morning time. In a flood, relief teams face the same shape of problem — limited stock, many villages, and no clear answer to ", False, BLACK),
      ("who gets aid first and by which road?", True, BLACK),
      (" AllocateX treats both as allocation problems and solves them with the data structures taught in CS-511.", False, BLACK)], size=10.3, after=6)

table(["#", "Objective", "How it is achieved"], [
    ["1","Clash-free seating","Graph adjacency check on every seat's neighbours"],
    ["2","Instant seat lookup","Hash Map on roll number — O(1) average"],
    ["3","Fair invigilator duties","Priority Queue: fewer past duties first"],
    ["4","Orderly exam entry","FIFO Queue check-in, front student first"],
    ["5","Urgent villages first","Priority Queue ranked by urgency score"],
    ["6","Shortest relief route","Dijkstra on the road graph"],
    ["7","Cheapest road network","Kruskal MST with Union-Find"],
    ["8","Real, persistent system","Login, roles, database, reports, tests"],
], widths=[1.1,6.2,11.2], size=9.5)

heading("2", "Features — Two Modules, One Engine")
table(["Module", "Main features"], [
    ["Exam Seating","Generate plan in one click (reproducible seed) · visual seat grid per room with board/front · clash & unallocated counts reported honestly · Find-My-Seat with hash bucket + neighbours · students/rooms CRUD with live search, sort, pagination · chief + assistant duty table · check-in queue · print plan for notice board"],
    ["Flood Relief","5 Layyah centres with inventory bars (food, water, medicine, tents) · villages with urgency 1–10 and needs · shortest-route finder · MST network with total km · priority dispatch plan · one-click dispatch deducts inventory and blocks double-dispatch · low-stock alerts · dispatch history"],
    ["Platform","Dashboard with 8 live stat cards + charts · role-based login (admin / operator / viewer) · activity feed · CSV exports · printable report · responsive neo white/black/blue UI · no external CDN — fully self-contained"],
], widths=[3.6,14.9], size=9.6)

image(SEAT, 18.4)
caption("Figure 1 — Seat grid pattern: sections A / B / C are interleaved so neighbours never share a section.")
table(["Who uses it", "Their daily win"], [
    ["Exam office / teachers","One-click plan, fair duties, printed notice-board sheet"],
    ["Students","Roll number typed once — room, seat and neighbours instantly"],
    ["Relief coordinators","Urgent villages first, shortest road, stock never over-promised"],
], widths=[5.4,13.1], size=9.6)
doc.add_page_break()

# ================= PAGE 3 — ARCHITECTURE =================
heading("3", "System Architecture")
image(ARCH, 18.3)
caption("Figure 2 — Request flow: browser → REST API → services with hand-written data structures → SQLite.")
table(["Layer", "Technology", "Responsibility"], [
    ["Frontend","HTML · CSS · JavaScript (14 files)","Dashboard, seat grids, forms, charts, print layout"],
    ["API","FastAPI routers (12 files)","25 REST endpoints, validation, Bearer-token auth"],
    ["Services","Python service layer (5 files)","Seating engine, relief engine, reports, activity log"],
    ["Data Structures","Hand-written modules (11 files)","Hash map, heap, graph, trie, BST, stack, queue…"],
    ["Database","SQLite (12 tables)","Users, students, rooms, plans, centres, dispatches"],
], widths=[3.4,6.4,8.7], size=9.5)

heading("4", "Users, Database & API")
table(["Role", "Can do", "Cannot do"], [
    ["Admin","Everything: CRUD, generate, dispatch, reports","—"],
    ["Operator","Daily operations: add data, generate, dispatch","Manage user accounts"],
    ["Viewer","View dashboard, plans, history","Any write action (buttons hidden)"],
], widths=[3.2,8.3,7.0], size=9.5)
rich([("Database tables:  ", True, BLUE),
      ("users · sessions · students · rooms · seating_plans · seat_allocations · invigilators · duties · relief_centres · villages · road_edges · dispatches · activity_log.  ", False, BLACK),
      ("API groups:  ", True, BLUE),
      ("/api/auth · /api/dashboard · /api/students · /api/rooms · /api/seating · /api/invigilators · /api/relief · /api/dispatch · /api/search · /api/reports — JSON in/out, server-side validation on every write.", False, BLACK)], size=9.8, after=6)
image(FLOW, 18.3)
caption("Figure 3 — User workflow from login to printed report.")
table(["Project structure (83 files)", "Contents"], [
    ["backend/  (61 files)","models · schemas · routers · services · datastructures · tests"],
    ["frontend/  (14 files)","index.html · 4 CSS files · 9 JavaScript files"],
    ["docs/ + root","report · viva script · features · README · Docker · requirements"],
], widths=[6.2,12.3], size=9.6)
doc.add_page_break()

# ================= PAGE 4 — DATA STRUCTURES =================
heading("5", "Data Structures — Where Each One Works")
table(["Structure", "Used for in AllocateX", "Complexity"], [
    ["Hash Map","Roll-number → seat lookup, hash bucket shown live","O(1) avg"],
    ["Queue (FIFO)","Exam-day check-in; dispatch job order","O(1) enq/deq"],
    ["Priority Queue","Invigilator duties; urgent villages first; Dijkstra heap","O(log n)"],
    ["Graph","Seat adjacency (clash check); road network","O(V + E)"],
    ["Dijkstra","Shortest relief route centre → village","O(E log V)"],
    ["Kruskal MST","Cheapest network connecting all centres/villages","O(E log E)"],
    ["Union-Find","Cycle detection inside Kruskal","≈ O(α(n))"],
    ["Trie","Prefix search on student name / roll","O(L) per query"],
    ["BST","Invigilator leaderboard kept sorted","O(log n) avg"],
    ["Stack","Recent-activity feed, latest action on top","O(1) push/pop"],
    ["Sorting","Students by roll/name/section; report ordering","O(n log n)"],
    ["2D Grid","Room seat layout rows × columns","O(1) seat access"],
], widths=[3.8,10.2,4.5], size=9.6)
rich([("Why these choices?  ", True, BLUE),
      ("Each structure matches the shape of its problem: a hash map because seat lookup must be instant on exam morning; a heap because “most urgent first” is exactly a priority queue; a graph because both seat neighbours and roads are connections; Dijkstra/MST because relief planning is a shortest-path and minimum-network question. No structure was added for decoration — removing any one breaks a visible feature.", False, BLACK)], size=10, after=6)
image(RELIEF, 18.4)
caption("Figure 4 — Relief road graph: blue edges are the Dijkstra shortest routes used for dispatch.")
table(["Algorithm spotlight", "In one line"], [
    ["Seating generator","Shuffle with fixed seed → place → graph-check neighbours → swap on clash"],
    ["Priority dispatch","Heap pops highest urgency first — never first-come-first-served"],
    ["Route + network","Dijkstra answers one trip; Kruskal answers the whole network"],
], widths=[5.4,13.1], size=9.6)
doc.add_page_break()

# ================= PAGE 5 — TESTING + CONCLUSION =================
heading("6", "Testing & Results")
table(["Test area", "Result"], [
    ["Automated test suite","25 tests run — 25 passed (data structures, API, seating, relief)"],
    ["Seating generation","60 students allocated · 0 unallocated · 0 same-section clashes"],
    ["Seat lookup","Roll BSAIM-A-25-48 found with room, seat, neighbours, hash bucket"],
    ["Dijkstra route","Layyah City → Basti Ahmad Wala verified at 9 km"],
    ["MST network","Edges + total network length returned for all centres/villages"],
    ["Dispatch safety","Inventory deducted once; double-dispatch blocked; history saved"],
    ["Auth & roles","Login works; viewer is read-only; passwords stored hashed (PBKDF2)"],
    ["Frontend","All 9 JS files syntax-checked; pages, CSS, JS served with HTTP 200"],
], widths=[5.4,13.1], size=9.6)

heading("7", "Security, Limitations & Future Work")
table(["Security & reliability", "Limitation → future work"], [
    ["Hashed passwords, never plain text","Check-in queue resets on restart → persist queue in DB"],
    ["Role-based access; viewer read-only","New centre/village needs road edges → add edge editor UI"],
    ["Server-side validation on every write","Demo seed data → CSV import of real class lists"],
    ["XSS-escaped output; no secrets in frontend","Single-server SQLite → PostgreSQL for multi-campus use"],
    ["Activity log for every important action","No SMS alerts → notify villages when aid is dispatched"],
], widths=[9.25,9.25], size=9.5)

heading("8", "Conclusion")
rich([("AllocateX proves that course data structures solve real problems: the same heap that assigns a fair invigilator duty also sends aid to the most urgent village first, and the same graph that keeps classmates apart in an exam hall also finds the shortest relief road. It is a complete full-stack product — frontend, backend, database, login, reports and tests — built around twelve hand-written data structures, each earning its place.", False, BLACK)], size=10.3, after=6)

t = doc.add_table(rows=1, cols=1); shade(t.rows[0].cells[0], BLACK); borders(t, BLACK, "14")
cell_text(t.rows[0].cells[0], "RUN IT:   pip install -r requirements.txt   →   uvicorn backend.main:app --port 8000   →   http://localhost:8000        ·        Docker: docker compose up --build",
          9.5, True, WHITE, WD_ALIGN_PARAGRAPH.CENTER)
table(["Viva demo sequence (2 minutes)", "What sir sees"], [
    ["1. Dashboard → Generate Seating","60 allocated, 0 clashes, colour seat grids"],
    ["2. Search BSAIM-A-25-48","Hash bucket, room, seat, neighbours"],
    ["3. Allocate Duties → Check-in","Priority Queue fairness, FIFO entry"],
    ["4. Relief: route → MST → dispatch","Dijkstra 9 km, network km, stock deducted"],
], widths=[8.6,9.9], size=9.6)
para("References: Cormen et al., Introduction to Algorithms (CLRS) · FastAPI documentation · SQLite documentation · CS-511 course notes (Muhammad Arshad).",
     8.8, False, "555555", WD_ALIGN_PARAGRAPH.CENTER, after=0, italic=True)

os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, "AllocateX-Project-Report.docx")
doc.save(path)
print("saved", path)
