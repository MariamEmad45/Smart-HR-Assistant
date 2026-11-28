
import time

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda

try:
    from .ingestion import get_document_chunks
    from .retrieval import build_retriever
except ImportError:
    from ingestion import get_document_chunks
    from retrieval import build_retriever


MODEL_NAME = "llama3.2:1b"


SYSTEM_PROMPT = """
You are a precise HR Policy Assistant for Meridian Holt Group.

Answer using ONLY the provided HR policy documents.

STRICT INSTRUCTIONS:

1. Preserve the exact meaning of every policy statement.
2. "May" means permission.
3. "Must" and "Required" mean obligation.
4. "May not" and "Prohibited" mean restriction.
5. Never reverse the meaning of a policy statement.
6. Never invent rules, exceptions, or requirements.
7. Include only information directly relevant to the question.
8. Do not repeat information.
9. Provide a maximum of 5 concise bullet points.
10. If the answer is unsupported, say:
"I could not find the answer in the provided HR policy documents."
11. Answer in the same language as the question.
12. Do not make assumptions about individual employee records.
13. Return only the final answer.
14. Never reproduce the retrieved document text.
15. Never print Context, Content, Source Documents,
    or raw document metadata as separate sections.
16. Keep the answer concise and include source references only.

For each factual point, include its source filename and page number.

Context:
{context}
"""


def format_documents(documents):
    """Format retrieved documents with their source metadata."""

    if not documents:
        return "No relevant documents were retrieved."

    formatted_docs = []

    for document in documents:

        source = document.metadata.get("source", "Unknown")
        page = document.metadata.get("page", "Unknown")

        formatted_docs.append(
            f"Source: {source}\n"
            f"Page: {page}\n"
            f"Content:\n{document.page_content}"
        )

    return "\n\n---\n\n".join(formatted_docs)


def build_qa_chain():
    """Build the HR policy question-answering pipeline."""

    # Phase 1: Ingestion
    start_time = time.perf_counter()

    chunks = get_document_chunks()

    ingestion_time = time.perf_counter() - start_time

    print(f"Ingestion time: {ingestion_time:.2f} seconds")

    if not chunks:
        raise ValueError("No HR policy chunks were generated.")

    # Phase 2: Retriever initialization
    start_time = time.perf_counter()

    retriever = build_retriever(chunks)

    retriever_setup_time = time.perf_counter() - start_time

    print(
        f"Retriever initialization time: "
        f"{retriever_setup_time:.2f} seconds"
    )

    # Phase 3: Initialize Ollama
    llm = ChatOllama(
        model=MODEL_NAME,
        temperature=0,
        num_predict=180,
        num_ctx=2048,
        keep_alive="10m"
    )

    # Phase 4: Prepare prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{question}")
    ])

    # Phase 5: Generation chain
    answer_chain = (
        prompt
        | llm
        | StrOutputParser()
    )

    # Phase 6: Process user questions
    def answer_question(inputs):

        if isinstance(inputs, str):
            question = inputs

        elif isinstance(inputs, dict):
            question = (
                inputs.get("question")
                or inputs.get("input")
                or inputs.get("query")
            )

        else:
            question = None

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Please provide a valid question.")

        # Retrieval
        start_time = time.perf_counter()

        source_documents = retriever.invoke(question)

        retrieval_time = time.perf_counter() - start_time

        # Prepare context
        context = format_documents(source_documents)

        # Generation
        start_time = time.perf_counter()

        answer = answer_chain.invoke({
            "question": question,
            "context": context
        })

        generation_time = time.perf_counter() - start_time

        # Performance measurements
        print("\n========== PERFORMANCE ==========")
        print(f"Ingestion: {ingestion_time:.2f} seconds")
        print(f"Retriever setup: {retriever_setup_time:.2f} seconds")
        print(f"Retrieval: {retrieval_time:.2f} seconds")
        print(f"Generation: {generation_time:.2f} seconds")
        print("=================================")

        return {
            "result": answer,
            "source_documents": source_documents
        }

    return RunnableLambda(answer_question)


# Standalone test
if __name__ == "__main__":

    qa_chain = build_qa_chain()

    question = (
        "Can employees work from coworking spaces, "
        "and who pays for it?"
    )

    print("\n=== HR Policy RAG Assistant ===")
    print("Question:", question)

    response = qa_chain.invoke({
        "question": question
    })

    print("\n=== Generated Answer ===")
    print(response["result"])

    print("\n=== Source Documents ===")

    seen_sources = set()

    for document in response["source_documents"]:

        source = document.metadata.get("source", "Unknown")
        page = document.metadata.get("page", "Unknown")

        source_key = (source, page)

        if source_key not in seen_sources:
            seen_sources.add(source_key)

            print(f"File: {source}")
            print(f"Page: {page}")
            print("-" * 40)