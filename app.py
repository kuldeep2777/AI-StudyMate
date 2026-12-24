
import streamlit as st
import re
import random
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4


# Page Configuration
st.set_page_config(
    page_title="AI StudyMate",
    page_icon="📚",
    layout="wide"
)


# Dashboard Data
if "quiz_attempts" not in st.session_state:
    st.session_state.quiz_attempts = 0

if "last_score" not in st.session_state:
    st.session_state.last_score = None

if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""


# PDF Function
def create_pdf(topic, level, content):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph("AI StudyMate - Lesson Notes", styles["Title"])
    )

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph("Topic: " + escape(topic), styles["Heading2"])
    )

    elements.append(
        Paragraph("Study Level: " + escape(level), styles["Normal"])
    )

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph("Lesson Notes", styles["Heading2"])
    )

    for paragraph in content.split("\n"):

        if paragraph.strip():

            safe_text = escape(paragraph.strip())

            elements.append(
                Paragraph(safe_text, styles["BodyText"])
            )

            elements.append(Spacer(1, 8))

    pdf.build(elements)

    buffer.seek(0)

    return buffer.getvalue()


# Main Heading
st.title("📚 AI StudyMate")

st.subheader("Lesson Notes & Quiz Generator")

st.write(
    "Create study notes and practice quizzes from your lesson."
)


# Student Dashboard
st.divider()

st.header("📊 Student Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Quiz Attempts",
        st.session_state.quiz_attempts
    )

with col2:
    st.metric(
        "Last Quiz Score",
        st.session_state.last_score
        if st.session_state.last_score is not None
        else "Not Attempted"
    )

with col3:
    st.metric(
        "Last Study Topic",
        st.session_state.last_topic
        if st.session_state.last_topic
        else "No Topic Yet"
    )

st.divider()


# Lesson Input
topic = st.text_input(
    "Enter your lesson topic",
    placeholder="Example: Artificial Intelligence"
)

level = st.selectbox(
    "Select your study level",
    ["School", "College", "Beginner", "Advanced"]
)

content = st.text_area(
    "Paste your lesson content here",
    height=220,
    placeholder="Paste your textbook or lesson content..."
)


# Notes Generator
if st.button("📖 Generate Lesson Notes"):

    if not topic.strip() or not content.strip():

        st.warning("Please enter topic and lesson content.")

    else:

        st.success("Your study notes are ready!")

        st.header(topic)

        st.caption("Study Level: " + level)

        st.subheader("📚 Lesson Notes")

        for paragraph in content.split("\n"):

            if paragraph.strip():
                st.write("• " + paragraph.strip())

        pdf_file = create_pdf(topic, level, content)

        st.download_button(
            label="📄 Download Notes as PDF",
            data=pdf_file,
            file_name="AI_StudyMate_Notes.pdf",
            mime="application/pdf"
        )


# MCQ Quiz Generator
st.divider()

st.subheader("📝 MCQ Quiz Generator")

if st.button("🎯 Generate Quiz"):

    if not content.strip():

        st.warning("Please paste lesson content first.")

    else:

        sentences = re.split(
            r'(?<=[.!?])\s+',
            content.strip()
        )

        stop_words = {
            "which", "there", "their", "these", "those",
            "about", "using", "normally", "branch", "tasks",
            "human", "machines", "where", "because", "through"
        }

        words = re.findall(r'\b[A-Za-z]{5,}\b', content)

        candidates = list(dict.fromkeys(
            word for word in words
            if word.lower() not in stop_words
        ))

        random.shuffle(candidates)

        questions = []
        used_answers = set()

        for sentence in sentences:

            sentence_words = re.findall(
                r'\b[A-Za-z]{5,}\b',
                sentence
            )

            possible_answers = [
                word for word in sentence_words
                if word.lower() not in stop_words
                and word.lower() not in used_answers
            ]

            if not possible_answers:
                continue

            answer = max(possible_answers, key=len)

            distractors = [
                word for word in candidates
                if word.lower() != answer.lower()
                and word.lower() not in used_answers
            ]

            distractors = list(dict.fromkeys(
                word.lower() for word in distractors
            ))

            if len(distractors) < 3:
                continue

            options = random.sample(distractors, 3)

            options.append(answer)

            random.shuffle(options)

            question_text = re.sub(
                rf'\b{re.escape(answer)}\b',
                "_____",
                sentence,
                count=1,
                flags=re.IGNORECASE
            )

            questions.append({
                "question": question_text,
                "options": options,
                "answer": answer
            })

            used_answers.add(answer.lower())

            if len(questions) == 5:
                break

        if questions:

            st.session_state.quiz_questions = questions

            st.session_state.quiz_submitted = False

            st.session_state.quiz_recorded = False

            st.success(
                f"{len(questions)} questions generated!"
            )

        else:

            st.warning(
                "Not enough suitable words found. "
                "Please paste a longer lesson."
            )


# Display Quiz
if "quiz_questions" in st.session_state:

    st.divider()

    st.subheader("📋 Your Practice Quiz")

    if not st.session_state.get("quiz_submitted", False):

        with st.form("quiz_form"):

            for i, question in enumerate(
                st.session_state.quiz_questions
            ):

                st.write(
                    f"**Q{i + 1}. {question['question']}**"
                )

                st.radio(
                    "Choose your answer:",
                    question["options"],
                    key=f"answer_{i}",
                    index=None
                )

            submitted = st.form_submit_button(
                "✅ Submit Quiz"
            )

            if submitted:

                st.session_state.quiz_submitted = True

                st.rerun()

    else:

        score = 0

        for i, question in enumerate(
            st.session_state.quiz_questions
        ):

            selected = st.session_state.get(f"answer_{i}")

            st.write(
                f"**Q{i + 1}. {question['question']}**"
            )

            if selected == question["answer"]:

                score += 1

                st.success("Correct answer!")

            else:

                st.error(
                    f"Correct answer: {question['answer']}"
                )

        total = len(st.session_state.quiz_questions)

        # Update Dashboard only once per quiz
        if not st.session_state.get("quiz_recorded", False):

            st.session_state.quiz_attempts += 1

            st.session_state.last_score = f"{score} / {total}"

            st.session_state.last_topic = topic

            st.session_state.quiz_recorded = True

        st.subheader("🏆 Your Quiz Result")

        st.write(f"Your Score: {score} / {total}")

        st.progress(score / total)

        if score == total:

            st.success("Excellent! All answers are correct!")

        elif score >= total / 2:

            st.info("Good job! Keep practising.")

        else:

            st.warning("Keep learning and try again!")

        if st.button("🔄 Try Another Quiz"):

            del st.session_state.quiz_questions

            st.session_state.quiz_submitted = False

            st.rerun()


# About Section
st.divider()

st.subheader("📖 About AI StudyMate")

st.write(
    "AI StudyMate helps students organize lesson content, "
    "prepare notes and practise MCQ quizzes."
)
