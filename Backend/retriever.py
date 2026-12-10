from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def get_context(question: str, history: list[dict[str, str]]) -> str:
    print("1. Initializing embeddings...")

    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001"
    )

    print("2. Loading ChromaDB...")

    vector_store = Chroma(
        collection_name="interview_prep",
        embedding_function=embeddings,
        persist_directory="./chroma_db"
    )

    print("Database path:", Path("./chroma_db").resolve())
    print("Collection count:", vector_store._collection.count())

    print("3. Creating retriever...")

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}
    )

    print("4. Retrieving documents...")

    answers = retriever.invoke(question)

    print(f"5. Retrieved {len(answers)} documents")

    context = "\n\n".join(
        answer.page_content for answer in answers
    )

    print("6. Context prepared")

    return context