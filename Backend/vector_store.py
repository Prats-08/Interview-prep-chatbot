from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from pdf_loader import load_pdf
from dotenv import load_dotenv

load_dotenv()

filePath = "D:/Practice/Python/Mini-Projects/Interview-prep-chatbot/Python to GenAI Study Notes.pdf"

def store_vector():
    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001"
    )
    chunks = load_pdf(filePath)
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name="interview_prep",
        persist_directory="./chroma_db"
    )