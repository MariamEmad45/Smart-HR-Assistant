
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document


# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]

DEFAULT_PERSIST_DIRECTORY = (
    PROJECT_DIR / "vector_store" / "hr_policies"
)

# RAG configuration
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

COLLECTION_NAME = "hr_policy_documents"

NUMBER_OF_CHUNKS_TO_RETRIEVE = 3


def generate_document_ids(chunks: list[Document]) -> list[str]:
    """Generate stable IDs for policy chunks."""

    ids = []

    for index, chunk in enumerate(chunks):

        source = chunk.metadata["source"]
        page = chunk.metadata["page"]

        unique_text = (
            f"{source}|{page}|{index}|{chunk.page_content}"
        )

        document_id = str(
            uuid5(NAMESPACE_URL, unique_text)
        )

        ids.append(document_id)

    return ids


def build_retriever(
    chunks: list[Document],
    persist_directory: str | Path = DEFAULT_PERSIST_DIRECTORY
):
    """Create or update the Chroma vector store and return a retriever."""

    if not chunks:
        raise ValueError(
            "No document chunks received. "
            "Check the ingestion module."
        )

    persist_path = Path(persist_directory)
    persist_path.mkdir(parents=True, exist_ok=True)

    # Load embedding model
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL_NAME
    )

    # Connect to persistent Chroma collection
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(persist_path)
    )

    # Generate stable IDs
    document_ids = generate_document_ids(chunks)

    # Get existing document IDs
    existing_ids = set(vector_store.get()["ids"])

    expected_ids = set(document_ids)

    # Remove obsolete chunks if source documents changed
    ids_to_delete = existing_ids - expected_ids

    if ids_to_delete:
        vector_store.delete(ids=list(ids_to_delete))

    # Add only new chunks
    documents_to_add = []
    ids_to_add = []

    for document, document_id in zip(chunks, document_ids):

        if document_id not in existing_ids:
            documents_to_add.append(document)
            ids_to_add.append(document_id)

    if documents_to_add:
        vector_store.add_documents(
            documents=documents_to_add,
            ids=ids_to_add
        )

    print(f"Chroma collection: {COLLECTION_NAME}")
    print(f"Total indexed chunks: {len(document_ids)}")
    print(f"New chunks added: {len(documents_to_add)}")
    print(f"Obsolete chunks removed: {len(ids_to_delete)}")

    # Create retriever
    return vector_store.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": NUMBER_OF_CHUNKS_TO_RETRIEVE,
            "fetch_k": 10
        }
 )

    return retriever


# Test retrieval
if __name__ == "__main__":

    from ingestion import get_document_chunks

    print("Loading HR policies...")

    chunks = get_document_chunks()

    print("\nBuilding Chroma retriever...")

    retriever = build_retriever(chunks)

    question = "Can employees work from coworking spaces, and who pays for it?"

    print(f"\nQuestion: {question}")

    results = retriever.invoke(question)

    print("\n=== Retrieved Documents ===")

    for index, document in enumerate(results, start=1):

        print(f"\nResult {index}")

        print("Source:", document.metadata["source"])
        print("Page:", document.metadata["page"])
        print("Content:")
        print(document.page_content)

        print("-" * 50)
