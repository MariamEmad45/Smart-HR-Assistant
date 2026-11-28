
from pathlib import Path

from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
import re

# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_POLICIES_DIR = PROJECT_DIR / "data" / "policies"


# Chunk configuration
CHUNK_SIZE = 800
CHUNK_OVERLAP = 120


def get_document_chunks(
    data_folder_path: str | Path = DEFAULT_POLICIES_DIR
) -> list[Document]:

    """
    Load HR policy PDFs and split their text into chunks.

    Each chunk keeps its source filename and original page number.
    """

    policies_dir = Path(data_folder_path)

    if not policies_dir.exists():
        raise FileNotFoundError(
            f"Policies folder not found: {policies_dir}"
        )

    # Read PDF files only from the policies folder
    pdf_files = sorted(policies_dir.rglob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in: {policies_dir}"
        )

    documents = []

    for pdf_path in pdf_files:

        try:
            reader = PdfReader(str(pdf_path))

            for page_number, page in enumerate(reader.pages, start=1):

                # Extract text from PDF page
                text = page.extract_text() or ""

                # Normalize extra spaces
                text = re.sub(r"[ \t]+", " ", text)

                # Clean spaces around line breaks
                text = re.sub(r"[ \t]*\n[ \t]*", "\n", text)

                # Remove excessive empty lines
                text = re.sub(r"\n{3,}", "\n\n", text)

                text = text.strip()

                if not text:
                    continue

                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": pdf_path.name,
                            "page": page_number,
                            "document_type": "policy"
                        }
                    )
                )

        except Exception as error:
            raise RuntimeError(
                f"Failed to read PDF: {pdf_path.name}"
            ) from error

    if not documents:
        raise ValueError(
            "No extractable text found in the policy PDF files."
        )

    # Split documents into smaller chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    chunks = text_splitter.split_documents(documents)

    # Validate metadata
    for chunk in chunks:

        if "source" not in chunk.metadata:
            raise ValueError("Missing source metadata.")

        if "page" not in chunk.metadata:
            raise ValueError("Missing page metadata.")

    return chunks


# Test the ingestion module
if __name__ == "__main__":

    chunks = get_document_chunks()

    sources = sorted({
        chunk.metadata["source"]
        for chunk in chunks
    })

    print("\n=== HR Policy Ingestion Results ===")

    print(f"Total PDF files: {len(sources)}")
    print(f"Total chunks: {len(chunks)}")

    for source in sources:

        source_chunks = [
            chunk for chunk in chunks
            if chunk.metadata["source"] == source
        ]

        pages = {
            chunk.metadata["page"]
            for chunk in source_chunks
        }

        print(
            f"\n{source}: "
            f"{len(pages)} pages, "
            f"{len(source_chunks)} chunks"
        )

    print("\n=== Sample Chunk ===")

    print("Source:", chunks[0].metadata["source"])
    print("Page:", chunks[0].metadata["page"])
    print("Content:", chunks[0].page_content[:300])
