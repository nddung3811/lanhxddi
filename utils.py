import json
from pathlib import Path
import streamlit as st


EXAM_DIR = Path(__file__).resolve().parent / "exams"


def load_exam_list():
    return sorted(path.name for path in EXAM_DIR.glob("*.json") if path.is_file())


def load_exam(filename):
    with (EXAM_DIR / filename).open(encoding="utf-8") as f:
        return json.load(f)


def clear_answers():
    for k in list(st.session_state.keys()):
        if k.startswith("q_"):
            del st.session_state[k]
    st.session_state.pop("last_result", None)
