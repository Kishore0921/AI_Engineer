#Prerequisites & Setup
#pip install openai requests
#export OPENAI_API_KEY="your-api-key-here"
import random

QUESTION_BANK = [
    {
        "question": "What technique reduces LLM hallucinations by injecting external retrieved documents into the prompt?",
        "keywords": [
            "rag",
            "retrieval augmented generation",
            "retrieval-augmented generation",
        ],
        "explanation": "Retrieval-Augmented Generation (RAG) grounds LLM responses in retrieved factual context.",
    },
    {
        "question": "Which parameter controls the randomness/creativity of token sampling in an LLM?",
        "keywords": ["temperature", "top-p", "top_p"],
        "explanation": "Temperature scales logits before softmax; lower values make outputs deterministic, higher values increase randomness.",
    },
    {
        "question": "What algorithm is used in Transformers to weigh the importance of different tokens relative to each other?",
        "keywords": ["self-attention", "attention", "scaled dot-product"],
        "explanation": "Self-attention computes Query, Key, and Value matrices to model token relationships across sequences.",
    },
    {
        "question": "What method adapts a large pre-trained model efficiently by freezing base weights and training low-rank matrices?",
        "keywords": ["lora", "low-rank adaptation", "peft", "qlora"],
        "explanation": "LoRA (Low-Rank Adaptation) injects trainable rank-decomposition matrices into Transformer layers.",
    },
    {
        "question": "Which vector similarity metric measures the angle between two embedding vectors regardless of magnitude?",
        "keywords": ["cosine", "cosine similarity"],
        "explanation": "Cosine similarity measures directional alignment between embeddings, making it invariant to vector length.",
    },
]


def run_quiz(num_questions: int = 3):
    questions = random.sample(
        QUESTION_BANK, min(num_questions, len(QUESTION_BANK))
    )
    score = 0

    print("=== AI ENGINEERING REVISION QUIZ ===")
    print(f"Answer {len(questions)} randomly selected questions.\n")

    for idx, item in enumerate(questions, start=1):
        print(f"Q{idx}: {item['question']}")
        user_answer = input("Your answer: ").strip().lower()

        # Check if any expected concept keyword appears in the user's answer
        is_correct = any(kw in user_answer for kw in item["keywords"])

        if is_correct:
            print("✅ Correct!")
            score += 1
        else:
            print("❌ Not quite.")

        print(f"💡 Explanation: {item['explanation']}\n")

    percentage = (score / len(questions)) * 100
    print("=" * 36)
    print(f"FINAL SCORE: {score}/{len(questions)} ({percentage:.0f}%)")
    print("=" * 36)


if __name__ == "__main__":
    run_quiz(num_questions=3)
