#Prerequisites
#pip install chromadb sentence-transformers pypdf google-genai langchain langchain-community langchain-chroma langchain-huggingface langchain-google-genai
#export GEMINI_API_KEY="your-api-key-here"
'''
import os
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

def build_langchain_rag(file_path: str):
    # 1. Load Document
    loader = PyPDFLoader(file_path) if file_path.endswith(".pdf") else TextLoader(file_path)
    docs = loader.load()

    # 2. Split into Chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)

    # 3. Generate Embeddings & Connect Chroma Vector Store
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name="langchain_rag_docs"
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    # 4. Initialize LLM and Prompt
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    
    template = """Answer the question using only the following context:
    {context}

    Question: {question}
    """
    prompt = ChatPromptTemplate.from_template(template)

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    # 5. Construct LCEL RAG Chain
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return rag_chain

if __name__ == "__main__":
    sample_file = "sample_policy.txt"
    if not os.path.exists(sample_file):
        with open(sample_file, "w") as f:
            f.write("Remote Work Policy: Employees may work remotely up to 3 days a week. "
                    "Core working hours are 10:00 AM to 4:00 PM IST. "
                    "Home office stipends are capped at ₹25,000 per fiscal year.")

    print("Building LangChain RAG pipeline...")
    chain = build_langchain_rag(sample_file)

    print("LangChain Chatbot ready! Type 'exit' to quit.")
    while True:
        user_q = input("\nYou: ")
        if user_q.lower() in ["exit", "quit"]:
            break
        response = chain.invoke(user_q)
        print(f"Bot: {response}")
'''