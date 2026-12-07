
import streamlit as st
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_PATH = PROJECT_ROOT / "Backend"

sys.path.insert(0, str(BACKEND_PATH))

load_dotenv(BACKEND_PATH / ".env")

from chains import generate_question, evaluate_answer



# Page configuration
st.set_page_config(
    page_title="Interview Prep Assistant",
    page_icon="🎯",
    layout="centered"
)

st.title("🎯 Interview Prep Assistant")
st.caption("Your AI-powered technical interview practice partner.")


# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "current_question" not in st.session_state:
    st.session_state.current_question = None

if "question_number" not in st.session_state:
    st.session_state.question_number = 1

if "topic" not in st.session_state:
    st.session_state.topic = "LangChain"

if "difficulty" not in st.session_state:
    st.session_state.difficulty = "Intermediate"


# Sidebar
with st.sidebar:
    st.header("Interview Settings")

    selected_topic = st.selectbox(
        "Topic",
        ["Python", "SQL", "FastAPI", "LangChain", "RAG", "ASP.NET Core"]
    )

    selected_difficulty = st.selectbox(
        "Difficulty",
        ["Beginner", "Intermediate", "Advanced"],
        index=1
    )

    if st.button("Start New Interview", use_container_width=True):
        st.session_state.messages = []
        st.session_state.current_question = None
        st.session_state.question_number = 1
        st.session_state.topic = selected_topic
        st.session_state.difficulty = selected_difficulty
        st.rerun()


# Display conversation
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Generate first question
if st.session_state.current_question is None:

    if not st.session_state.messages:
        if st.button("Start Interview", type="primary"):
            with st.spinner("Generating your question..."):
                question = generate_question(
                    topic=st.session_state.topic,
                    difficulty=st.session_state.difficulty,
                    question_number=st.session_state.question_number
                )

                st.session_state.current_question = question

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"**Question {st.session_state.question_number}**\n\n{question}"
                })

            st.rerun()


# Answer submission
if st.session_state.current_question:

    with st.form("answer_form"):
        answer = st.text_area(
            "Your answer",
            placeholder="Write your technical answer here...",
            height=150
        )

        submitted = st.form_submit_button(
            "Submit Answer",
            type="primary"
        )

    if submitted:
        if not answer.strip():
            st.warning("Please enter your answer.")

        else:
            st.session_state.messages.append({
                "role": "user",
                "content": answer
            })

            with st.spinner("Evaluating your answer..."):
                feedback = evaluate_answer(
                    topic=st.session_state.topic,
                    difficulty=st.session_state.difficulty,
                    question=st.session_state.current_question,
                    answer=answer
                )

            st.session_state.messages.append({
                "role": "assistant",
                "content": feedback
            })

            st.session_state.current_question = None
            st.rerun()


# Next question
if (
    st.session_state.current_question is None
    and st.session_state.messages
    and st.session_state.messages[-1]["role"] == "assistant"
    and len(st.session_state.messages) >= 2
):
    if st.button("Next Question →", type="primary"):
        st.session_state.question_number += 1

        with st.spinner("Generating next question..."):
            question = generate_question(
                topic=st.session_state.topic,
                difficulty=st.session_state.difficulty,
                question_number=st.session_state.question_number
            )

        st.session_state.current_question = question

        st.session_state.messages.append({
            "role": "assistant",
            "content": f"**Question {st.session_state.question_number}**\n\n{question}"
        })

        st.rerun()
