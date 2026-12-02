# -*- coding: utf-8 -*-
"""Generate report diagrams (PNG) for EDUCORE AI major project report."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse, Rectangle
import os

OUT = r"C:\Users\Acer\Downloads\report_figs"
os.makedirs(OUT, exist_ok=True)

C_EDGE = "#1e293b"; C_FILL = "#eef2ff"; C_FILL2 = "#fef3c7"; C_FILL3 = "#ecfdf5"
C_TXT = "#0f172a"; C_ACC = "#4f46e5"

def box(ax, x, y, w, h, text, fc=C_FILL, fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=C_EDGE, lw=1.2))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs,
            color=C_TXT, fontweight="bold" if bold else "normal", linespacing=1.4)

def arrow(ax, x1, y1, x2, y2, label="", both=False):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                 mutation_scale=14, color=C_EDGE, lw=1.4,
                 shrinkA=2, shrinkB=2))
    if label:
        ax.text((x1+x2)/2, (y1+y2)/2 + 0.25, label, ha="center", fontsize=7.5,
                color="#475569", style="italic")

def canvas(w=10, h=6.5):
    fig, ax = plt.subplots(figsize=(w, h), dpi=150)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10 * h / w * (w/h) * (h/w) * (w/ h)) if False else None
    ax.set_xlim(0, 10); ax.set_ylim(0, 10 * h / w)
    ax.axis("off")
    return fig, ax

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", facecolor="white")
    plt.close(fig)

# ---------- 1. System Architecture ----------
fig, ax = canvas(10, 6.8)
ax.set_ylim(0, 6.8)
box(ax, 0.3, 5.4, 2.0, 0.9, "Student\n(Browser)", C_FILL2, 10, True)
box(ax, 3.0, 5.4, 2.2, 0.9, "SPA Frontend\n(HTML/CSS/JS)", C_FILL, 9, True)
box(ax, 6.0, 5.4, 3.6, 0.9, "Firebase Hosting +\nCloudflare Tunnel", C_FILL3, 9, True)
box(ax, 3.0, 3.6, 4.0, 0.9, "Java 17 Backend\n(JDK HttpServer, REST API)", C_FILL, 9, True)
box(ax, 0.3, 1.9, 2.2, 1.4, "Auth & Profile\nNotes & Documents\nQuiz / Exams\nPlanner / Insights", C_FILL, 8)
box(ax, 3.0, 1.9, 1.9, 1.4, "AI Services\nGemini / OpenAI\nprovider switch", C_FILL2, 8)
box(ax, 5.4, 1.9, 1.9, 1.4, "Classrooms &\nVideo Finder\nNotifications", C_FILL, 8)
box(ax, 8.0, 1.9, 1.7, 1.4, "Persistence\nJSON store /\nNeon PostgreSQL", C_FILL3, 8)
box(ax, 3.0, 0.3, 4.0, 0.9, "External APIs: Gemini LLM · YouTube Data · SMTP (OTP)", C_FILL2, 9, True)
arrow(ax, 2.3, 5.85, 3.0, 5.85); arrow(ax, 5.2, 5.85, 6.0, 5.85)
arrow(ax, 7.8, 5.4, 5.0, 4.5, "HTTPS /api/*")
arrow(ax, 5.0, 3.6, 5.0, 3.3)
arrow(ax, 2.5, 3.3, 1.4, 1.9+1.4/2, "")  # rough
ax.annotate("", xy=(3.0, 4.05), xytext=(5.0, 3.3), arrowprops=dict(arrowstyle="-|>", color=C_EDGE, lw=1.2))
arrow(ax, 5.0, 1.9, 5.0, 1.2); arrow(ax, 5.0, 0.3+0.9, 5.0, 0.3+0.9)
ax.annotate("", xy=(6.4, 1.9), xytext=(6.4, 1.2), arrowprops=dict(arrowstyle="-|>", color=C_EDGE, lw=1.2))
ax.annotate("", xy=(4.0, 4.05), xytext=(4.0, 3.3), arrowprops=dict(arrowstyle="-|>", color=C_EDGE, lw=1.2))
ax.text(5.0, 6.55, "Figure: EDUCORE AI system architecture", ha="center", fontsize=9, style="italic", color="#475569")
save(fig, "fig_arch.png")

# ---------- 2. Context DFD ----------
fig, ax = canvas(10, 5.2)
ax.set_ylim(0, 5.2)
box(ax, 0.4, 2.4, 1.8, 1.2, "Student\n(actor)", C_FILL2, 10, True)
box(ax, 3.4, 1.6, 3.2, 2.4, "EDUCORE AI\nSystem\n\n• Auth & Profiles\n• AI Tutor / Notes / Quiz\n• Documents (RAG)\n• Planner / Insights\n• Classrooms / Video", C_FILL, 9, True)
box(ax, 7.6, 3.4, 2.0, 1.0, "Gemini / OpenAI\nLLM APIs", C_FILL3, 9)
box(ax, 7.6, 1.4, 2.0, 1.0, "YouTube Data\nAPI", C_FILL3, 9)
box(ax, 3.4, 0.3, 3.2, 0.8, "Neon PostgreSQL +\nJSON file store", C_FILL3, 9)
arrow(ax, 2.2, 3.0, 3.4, 3.0, "requests")
arrow(ax, 3.4, 2.4, 2.2, 2.4, "responses")
arrow(ax, 6.6, 3.6, 7.6, 3.7, "prompts")
arrow(ax, 7.6, 3.4, 6.6, 3.1, "completions")
arrow(ax, 6.6, 1.9, 7.6, 1.8, "search")
arrow(ax, 7.6, 1.5, 6.6, 1.7, "results")
arrow(ax, 5.0, 1.6, 5.0, 1.1, "read/write")
ax.text(5.0, 5.0, "Figure: Context-level Data Flow Diagram", ha="center", fontsize=9, style="italic", color="#475569")
save(fig, "fig_dfd.png")

# ---------- 3. ER Diagram ----------
fig, ax = canvas(10, 6.2)
ax.set_ylim(0, 6.2)
def ent(ax, x, y, w, h, title, attrs):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=C_EDGE, lw=1.4))
    ax.add_patch(Rectangle((x, y+h-0.42), w, 0.42, fc=C_ACC, ec=C_EDGE, lw=1.4))
    ax.text(x+w/2, y+h-0.21, title, ha="center", va="center", fontsize=9.5,
            color="white", fontweight="bold")
    for i, a in enumerate(attrs):
        ax.text(x+0.12, y+h-0.62-i*0.3, a, fontsize=7.5, color=C_TXT, va="center")

ent(ax, 0.3, 3.6, 2.4, 2.0, "USERS", ["user_id (PK)", "email", "password_hash", "role"])
ent(ax, 3.6, 4.6, 2.4, 1.7, "STUDENT_PROFILE", ["user_id (FK,PK)", "qualification", "course", "year", "language", "notification_prefs"])
ent(ax, 3.6, 2.0, 2.4, 1.9, "NOTES", ["note_id (PK)", "user_id (FK)", "title", "content", "subject", "created_at"])
ent(ax, 7.0, 4.6, 2.4, 1.7, "CLASSROOM", ["classroom_id (PK)", "code (unique)", "name", "owner_id (FK)", "created_at"])
ent(ax, 7.0, 2.0, 2.4, 1.9, "QUIZ_ATTEMPT", ["attempt_id (PK)", "user_id (FK)", "topic", "score", "answers (JSON)", "created_at"])
ent(ax, 0.3, 0.3, 2.4, 1.5, "DOCUMENT", ["doc_id (PK)", "user_id (FK)", "filename", "text", "uploaded_at"])
ent(ax, 3.6, 0.3, 2.4, 1.5, "PLANNER_TASK", ["task_id (PK)", "user_id (FK)", "title", "due_date", "done"])
ent(ax, 7.0, 0.3, 2.4, 1.5, "CLASSROOM_MEMBER", ["classroom_id (FK)", "user_id (FK)", "role", "joined_at"])
# relationships (lines with labels)
def rel(x1,y1,x2,y2,label):
    ax.plot([x1,x2],[y1,y2], color="#64748b", lw=1.1)
    ax.text((x1+x2)/2, (y1+y2)/2+0.15, label, fontsize=7, ha="center", color="#475569", style="italic")
rel(2.7,4.6,3.6,5.2,"1:1"); rel(2.7,4.2,3.6,2.9,"1:N")
rel(6.0,4.6,7.0,5.2,"1:N"); rel(6.0,3.0,7.0,3.6,"1:N")
rel(3.0,3.6,3.6,3.0,"1:N"); rel(2.7,1.0,3.6,1.0,"1:N")
rel(6.0,2.9,7.0,2.5,"1:N"); rel(8.2,2.0,8.2,1.05,"M:N")
ax.text(5.0, 5.95, "Figure: Entity-Relationship diagram (core entities)", ha="center", fontsize=9, style="italic", color="#475569")
save(fig, "fig_er.png")

# ---------- 4. Activity diagram: quiz flow ----------
fig, ax = canvas(4.5, 8.5)
ax.set_xlim(0, 4.5); ax.set_ylim(0, 8.5); ax.axis("off")
steps = [
    ("Student opens Quiz Generator", "rounded"),
    ("Select subject, topic,\ncount, difficulty", "rounded"),
    ("POST /api/quiz", "diamond"),
    ("QuizService validates\ninput & quota", "rounded"),
    ("AI provider generates\nMCQs + explanations", "rounded"),
    ("Questions rendered\nwith timer", "rounded"),
    ("Student submits answers", "rounded"),
    ("Server scores &\nstores attempt", "rounded"),
    ("Review screen: score,\nexplanations, weak topics", "rounded"),
    ("Insights updated:\nmistakes, readiness,\nrevision queue", "rounded"),
]
y = 8.1
for i, (t, shape) in enumerate(steps):
    if shape == "diamond":
        ax.add_patch(plt.Polygon([(2.25, y+0.28),(2.6,y),(2.25,y-0.28),(1.9,y)], fc=C_FILL2, ec=C_EDGE, lw=1.3))
        ax.text(2.25, y, t, ha="center", va="center", fontsize=8.5, color=C_TXT)
    else:
        ax.add_patch(FancyBboxPatch((0.7, y-0.26), 3.1, 0.52, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc=C_FILL if i % 2 == 0 else "white", ec=C_EDGE, lw=1.2))
        ax.text(2.25, y, t, ha="center", va="center", fontsize=8.5, color=C_TXT)
    if i < len(steps)-1:
        ax.annotate("", xy=(2.25, y-0.42), xytext=(2.25, y-0.72),
                    arrowprops=dict(arrowstyle="-|>", color=C_EDGE, lw=1.3))
    y -= 0.78
ax.text(2.25, 8.45, "Figure: Activity diagram - quiz generation & assessment flow", ha="center", fontsize=8.5, style="italic", color="#475569")
fig.savefig(os.path.join(OUT, "fig_activity.png"), bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------- 5. Sequence diagram: notes generation ----------
fig, ax = canvas(10, 6.4)
ax.set_xlim(0, 10); ax.set_ylim(0, 6.4); ax.axis("off")
actors = [(1.2, "Student\n(Browser)"), (3.9, "Frontend\n(SPA)"), (6.6, "Notes API\n(/api/notes)"), (9.0, "AI Provider\n(Gemini)")]
for x, t in actors:
    ax.add_patch(FancyBboxPatch((x-0.75, 5.55), 1.5, 0.6, boxstyle="round,pad=0.02,rounding_size=0.08", fc=C_FILL2, ec=C_EDGE, lw=1.2))
    ax.text(x, 5.85, t, ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_TXT)
    ax.plot([x, x], [5.55, 0.6], color="#94a3b8", lw=1, ls="--")
msgs = [
    (1.2, 3.9, 5.2, "1. Submit topic + params", "->"),
    (3.9, 6.6, 4.8, "2. POST /api/notes (JWT)", "->"),
    (6.6, 9.0, 4.4, "3. Build prompt + call LLM", "->"),
    (9.0, 6.6, 4.0, "4. Generated note (stream)", "<-"),
    (6.6, 3.9, 3.6, "5. Note JSON + auto-save", "<-"),
    (3.9, 1.2, 3.2, "6. Render note + save to library", "<-"),
    (6.6, 6.6, 2.6, "7. Persist to store (async)", "self"),
]
for x1, x2, y, label, d in msgs:
    if d == "self":
        ax.annotate("", xy=(x1+0.3, y+0.25), xytext=(x1-0.3, y+0.25),
                    arrowprops=dict(arrowstyle="-|>", color=C_EDGE, lw=1.2, connectionstyle="arc3,rad=0.4"))
        ax.text(x1, y-0.12, label, ha="center", fontsize=7.5, color=C_TXT)
        continue
    arr = "-|>" if d == "->" else "<-|-"
    if d == "<-":
        ax.annotate("", xy=(x1, y), xytext=(x2, y), arrowprops=dict(arrowstyle="-|>", color=C_EDGE, lw=1.2))
    else:
        ax.annotate("", xy=(x2, y), xytext=(x1, y), arrowprops=dict(arrowstyle="-|>", color=C_EDGE, lw=1.2))
    ax.text((x1+x2)/2, y+0.18, label, ha="center", fontsize=7.3, color=C_TXT)
ax.text(5.0, 6.25, "Figure: Sequence diagram - AI notes generation", ha="center", fontsize=9, style="italic", color="#475569")
save(fig, "fig_sequence.png")

# ---------- 6. Use case diagram ----------
fig, ax = canvas(10, 6.4)
ax.set_xlim(0, 10); ax.set_ylim(0, 6.4); ax.axis("off")
# actor
ax.add_patch(plt.Circle((0.9, 4.6), 0.28, fc=C_FILL2, ec=C_EDGE, lw=1.3))
ax.plot([0.9, 0.9], [4.32, 3.3], color=C_EDGE, lw=1.3)
ax.plot([0.45, 1.35], [4.05, 3.75], color=C_EDGE, lw=1.3)
ax.plot([0.55, 1.25], [3.3, 3.3], color=C_EDGE, lw=1.3)
ax.plot([0.9, 0.6], [3.3, 2.4], color=C_EDGE, lw=1.3)
ax.plot([0.9, 1.2], [3.3, 2.4], color=C_EDGE, lw=1.3)
ax.text(0.9, 2.0, "Student", ha="center", fontsize=9.5, fontweight="bold", color=C_TXT)
# system boundary
ax.add_patch(FancyBboxPatch((2.6, 0.5), 7.2, 5.6, boxstyle="round,pad=0.02,rounding_size=0.06", fc="none", ec="#94a3b8", lw=1.4, ls="--"))
ax.text(6.2, 5.85, "EDUCORE AI System", ha="center", fontsize=10, fontweight="bold", color=C_TXT)
ucs = [
    (4.0, 5.0, "Register / Login"), (5.9, 5.0, "AI Tutor Chat"),
    (7.8, 5.0, "Generate Notes"), (4.0, 3.9, "Take Quiz / Exam"),
    (5.9, 3.9, "Upload Documents"), (7.8, 3.9, "Ask about Docs"),
    (4.0, 2.8, "Plan Studies"), (5.9, 2.8, "View Insights"),
    (7.8, 2.8, "Join Classroom"), (5.9, 1.7, "Find Lecture Videos"),
]
for x, y, t in ucs:
    ax.add_patch(Ellipse((x, y), 1.7, 0.62, fc="white", ec=C_EDGE, lw=1.2))
    ax.text(x, y, t, ha="center", va="center", fontsize=7.8, color=C_TXT)
    ax.plot([1.35, x-0.85], [4.6 if y > 3.5 else 4.0, y], color="#94a3b8", lw=0.9)
ax.text(5.0, 0.15, "Figure: Use case diagram - student actor", ha="center", fontsize=9, style="italic", color="#475569")
save(fig, "fig_usecase.png")

# ---------- 7. RAG / document Q&A data flow ----------
fig, ax = canvas(10, 5.6)
ax.set_xlim(0, 10); ax.set_ylim(0, 5.6); ax.axis("off")
steps = [
    ("Upload PDF /\nnotes / slides", C_FILL2),
    ("Text extraction\n& chunking", C_FILL),
    ("Embedding via\nGemini", C_FILL),
    ("Store chunks\n(JSON store)", C_FILL3),
    ("User asks\nquestion", C_FILL2),
    ("Keyword + semantic\nretrieval (top-K)", C_FILL),
    ("Prompt = context\n+ question", C_FILL),
    ("LLM answer\nwith citations", C_FILL3),
]
x = 0.25
for t, fc in steps:
    box(ax, x, 2.6, 1.12, 1.5, t, fc, 7.5)
    x += 1.22
for i in range(len(steps)-1):
    arrow(ax, 0.25+i*1.22+1.12, 3.35, 0.25+(i+1)*1.22, 3.35)
ax.text(5.0, 5.35, "Figure: Document ingestion & retrieval-augmented Q&A pipeline", ha="center", fontsize=9, style="italic", color="#475569")
save(fig, "fig_rag.png")

print("DONE", os.listdir(OUT))
