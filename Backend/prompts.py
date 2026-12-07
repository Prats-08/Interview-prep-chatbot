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