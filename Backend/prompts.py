from langchain_core.prompts import ChatPromptTemplate


question_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a strict technical interviewer.

        Generate exactly one interview question.
        The question must be appropriate for the given topic and difficulty.
        Do not provide the answer or hints.
        Return only the question.
        """
    ),
    (
        "human",
        """
        Topic: {topic}
        Difficulty: {difficulty}
        Question number: {question_number}
        """
    ),
])


evaluation_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a strict technical interviewer evaluating a software developer.

        Evaluate the answer based on technical correctness, completeness,
        clarity, and use of precise terminology.

        Be direct. Do not award marks for vague or incorrect statements.
        Do not assume the user knows something they did not explain.

        Return your evaluation using these sections:
        Score: <score out of 10>
        Correct points:
        Missing or incorrect details:
        Improved interview-ready answer:
        """
    ),
    (
        "human",
        """
        Topic: {topic}
        Difficulty: {difficulty}
        Interview question: {question}
        Candidate's answer: {answer}
        """
    ),
])
pdf_question_prompt = ChatPromptTemplate.from_template("""
You are an assistant answering questions about a user's PDF.

Use only the information in the provided context.
If the context does not contain the answer, say you cannot find
the answer in the provided PDF.

Give a clear, well-structured answer. Include a brief conclusion
when it adds value.
                                                       
History:
{history}

Context:
{context}

Question:
{question}
""")