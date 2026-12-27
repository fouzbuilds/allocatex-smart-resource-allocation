#!/usr/bin/env python3
"""AllocateX professional academic 5-page report: navy/white/slate/gold."""
import os
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = os.path.expanduser("~/workspace/your_files")
IMG = "/tmp/allocatex-prof-img"
os.makedirs(IMG, exist_ok=True)
LOGO = os.path.expanduser("~/workspace/your_files/university-of-layyah-logo-real.png")

NAVY = "012B60"; SLATE = "5B6B7C"; LGRAY = "EEF2F6"; GOLD = "C5A253"
WHITE = "FFFFFF"; INK = "1F2A36"; MGRAY = "D7DEE6"; PALE = "F7F9FB"
FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def F(sz, bold=False): return ImageFont.truetype(FD if bold else FR, sz)
def C(h): return "#" + h

# ---------- diagrams (muted navy/gray) ----------
def arch_diagram():
    W,H = 1700,430
    im = Image.new("RGB",(W,H),"white"); d = ImageDraw.Draw(im)
    boxes = [
        ("Frontend","HTML · CSS · JS\nDashboard · Seating"),
        ("REST API","JSON over HTTP\nDirect access"),
        ("Backend","FastAPI (Python)\nEngines + Structures"),
        ("Database","SQLite\n12 relational tables"),
    ]
    bw,bh,gap,y = 360,240,70,70
    x = (W-(4*bw+3*gap))//2
    for i,(t,s) in enumerate(boxes):
        fill = C(NAVY) if i==2 else C(LGRAY)
        d.rounded_rectangle([x,y,x+bw,y+bh],radius=18,fill=fill,outline=C(NAVY),width=3)
        tc = "white" if i==2 else C(NAVY)
        d.text((x+bw/2,y+52),t,font=F(36,True),fill=tc,anchor="mm")
        d.line([x+50,y+95,x+bw-50,y+95],fill=C(GOLD),width=4)
        for j,line in enumerate(s.split("\n")):
            d.text((x+bw/2,y+140+j*44),line,font=F(27),fill=tc if i==2 else C(SLATE),anchor="mm")
        if i<3:
            ax=x+bw+12; ay=y+bh//2
            d.line([ax,ay,ax+gap-24,ay],fill=C(SLATE),width=5)
            d.polygon([(ax+gap-24,ay),(ax+gap-48,ay-13),(ax+gap-48,ay+13)],fill=C(SLATE))
        x += bw+gap
    d.text((W/2,H-42),"Figure 1 — Three-layer system architecture",font=F(30),fill=C(SLATE),anchor="mm")
    p=os.path.join(IMG,"arch.png"); im.save(p,dpi=(220,220)); return p

def seating_diagram():
    W,H=1700,520
    im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
    d.text((60,38),"Lec Room 6/7 — seating grid (extract)",font=F(36,True),fill=C(NAVY))
    d.text((60,88),"Adjacent seats hold different sections; clash check covers four neighbours.",font=F(29),fill=C(SLATE))
    secs=[["A","B","C","A","B","C"],["C","A","B","C","A","B"],["B","C","A","B","C","A"]]
    fills={"A":C(LGRAY),"B":"#E3EAF2","C":"#F3EFE6"}
    cw,ch,gx,gy=240,96,18,16; x0,y0=90,150; seat=1
    for r,row in enumerate(secs):
        for c,s in enumerate(row):
            x=x0+c*(cw+gx); y=y0+r*(ch+gy)
            d.rounded_rectangle([x,y,x+cw,y+ch],radius=12,fill=fills[s],outline=C(MGRAY),width=3)
            d.text((x+22,y+ch/2),f"S{seat}",font=F(30,True),fill=C(NAVY),anchor="lm")
            d.text((x+cw-24,y+ch/2),f"Sec {s}",font=F(29),fill=C(SLATE),anchor="rm")
            seat+=1
    d.text((W/2,H-34),"Figure 2 — Clash-aware seating arrangement",font=F(30),fill=C(SLATE),anchor="mm")
    p=os.path.join(IMG,"seating.png"); im.save(p,dpi=(220,220)); return p

def route_diagram():
    W,H=1700,600
    im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
    nodes={"Layyah City\n(centre)":(280,270),"Kot Sultan\n(centre)":(660,135),
           "Basti Ahmad\nWala":(1040,290),"Chaubara\n(centre)":(660,425),
           "Village B":(1380,145),"Village C":(1380,415)}
    edges=[("Layyah City\n(centre)","Kot Sultan\n(centre)","6 km",False),
           ("Kot Sultan\n(centre)","Basti Ahmad\nWala","3 km",True),
           ("Layyah City\n(centre)","Chaubara\n(centre)","8 km",False),
           ("Chaubara\n(centre)","Basti Ahmad\nWala","7 km",False),
           ("Basti Ahmad\nWala","Village B","4 km",False),
           ("Basti Ahmad\nWala","Village C","5 km",False),
           ("Layyah City\n(centre)","Basti Ahmad\nWala","12 km",False)]
    for a,b,lab,hot in edges:
        x1,y1=nodes[a]; x2,y2=nodes[b]
        d.line([x1,y1,x2,y2],fill=C(NAVY) if hot else C(MGRAY),width=7 if hot else 4)
        d.text(((x1+x2)/2,(y1+y2)/2-26),lab,font=F(28,hot),fill=C(NAVY) if hot else C(SLATE),anchor="mm")
    # highlight first leg of shortest path too
    x1,y1=nodes["Layyah City\n(centre)"]; x2,y2=nodes["Kot Sultan\n(centre)"]
    d.line([x1,y1,x2,y2],fill=C(NAVY),width=7)
    d.text(((x1+x2)/2,(y1+y2)/2-30),"6 km",font=F(28,True),fill=C(NAVY),anchor="mm")
    for name,(x,y) in nodes.items():
        centre="centre" in name
        d.ellipse([x-58,y-58,x+58,y+58],fill=C(NAVY) if centre else "white",outline=C(NAVY),width=4)
        d.text((x,y+92),name,font=F(29,centre),fill=C(NAVY),anchor="mm",align="center")
    d.text((W/2,H-30),"Figure 3 — Road graph; navy path is Dijkstra shortest route (9 km)",font=F(30),fill=C(SLATE),anchor="mm")
    p=os.path.join(IMG,"route.png"); im.save(p,dpi=(220,220)); return p

ARCH=arch_diagram(); SEAT=seating_diagram(); ROUTE=route_diagram()

# ---------- docx helpers ----------
doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21.0); sec.page_height=Cm(29.7)
sec.top_margin=Cm(1.6); sec.bottom_margin=Cm(1.5); sec.left_margin=Cm(1.9); sec.right_margin=Cm(1.9)
sec.header_distance=Cm(0.9); sec.footer_distance=Cm(0.9)

st=doc.styles['Normal']; st.font.name='Liberation Serif'; st.font.size=Pt(10.5)
st.font.color.rgb=RGBColor.from_string(INK)
st.paragraph_format.space_after=Pt(5); st.paragraph_format.line_spacing=1.12
st.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY

def shade(cell,color):
    tcPr=cell._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd')
    sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),color); tcPr.append(sh)
def cell_borders(cell,color=MGRAY,sz="4"):
    tcPr=cell._tc.get_or_add_tcPr(); borders=OxmlElement('w:tcBorders')
    for edge in ('top','left','bottom','right'):
        e=OxmlElement(f'w:{edge}'); e.set(qn('w:val'),'single')
        e.set(qn('w:sz'),sz); e.set(qn('w:color'),color); borders.append(e)
    tcPr.append(borders)
def set_cell(cell,text,bold=False,color=INK,size=9.5,align=None,italic=False):
    cell.text=""; p=cell.paragraphs[0]
    p.paragraph_format.space_after=Pt(1); p.paragraph_format.space_before=Pt(1)
    p.paragraph_format.line_spacing=1.05
    if align is not None: p.alignment=align
    r=p.add_run(text); r.bold=bold; r.italic=italic; r.font.size=Pt(size)
    r.font.name='Liberation Sans'; r.font.color.rgb=RGBColor.from_string(color)
    cell_borders(cell)
    return p
def para(text="",size=10.5,bold=False,italic=False,color=INK,align=None,after=5,before=0,font='Liberation Serif'):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(after)
    p.paragraph_format.space_before=Pt(before)
    if align is not None: p.alignment=align
    if text:
        r=p.add_run(text); r.bold=bold; r.italic=italic; r.font.size=Pt(size)
        r.font.name=font; r.font.color.rgb=RGBColor.from_string(color)
    return p
def rich(parts,size=10.5,after=5,align=None,before=0):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(after)
    p.paragraph_format.space_before=Pt(before)
    if align is not None: p.alignment=align
    for text,bold,italic in parts:
        r=p.add_run(text); r.bold=bold; r.italic=italic; r.font.size=Pt(size)
        r.font.name='Liberation Serif'; r.font.color.rgb=RGBColor.from_string(INK)
    return p
def rule(color=GOLD,sz="12",after=8,before=2):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(after); p.paragraph_format.space_before=Pt(before)
    pPr=p._p.get_or_add_pPr(); pbdr=OxmlElement('w:pBdr'); bot=OxmlElement('w:bottom')
    bot.set(qn('w:val'),'single'); bot.set(qn('w:sz'),sz); bot.set(qn('w:color'),color)
    bot.set(qn('w:space'),'1'); pbdr.append(bot); pPr.append(pbdr)
    return p
def heading(num,title):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(10); p.paragraph_format.space_after=Pt(2)
    p.paragraph_format.keep_with_next=True
    r=p.add_run(f"{num}   {title}"); r.bold=True; r.font.size=Pt(13)
    r.font.name='Liberation Sans'; r.font.color.rgb=RGBColor.from_string(NAVY)
    rule(color=MGRAY,sz="6",after=6,before=0)
def subhead(text):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(7); p.paragraph_format.space_after=Pt(3)
    p.paragraph_format.keep_with_next=True
    r=p.add_run(text); r.bold=True; r.font.size=Pt(11)
    r.font.name='Liberation Sans'; r.font.color.rgb=RGBColor.from_string(NAVY)
def bullet(text,bold_prefix=None,size=10.5):
    p=doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after=Pt(2); p.paragraph_format.left_indent=Cm(0.7)
    p.paragraph_format.line_spacing=1.1
    if bold_prefix:
        r=p.add_run(bold_prefix); r.bold=True; r.font.size=Pt(size); r.font.name='Liberation Serif'
    r=p.add_run(text); r.font.size=Pt(size); r.font.name='Liberation Serif'
    return p
def table(headers,rows,widths=None,header=True,size=9.5,aligns=None):
    t=doc.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    if widths:
        for i,w in enumerate(widths): t.columns[i].width=Cm(w)
    if header:
        for i,h in enumerate(headers):
            shade(t.rows[0].cells[i],NAVY)
            set_cell(t.rows[0].cells[i],h,bold=True,color=WHITE,size=size)
    else:
        for i,h in enumerate(headers): set_cell(t.rows[0].cells[i],h,size=size)
    for ri,row in enumerate(rows):
        cells=t.add_row().cells
        for i,val in enumerate(row):
            if ri%2==1: shade(cells[i],LGRAY)
            bold = (i==0)
            set_cell(cells[i],val,bold=bold,size=size,
                     align=aligns[i] if aligns else None)
    doc.add_paragraph().paragraph_format.space_after=Pt(2)
    return t
def caption(text):
    para(text,size=9,italic=True,color=SLATE,align=WD_ALIGN_PARAGRAPH.CENTER,after=6,font='Liberation Sans')
def footer_setup():
    f=sec.footer; p=f.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run("AllocateX  ·  Muhammad Fouz Khan (BSAIM-A-25-48)  ·  CS-511 Data Structures  ·  Page ")
    r.font.size=Pt(8); r.font.name='Liberation Sans'; r.font.color.rgb=RGBColor.from_string(SLATE)
    fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE')
    p._p.append(fld)
    r=p.add_run(" of 5"); r.font.size=Pt(8); r.font.name='Liberation Sans'
    r.font.color.rgb=RGBColor.from_string(SLATE)
footer_setup()
def page_break():
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(0); p.paragraph_format.space_after=Pt(0)
    r=p.add_run(); r.font.size=Pt(1); r.add_break(WD_BREAK.PAGE)

# ================= PAGE 1 — COVER =================
if os.path.exists(LOGO):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after=Pt(4)
    p.add_run().add_picture(LOGO,width=Cm(3.4))
para("UNIVERSITY OF LAYYAH",size=17,bold=True,color=NAVY,align=WD_ALIGN_PARAGRAPH.CENTER,after=1,font='Liberation Sans')
para("Department of Computer Science",size=12,color=SLATE,align=WD_ALIGN_PARAGRAPH.CENTER,after=4,font='Liberation Sans')
rule(after=14)
para("AllocateX",size=34,bold=True,color=NAVY,align=WD_ALIGN_PARAGRAPH.CENTER,after=2,font='Liberation Sans')
para("Smart Resource Allocation System Using Data Structures",size=15,bold=True,color=INK,align=WD_ALIGN_PARAGRAPH.CENTER,after=3,font='Liberation Sans')
para("Semester Project Report",size=12,italic=True,color=SLATE,align=WD_ALIGN_PARAGRAPH.CENTER,after=12,font='Liberation Sans')

details=[("Student","Muhammad Fouz Khan"),("Roll Number","BSAIM-A-25-48"),
("Program","BS Artificial Intelligence — Semester 3, Section A"),
("Course","CS-511 Data Structures"),("Instructor","Muhammad Arshad"),
("Department","Department of Computer Science, University of Layyah"),
("Date","28 December 2026")]
t=doc.add_table(rows=0,cols=2); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
t.columns[0].width=Cm(4.2); t.columns[1].width=Cm(12.6)
for i,(k,v) in enumerate(details):
    c=t.add_row().cells
    shade(c[0],LGRAY); set_cell(c[0],k,bold=True,color=NAVY,size=10)
    set_cell(c[1],v,size=10)
para("",after=6)

subhead("Abstract")
para("AllocateX is a full-stack resource allocation system that applies the core data structures of CS-511 to two "
"real problems, with a third learning module. Its Exam Seating & Invigilation module generates a clash-aware seating plan, finds a student's "
"seat by roll number through a hash map, allocates invigilation duties, and manages exam-day check-in in FIFO "
"order. Its Flood Relief Dispatch module tracks Layyah relief centres, inventory and affected villages; ranks "
"urgent villages with a priority queue; finds the shortest delivery route with Dijkstra's algorithm; and computes "
"the cheapest connecting road network with Kruskal's Minimum Spanning Tree algorithm. Built with a FastAPI and "
"SQLite backend and a separate frontend, the system opens directly to a live dashboard with no login, and includes reports, CSV "
"exports and printable plans. A simple DS Visualizer animates the main CS-511 topics and saves practice sessions. Every major structure performs a genuine task, so the project is both a useful "
"system and a practical demonstration of why data structures matter.",after=5)
rich([("Keywords: ",True,False),("hash map, queue, priority queue, graph, Dijkstra, Kruskal MST, trie, exam seating, flood relief.",False,True)],size=10,after=8)

subhead("Key Facts")
table(["Measure","Value","Measure","Value"],
[["Source files","89","Modules","3"],
 ["Data structures","12","Automated tests","34 / 34 passed"],
 ["Students seated","60","Same-section clashes","0"]],
widths=[4.2,4.2,4.2,4.2],size=9.5)
page_break()

# ================= PAGE 2 =================
heading("1","Introduction and Problem Statement")
para("Resource allocation is a recurring problem in institutions and in disaster management. Every semester an "
"examination office must seat hundreds of students in a few rooms, fairly and without letting classmates sit "
"together. Every monsoon, relief coordinators in districts such as Layyah must decide which flood-affected "
"village receives food, tents and medicine first, from which centre, and by which road. Both problems are "
"algorithmic underneath: they need fast lookup, fair ordering, priority handling and shortest paths.")
para("Manual seating plans are slow to prepare and easy to get wrong; same-section students end up adjacent, seat "
"lookup in a printed list is linear, duties are assigned informally, and entry has no orderly queue. In flood "
"relief, villages may be served by request order instead of need, stock levels are unclear, vehicles take longer "
"routes than necessary, and dispatch records are incomplete. The common root is missing structure: no index for "
"fast lookup, no priority ordering, no graph model of the roads, and no persistent record. AllocateX addresses "
"each gap with a specific data structure.")
heading("2","Objectives")
for b in ["Generate a reproducible seating plan that minimises same-section neighbours and reports clashes honestly.",
"Answer seat lookup by roll number in O(1) average time using a hash map.",
"Allocate chief and assistant invigilators automatically and manage check-in fairly in FIFO order.",
"Track relief centres, inventory, affected villages and urgency in one system.",
"Dispatch aid by urgency and shortest route, recording every inventory change.",
"Demonstrate each CS-511 structure inside a working feature, with its complexity stated."]:
    bullet(b)
heading("3","System Modules and Features")
subhead("3.1  Module 1 — Exam Seating & Invigilation Allocation")
for bp,tx in [("Seating generation: ","seeded shuffle and greedy placement into room grids; allocated, unallocated and clash counts are shown."),
("Seat grids and print: ","rows × columns grid per room, colour-coded by section, with a clean printable plan."),
("Find My Seat: ","roll-number search returns room, seat, row/column, hash bucket and neighbours."),
("Management: ","students, rooms and invigilators can be added, edited, deleted, searched, sorted and paginated."),
("Duties and check-in: ","each room receives a chief and an assistant; waiting students are checked in strictly FIFO.")]:
    bullet(tx,bold_prefix=bp)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(1)
p.add_run().add_picture(SEAT,width=Cm(9.4))
subhead("3.2  Module 2 — Flood Relief Resource Dispatch (Layyah)")
for bp,tx in [("Centres and inventory: ","food kits, tents, medicine and water are tracked, with low-stock alerts."),
("Villages: ","population, affected families, urgency and primary need are recorded."),
("Priority dispatch: ","a binary-heap priority queue places the most urgent village first."),
("Routes and network: ","Dijkstra finds the shortest delivery route; Kruskal MST finds the cheapest road network."),
("Dispatch record: ","one-click dispatch deducts inventory, updates village status and saves history.")]:
    bullet(tx,bold_prefix=bp)
subhead("3.3  Module 3 — DS Visualizer (simple)")
para("One card per main topic: Stack; one Queue module (Simple/Circular/Priority tabs); Stack & Queue Implementation; Tree & Types; Binary Tree Traversal; Graph BFS/DFS; MST; Hashing; Infix/Prefix/Postfix; BST; Dijkstra. Simple input, 2–4 buttons, animated stage, status line and one-line complexity; practice sessions save per user via the visualizer API.",after=0)
page_break()

# ================= PAGE 3 =================
heading("4","System Architecture")
para("AllocateX follows a three-layer architecture. The browser frontend communicates with a FastAPI backend over a "
"JSON REST API; the backend services apply the data-structure engines and persist every record in SQLite, so data "
"survives restarts. The whole system runs from one command and needs no external service.")
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(4)
p.add_run().add_picture(ARCH,width=Cm(14.2))
table(["Layer","Technology","Responsibility"],
[["Frontend","HTML, CSS, JavaScript (15 files)","Dashboard, seating, relief, DS Visualizer, charts, print layout"],
 ["Backend","FastAPI, Python (62 files)","CRUD, seating/dispatch engines, visualizer API, reports"],
 ["Data structures","Hand-written Python modules","Hash map, queues, graph, Dijkstra, MST, trie, BST, stack"],
 ["Database","SQLite","Students, rooms, duties, centres, villages, roads, dispatches"]],
widths=[3.4,5.2,8.2],size=9.5)
subhead("4.1  Direct dashboard access")
table(["Area","Access","Typical user"],
[["Dashboard","Opens directly, no login screen","Student / examiner"],
 ["Modules","Seating, relief and visualizer from sidebar","Office staff"],
 ["Reports","CSV export and print views","Teacher / observer"]],
widths=[3.4,7.4,6.0],size=9.5)
para("There is no username or password step: opening the project loads the dashboard immediately, which keeps the "
"viva demo simple. Inputs are validated on the server and database access uses parameterised queries.",after=4)
subhead("4.2  Database and API summary")
para("The database holds twelve tables: students, rooms, invigilators, seating plans, seating assignments, duties, relief "
"centres, villages, roads, dispatches, activity and visualizer sessions. A seating row links one student to one room seat; a duty links "
"one room to two invigilators; a dispatch links one village to one centre; roads connect named locations as "
"weighted graph edges. The REST API exposes grouped endpoints for dashboard, students, rooms, "
"seating, invigilators, check-in, relief centres, villages, dispatch, routes, MST, search, visualizer topics/complexity/sessions/progress and reports, including "
"CSV exports for the seating plan and dispatch history.",after=4)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(1)
p.add_run().add_picture(ROUTE,width=Cm(12.6))
page_break()

# ================= PAGE 4 =================
heading("5","Data Structures and Algorithms")
para("Each structure below is implemented in the backend and used by a real feature. The table states where it "
"works and the complexity that makes it suitable for that task.",after=6)
table(["Structure / Algorithm","Where used in AllocateX","Complexity"],
[["Hash Map","Roll number → seat lookup; hash bucket shown to the user","O(1) average search"],
 ["Queue (FIFO)","Exam-day check-in waiting line","O(1) enqueue / dequeue"],
 ["Priority Queue","Urgent villages and invigilator duty allocation","O(log n) insert / extract"],
 ["Graph","Road network and seat-neighbour relationships","O(V + E) space"],
 ["Dijkstra","Shortest relief route from centre to village","O((V + E) log V)"],
 ["Kruskal MST + Union-Find","Cheapest road network connecting all locations","O(E log E)"],
 ["Binary Search Tree","Ordered student records and leaderboard-style listing","O(log n) average"],
 ["Stack (LIFO)","Recent activity and undo-style action history","O(1) push / pop"],
 ["Trie","Student prefix search by name or roll number","O(k), k = prefix length"],
 ["Sorting","Students, villages and reports ordered by selected fields","O(n log n)"],
 ["Seeded Shuffle + Greedy","Reproducible seating avoiding same-section neighbours","O(students × seats)"],
 ["2D Array Grid","Room layout and four-neighbour clash checking","O(1) access / check"]],
widths=[4.6,8.0,4.2],size=9.5)
subhead("5.1  Why these choices")
for bp,tx in [("Hash map: ","seat lookup is an exact roll-number query, so average O(1) access is better than scanning a list."),
("Queue and priority queue: ","check-in needs fairness by arrival, while relief needs fairness by urgency; the two queues model those different rules."),
("Graph algorithms: ","roads have distances, so Dijkstra minimises kilometres rather than road hops; Kruskal with union-find builds the minimum network without cycles."),
("Trie: ","prefix search cost depends on the typed prefix, not on the number of students.")]:
    bullet(tx,bold_prefix=bp)
subhead("5.2  Worked example")
para("With the seeded data, generating the seating plan allocates all 60 students across three rooms with zero "
"same-section neighbour clashes, and searching roll number BSAIM-A-25-48 returns its room, seat and neighbours "
"immediately. In the relief module, the shortest route from Layyah City to Basti Ahmad Wala is 9 km via Kot "
"Sultan, shorter than the direct 12 km road — exactly the decision Dijkstra's algorithm is designed to make.",after=2)
page_break()

# ================= PAGE 5 =================
heading("6","Testing and Results")
para("The system was tested with automated backend tests and live end-to-end checks against the running server. "
"All 34 automated tests passed, and the key user journeys below were verified with the seeded data.",after=6)
table(["Test","Expected result","Result"],
[["Open project root","Dashboard loads directly, no login","Pass"],
 ["Generate seating plan","60 allocated, 0 unallocated, 0 clashes","Pass"],
 ["Search roll number BSAIM-A-25-48","Correct room, seat and neighbours","Pass"],
 ["Allocate invigilator duties","Chief and assistant for every room","Pass"],
 ["Check-in queue","Students served strictly in FIFO order","Pass"],
 ["Dijkstra route finder","Layyah City → Basti Ahmad Wala = 9 km","Pass"],
 ["Kruskal MST","All locations connected, minimum total","Pass"],
 ["Dispatch urgent village","Inventory deducted, history recorded","Pass"],
 ["DS Visualizer + CSV/print","Topics load, session saved, clean exports","Pass"]],
widths=[6.4,7.2,3.2],size=9.5,
aligns=[None,None,WD_ALIGN_PARAGRAPH.CENTER])
heading("7","Limitations and Future Work")
for b in ["Seating placement is greedy rather than optimal; with very tight capacity some clashes can remain, and they are reported rather than hidden.",
"The road graph uses fixed distances; live closures, weather and vehicle capacity are not yet modelled.",
"SQLite suits classroom and demo scale; a district-wide rollout would move to PostgreSQL with HTTPS.",
"Future work includes live map visualisation, SMS or WhatsApp seat notifications, QR check-in, and multi-vehicle dispatch planning."]:
    bullet(b)
heading("8","Conclusion")
para("AllocateX shows that data structures are not exam-only theory: a hash map ends the notice-board crowd, a queue "
"makes check-in fair, a priority queue makes relief humane, and Dijkstra with Kruskal turn a road network into "
"decisions. By building two allocation modules and a DS Visualizer on one full-stack platform, the project covers the CS-511 toolbox "
"inside a working, direct-access and printable system that an examination office or a Layyah relief coordinator "
"could genuinely use.",after=8)
rule(after=6)
para("Muhammad Fouz Khan  ·  BSAIM-A-25-48  ·  CS-511 Data Structures  ·  University of Layyah",
size=9.5,color=SLATE,align=WD_ALIGN_PARAGRAPH.CENTER,after=2,font='Liberation Sans')
para("Run command:  uvicorn backend.main:app --port 8000   ·   Open http://localhost:8000",
size=9.5,color=SLATE,align=WD_ALIGN_PARAGRAPH.CENTER,after=0,font='Liberation Sans')

docx_path=os.path.join(OUT,"AllocateX-Project-Report.docx")
doc.save(docx_path)
print("saved",docx_path)
