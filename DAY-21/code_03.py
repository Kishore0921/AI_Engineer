#Prerequisites
#pip install chromadb sentence-transformers pypdf google-genai langchain langchain-community langchain-chroma langchain-huggingface langchain-google-genai
#export GEMINI_API_KEY="your-api-key-here"
'''import time
import json
import chromadb
from sentence_transformers import SentenceTransformer
from google import genai

# Initialize Models
client = genai.Client()
embed_model = SentenceTransformer("all-MiniLM-L6-v2")
chroma_client = chromadb.Client()
collection = chroma_client.get_or_create_collection(name="rag_eval_docs")

# Setup Knowledge Base
KNOWLEDGE_BASE = [
    {"id": "doc_1", "source": "hr_policy.txt", "text": "Employees receive 24 days of paid annual leave per calendar year."},
    {"id": "doc_2", "source": "it_security.txt", "text": "Passwords must be at least 14 characters long and rotated every 90 days."},
    {"id": "doc_3", "source": "expenses.txt", "text": "Meal reimbursements during business travel are capped at ₹1,500 per day."}
]

collection.add(
    documents=[d["text"] for d in KNOWLEDGE_BASE],
    embeddings=embed_model.encode([d["text"] for d in KNOWLEDGE_BASE]).tolist(),
    metadatas=[{"source": d["source"]} for d in KNOWLEDGE_BASE],
    ids=[d["id"] for d in KNOWLEDGE_BASE]
)

# Golden Evaluation Dataset
TEST_CASES = [
    {
        "question": "How many days of paid annual leave do employees get?",
        "expected_answer": "24 days per calendar year.",
        "expected_source": "hr_policy.txt"
    },
    {
        "question": "What is the daily limit for meal reimbursements on business trips?",
        "expected_answer": "₹1,500 per day.",
        "expected_source": "expenses.txt"
    },
    {
        "question": "What is the company's parental leave policy?",
        "expected_answer": "I don't know based on the provided documents.",
        "expected_source": None # Expecting hallucination guardrail to trigger
    }
]

def evaluate_answer_with_llm(question: str, expected: str, actual: str) -> bool:
    """Use an LLM-as-a-Judge to verify if the generated answer matches the expected truth."""
    judge_prompt = f"""Compare the Actual Answer to the Expected Answer for the given Question.
Return ONLY 'PASS' if the Actual Answer conveys the same factual meaning as the Expected Answer, or 'FAIL' otherwise.

Question: {question}
Expected Answer: {expected}
Actual Answer: {actual}"""
    
    res = client.models.generate_content(model="gemini-2.5-flash", contents=judge_prompt)
    return "PASS" in res.text.strip().upper()

def run_test_suite():
    report = []
    failed_tests = []

    print("Running RAG End-to-End Test Suite...\n" + "="*50)

    for idx, test in enumerate(TEST_CASES, 1):
        start_time = time.perf_counter()
        
        # 1. Retrieval
        q_emb = embed_model.encode([test["question"]]).tolist()
        results = collection.query(query_embeddings=q_emb, n_results=1)
        
        retrieved_text = results["documents"][0][0]
        retrieved_source = results["metadatas"][0][0]["source"]
        
        # Check retrieval accuracy (skip if expected_source is None)
        retrieval_passed = (
            True if test["expected_source"] is None 
            else (retrieved_source == test["expected_source"])
        )

        # 2. Generation
        prompt = f"Answer strictly using the context. If unknown, say 'I don't know based on the provided documents.'\nContext: {retrieved_text}\nQuestion: {test['question']}"
        gen_response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        actual_answer = gen_response.text.strip()

        execution_time = round(time.perf_counter() - start_time, 3)

        # 3. Grade Answer Quality
        answer_passed = evaluate_answer_with_llm(test["question"], test["expected_answer"], actual_answer)
        overall_passed = retrieval_passed and answer_passed

        result_entry = {
            "test_id": idx,
            "question": test["question"],
            "status": "PASS" if overall_passed else "FAIL",
            "retrieval_match": retrieval_passed,
            "answer_match": answer_passed,
            "source_retrieved": retrieved_source,
            "execution_time_sec": execution_time,
            "generated_answer": actual_answer
        }
        report.append(result_entry)

        if not overall_passed:
            failed_tests.append(result_entry)

        print(f"Test #{idx}: [{result_entry['status']}] ({execution_time}s) - {test['question']}")
        print(f"   Source: {retrieved_source} | Answer: {actual_answer}\n")

    # Summary Report
    print("="*50)
    print(f"SUMMARY: {len(TEST_CASES) - len(failed_tests)}/{len(TEST_CASES)} Passed")
    if failed_tests:
        print("\nFAILED TESTS LOG:")
        print(json.dumps(failed_tests, indent=2))

if __name__ == "__main__":
    run_test_suite()
'''