
import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")

# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Interview Prep Assistant",
    page_icon="🎯",
    layout="centered"
)

st.title("🎯 Interview Prep Assistant")
st.caption("Your AI-powered technical interview practice partner.")

# --------------------------------------------------
# Session state initialization
# --------------------------------------------------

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

if "pdf_messages" not in st.session_state:
    st.session_state.pdf_messages = []

# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.header("Settings")

    mode = st.radio(
        "Choose Mode",
        ["Interview Practice", "Ask Questions from PDF"]
    )

    if mode == "Interview Practice":

        st.divider()
        st.subheader("Interview Settings")

        selected_topic = st.selectbox(
            "Topic",
            [
                "Python",
                "SQL",
                "FastAPI",
                "LangChain",
                "RAG",
                "ASP.NET Core"
            ],
            index=[
                "Python",
                "SQL",
                "FastAPI",
                "LangChain",
                "RAG",
                "ASP.NET Core"
            ].index(st.session_state.topic)
        )

        selected_difficulty = st.selectbox(
            "Difficulty",
            ["Beginner", "Intermediate", "Advanced"],
            index=["Beginner", "Intermediate", "Advanced"].index(
                st.session_state.difficulty
            )
        )

        if st.button("Start New Interview", use_container_width=True):

            st.session_state.messages = []
            st.session_state.current_question = None
            st.session_state.question_number = 1

            st.session_state.topic = selected_topic
            st.session_state.difficulty = selected_difficulty

            st.rerun()

    else:

        st.divider()
        st.caption("Ask questions based on your indexed PDF study material.")

        if st.button("Clear PDF Chat", use_container_width=True):
            st.session_state.pdf_messages = []
            st.rerun()


# ==================================================
# MODE 1: INTERVIEW PRACTICE
# ==================================================

if mode == "Interview Practice":

    st.subheader("📝 Interview Practice")

    st.write(
        f"**Topic:** {st.session_state.topic}  |  "
        f"**Difficulty:** {st.session_state.difficulty}"
    )

    # ----------------------------------------------
    # Display conversation
    # ----------------------------------------------

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # ----------------------------------------------
    # Generate first question
    # ----------------------------------------------

    if st.session_state.current_question is None:

        if not st.session_state.messages:

            if st.button("Start Interview", type="primary"):

                try:
                    with st.spinner("Generating your question..."):

                        response = requests.post(
                            f"{API_URL}/generate_question/",
                            json={
                                "topic": st.session_state.topic,
                                "difficulty": st.session_state.difficulty,
                                "question_number": st.session_state.question_number
                            },
                            timeout=120
                        )

                        response.raise_for_status()
                        question = response.json()

                    st.session_state.current_question = question

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": (
                            f"**Question {st.session_state.question_number}**\n\n"
                            f"{question}"
                        )
                    })

                    st.rerun()

                except requests.RequestException as error:
                    st.error(f"Could not generate question: {error}")

    # ----------------------------------------------
    # Answer submission
    # ----------------------------------------------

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

                try:
                    with st.spinner("Evaluating your answer..."):

                        response = requests.post(
                            f"{API_URL}/evaluate_answer/",
                            json={
                                "topic": st.session_state.topic,
                                "difficulty": st.session_state.difficulty,
                                "question": st.session_state.current_question,
                                "answer": answer
                            },
                            timeout=120
                        )

                        response.raise_for_status()
                        feedback = response.json()

                    st.session_state.messages.append({
                        "role": "user",
                        "content": answer
                    })

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": feedback
                    })

                    st.session_state.current_question = None

                    st.rerun()

                except requests.RequestException as error:
                    st.error(f"Could not evaluate your answer: {error}")

    # ----------------------------------------------
    # Next question
    # ----------------------------------------------

    if (
        st.session_state.current_question is None
        and st.session_state.messages
        and st.session_state.messages[-1]["role"] == "assistant"
        and len(st.session_state.messages) >= 2
    ):

        if st.button("Next Question →", type="primary"):

            try:
                st.session_state.question_number += 1

                with st.spinner("Generating next question..."):

                    response = requests.post(
                        f"{API_URL}/generate_question/",
                        json={
                            "topic": st.session_state.topic,
                            "difficulty": st.session_state.difficulty,
                            "question_number": st.session_state.question_number
                        },
                        timeout=120
                    )

                    response.raise_for_status()
                    question = response.json()

                st.session_state.current_question = question

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": (
                        f"**Question {st.session_state.question_number}**\n\n"
                        f"{question}"
                    )
                })

                st.rerun()

            except requests.RequestException as error:
                st.session_state.question_number -= 1
                st.error(f"Could not generate next question: {error}")


# ==================================================
# MODE 2: ASK QUESTIONS FROM PDF
# ==================================================

elif mode == "Ask Questions from PDF":

    st.subheader("📚 Ask Questions from Your PDF")

    st.caption(
        "Ask questions about the study material stored in your vector database."
    )

    # ----------------------------------------------
    # Display PDF conversation
    # ----------------------------------------------

    for message in st.session_state.pdf_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # ----------------------------------------------
    # Ask a question
    # ----------------------------------------------

    question = st.chat_input(
        "Ask a question about your PDF..."
    )

    if question:

        st.session_state.pdf_messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        try:
            with st.spinner("Searching PDF and generating answer..."):

                response = requests.post(
                    f"{API_URL}/ask_pdf/",
                    json={
                        "question": question,
                        "history": st.session_state.pdf_messages
                    },
                    timeout=120
                )

                response.raise_for_status()
                answer = response.json()

            st.session_state.pdf_messages.append({
                "role": "assistant",
                "content": answer
            })

            with st.chat_message("assistant"):
                st.markdown(answer)

        except requests.RequestException as error:

            error_message = f"Could not get an answer: {error}"

            st.error(error_message)

            st.session_state.pdf_messages.append({
                "role": "assistant",
                "content": error_message
            })
