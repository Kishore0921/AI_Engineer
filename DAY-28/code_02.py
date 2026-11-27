# Prerequisites & Setup
# pip install langchain-openai langchain-core llama-index llama-index-multi-modal-llms-openai llama-index-embeddings-clip opencv-python openai moviepy
# export OPENAI_API_KEY="your-api-key-here"
'''
import os
from llama_index.core import SimpleDirectoryReader
from llama_index.core.indices import MultiModalVectorStoreIndex
from llama_index.embeddings.clip import ClipEmbedding
from llama_index.multi_modal_llms.openai import OpenAIMultiModal


def build_and_query_multimodal_rag(data_dir: str, query: str):
    # 1. Load mixed documents (text, PDFs, JPGs, PNGs) from a folder
    documents = SimpleDirectoryReader(data_dir).load_data()

    # 2. Create searchable representations (uses CLIP for image embeddings)
    index = MultiModalVectorStoreIndex.from_documents(
        documents, image_embed_model=ClipEmbedding()
    )

    # 3. Initialize the Multimodal LLM for synthesis
    openai_mm_llm = OpenAIMultiModal(model="gpt-4o", max_new_tokens=1000)

    # 4. Create a query engine that retrieves both text and image nodes
    query_engine = index.as_query_engine(
        llm=openai_mm_llm,
        similarity_top_k=3,  # Top text chunks
        image_similarity_top_k=2,  # Top relevant images
    )

    # 5. Retrieve and generate answer
    response = query_engine.query(query)
    return response


if __name__ == "__main__":
    data_folder = "./multimodal_data"
    os.makedirs(data_folder, exist_ok=True)

    user_query = "Summarize the product specifications from the text and describe the design shown in the images."

    if not os.listdir(data_folder):
        print(
            f"Please add some text files and images into '{data_folder}' and run again."
        )
    else:
        result = build_and_query_multimodal_rag(data_folder, user_query)
        print("Multimodal RAG Answer:\n", result)
'''