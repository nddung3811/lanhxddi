import json
import os
import streamlit as st


EXAM_DIR = "exams"


def load_exam_list():
    return [f for f in os.listdir(EXAM_DIR) if f.endswith(".json")]


def load_exam(filename):
    with open(os.path.join(EXAM_DIR, filename), "r", encoding="utf-8") as f:
        return json.load(f)


def clear_answers():
    for k in list(st.session_state.keys()):
        if k.startswith("q_"):
            del st.session_state[k]
    st.session_state.pop("last_result", None)
