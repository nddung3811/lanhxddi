import random
import streamlit as st
from grading import grade_exam
from utils import load_exam_list, load_exam, clear_answers
import streamlit.components.v1 as components


def safe_reset_exam_state():
    keys_to_remove = [
        k for k in st.session_state.keys()
        if k.startswith("q_")
        or k in ["last_result", "question_order", "shuffle_enabled"]
    ]
    for k in keys_to_remove:
        del st.session_state[k]
# ===== RESET PHẢI Ở ĐÂY =====
if "need_reset" not in st.session_state:
    st.session_state.need_reset = False

if st.session_state.need_reset:
    safe_reset_exam_state()
    st.session_state.need_reset = False

st.set_page_config(page_title="Thi Trắc Nghiệm", layout="wide")
st.markdown('<div id="top"></div>', unsafe_allow_html=True)

if "exam_version" not in st.session_state:
    st.session_state.exam_version = 0

st.markdown("""
<style>
    /* --- FONTS & GENERAL --- */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        color: #1f2937;
        font-size: 17px; /* Tăng cỡ chữ tổng thể */
    }

    .stApp {
        background-color: #f8fafc; /* Nền xám cực nhạt dễ chịu */
    }

    /* --- HEADER --- */
    h1 {
        color: #1e3a8a; /* Xanh Navy đậm */
        font-weight: 800;
        text-align: center;
        padding-bottom: 1rem;
        border-bottom: 2px solid #e2e8f0;
        margin-bottom: 2rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* --- INPUT LABELS (Bỏ icon, chữ to, đậm) --- */
    .stSelectbox label, .stRadio label, .stCheckbox label {
        font-size: 18px !important;
        font-weight: 600 !important;
        color: #334155 !important;
    }

    /* --- QUESTION CARD --- */
    .question-card {
        background-color: white;
        padding: 30px; /* Padding rộng hơn */
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        margin-bottom: 30px;
        border-left: 6px solid #2563eb; /* Thanh màu xanh bên trái */
    }

    .question-header {
        font-size: 20px;
        font-weight: 700;
        color: #1e3a8a;
        margin-bottom: 15px;
    }

    .question-content {
        font-size: 18px;
        line-height: 1.6;
        margin-bottom: 20px;
        color: #0f172a;
    }

    /* --- RADIO/CHECKBOX STYLING --- */
    /* Làm cho các lựa chọn thoáng hơn */
    .stRadio > div[role="radiogroup"] > label {
        background: #f1f5f9;
        padding: 12px 20px;
        border-radius: 8px;
        margin-bottom: 8px;
        border: 1px solid transparent;
        transition: all 0.2s;
    }

    .stRadio > div[role="radiogroup"] > label:hover {
        background: #e2e8f0;
        border-color: #cbd5e1;
    }

    /* --- NAVIGATION PANEL (STICKY) --- */
    .nav-container {
        position: sticky;
        top: 2rem;
        background: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.05);
        border: 1px solid #e2e8f0;
    }

    .nav-title {
        font-weight: 700;
        font-size: 16px;
        color: #475569;
        margin-bottom: 15px;
        text-transform: uppercase;
    }

    .nav-grid {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 10px;

        max-height: 420px;   /* ← QUAN TRỌNG */
        overflow-y: auto;   /* ← QUAN TRỌNG */
    }

    .nav-item {
        display: flex;
        align-items: center;
        justify-content: center;
        height: 40px; /* Ô to hơn */
        border-radius: 6px;
        font-size: 16px;
        font-weight: 600;
        text-decoration: none;
        color: #64748b;
        background-color: #f1f5f9;
        transition: all 0.2s;
    }

    .nav-item:hover {
        background-color: #cbd5e1;
        color: #1e293b;
    }

    .nav-item.done {
        background-color: #10b981; /* Xanh lá */
        color: white;
    }

    .nav-item.active {
        background-color: #2563eb; /* Xanh dương đậm */
        color: white;
        box-shadow: 0 4px 6px rgba(37, 99, 235, 0.3);
    }

    /* --- BADGES & ALERTS --- */
    .status-badge {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 15px;
        margin-top: 10px;
    }
    .status-correct { background: #dcfce7; color: #166534; border: 1px solid #86efac; }
    .status-wrong { background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }

    /* --- BUTTONS --- */
    .stButton > button {
        font-size: 16px;
        padding: 0.6rem 1rem;
        border-radius: 8px;
        font-weight: 600;
    }
    /* ================= MOBILE FIRST ================= */
    @media (max-width: 768px) {
    
        html, body, [class*="css"] {
            font-size: 15px;
        }
    
        .question-card {
            padding: 16px;
            margin-bottom: 18px;
            border-left-width: 4px;
        }
    
        .question-header {
            font-size: 18px;
        }
    
        .question-content {
            font-size: 16px;
        }
    
        /* ẨN NAV BÊN PHẢI TRÊN MOBILE */
        .desktop-nav {
            display: none !important;
        }
    
        /* NAV TRONG EXPANDER */
        .mobile-nav {
            display: block;
            margin-bottom: 16px;
        }
    
        .nav-grid {
            grid-template-columns: repeat(4, 1fr);
            max-height: none;
        }
    }
    
    /* ================= DESKTOP ================= */
    @media (min-width: 769px) {
        .mobile-nav {
            display: none;
        }
    }
    /* ====== ẨN EXPANDER TRÊN DESKTOP ====== */
    @media (min-width: 769px) {
        div[data-testid="stExpander"] {
            display: none !important;
        }
    }
        :root {
        color-scheme: light only;
    }
    
    input, textarea, select, button {
        color-scheme: light;
    }
    
    input[type="radio"],
    input[type="checkbox"] {
        accent-color: #2563eb;
    }
    /* ===== STICKY ACTION BAR ===== */
    .sticky-footer {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
    
        background: white;
        border-top: 1px solid #e5e7eb;
        box-shadow: 0 -2px 8px rgba(0,0,0,0.06);
    
        padding: 12px 20px;
        z-index: 999;
    }
    
    /* Chừa chỗ cho footer */
    .main-content-padding {
        padding-bottom: 90px;
    }
    
    /* Mobile tối ưu */
    @media (max-width: 768px) {
        .sticky-footer {
            padding: 10px 14px;
        }
    }
    /* ===== STREAMLIT STICKY FOOTER (ĐÚNG CÁCH) ===== */
    div[data-testid="stVerticalBlock"]:has(> div.footer-actions) {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
    
        background: #ffffff;
        border-top: 1px solid #e5e7eb;
        box-shadow: 0 -2px 8px rgba(0,0,0,0.06);
    
        padding: 12px 20px;
        z-index: 999;
    }


</style>
""", unsafe_allow_html=True)

# ----------------- HEADER & CONFIG -----------------
st.title("HỆ THỐNG THI TRẮC NGHIỆM")

with st.container():
    # Sử dụng container để gom nhóm điều khiển
    col1, col2 = st.columns([1, 2])

    with col1:
        exam_files = load_exam_list()
        if not exam_files:
            st.warning("Chưa có bộ đề JSON trong thư mục exams.")
            st.stop()
        # Bỏ icon trong label
        selected_exam = st.selectbox("Chọn bộ đề thi", exam_files)

    with col2:
        # Bỏ icon trong label
        mode = st.radio(
            "Chế độ làm bài",
            ["Luyện tập (hiện kết quả)", "Thi (ẩn kết quả)"],
            horizontal=True
        )
        shuffle_questions = st.checkbox(
            "Xáo thứ tự câu hỏi",
            value=False,
            help="Bật để trộn thứ tự câu hỏi mỗi lần làm bài"
        )
with st.sidebar:
    components.html(
        """
        <div style="display:flex;flex-direction:column;gap:10px;padding:10px;">
            <a href="#top"
               style="padding:10px;background:#2563eb;color:white;
                      border-radius:8px;text-decoration:none;
                      text-align:center;font-weight:600;">
                Lên đầu trang
            </a>

            <a href="#bottom"
               style="padding:10px;background:#6b7280;color:white;
                      border-radius:8px;text-decoration:none;
                      text-align:center;font-weight:600;">
                Xuống cuối trang
            </a>
        </div>
        """,
        height=140
    )


# Logic tải đề (Giữ nguyên)
if "current_exam" not in st.session_state:
    st.session_state.current_exam = None

if selected_exam != st.session_state.current_exam:
    try:
        st.session_state.questions = load_exam(selected_exam)
    except (OSError, ValueError) as error:
        st.error(f"Không thể tải bộ đề: {error}")
        st.stop()
    st.session_state.current_exam = selected_exam
    clear_answers()

questions = st.session_state.get("questions")
if not questions:
    st.stop()

if (
    "question_order" not in st.session_state
    or st.session_state.get("shuffle_enabled") != shuffle_questions
    or len(st.session_state.question_order) != len(questions)
):

    n = len(questions)
    st.session_state.question_order = list(range(n))

    if shuffle_questions:
        random.shuffle(st.session_state.question_order)

    st.session_state.shuffle_enabled = shuffle_questions

instant_feedback = mode.startswith("Luyện")
if instant_feedback:
    show_answer = st.checkbox("Hiển thị đáp án chi tiết")  # Bỏ icon
else:
    show_answer = False

st.markdown("<br>", unsafe_allow_html=True)  # Khoảng cách


# ----------------- LOGIC CHECK DONE -----------------


def is_answered(i, q):
    if q.get("type", "single") == "single":
        return st.session_state.get(f"q_{i}") is not None
    return any(
        st.session_state.get(f"q_{i}_opt_{j}", False)
        for j in range(len(q["options"]))
    )
def render_nav():
    nav_html = ['<div class="nav-container">']
    nav_html.append('<div class="nav-title">Danh sách câu hỏi</div>')
    nav_html.append('<div class="nav-grid">')

    for display_idx, real_idx in enumerate(st.session_state.question_order):
        q = questions[real_idx]
        answered = is_answered(real_idx, q)
        css_class = "nav-item done" if answered else "nav-item"

        nav_html.append(
            f'<a href="#q{real_idx}" class="{css_class}">{display_idx + 1}</a>'
        )

    nav_html.append('</div></div>')
    return "".join(nav_html)


# ----------------- LAYOUT CHÍNH -----------------
with st.expander(" Danh sách câu hỏi", expanded=False):
    st.markdown(render_nav(), unsafe_allow_html=True)


col_main, col_side = st.columns([3, 1])

# ================= PANEL BÊN PHẢI (NAV) =================
with col_side:
    st.markdown(
        f'<div class="desktop-nav">{render_nav()}</div>',
        unsafe_allow_html=True
    )

    if "last_result" in st.session_state:
        res = st.session_state.last_result
        st.markdown(
            f"""
            <div style="margin-top: 20px; padding: 15px; background: white;
                        border-radius: 12px; border: 1px solid #e2e8f0;
                        text-align: center;">
                <div style="color: #64748b; font-size: 14px;">KẾT QUẢ</div>
                <div style="font-size: 28px; font-weight: 800; color: #1e3a8a;">
                    {res['total']:.2f} / {len(questions)}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


# ================= MAIN CONTENT (CÂU HỎI) =================
with col_main:
    st.markdown('<div class="main-content-padding">', unsafe_allow_html=True)
    for display_idx, real_idx in enumerate(st.session_state.question_order):
        q = questions[real_idx]

        # Anchor div để scroll
        st.markdown(
            f'<div id="q{real_idx}" style="scroll-margin-top: 100px;"></div>',
            unsafe_allow_html=True
        )

        # Bắt đầu Card
        st.markdown('<div class="question-card">', unsafe_allow_html=True)

        # Header + Nội dung
        st.markdown(
            f'<div class="question-header">Câu {display_idx + 1}</div>',
            unsafe_allow_html=True
        )
        st.markdown(
            f'<div class="question-content">{q["question"]}</div>',
            unsafe_allow_html=True
        )

        options = q["options"]
        correct = q["correct_answers"]

        # Widgets
        if q.get("type", "single") == "single":
            choice = st.radio(
                "Chọn đáp án:",
                options,
                key=f"q_{real_idx}_v{st.session_state.exam_version}",
                index=None,
                label_visibility="collapsed"
            )

            if instant_feedback and choice is not None:
                idx = options.index(choice)
                if idx in correct:
                    st.markdown('<div class="status-badge status-correct">Chính xác</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="status-badge status-wrong">Sai rồi</div>', unsafe_allow_html=True)

        else:
            st.markdown('<i style="color:#64748b; font-size: 15px;">(Chọn nhiều đáp án)</i>', unsafe_allow_html=True)
            selected = []
            for j, opt in enumerate(options):
                if st.checkbox(
                        opt,
                        key=f"q_{real_idx}_opt_{j}_v{st.session_state.exam_version}"
                ):
                    selected.append(j)

            if instant_feedback and selected:
                if set(selected) == set(correct):
                    st.markdown('<div class="status-badge status-correct">Chính xác</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="status-badge status-wrong">Chưa chính xác</div>', unsafe_allow_html=True)

        # Hiển thị đáp án
        if show_answer:
            ans_str = ", ".join(options[j] for j in correct)
            st.markdown(
                f"""
                <div style="margin-top: 15px; padding: 15px; background: #eff6ff; border-radius: 8px; color: #1e40af;">
                    <strong>Đáp án đúng:</strong> {ans_str}
                </div>
                """,
                unsafe_allow_html=True
            )

        # Đóng Card
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div id="bottom"></div>', unsafe_allow_html=True)

# ----------------- FOOTER -----------------
footer = st.container()
with footer:
    st.markdown('<div class="footer-actions"></div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])

    with col1:
        if st.button(" Làm lại từ đầu", use_container_width=True):
            st.session_state.exam_version += 1
            st.session_state.pop("last_result", None)
            st.rerun()

    with col2:
        if st.button(" Nộp bài", type="primary", use_container_width=True):
            total, detail = grade_exam(questions)
            st.session_state.last_result = {
                "total": total,
                "detail": detail
            }
            st.balloons()
            st.rerun()
