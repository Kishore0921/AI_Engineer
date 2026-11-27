#Prerequisites
#pip install chromadb sentence-transformers pypdf google-genai langchain langchain-community langchain-chroma langchain-huggingface langchain-google-genai
#export GEMINI_API_KEY="your-api-key-here"
'''
import os
import pypdf
import chromadb
from sentence_transformers import SentenceTransformer
from google import genai

# 1. Initialize Clients & Models
client = genai.Client() # Automatically picks up GEMINI_API_KEY from environment
embed_model = SentenceTransformer("all-MiniLM-L6-v2")
chroma_client = chromadb.Client()
collection = chroma_client.get_or_create_collection(name="direct_rag_docs")

def load_document(file_path: str) -> str:
    """Load text from a TXT or PDF file."""
    if file_path.endswith(".pdf"):
        reader = pypdf.PdfReader(file_path)
        return "\n".join(page.extract_text() for page in reader.pages if page.extract_text())
    elif file_path.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    raise ValueError("Unsupported file format. Use .pdf or .txt")

def split_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into overlapping character chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def ingest_document(file_path: str):
    """Chunk, embed, and store document in ChromaDB."""
    print(f"Loading {file_path}...")
    text = load_document(file_path)
    chunks = split_text(text)
    
    print(f"Generating embeddings for {len(chunks)} chunks...")
    embeddings = embed_model.encode(chunks).tolist()
    ids = [f"chunk_{i}" for i in range(len(chunks))]
    
    collection.add(
        documents=chunks,
        embeddings=embeddings,
        ids=ids
    )
    print("Document successfully indexed!\n")

def ask_question(query: str, top_k: int = 3) -> str:
    """Retrieve relevant chunks and generate an answer using the LLM SDK."""
    # Embed query & retrieve from Chroma
    query_embedding = embed_model.encode([query]).tolist()
    results = collection.query(query_embeddings=query_embedding, n_results=top_k)
    retrieved_chunks = results["documents"][0]
    
    context = "\n\n---\n\n".join(retrieved_chunks)
    prompt = f"""Answer the question based strictly on the provided context. 
If the answer is not in the context, say "I don't know based on the provided document."

Context:
{context}

Question: {query}"""

    # Generate answer using Gemini SDK
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return response.text

if __name__ == "__main__":
    # Create a sample file for testing if you don't have one
    sample_file = "sample_policy.txt"
    with open(sample_file, "w") as f:
        f.write("Remote Work Policy: Employees may work remotely up to 3 days a week. "
                "Core working hours are 10:00 AM to 4:00 PM IST. "
                "Home office stipends are capped at ₹25,000 per fiscal year.")

    ingest_document(sample_file)

    print("Chatbot ready! Type 'exit' to quit.")
    while True:
        user_q = input("\nYou: ")
        if user_q.lower() in ["exit", "quit"]:
            break
        answer = ask_question(user_q)
        print(f"Bot: {answer}")
'''