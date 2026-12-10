import os
import time
from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from monitoring import log_llm_usage
from prompts import evaluation_prompt, question_prompt, pdf_question_prompt
from retriever import get_context

ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

MODEL_NAME = "gemini-3.5-flash-lite"

model = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    google_api_key=os.getenv("GEMINI_API_KEY"),
)


def extract_text(response) -> str:
    content = response.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )

    return str(content)


def _invoke_with_monitoring(operation: str, prompt, inputs: dict) -> str:
    start_time = time.perf_counter()
    response = None

    try:
        prompt_value = prompt.invoke(inputs)
        response = model.invoke(prompt_value)
        return extract_text(response)
    finally:
        latency = time.perf_counter() - start_time
        usage = response.usage_metadata if response is not None else None
        log_llm_usage(
            operation=operation,
            model_name=MODEL_NAME,
            latency=latency,
            usage_metadata=usage,
        )


def generate_question(topic: str, difficulty: str, question_number: int) -> str:
    return _invoke_with_monitoring(
        operation="generate_question",
        prompt=question_prompt,
        inputs={
            "topic": topic,
            "difficulty": difficulty,
            "question_number": question_number,
        },
    )


def evaluate_answer(topic: str, difficulty: str, question: str, answer: str) -> str:
    return _invoke_with_monitoring(
        operation="evaluate_answer",
        prompt=evaluation_prompt,
        inputs={
            "topic": topic,
            "difficulty": difficulty,
            "question": question,
            "answer": answer,
        },
    )

def ask_pdf(question: str, history : list[dict[str,str]]) -> str:
    print("Starting PDF question answering...")

    context = get_context(question, history)

    print("Sending context to Gemini...")

    answer = _invoke_with_monitoring(
        operation="ask_pdf",
        prompt=pdf_question_prompt,
        inputs={
            "context": context,
            "question": question,
            "history": history
        },
    )

    print("Answer generated!")

    return answer