# -*- coding: utf-8 -*-
"""Build EDUCORE AI Major Project Report (.docx) matching JU sample format."""
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

FIG = r"C:\Users\Acer\Downloads\report_figs"
OUT = r"A:\Projects\EducoreAI\docs\EDUCORE_AI_Major_Project_Report.docx"

# ---------- helpers ----------
def set_cell_font(cell, text, bold=False, size=11, align=WD_ALIGN_PARAGRAPH.CENTER):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    r = p.add_run(text)
    r.font.name = "Times New Roman"; r.font.size = Pt(size); r.font.bold = bold
    return p

def new_doc():
    doc = Document()
    # page setup A4 + margins per spec
    for s in doc.sections:
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.top_margin = s.bottom_margin = Cm(2.54)
        s.left_margin = Cm(3.81); s.right_margin = Cm(2.54)
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"; st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = st.paragraph_format
    pf.line_spacing = 1.5; pf.space_after = Pt(6); pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for name, size, before in [("Heading 1", 16, 12), ("Heading 2", 14, 12), ("Heading 3", 12, 12)]:
        hs = doc.styles[name]
        hs.font.name = "Times New Roman"; hs.font.size = Pt(size); hs.font.bold = True
        hs.font.color.rgb = RGBColor(0, 0, 0)
        hs.paragraph_format.space_before = Pt(before)
        hs.paragraph_format.space_after = Pt(6)
        hs.paragraph_format.line_spacing = 1.5
        hs.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return doc

def P(doc, text, bold=False, italic=False, size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
      space_after=6, space_before=0):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    r.font.name = "Times New Roman"; r.font.size = Pt(size)
    r.font.bold = bold; r.font.italic = italic
    return p

def H(doc, text, level=1, page_break=False):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.page_break_before = page_break
    r = p.add_run(text)
    r.font.name = "Times New Roman"; r.font.bold = True
    r.font.size = Pt({1: 18, 2: 16, 3: 14, 4: 12}[level])
    r.font.color.rgb = RGBColor(0, 0, 0)
    return p

def caption(doc, text, kind="Figure"):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(10)
    r = p.add_run(text)
    r.font.name = "Garamond"; r.font.size = Pt(10); r.font.bold = True
    r.font.color.rgb = RGBColor(0, 0, 0)
    return p

def figure(doc, fname, cap, width=6.2):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.add_run().add_picture(os.path.join(FIG, fname), width=Inches(width))
    caption(doc, cap)

def add_table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for j, h in enumerate(headers):
        set_cell_font(t.rows[0].cells[j], h, bold=True, size=10)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            set_cell_font(t.rows[i+1].cells[j], str(v), size=10,
                          align=WD_ALIGN_PARAGRAPH.LEFT if j else WD_ALIGN_PARAGRAPH.CENTER)
    P(doc, "", space_after=2)
    return t

def field_para(doc, instr, placeholder="(update field)"):
    p = doc.add_paragraph()
    r = p.add_run()
    for tag, attrs, text in [
        ("w:fldChar", {"w:fldCharType": "begin"}, None),
        ("w:instrText", {"xml:space": "preserve"}, instr),
        ("w:fldChar", {"w:fldCharType": "separate"}, None),
        ("w:t", {}, placeholder),
        ("w:fldChar", {"w:fldCharType": "end"}, None),
    ]:
        el = OxmlElement(tag)
        for k, v in attrs.items(): el.set(qn(k), v)
        if text is not None:
            el.text = text
        r._r.append(el)
    return p

def page_number_footer(section, fmt=None, start=None):
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for tag, attrs, text in [
        ("w:fldChar", {"w:fldCharType": "begin"}, None),
        ("w:instrText", {"xml:space": "preserve"}, "PAGE"),
        ("w:fldChar", {"w:fldCharType": "separate"}, None),
        ("w:t", {}, "1"),
        ("w:fldChar", {"w:fldCharType": "end"}, None),
    ]:
        el = OxmlElement(tag)
        for k, v in attrs.items(): el.set(qn(k), v)
        if text is not None: el.text = text
        r._r.append(el)
    r.font.name = "Times New Roman"; r.font.size = Pt(11)
    # page number format / restart
    sectPr = section._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType"); sectPr.append(pg)
    if fmt: pg.set(qn("w:fmt"), fmt)
    if start is not None: pg.set(qn("w:start"), str(start))

# ================= BUILD =================
doc = new_doc()
sec1 = doc.sections[0]
page_number_footer(sec1, fmt="lowerRoman", start=1)

# ---------- COVER ----------
P(doc, "", space_after=120)
P(doc, "MAJOR PROJECT REPORT", bold=True, size=22, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
P(doc, "on", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
P(doc, "“EDUCORE AI”", bold=True, size=26, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
P(doc, "An Intelligent AI-Powered Educational Platform", italic=True, size=14,
  align=WD_ALIGN_PARAGRAPH.CENTER, space_after=40)
P(doc, "Submitted in partial fulfillment of the requirements for the award of the degree of",
  size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
P(doc, "Bachelor of Technology in Computer Science and Engineering",
  bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=40)
P(doc, "Submitted By:", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
for n, r in [("Vansh Pratap Singh", "25BCON2695"), ("Pawan Gupta", "25BCON0398"), ("Shreyansh Rathor", "25BCON2705")]:
    P(doc, f"{n}  ({r})", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
P(doc, "", space_after=20)
P(doc, "Department of Computer Science and Engineering", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
P(doc, "JECRC University, Jaipur", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
P(doc, "Session: 2025–26", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=60)
P(doc, "Guide:", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
P(doc, "Ms. Sreyanshi", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
P(doc, "Assistant Professor", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
P(doc, "Department of Computer Science and Engineering", align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

# ---------- DECLARATION ----------
H(doc, "DECLARATION", level=1)
P(doc, "We, the undersigned students of the Bachelor of Technology programme in Computer Science and "
       "Engineering at JECRC University, Jaipur, do hereby certify that the work embodied in this report "
       "entitled “EDUCORE AI — An Intelligent AI-Powered Educational Platform” is our own bonafide work "
       "carried out under the supervision of our project guide, and that the report has not been submitted "
       "to any other university or institution for the award of any degree or diploma.")
P(doc, "We further declare that the project work and the report have been completed by us during the "
       "academic session 2025–26, and that all sources of information have been duly acknowledged.")
P(doc, "", space_after=40)
P(doc, "Date: ____________________", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
P(doc, "Place: Jaipur", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=30)
tbl = doc.add_table(rows=3, cols=2); tbl.alignment = WD_ALIGN_PARAGRAPH.CENTER
for i, (n, r) in enumerate([("Vansh Pratap Singh", "25BCON2695"), ("Pawan Gupta", "25BCON0398"), ("Shreyansh Rathor", "25BCON2705")]):
    set_cell_font(tbl.rows[i].cells[0], "Signature of Student", size=11)
    set_cell_font(tbl.rows[i].cells[1], f"{n}  (Reg. No. {r})", size=11)
doc.add_page_break()

# ---------- CERTIFICATE ----------
H(doc, "CERTIFICATE", level=1)
P(doc, "This is to certify that the Major Project titled “EDUCORE AI — An Intelligent AI-Powered "
       "Educational Platform” has been successfully completed by:")
P(doc, "Vansh Pratap Singh (25BCON2695)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
P(doc, "Pawan Gupta (25BCON0398)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
P(doc, "Shreyansh Rathor (25BCON2705)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
P(doc, "under our supervision, in partial fulfillment of the requirements for the award of the degree "
       "of Bachelor of Technology in Computer Science and Engineering, JECRC University, Jaipur. The "
       "work presented in this report is found to be satisfactory and worthy of submission.")
P(doc, "", space_after=50)
for label, name, desig in [
    ("(Project Guide Signature)", "Ms. Sreyanshi", "Assistant Professor, Dept. of CSE"),
    ("(HOD Signature)", "", "Head, Department of CSE"),
    ("(Dean Signature)", "", "Dean, School of Engineering"),
]:
    P(doc, label, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2)
    P(doc, "Name: " + name, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2)
    P(doc, "Designation: " + desig, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=18)
doc.add_page_break()

# ---------- ACKNOWLEDGEMENT ----------
H(doc, "ACKNOWLEDGEMENT", level=1)
P(doc, "We take this opportunity to express our sincere gratitude to everyone who contributed to the "
       "successful completion of this major project. First and foremost, we are deeply thankful to our "
       "project guide, Ms. Sreyanshi, Assistant Professor, Department of Computer Science and "
       "Engineering, for her invaluable guidance, continuous support, patience and constructive feedback "
       "throughout the course of this work. Her expertise in software engineering and artificial "
       "intelligence helped us shape the project from a conceptual idea into a functional platform.")
P(doc, "We are grateful to the Head of the Department and the faculty members of the Department of "
       "Computer Science and Engineering for providing the academic environment, laboratory facilities "
       "and resources that made this project possible.")
P(doc, "We extend our heartfelt thanks to our classmates and friends who participated in usability "
       "testing, shared honest feedback and encouraged us during the development phase. We are also "
       "thankful to our families for their constant support, motivation and belief in our efforts.")
P(doc, "Finally, we acknowledge the open-source community and the providers of the APIs and platforms "
       "used in this project, whose documentation and services made the implementation feasible.")
doc.add_page_break()

# ---------- ABSTRACT ----------
H(doc, "ABSTRACT", level=1)
P(doc, "EDUCORE AI is an intelligent, AI-powered educational platform designed to help undergraduate "
       "students learn more effectively by unifying personalised tutoring, automated note generation, "
       "adaptive quizzes, document-grounded question answering, structured study planning and progress "
       "analytics in a single web application. The platform addresses the problems of scattered study "
       "resources, time-consuming manual planning and the lack of personalised feedback in conventional "
       "learning tools. It is built on a modern client-server architecture: a single-page web frontend "
       "served through Firebase Hosting communicates with a Java 17 REST backend that orchestrates "
       "large language model providers (Google Gemini and OpenAI), persistent storage backed by Neon "
       "PostgreSQL with a JSON fallback store, and optional integrations such as the YouTube Data API. "
       "Key features include an AI tutor, notes and summarisation tools, quiz and exam engines, a "
       "document library with retrieval-augmented Q&A, learning insights with mistake analysis and "
       "spaced-revision scheduling, a study planner, multi-user classrooms and an in-app lecture video "
       "finder. The project demonstrates that a feature-rich, zero-cost learning platform can be built "
       "with free-tier services, standard libraries and careful engineering.", italic=True)
P(doc, "Keywords: Artificial Intelligence, Large Language Models, Retrieval-Augmented Generation, "
       "Educational Technology, Personalised Learning, Java, REST API, Web Application", italic=True)
doc.add_page_break()

# ---------- TOC / LOF / LOT / LOA ----------
H(doc, "TABLE OF CONTENTS", level=1)
field_para(doc, 'TOC \\o "1-3" \\h \\z \\u', "Table of contents — open in Microsoft Word and press Ctrl+A then F9 (or right-click → Update Field) to generate page numbers.")
doc.add_page_break()

H(doc, "LIST OF FIGURES", level=1)
for f in [
    "Figure 1.1: Generic architecture of an AI-assisted learning platform.",
    "Figure 3.1: EDUCORE AI system architecture.",
    "Figure 3.2: Context-level data flow diagram.",
    "Figure 3.3: Entity-relationship diagram of core entities.",
    "Figure 3.4: Use case diagram — student actor.",
    "Figure 3.5: Sequence diagram — AI notes generation.",
    "Figure 3.6: Activity diagram — quiz generation and assessment flow.",
    "Figure 3.7: Document ingestion and retrieval-augmented Q&A pipeline.",
    "Figure 5.1–5.x: Application screenshots (see Appendix B).",
]:
    p = doc.add_paragraph(); p.paragraph_format.tab_stops.add_tab_stop(Cm(16), alignment=2)
    r = p.add_run(f); r.font.name = "Times New Roman"; r.font.size = Pt(11)
    r2 = p.add_run("\t"); r2.font.size = Pt(11)
    r3 = p.add_run("—"); r3.font.name = "Times New Roman"; r3.font.size = Pt(11)
doc.add_page_break()

H(doc, "LIST OF TABLES", level=1)
for f in [
    "Table 2.1: Comparative study of existing learning platforms.",
    "Table 2.2: Feasibility assessment summary.",
    "Table 4.1: Tools and technologies used.",
    "Table 4.2: System requirements.",
    "Table 4.3: Module description.",
    "Table 5.1: Test plan.",
    "Table 5.2: Functional test cases and results.",
]:
    p = doc.add_paragraph()
    r = p.add_run(f); r.font.name = "Times New Roman"; r.font.size = Pt(11)
doc.add_page_break()

H(doc, "LIST OF ABBREVIATIONS", level=1)
abbr = [
    ("AI", "Artificial Intelligence"), ("API", "Application Programming Interface"),
    ("CSE", "Computer Science and Engineering"), ("DFD", "Data Flow Diagram"),
    ("ER", "Entity-Relationship"), ("HTML", "HyperText Markup Language"),
    ("HTTP", "HyperText Transfer Protocol"), ("JWT", "JSON Web Token"),
    ("LLM", "Large Language Model"), ("MCQ", "Multiple Choice Question"),
    ("OTP", "One-Time Password"), ("RAG", "Retrieval-Augmented Generation"),
    ("REST", "Representational State Transfer"), ("SPA", "Single-Page Application"),
    ("SQL", "Structured Query Language"), ("UI", "User Interface"), ("URL", "Uniform Resource Locator"),
    ("UX", "User Experience"), ("JSON", "JavaScript Object Notation"),
]
for a, m in abbr:
    p = doc.add_paragraph(); p.paragraph_format.tab_stops.add_tab_stop(Cm(4))
    r = p.add_run(f"{a}\t{m}"); r.font.name = "Times New Roman"; r.font.size = Pt(11)

# ---------- new section for body (arabic page numbers) ----------
doc.add_section(WD_SECTION.NEW_PAGE)
sec2 = doc.sections[-1]
page_number_footer(sec2, fmt="decimal", start=1)

# ================= CHAPTER 1 =================
H(doc, "CHAPTER 1: INTRODUCTION", level=1, page_break=True)
H(doc, "1.1 Background of the Study", level=2)
P(doc, "The rapid advancement of large language models (LLMs) has transformed how students access and "
       "interact with educational content. General-purpose assistants such as ChatGPT, Gemini and Claude "
       "can explain concepts, write summaries and generate practice questions on demand. However, these "
       "tools are designed as conversational endpoints: they do not remember a student's history, do not "
       "track weaknesses across topics, do not schedule revision and do not provide structured study "
       "workflows. At the same time, learners face an overload of scattered resources — lecture PDFs, "
       "slide decks, video lectures, question banks and notes scattered across platforms — and spend "
       "considerable time converting raw material into revision-ready notes and plans.")
P(doc, "EDUCORE AI was conceived to bridge this gap. It is a unified educational platform that applies "
       "LLMs and retrieval-augmented generation not as a chat wrapper, but as the intelligence layer of a "
       "complete learning system: content generation, assessment, mistake analysis, spaced revision, "
       "progress analytics and collaboration, all under one account. The platform targets undergraduate "
       "students who want a personal learning operating system rather than another chatbot.")
figure(doc, "fig_arch.png", "Figure 1.1: Generic layered architecture of an AI-assisted learning platform "
       "(client tier, service tier, intelligence tier, data tier).")

H(doc, "1.2 Problem Statement", level=2)
P(doc, "Conventional study workflows suffer from six recurring problems, which form the problem statement "
       "of this project:")
for t in [
    "Scattered resources: study material is fragmented across PDFs, slides, videos and websites, forcing "
    "students to hunt for information instead of learning.",
    "Manual note-making: converting lectures and reference material into concise, exam-oriented notes is "
    "time-consuming and inconsistent in quality.",
    "No honest self-assessment: practice questions generated informally have no server-side scoring, no "
    "per-question review and no record of which topics cause repeated mistakes.",
    "No learning memory: general AI assistants forget the student after each session, so no weakness "
    "profile, revision schedule or progress trend can be built.",
    "Manual planning: study schedules are maintained on paper or generic calendars with no linkage to "
    "actual topic weaknesses.",
    "Lecture discovery effort: finding relevant, level-appropriate video lectures for a specific topic "
    "requires manual searching across video platforms.",
]:
    p = doc.add_paragraph(t, style="List Bullet")
    for r in p.runs:
        r.font.name = "Times New Roman"; r.font.size = Pt(12)
P(doc, "The objective is therefore to design and implement a single platform that resolves these problems "
       "at minimal cost, using freely available services and standard engineering practices.")

H(doc, "1.3 Objectives of the Project", level=2)
for t in [
    "To design and implement a web-based educational platform unifying tutoring, notes, quizzes, "
    "documents, planning and analytics for students.",
    "To integrate large language model providers through a provider-abstraction layer so that Gemini and "
    "OpenAI can be used interchangeably without changing application code.",
    "To build server-side scoring and persistent attempt records so that every assessment feeds a real "
    "learning-analytics pipeline (mistake analysis, topic weaknesses, exam-readiness).",
    "To implement spaced-repetition revision scheduling driven by detected weak topics.",
    "To provide document-grounded question answering using retrieval-augmented generation over uploaded "
    "study material.",
    "To support multi-user classrooms with role-based access, join codes and shared resources.",
    "To keep the platform operational at zero recurring cost using free-tier hosting, databases and APIs.",
]:
    p = doc.add_paragraph(t, style="List Number")
    for r in p.runs:
        r.font.name = "Times New Roman"; r.font.size = Pt(12)

H(doc, "1.4 Scope of the Project", level=2)
P(doc, "The project scope covers the design, implementation, testing and deployment of the web platform "
       "described in this report. The platform is delivered as a responsive single-page application backed "
       "by a REST API, deployed on free-tier infrastructure. In scope: user authentication and profiles, "
       "all learning modules listed in Chapter 4, persistent per-user data storage, role-based classroom "
       "collaboration, automated testing of backend services and public deployment.")
P(doc, "Out of scope for the current version: native mobile applications, real-time collaborative editing, "
       "payment/billing integration, institutional LMS integrations and offline-first operation. These are "
       "identified as future work in Chapter 6.")

# ================= CHAPTER 2 =================
H(doc, "CHAPTER 2: LITERATURE REVIEW / ANALYSIS", level=1, page_break=True)
H(doc, "2.1 Related Work", level=2)
P(doc, "Research on AI in education has grown rapidly since the release of ChatGPT in late 2022. Kasneci "
       "et al. (2023) analysed both opportunities and risks of ChatGPT for education, noting its strength "
       "in explanation and question generation but also its limitations in memory, assessment integrity and "
       "pedagogical structure. Lewis et al. (2020) introduced retrieval-augmented generation (RAG), the "
       "technique of grounding LLM outputs in retrieved documents, which EDUCORE AI adopts for its document "
       "library so that answers cite the student's own uploaded material rather than generic model knowledge.")
P(doc, "Commercial platforms occupy adjacent niches. Khan Academy provides structured practice and mastery "
       "tracking but limited generative AI personalisation. Coursera and edX offer credential courses with "
       "video content but no per-student adaptive tutoring loop. Google Classroom and Microsoft Teams "
       "facilitate course management and announcements but contain no AI tutoring or analytics. General "
       "chatbots (ChatGPT, Gemini, Claude) generate content on request but maintain no persistent learner "
       "model. EDUCORE AI's contribution is the integration: it combines generation, assessment, analytics "
       "and revision scheduling into one closed learning loop, while remaining usable at zero cost.")
P(doc, "Spaced repetition, formalised by Wozniak's SM-2 algorithm, underpins the platform's revision queue: "
       "topics where a student repeatedly errs are re-scheduled at expanding intervals, matching established "
       "cognitive-science findings on long-term retention.")

H(doc, "2.2 Comparative Study", level=2)
add_table(doc,
    ["Platform", "AI Tutoring", "Personalised Progress", "Note/Quiz Automation", "Cost to Student", "Classroom Collaboration"],
    [
        ["ChatGPT / Gemini / Claude", "Yes (generic)", "No memory of learner", "Manual prompting only", "Paid tiers", "No"],
        ["Khan Academy", "Limited", "Mastery tracking", "Curated exercises only", "Free", "Limited"],
        ["Coursera / edX", "No", "Course progress only", "No", "Freemium", "Discussion forums"],
        ["Google Classroom", "No", "Gradebook only", "No", "Free", "Yes"],
        ["EDUCORE AI", "Yes (profile-aware)", "Mistakes, DNA, readiness, streak", "Yes (server-scored)", "Free", "Yes (codes + roles)"],
    ])
caption(doc, "Table 2.1: Comparative study of existing learning platforms and EDUCORE AI.")
P(doc, "The comparison shows that no single existing platform combines generative AI tutoring, persistent "
       "learner analytics and classroom collaboration at zero cost, which justifies the project.")

H(doc, "2.3 Feasibility Study", level=2)
H(doc, "2.3.1 Technical Feasibility", level=3)
P(doc, "The platform uses mature, well-documented technologies: Java 17 for the backend, standard HTML/CSS/"
       "JavaScript for the frontend, REST over HTTP/JSON for communication, PostgreSQL for relational data "
       "and free-tier LLM APIs for intelligence. No exotic infrastructure is required; every component has "
       "public documentation and free tiers sufficient for a student project. Technical feasibility is "
       "therefore high.")
H(doc, "2.3.2 Economic Feasibility", level=3)
P(doc, "All infrastructure operates on free tiers: Firebase Hosting for static assets, a free PostgreSQL "
       "instance (Neon) with JSON-file fallback, free LLM API quotas and free tunneling for API exposure. "
       "The only potential cost is a custom domain, which is optional. The project is economically feasible "
       "for students with no budget.")
H(doc, "2.3.3 Operational Feasibility", level=3)
P(doc, "The application is browser-based and responsive, requires no installation, and stores data per "
       "account. Students need only a modern browser and internet connectivity. Faculty can adopt it "
       "without training overhead because the interface follows standard dashboard conventions. "
       "Operational feasibility is high.")
add_table(doc, ["Feasibility Dimension", "Assessment", "Justification"],
    [
        ["Technical", "High", "Standard Java/JS stack, free APIs, documented frameworks"],
        ["Economic", "High", "Zero recurring cost; all components on free tiers"],
        ["Operational", "High", "Browser-based, no install, intuitive dashboard UI"],
    ])
caption(doc, "Table 2.2: Feasibility assessment summary.")

# ================= CHAPTER 3 =================
H(doc, "CHAPTER 3: SYSTEM DESIGN", level=1, page_break=True)
H(doc, "3.1 System Architecture", level=2)
P(doc, "EDUCORE AI follows a three-tier client-server architecture. The presentation tier is a vanilla "
       "JavaScript single-page application (SPA) served as static files through Firebase Hosting; all "
       "rendering, routing and client-side state live in the browser. The application tier is a Java 17 "
       "HTTP server (JDK's built-in HttpServer) exposing a REST API under /api/*; it is reached from the "
       "public internet through a Cloudflare quick tunnel during development/demonstration. The data tier "
       "combines a Neon PostgreSQL database for persistent records with a JSON-file store as a resilient "
       "fallback, and an AI service layer that routes generation requests to Google Gemini or OpenAI "
       "through a provider-abstraction interface.")
figure(doc, "fig_arch.png", "Figure 3.1: EDUCORE AI system architecture — client, service, intelligence "
       "and data tiers.")
P(doc, "Key design decisions: (i) a dependency-light backend using only the JDK HTTP server and a small set "
       "of libraries keeps the build reproducible and the footprint small; (ii) JWT access/refresh tokens "
       "secure the API without server-side sessions; (iii) all mutations on shared resources (classrooms) "
       "are serialised under locks to prevent lost updates; (iv) AI calls are rate-limited per user via a "
       "quota mechanism to control cost and abuse; (v) static assets carry long-lived cache headers and "
       "the frontend deduplicates profile requests to reduce latency.")
figure(doc, "fig_dfd.png", "Figure 3.2: Context-level data flow diagram of EDUCORE AI.")
figure(doc, "fig_er.png", "Figure 3.3: Entity-relationship diagram of the core persistent entities.")

H(doc, "3.2 UML Diagrams", level=2)
H(doc, "3.2.1 Use Case Diagram", level=3)
P(doc, "The primary actor is the Student, who interacts with the system boundary containing all learning "
       "modules. Secondary actors are the AI Provider (Gemini/OpenAI) and external services (YouTube, SMTP "
       "for OTP). Figure 3.4 summarises the principal use cases.")
figure(doc, "fig_usecase.png", "Figure 3.4: Use case diagram — student actor and core use cases.")
H(doc, "3.2.2 Activity Diagram", level=3)
P(doc, "The quiz generation and assessment flow (Figure 3.6) illustrates a representative activity: the "
       "student configures parameters, the API validates input and quota, the AI provider generates "
       "questions with explanations, the student attempts them, the server scores deterministically and "
       "the insights pipeline updates weakness and readiness metrics.")
figure(doc, "fig_activity.png", "Figure 3.6: Activity diagram — quiz generation and assessment flow.")
H(doc, "3.2.3 Sequence Diagram", level=3)
P(doc, "Figure 3.5 shows the sequence for AI notes generation: the browser posts topic parameters with a "
       "JWT, the API builds a profile-aware prompt, the provider streams the completion, the frontend "
       "renders the note and the result is persisted asynchronously to the notes library.")
figure(doc, "fig_sequence.png", "Figure 3.5: Sequence diagram — AI notes generation request flow.")

H(doc, "3.3 Data Flow Diagram (DFD)", level=2)
P(doc, "At the context level (Figure 3.2) the system exchanges requests and responses with the Student "
       "actor, submits prompts to the LLM provider, queries the YouTube Data API for lecture search and "
       "reads/writes persistent records. Internally, requests flow through authentication middleware, the "
       "router, the relevant service (notes, quiz, insights, classroom, etc.) and finally the storage "
       "layer, which selects PostgreSQL when reachable and the JSON store otherwise.")

H(doc, "3.4 ER Diagram", level=2)
P(doc, "The core entities (Figure 3.3) are USERS (with role and credentials), STUDENT_PROFILE (academic "
       "background, preferences, notification settings), NOTES, DOCUMENT, QUIZ_ATTEMPT (answers stored as "
       "JSON for per-question review), PLANNER_TASK and the classroom cluster (CLASSROOM, "
       "CLASSROOM_MEMBER with owner/student roles). Relationships are one-to-many from user to owned "
       "content and many-to-many between users and classrooms via membership.")

H(doc, "3.5 Database Design", level=2)
add_table(doc, ["Entity / Table", "Key Fields", "Purpose"],
    [
        ["users", "user_id, email, password_hash, role", "Authentication and authorisation"],
        ["student_profile", "user_id, qualification, course, year, language, notification_prefs", "Personalisation and preferences"],
        ["notes", "note_id, user_id, title, content, subject, created_at", "Saved AI-generated and edited notes"],
        ["documents", "doc_id, user_id, filename, text, uploaded_at", "Uploaded study material for RAG Q&A"],
        ["quiz_attempts", "attempt_id, user_id, topic, score, answers(JSON), created_at", "Assessment history and analytics"],
        ["planner_tasks", "task_id, user_id, title, due_date, done, completed_at", "Study planning and streak computation"],
        ["classrooms", "classroom_id, code, name, description, owner_id", "Course groups with join codes"],
        ["classroom_members", "classroom_id, user_id, role, joined_at", "Membership and roles (owner/student)"],
    ])
caption(doc, "Table 3.1: Database design — core tables and their purpose.")
P(doc, "When PostgreSQL is unreachable the backend transparently falls back to per-entity JSON files under "
       "data/store, preserving availability; the same service interfaces are used in both modes, so the "
       "application behaviour is identical.")

# ================= CHAPTER 4 =================
H(doc, "CHAPTER 4: IMPLEMENTATION", level=1, page_break=True)
H(doc, "4.1 Tools & Technologies Used", level=2)
add_table(doc, ["Component", "Technology", "Role"],
    [
        ["Backend", "Java 17, JDK HttpServer, Maven", "REST API, business logic, services"],
        ["Frontend", "HTML5, CSS3, vanilla JavaScript (SPA)", "Dashboard UI, routing, rendering"],
        ["AI Layer", "Google Gemini API, OpenAI API (provider abstraction)", "Tutor, notes, quiz, summaries, insights"],
        ["Database", "Neon PostgreSQL + JSON-file fallback", "Persistent per-user data"],
        ["Auth", "JWT (access + refresh), bcrypt hashing, Turnstile CAPTCHA", "Secure sessions and abuse protection"],
        ["Hosting", "Firebase Hosting, Cloudflare Tunnel", "Static assets and API exposure"],
        ["Integrations", "YouTube Data API (optional), SMTP OTP", "Lecture videos and password reset"],
        ["Testing", "JUnit 5", "Backend unit and integration tests"],
        ["Tooling", "Git, VS Code, Maven, PowerShell scripts", "Version control, IDE, build, watchdog automation"],
    ])
caption(doc, "Table 4.1: Tools and technologies used in EDUCORE AI.")

H(doc, "4.2 System Requirements", level=2)
H(doc, "4.2.1 Hardware", level=3)
P(doc, "Client side: any device with a modern web browser (4 GB RAM recommended for heavy documents). "
       "Server side: a machine capable of running a Java 17 runtime and an internet connection for API "
       "calls; for demonstration, a standard laptop suffices.")
H(doc, "4.2.2 Software", level=3)
P(doc, "Java 17 JDK, Maven (for builds), a modern browser (Chrome/Edge/Firefox), Git for version control "
       "and optionally Node.js for local JS syntax checks. Backend configuration is managed through a "
       ".env file for secrets (API keys, database URL, CAPTCHA keys).")

H(doc, "4.3 Modules Description", level=2)
P(doc, "The platform is organised into functional modules, summarised in Table 4.2. All modules share the "
       "same authentication, profile and storage infrastructure.")
add_table(doc, ["Module", "Description", "Status"],
    [
        ["Authentication & Profile", "Register/login with JWT sessions, CAPTCHA-protected login, profile with academic background, theme and notification preferences", "Implemented"],
        ["AI Tutor", "Conversational tutoring with profile-aware prompts, conversation history and follow-up context", "Implemented"],
        ["Notes Generator", "Topic/level/language-configurable note generation with LaTeX math, auto-save to library, search/rename/edit/download", "Implemented"],
        ["Summarizer", "Short/medium/long summaries of pasted or uploaded text", "Implemented"],
        ["Quiz Generator", "Server-scored MCQ/short-answer quizzes with per-question explanations and difficulty control", "Implemented"],
        ["Exams", "Timed multi-section exams with persistent attempts and review", "Implemented"],
        ["Document Library", "Upload PDFs/text, parse and store; chat with documents via retrieval-augmented context", "Implemented"],
        ["Learning Insights", "Mistake analysis, weak-topic detection, learning DNA, concept map, exam-readiness score, spaced-revision queue, streak and activity feed", "Implemented"],
        ["Study Planner", "Weekly task planner with due dates, completion tracking and streak contribution", "Implemented"],
        ["Lecture Video Finder", "Subject/topic/level/language search producing embedded YouTube player with study-notes scratchpad; direct API results when YOUTUBE_API_KEY is configured", "Implemented"],
        ["Classrooms", "Multi-user groups with 6-character join codes, owner/student roles enforced server-side, announcements, materials and membership management", "Implemented"],
        ["Notifications", "Preference panel (daily reminders with time, progress alerts, quiz recommendations) persisted to profile; browser Notification scheduler", "Implemented"],
        ["Admin Panel", "User management, role assignment and system audit views", "Implemented"],
        ["Global Search", "Topbar search across pages and saved notes with keyboard navigation", "Implemented"],
    ])
caption(doc, "Table 4.2: Module description and implementation status.")

H(doc, "4.4 Algorithms / Logic Used", level=2)
H(doc, "4.4.1 Retrieval-Augmented Generation (RAG)", level=3)
P(doc, "For document Q&A, uploaded files are parsed into text, chunked with overlap and stored with their "
       "metadata. When a student asks a question, the backend retrieves the most relevant chunks (keyword "
       "and metadata matching, extensible to vector embeddings) and injects them into the prompt as "
       "grounding context, instructing the model to answer only from the material and cite sources. This "
       "reduces hallucination and keeps answers tied to the student's own content.")
figure(doc, "fig_rag.png", "Figure 4.1: Document ingestion and retrieval-augmented Q&A pipeline.")
H(doc, "4.4.2 Server-Side Assessment Scoring", level=3)
P(doc, "Quiz and exam answers are scored deterministically on the server; the client never computes "
       "correctness. Each stored attempt retains per-question responses, enabling mistake classification "
       "(conceptual vs. calculation vs. misread), weak-topic aggregation and readiness scoring.")
H(doc, "4.4.3 Spaced-Repetition Revision Queue", level=3)
P(doc, "Weak topics identified from attempt history are seeded into a revision queue with scheduling "
       "intervals that expand with each successful review, implementing a lightweight SM-2-style policy "
       "without external dependencies.")
H(doc, "4.4.4 Role-Based Access Control", level=3)
P(doc, "Classroom mutations verify the caller's role (owner/student/admin) derived from the JWT on every "
       "request; membership is keyed by permanent user IDs, duplicate joins are idempotent and classroom "
       "listings are scoped to participants only.")

# ================= CHAPTER 5 =================
H(doc, "CHAPTER 5: TESTING & RESULTS", level=1, page_break=True)
H(doc, "5.1 Test Plan", level=2)
P(doc, "Testing was conducted at three levels: (i) automated backend tests written with JUnit 5 covering "
       "services such as authentication, quiz generation/scoring, notes, planner, classrooms and profile "
       "handling; (ii) API-level integration checks executed against the running server for each endpoint "
       "family; and (iii) manual usability testing of the full user journey in a browser. The test plan "
       "prioritises correctness of scoring and access control, since these carry the highest risk.")
add_table(doc, ["Level", "Scope", "Method", "Criterion"],
    [
        ["Unit", "Service classes (auth, quiz, notes, planner, classrooms, profile)", "JUnit 5", "All tests pass"],
        ["API", "Every /api/* endpoint: auth, validation, error codes", "HTTP requests via curl/scripts", "Expected status + payload"],
        ["Security", "Role enforcement, classroom scoping, token handling", "Two-account adversarial tests", "Denial of unauthorised actions"],
        ["Usability", "End-to-end journeys (register → learn → assess → review)", "Manual browser testing", "Task completion without errors"],
    ])
caption(doc, "Table 5.1: Test plan.")

H(doc, "5.2 Test Cases", level=2)
P(doc, "Eighteen automated backend tests pass consistently. Table 5.2 lists representative functional "
       "test cases, including the multi-account classroom scenario verified during development.")
add_table(doc, ["ID", "Scenario", "Steps", "Expected Result", "Result"],
    [
        ["TC-01", "Registration & login", "Register new account, login, access API", "JWT issued; profile retrievable", "Pass"],
        ["TC-02", "Quiz scoring integrity", "Submit known answers to generated quiz", "Server-computed score matches key", "Pass"],
        ["TC-03", "Classroom two-account flow", "A creates class; B joins with code; both list it", "Both see classroom; member_count = 2", "Pass"],
        ["TC-04", "Role enforcement", "Student attempts update/delete/remove-member", "403/denied for all owner actions", "Pass"],
        ["TC-05", "Duplicate join", "Same user joins same code twice", "Idempotent; count unchanged", "Pass"],
        ["TC-06", "Invalid join code", "Join with random code", "Error: classroom not found", "Pass"],
        ["TC-07", "Leave classroom", "Student leaves; owner views members", "Member removed; count decremented", "Pass"],
        ["TC-08", "Owner deletes classroom", "Owner deletes; member re-lists", "Classroom gone for all participants", "Pass"],
        ["TC-09", "Notes persistence", "Generate note, logout, login, search", "Note present in library", "Pass"],
        ["TC-10", "Notification prefs sync", "Toggle settings; reload; check profile", "Prefs persist via localStorage + backend", "Pass"],
        ["TC-11", "AI quota", "Exceed request limit in window", "429/quota message", "Pass"],
        ["TC-12", "Unauthenticated API", "Call protected endpoint without token", "401 Unauthorized", "Pass"],
    ])
caption(doc, "Table 5.2: Functional test cases and results.")

H(doc, "5.3 Output Screenshots", level=2)
P(doc, "The following screens demonstrate the system in operation; full-size captures are provided in "
       "Appendix B:")
for t in [
    "Overview dashboard — greeting, streak chip, recent activity feed and quick actions.",
    "AI Tutor — conversational interface with LaTeX-rendered answers.",
    "Notes Generator — generated note with formatting toolbar and library save.",
    "Quiz result — score banner, per-question review and explanations.",
    "Learning Insights — mistake analysis, readiness score and revision queue.",
    "Classrooms — created/joined classroom cards with member counts and roles.",
    "Lecture Video Finder — search form, results grid and embedded player modal.",
    "Settings — appearance, notification preferences and password management.",
]:
    P(doc, "• " + t, space_after=2)

H(doc, "5.4 Performance Analysis", level=2)
P(doc, "Because the backend uses the JDK HTTP server with shared HttpClient instances and in-memory "
       "caches for profile requests, typical API responses complete in well under a few hundred "
       "milliseconds on a local network. Frontend performance was improved during development by "
       "debouncing search inputs, deduplicating concurrent profile requests, lazy-loading images and "
       "showing skeleton placeholders during async loads. Formal benchmarking against competing platforms "
       "is identified as future work; no synthetic performance figures are claimed in this report.")

# ================= CHAPTER 6 =================
H(doc, "CHAPTER 6: CONCLUSION & FUTURE WORK", level=1, page_break=True)
H(doc, "6.1 Summary of Project", level=2)
P(doc, "EDUCORE AI delivers a working, deployed educational platform that unifies AI tutoring, automated "
       "notes, adaptive assessment, document-grounded Q&A, study planning, learning analytics, "
       "classrooms and lecture discovery in a single zero-cost web application. The project demonstrates "
       "that a complete learning loop — learn, practise, get scored, analyse mistakes, schedule revision, "
       "repeat — can be built on free infrastructure with standard engineering practices, and that "
       "LLM-based features become genuinely useful when wrapped in persistent learner state rather than "
       "offered as isolated chat.")
H(doc, "6.2 Achievements", level=2)
for t in [
    "A fully functional multi-module web platform, publicly deployed and usable today.",
    "Server-authoritative assessment with persistent analytics feeding insights and revision.",
    "Verified multi-user classrooms with role-based security tested across two real accounts.",
    "Eighteen automated backend tests and a self-healing deployment watchdog.",
    "Zero recurring infrastructure cost.",
]:
    p = doc.add_paragraph(t, style="List Bullet")
    for r in p.runs: r.font.name = "Times New Roman"; r.font.size = Pt(12)
H(doc, "6.3 Limitations", level=2)
for t in [
    "The backend runs on a single local/cloud-tunnel instance; a named tunnel or hosted deployment is "
    "needed for guaranteed 24×7 availability.",
    "Document retrieval uses keyword/metadata matching; semantic vector embeddings would improve "
    "relevance for large corpora.",
    "Browser-based daily reminders require the app to be open; server-side scheduling with push/email "
    "would be more reliable.",
    "No native mobile application; the responsive web UI covers most use cases but not offline study.",
]:
    p = doc.add_paragraph(t, style="List Bullet")
    for r in p.runs: r.font.name = "Times New Roman"; r.font.size = Pt(12)
H(doc, "6.4 Future Scope", level=2)
for t in [
    "Voice-based tutoring and speech-to-text ingestion for lectures.",
    "Native mobile applications (iOS/Android) and offline-first PWA support.",
    "Semantic embeddings (vector store) for document retrieval and concept mapping.",
    "Teacher dashboards with class-level analytics and assignment distribution.",
    "Adaptive learning paths that reorder topics based on readiness scores.",
    "Internationalisation (Hindi/regional languages) and institutional LMS integration.",
    "Formal user studies and quantitative benchmarking against existing platforms.",
]:
    p = doc.add_paragraph(t, style="List Bullet")
    for r in p.runs: r.font.name = "Times New Roman"; r.font.size = Pt(12)

# ================= REFERENCES =================
H(doc, "BIBLIOGRAPHY / REFERENCES", level=1, page_break=True)
refs = [
    "Kasneci, E., Sessler, K., Küchemann, S., et al. (2023). ChatGPT for good? On opportunities and "
    "challenges of large language models for education. Learning and Individual Differences, 103, 102274.",
    "Lewis, P., Perez, E., Piktus, A., et al. (2020). Retrieval-Augmented Generation for "
    "Knowledge-Intensive NLP Tasks. Advances in Neural Information Processing Systems (NeurIPS), 33.",
    "Google. Gemini API Documentation. https://ai.google.dev/docs",
    "OpenAI. API Documentation. https://platform.openai.com/docs",
    "PostgreSQL Global Development Group. PostgreSQL Documentation. https://www.postgresql.org/docs/",
    "Oracle. Java SE Documentation (Java 17). https://docs.oracle.com/en/java/javase/17/",
    "Firebase. Hosting Documentation. https://firebase.google.com/docs/hosting",
    "Cloudflare. Tunnel Documentation. https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/",
    "YouTube. YouTube Data API v3 Reference. https://developers.google.com/youtube/v3/docs",
    "Wozniak, P.A. (1990). Optimization of learning. Mastering Your Memory, 1.",
]
for i, r in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.27); p.paragraph_format.first_line_indent = Cm(-1.27)
    p.paragraph_format.line_spacing = 1.5; p.paragraph_format.space_after = Pt(6)
    run = p.add_run(f"[{i}] {r}"); run.font.name = "Times New Roman"; run.font.size = Pt(12)

# ================= APPENDICES =================
H(doc, "APPENDICES", level=1, page_break=True)
H(doc, "Appendix A: User Manual", level=2)
P(doc, "Getting started: open the platform URL, register with a valid email, verify the OTP if prompted, "
       "and complete the student profile in Settings (qualification, course, academic year, preferred "
       "language). The profile personalises every AI tool.")
P(doc, "Daily learning loop: (1) use the AI Tutor or Notes Generator for a topic; (2) take a generated "
       "quiz or exam; (3) review mistakes in Learning Insights; (4) work through the revision queue; "
       "(5) schedule tasks in the Study Planner. Use Lecture Video Finder in the Study Workspace to watch "
       "topic lectures inside the app and save scratchpad notes to the library.")
P(doc, "Classrooms: create a classroom to receive a join code, or enter a code to join an existing one. "
       "Owners can post announcements, share materials and manage members; students can leave anytime.")
P(doc, "Settings: choose theme, configure notification preferences (daily reminder time, progress and quiz "
       "alerts) and update the password. Preferences sync across devices via the backend profile.")
H(doc, "Appendix B: Screenshots", level=2)
P(doc, "Insert the following screenshots here (captured from the live application):")
for t in [
    "B.1 Overview dashboard", "B.2 AI Tutor session", "B.3 Notes Generator output",
    "B.4 Quiz result and review", "B.5 Learning Insights", "B.6 Classrooms",
    "B.7 Lecture Video Finder and player", "B.8 Settings page",
]:
    P(doc, "• " + t + " — [insert screenshot]", space_after=2)
H(doc, "Appendix C: Source Code", level=2)
P(doc, "The complete source code is maintained in the project repository: "
       "https://github.com/vansh-psingh/educore-ai — backend under src/main/java/com/educore/ai, "
       "frontend under src/main/resources/static, tests under src/test.")

doc.save(OUT)
print("SAVED:", OUT)
