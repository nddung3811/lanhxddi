import streamlit as st


def grade_exam(questions):
    detail_scores = []
    total_score = 0.0

    for i, q in enumerate(questions):
        q_type = q.get("type", "single")
        options = q["options"]
        correct = set(q["correct_answers"])

        if q_type == "single":
            user_choice = st.session_state.get(f"q_{i}")
            if user_choice is None:
                score = 0
                user_indices = []
            else:
                idx = options.index(user_choice)
                user_indices = [idx]
                score = 1 if idx in correct else 0

        else:
            user_indices = [
                j for j in range(len(options))
                if st.session_state.get(f"q_{i}_opt_{j}", False)
            ]
            true_sel = len(correct & set(user_indices))
            false_sel = len(set(user_indices) - correct)
            score = max(0, (true_sel - false_sel) / len(correct))

        total_score += score
        detail_scores.append({
            "id": q.get("id", i + 1),
            "question": q["question"],
            "options": options,
            "user_indices": user_indices,
            "correct_indices": list(correct),
            "score": score,
            "explanations": q.get("explanations", [])
        })

    return total_score, detail_scores
