import streamlit as st
import json
import os
import base64

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SCY Study Hub",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── LOAD DATA ─────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(__file__)

def load_json(filename):
    path = os.path.join(BASE_DIR, "data", filename)
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return {}

def save_json(filename, data):
    try:
        fpath = os.path.join(BASE_DIR, "data", filename)
        os.makedirs(os.path.dirname(fpath), exist_ok=True)
        with open(fpath, "w") as f:
            json.dump(data, f, indent=2)
    except Exception:
        # Streamlit Cloud has a read-only filesystem; data persists in session only
        pass

flashcards_data   = load_json("flashcards.json")
questions_data    = load_json("questions.json")
summaries_data    = load_json("summaries.json")
user_notes_data   = load_json("user_notes.json")
user_cards_data   = load_json("user_cards.json")

# ── SESSION STATE ─────────────────────────────────────────────────────────────
if "page"         not in st.session_state: st.session_state.page = "Home"
if "course"       not in st.session_state: st.session_state.course = "MTH 102"
if "card_index"   not in st.session_state: st.session_state.card_index = 0
if "card_flipped" not in st.session_state: st.session_state.card_flipped = False
if "cbt_answers"  not in st.session_state: st.session_state.cbt_answers = {}
if "cbt_started"  not in st.session_state: st.session_state.cbt_started = False
if "cbt_submitted"not in st.session_state: st.session_state.cbt_submitted = False
if "cbt_q_index"  not in st.session_state: st.session_state.cbt_q_index = 0

COURSES = ["MTH 102", "CHM 102", "PHY 102", "PHY 104", "STA 112"]
COURSE_COLORS = {
    "MTH 102": "#00d4ff",
    "CHM 102": "#7c3aed",
    "PHY 102": "#10b981",
    "PHY 104": "#f59e0b",
    "STA 112": "#ec4899",
}

# ── GLOBAL CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

/* ─ Base ─ */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background: #0a0e1a;
    color: #e2e8f0;
}
.stApp { background: #0a0e1a; }

/* ─ Sidebar ─ */
[data-testid="stSidebar"] {
    background: #111827 !important;
    border-right: 1px solid #1e2d45;
}
[data-testid="stSidebar"] * { color: #94a3b8 !important; }
[data-testid="stSidebarContent"] { padding: 0 !important; }

/* ─ Hide default streamlit elements ─ */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; padding-bottom: 2rem !important; }

/* ─ Buttons ─ */
.stButton > button {
    background: linear-gradient(135deg, #00d4ff, #0099cc) !important;
    color: #000 !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 10px 24px !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    box-shadow: 0 8px 24px rgba(0,212,255,0.25) !important;
    transform: translateY(-1px) !important;
}

/* ─ Radio ─ */
.stRadio > div { gap: 8px; }
.stRadio label {
    background: #131c2e !important;
    border: 1px solid #1e2d45 !important;
    border-radius: 10px !important;
    padding: 10px 16px !important;
    color: #e2e8f0 !important;
    cursor: pointer !important;
    transition: all 0.2s !important;
}

/* ─ Text input / textarea ─ */
.stTextInput input, .stTextArea textarea {
    background: #1a2235 !important;
    border: 1px solid #1e2d45 !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #7c3aed !important;
    box-shadow: 0 0 0 2px rgba(124,58,237,0.15) !important;
}

/* ─ Selectbox ─ */
.stSelectbox div[data-baseweb="select"] > div {
    background: #1a2235 !important;
    border: 1px solid #1e2d45 !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

/* ─ File uploader ─ */
[data-testid="stFileUploader"] {
    background: #131c2e !important;
    border: 2px dashed #1e2d45 !important;
    border-radius: 16px !important;
}

/* ─ Metric ─ */
[data-testid="stMetric"] {
    background: #131c2e;
    border: 1px solid #1e2d45;
    border-radius: 14px;
    padding: 16px 20px;
}
[data-testid="stMetricLabel"] { color: #64748b !important; font-size: 11px !important; letter-spacing: 1px; text-transform: uppercase; }
[data-testid="stMetricValue"] { color: #fff !important; font-family: 'Syne', sans-serif !important; font-weight: 800 !important; }

/* ─ Divider ─ */
hr { border-color: #1e2d45 !important; }

/* ─ Cards ─ */
.scy-card {
    background: #131c2e;
    border: 1px solid #1e2d45;
    border-radius: 16px;
    padding: 28px;
    margin-bottom: 16px;
}
.scy-card-title {
    font-family: 'Syne', sans-serif;
    font-size: 18px;
    font-weight: 700;
    color: #fff;
    margin-bottom: 10px;
}

/* ─ Flashcard ─ */
.flashcard {
    background: linear-gradient(135deg, #1a2235, #0d1526);
    border: 1px solid #1e2d45;
    border-radius: 20px;
    padding: 48px 36px;
    text-align: center;
    min-height: 240px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    margin-bottom: 20px;
    cursor: pointer;
    transition: all 0.3s;
}
.flashcard.answer {
    background: linear-gradient(135deg, rgba(124,58,237,0.15), rgba(0,212,255,0.08));
    border-color: rgba(124,58,237,0.3);
}
.flashcard-label {
    font-size: 10px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #64748b;
    margin-bottom: 16px;
}
.flashcard-text {
    font-family: 'Syne', sans-serif;
    font-size: 20px;
    font-weight: 700;
    color: #fff;
    line-height: 1.4;
}
.flashcard-subtext {
    font-size: 14px;
    color: #94a3b8;
    margin-top: 12px;
    font-weight: 300;
}

/* ─ Page title ─ */
.page-title {
    font-family: 'Syne', sans-serif;
    font-size: 28px;
    font-weight: 800;
    color: #fff;
    margin-bottom: 4px;
}
.page-sub {
    font-size: 14px;
    color: #64748b;
    margin-bottom: 28px;
}

/* ─ Tag ─ */
.tag {
    display: inline-block;
    font-size: 11px;
    border-radius: 20px;
    padding: 3px 10px;
    font-weight: 500;
    margin-left: 8px;
}

/* ─ Option buttons ─ */
.option-correct { color: #10b981 !important; border-color: #10b981 !important; }
.option-wrong   { color: #ef4444 !important; border-color: #ef4444 !important; }

/* ─ Progress bar ─ */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #00d4ff, #7c3aed) !important;
    border-radius: 4px !important;
}

/* ─ Hero banner ─ */
.hero {
    background: linear-gradient(135deg, #1a2235 0%, #0f1829 100%);
    border: 1px solid #1e2d45;
    border-radius: 20px;
    padding: 48px;
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
}
.hero-eyebrow {
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #00d4ff;
    margin-bottom: 10px;
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 34px;
    font-weight: 800;
    color: #fff;
    line-height: 1.2;
    margin-bottom: 12px;
}
.hero-title span {
    background: linear-gradient(135deg, #00d4ff, #7c3aed);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.hero-sub {
    color: #64748b;
    font-size: 15px;
    font-weight: 300;
    line-height: 1.6;
    max-width: 500px;
}
</style>
""", unsafe_allow_html=True)


# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:24px 20px 16px; border-bottom:1px solid #1e2d45;">
        <div style="display:flex;align-items:center;gap:10px;">
            <div style="width:38px;height:38px;background:linear-gradient(135deg,#00d4ff,#7c3aed);
                        border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:18px;">📚</div>
            <div>
                <div style="font-family:'Syne',sans-serif;font-weight:800;font-size:16px;color:#fff;">SCY Study Hub</div>
                <div style="font-size:10px;color:#64748b;letter-spacing:1px;text-transform:uppercase;">100-Level Engineering</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='padding:16px 4px 4px;'>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:10px;letter-spacing:1.5px;text-transform:uppercase;color:#64748b;padding-left:4px;margin-bottom:8px;'>Select Course</div>", unsafe_allow_html=True)

    course = st.selectbox("", COURSES, index=COURSES.index(st.session_state.course), label_visibility="collapsed")
    if course != st.session_state.course:
        st.session_state.course = course
        st.session_state.card_index = 0
        st.session_state.card_flipped = False
        st.session_state.cbt_started = False
        st.session_state.cbt_submitted = False
        st.session_state.cbt_answers = {}
        st.session_state.cbt_q_index = 0
        st.rerun()
    st.session_state.course = course

    st.markdown("<hr style='margin:16px 0;'>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:10px;letter-spacing:1.5px;text-transform:uppercase;color:#64748b;padding-left:4px;margin-bottom:8px;'>Navigate</div>", unsafe_allow_html=True)

    pages = {
        "🏠  Home":        "Home",
        "📄  Read PDFs":   "Reader",
        "🃏  Flashcards":  "Flashcards",
        "📝  Summary":     "Summary",
        "🎯  CBT Mode":    "CBT",
    }

    for label, pid in pages.items():
        active = st.session_state.page == pid
        if st.button(label, key=f"nav_{pid}", use_container_width=True,
                     type="primary" if active else "secondary"):
            st.session_state.page = pid
            st.session_state.card_flipped = False
            st.rerun()

    st.markdown("<hr style='margin:16px 0;'>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:10px;letter-spacing:1.5px;text-transform:uppercase;color:#64748b;margin-bottom:6px;'>Study Progress</div>", unsafe_allow_html=True)
    st.progress(0.62)
    st.markdown("<div style='font-size:12px;color:#64748b;'>62% complete this week</div>", unsafe_allow_html=True)


# ── HELPER ────────────────────────────────────────────────────────────────────
def get_course_key(course):
    return course.replace(" ", "_")

def section_header(title, subtitle=""):
    st.markdown(f"<div class='page-title'>{title}</div>", unsafe_allow_html=True)
    if subtitle:
        st.markdown(f"<div class='page-sub'>{subtitle}</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: HOME
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.page == "Home":
    color = COURSE_COLORS.get(st.session_state.course, "#00d4ff")

    st.markdown(f"""
    <div class='hero'>
        <div class='hero-eyebrow'>SCY Intelligence · Study Hub</div>
        <div class='hero-title'>Master Your<br><span>100-Level Courses</span></div>
        <div class='hero-sub'>
            Read PDFs, build flashcards, review summaries, and test yourself
            with CBT practice — all in one place. Currently studying
            <strong style='color:{color};'>{st.session_state.course}</strong>.
        </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📄 PDFs Loaded",   "12", "Across 5 courses")
    c2.metric("🃏 Flashcards",    "84", "36 mastered")
    c3.metric("🎯 CBT Score",     "76%", "+4% last attempt")
    c4.metric("🔥 Study Streak",  "5 days", "Keep it up!")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div style='font-family:Syne,sans-serif;font-size:18px;font-weight:700;color:#fff;margin-bottom:16px;'>Study Modes</div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class='scy-card' style='border-top:2px solid #00d4ff;cursor:pointer;'>
            <div style='font-size:28px;margin-bottom:12px;'>📄</div>
            <div class='scy-card-title'>Read PDFs</div>
            <div style='font-size:13px;color:#64748b;line-height:1.5;'>Upload and view your course materials with a clean reader.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open PDF Reader", key="go_reader"):
            st.session_state.page = "Reader"; st.rerun()

        st.markdown("""
        <div class='scy-card' style='border-top:2px solid #10b981;cursor:pointer;margin-top:8px;'>
            <div style='font-size:28px;margin-bottom:12px;'>📝</div>
            <div class='scy-card-title'>Summary Notes</div>
            <div style='font-size:13px;color:#64748b;line-height:1.5;'>Read condensed topic summaries. Add your own notes.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Summary", key="go_summary"):
            st.session_state.page = "Summary"; st.rerun()

    with col2:
        st.markdown("""
        <div class='scy-card' style='border-top:2px solid #7c3aed;cursor:pointer;'>
            <div style='font-size:28px;margin-bottom:12px;'>🃏</div>
            <div class='scy-card-title'>Flashcards</div>
            <div style='font-size:13px;color:#64748b;line-height:1.5;'>Flip through cards or create your own for active recall.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Flashcards", key="go_flash"):
            st.session_state.page = "Flashcards"; st.rerun()

        st.markdown("""
        <div class='scy-card' style='border-top:2px solid #f59e0b;cursor:pointer;margin-top:8px;'>
            <div style='font-size:28px;margin-bottom:12px;'>🎯</div>
            <div class='scy-card-title'>CBT Practice</div>
            <div style='font-size:13px;color:#64748b;line-height:1.5;'>Timed multiple-choice exams. Track score and improve.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open CBT", key="go_cbt"):
            st.session_state.page = "CBT"; st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: PDF READER
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "Reader":
    section_header("📄 Read PDFs", f"Upload your {st.session_state.course} materials")

    uploaded_files = st.file_uploader(
        "Upload PDFs",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

    if uploaded_files:
        for i, f in enumerate(uploaded_files):
            col1, col2, col3 = st.columns([5, 1, 1])
            with col1:
                st.markdown(f"""
                <div style='background:#131c2e;border:1px solid #1e2d45;border-radius:10px;
                            padding:14px 18px;display:flex;align-items:center;gap:12px;'>
                    <span style='font-size:20px;'>📕</span>
                    <span style='font-size:14px;font-weight:500;color:#e2e8f0;'>{f.name}</span>
                    <span style='font-size:12px;color:#64748b;margin-left:auto;'>{round(f.size/1024/1024, 1)} MB</span>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        selected = st.selectbox("Select a PDF to view", [f.name for f in uploaded_files])
        pdf_file = next((f for f in uploaded_files if f.name == selected), None)

        if pdf_file:
            b64 = base64.b64encode(pdf_file.read()).decode("utf-8")
            st.markdown(f"""
            <iframe src="data:application/pdf;base64,{b64}"
                    width="100%" height="700px"
                    style="border:1px solid #1e2d45;border-radius:14px;background:#fff;">
            </iframe>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style='border:2px dashed #1e2d45;border-radius:16px;padding:60px;text-align:center;'>
            <div style='font-size:40px;margin-bottom:16px;'>📂</div>
            <div style='font-family:Syne,sans-serif;font-size:18px;font-weight:700;color:#fff;margin-bottom:8px;'>
                No PDFs uploaded yet
            </div>
            <div style='font-size:13px;color:#64748b;'>Use the uploader above to add your course PDFs</div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: FLASHCARDS
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "Flashcards":
    section_header("🃏 Flashcards", f"Active recall for {st.session_state.course}")

    ck = get_course_key(st.session_state.course)

    # Combine admin + user cards
    admin_cards = flashcards_data.get(ck, [])
    user_cards  = user_cards_data.get(ck, [])
    all_cards   = admin_cards + user_cards

    if all_cards:
        idx = st.session_state.card_index % len(all_cards)
        card = all_cards[idx]
        flipped = st.session_state.card_flipped

        # Counter
        st.markdown(f"""
        <div style='text-align:center;font-size:13px;color:#64748b;margin-bottom:12px;'>
            Card <strong style='color:#e2e8f0;'>{idx+1}</strong> of {len(all_cards)}
        </div>
        """, unsafe_allow_html=True)

        # Card display
        if not flipped:
            st.markdown(f"""
            <div class='flashcard'>
                <div class='flashcard-label'>Question</div>
                <div class='flashcard-text'>{card['question']}</div>
                <div class='flashcard-subtext'>Click "Reveal Answer" to flip</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class='flashcard answer'>
                <div class='flashcard-label'>Answer</div>
                <div class='flashcard-text'>{card['answer']}</div>
            </div>
            """, unsafe_allow_html=True)

        # Controls
        c1, c2, c3 = st.columns([1, 1, 1])
        with c1:
            if st.button("← Previous", use_container_width=True):
                st.session_state.card_index = (idx - 1) % len(all_cards)
                st.session_state.card_flipped = False
                st.rerun()
        with c2:
            label = "Hide Answer" if flipped else "Reveal Answer"
            if st.button(label, use_container_width=True):
                st.session_state.card_flipped = not flipped
                st.rerun()
        with c3:
            if st.button("Next →", use_container_width=True):
                st.session_state.card_index = (idx + 1) % len(all_cards)
                st.session_state.card_flipped = False
                st.rerun()
    else:
        st.info(f"No flashcards yet for {st.session_state.course}. Add some below!")

    # Add own flashcard
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<div style='font-family:Syne,sans-serif;font-size:18px;font-weight:700;color:#fff;margin-bottom:16px;'>➕ Add Your Own Card</div>", unsafe_allow_html=True)

    q = st.text_area("Question", placeholder="Type your question here...", key="new_q")
    a = st.text_area("Answer",   placeholder="Type the answer here...",   key="new_a")

    if st.button("💾 Save Flashcard"):
        if q.strip() and a.strip():
            if ck not in user_cards_data:
                user_cards_data[ck] = []
            user_cards_data[ck].append({"question": q.strip(), "answer": a.strip()})
            save_json("user_cards.json", user_cards_data)
            st.success("✅ Flashcard saved!")
            st.rerun()
        else:
            st.warning("Please fill in both question and answer.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "Summary":
    section_header("📝 Summary Notes", f"Key topics for {st.session_state.course}")

    ck = get_course_key(st.session_state.course)
    topics = summaries_data.get(ck, [])

    if topics:
        for i, topic in enumerate(topics):
            with st.expander(f"📌 {topic['title']}", expanded=(i == 0)):
                st.markdown(f"""
                <div style='font-size:14px;color:#94a3b8;line-height:1.8;font-weight:300;'>
                    {topic['content']}
                </div>
                """, unsafe_allow_html=True)
                if "key_points" in topic:
                    st.markdown("<br>**Key Points:**", unsafe_allow_html=False)
                    for pt in topic["key_points"]:
                        st.markdown(f"- {pt}")
    else:
        st.info(f"No summaries yet for {st.session_state.course}.")

    # My Notes
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<div style='font-family:Syne,sans-serif;font-size:18px;font-weight:700;color:#fff;margin-bottom:16px;'>📓 My Notes</div>", unsafe_allow_html=True)

    existing_note = user_notes_data.get(ck, "")
    note = st.text_area("Your notes", value=existing_note, height=200,
                         placeholder="Write your own notes, formulas, or reminders here...",
                         label_visibility="collapsed")

    if st.button("💾 Save Notes"):
        user_notes_data[ck] = note
        save_json("user_notes.json", user_notes_data)
        st.success("✅ Notes saved!")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: CBT
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "CBT":
    section_header("🎯 CBT Practice", f"{st.session_state.course} · Multiple Choice Exam")

    ck = get_course_key(st.session_state.course)
    questions = questions_data.get(ck, [])

    if not questions:
        st.info(f"No CBT questions yet for {st.session_state.course}.")
    elif not st.session_state.cbt_started:
        # START SCREEN
        st.markdown(f"""
        <div class='scy-card' style='text-align:center;padding:48px;'>
            <div style='font-size:48px;margin-bottom:16px;'>🎯</div>
            <div style='font-family:Syne,sans-serif;font-size:24px;font-weight:800;color:#fff;margin-bottom:8px;'>
                Ready for {st.session_state.course} CBT?
            </div>
            <div style='font-size:14px;color:#64748b;margin-bottom:4px;'>{len(questions)} Questions · 15 Minutes</div>
            <div style='font-size:13px;color:#64748b;'>Answer all questions, then submit to see your score.</div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("▶️  Start Exam", use_container_width=True):
                st.session_state.cbt_started   = True
                st.session_state.cbt_submitted = False
                st.session_state.cbt_answers   = {}
                st.session_state.cbt_q_index   = 0
                st.rerun()

    elif st.session_state.cbt_submitted:
        # RESULTS SCREEN
        correct = sum(
            1 for i, q in enumerate(questions)
            if st.session_state.cbt_answers.get(i) == q["answer"]
        )
        total  = len(questions)
        pct    = int(correct / total * 100)
        grade  = "A" if pct>=70 else "B" if pct>=60 else "C" if pct>=50 else "F"
        color  = "#10b981" if pct>=50 else "#ef4444"

        st.markdown(f"""
        <div class='scy-card' style='text-align:center;padding:48px;border-top:3px solid {color};'>
            <div style='font-size:48px;margin-bottom:12px;'>{"🏆" if pct>=70 else "📊"}</div>
            <div style='font-family:Syne,sans-serif;font-size:52px;font-weight:800;color:{color};'>{pct}%</div>
            <div style='font-family:Syne,sans-serif;font-size:20px;color:#fff;margin:8px 0;'>Grade: {grade}</div>
            <div style='font-size:14px;color:#64748b;'>{correct} correct out of {total} questions</div>
        </div>
        """, unsafe_allow_html=True)

        # Review answers
        st.markdown("<br>**Review Answers:**")
        for i, q in enumerate(questions):
            user_ans = st.session_state.cbt_answers.get(i, "Not answered")
            correct_ans = q["answer"]
            is_correct = user_ans == correct_ans
            icon = "✅" if is_correct else "❌"
            with st.expander(f"{icon} Q{i+1}: {q['question'][:60]}..."):
                st.markdown(f"**Your answer:** {user_ans}")
                st.markdown(f"**Correct answer:** {correct_ans}")
                if "explanation" in q:
                    st.markdown(f"**Explanation:** {q['explanation']}")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Retry Exam", use_container_width=True):
                st.session_state.cbt_started   = True
                st.session_state.cbt_submitted = False
                st.session_state.cbt_answers   = {}
                st.session_state.cbt_q_index   = 0
                st.rerun()
        with col2:
            if st.button("🏠 Back to Home", use_container_width=True):
                st.session_state.cbt_started   = False
                st.session_state.cbt_submitted = False
                st.session_state.page          = "Home"
                st.rerun()

    else:
        # EXAM IN PROGRESS
        q_idx     = st.session_state.cbt_q_index
        total_q   = len(questions)
        q         = questions[q_idx]

        # Progress bar
        st.progress((q_idx) / total_q)
        st.markdown(f"""
        <div style='display:flex;justify-content:space-between;font-size:13px;color:#64748b;margin-bottom:20px;'>
            <span>Question {q_idx+1} of {total_q}</span>
            <span>{st.session_state.course}</span>
        </div>
        """, unsafe_allow_html=True)

        # Question
        st.markdown(f"""
        <div class='scy-card'>
            <div style='font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:#00d4ff;margin-bottom:10px;'>
                Question {str(q_idx+1).zfill(2)}
            </div>
            <div style='font-family:Syne,sans-serif;font-size:19px;font-weight:600;color:#fff;line-height:1.5;'>
                {q['question']}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Options
        prev_answer = st.session_state.cbt_answers.get(q_idx)
        options = q["options"]
        selected = st.radio("Choose your answer:", options,
                            index=options.index(prev_answer) if prev_answer in options else 0,
                            key=f"q_{q_idx}")
        st.session_state.cbt_answers[q_idx] = selected

        # Navigation
        col1, col2, col3 = st.columns([1, 2, 1])
        with col1:
            if q_idx > 0:
                if st.button("← Previous", use_container_width=True):
                    st.session_state.cbt_q_index -= 1
                    st.rerun()
        with col3:
            if q_idx < total_q - 1:
                if st.button("Next →", use_container_width=True):
                    st.session_state.cbt_q_index += 1
                    st.rerun()
            else:
                if st.button("✅ Submit Exam", use_container_width=True):
                    st.session_state.cbt_submitted = True
                    st.rerun()

        # Answer tracker
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("<div style='font-size:12px;color:#64748b;margin-bottom:8px;'>Question tracker:</div>", unsafe_allow_html=True)
        num_cols = min(total_q, 10)
        cols = st.columns(num_cols)
        for i in range(total_q):
            answered = i in st.session_state.cbt_answers
            current  = i == q_idx
            color    = "#00d4ff" if current else ("#10b981" if answered else "#1e2d45")
            cols[i % num_cols].markdown(
                f"<div style='width:28px;height:28px;border-radius:6px;background:{color};"
                f"display:flex;align-items:center;justify-content:center;"
                f"font-size:11px;font-weight:700;color:#fff;'>{i+1}</div>",
                unsafe_allow_html=True
            )
