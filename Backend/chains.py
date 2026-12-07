import os
import time
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser

from monitoring import log_llm_usage

from prompts import question_prompt, evaluation_prompt

MODEL_NAME = "gemini-3.5-flash-lite"

model = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    google_api_key=os.getenv("GEMINI_API_KEY"),
)

text_parser = StrOutputParser()


question_chain = question_prompt | model | text_parser

def extract_text(response):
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

def generate_question(
    topic: str,
    difficulty: str,
    question_number: int
) -> str:

    start_time = time.perf_counter()

    try:
        prompt_value = question_prompt.invoke({
            "topic": topic,
            "difficulty": difficulty,
            "question_number": question_number,
        })

        response = model.invoke(prompt_value)

        return extract_text(response)

    finally:
        latency = time.perf_counter() - start_time

        usage = (
            response.usage_metadata
            if "response" in locals()
            else None
        )

        log_llm_usage(
            operation="generate_question",
            model_name=MODEL_NAME,
            latency=latency,
            usage_metadata=usage,
        )


def evaluate_answer(
    topic: str,
    difficulty: str,
    question: str,
    answer: str
) -> str:

    start_time = time.perf_counter()

    try:
        prompt_value = evaluation_prompt.invoke({
            "topic": topic,
            "difficulty": difficulty,
            "question": question,
            "answer": answer,
        })

        response = model.invoke(prompt_value)

        return extract_text(response)

    finally:
        latency = time.perf_counter() - start_time

        usage = (
            response.usage_metadata
            if "response" in locals()
            else None
        )

        log_llm_usage(
            operation="evaluate_answer",
            model_name=MODEL_NAME,
            latency=latency,
            usage_metadata=usage,
        )