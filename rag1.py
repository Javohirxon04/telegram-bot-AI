#kutubxonlarni chaqirish 
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
import os
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

#pdf yuklash
pdf_path = r"C:\Users\user\Desktop\mening saytim\pythonlearn.pdf"
loader = PyPDFLoader(pdf_path)
docs = loader.load()
print("PDF yuklandi:", len(docs))

#text chunking
splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,
    chunk_overlap=50
)

chunks = splitter.split_documents(docs)

#embeding qismi
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
#faiss database qismi
db = FAISS.from_documents(chunks, embeddings)
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model_name="llama-3.3-70b-versatile"
)

print("RAG AI tayyor! Savol ber (exit - chiqish)\n")

#chat loop qismi
while True:
    query = input("Savol: ")

    if query.lower() == "exit":
        break

    # eng mos chunklarni topish
    docs_found = db.similarity_search(query, k=3)

    # context yig'ish
    context = "\n\n".join([d.page_content for d in docs_found])

    # prompt
    prompt = f"""
You are a helpful AI assistant.
Answer ONLY from the context below.

Context:
{context}

Question:
{query}

Answer:
"""

    # javob
    result = llm.invoke(prompt)

    print("\nJavob:", result.content)
    print("-" * 50)
