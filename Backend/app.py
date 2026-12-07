from dotenv import load_dotenv

load_dotenv()
from chains import generate_question, evaluate_answer

question = generate_question(
    topic="LangChain",
    difficulty="Intermediate",
    question_number=1,
)

print("Question:", question)

answer = input("Your answer: ")

feedback = evaluate_answer(
    topic="LangChain",
    difficulty="Intermediate",
    question=question,
    answer=answer,
)

print("\nEvaluation:\n", feedback)