from fastapi import FastAPI
from pydantic import BaseModel

from chains import ask_pdf, generate_question, evaluate_answer

app = FastAPI()


class QuestionRequest(BaseModel):
    topic: str
    difficulty: str
    question_number: int


class EvaluationRequest(BaseModel):
    topic: str
    difficulty: str
    question: str
    answer: str

class AskPDFRequest(BaseModel):
    question: str
    history : list[dict[str,str]] = []


@app.post("/generate_question/")
def generate_question_endpoint(request: QuestionRequest):
    return generate_question(
        request.topic,
        request.difficulty,
        request.question_number
    )


@app.post("/evaluate_answer/")
def evaluate_answer_endpoint(request: EvaluationRequest):
    return evaluate_answer(
        request.topic,
        request.difficulty,
        request.question,
        request.answer
    )

@app.post("/ask_pdf/")
def ask_pdf_endpoint(request: AskPDFRequest):
    return ask_pdf(request.question, request.history)