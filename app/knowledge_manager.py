from pathlib import Path
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from threading import Lock
from app.security import filter_safe_documents


load_dotenv()

VECTOR_STORE_DIR = Path("chroma_db")

COLLECTION_NAME = "project_knowledge"

EMBEDDING_MODEL = "text-embedding-3-small"

KNOWLEDGE_DIR = Path("knowledge_base")

_vector_store = None

_vector_store_lock = Lock()

def load_documents() -> list[Document]:

    documents = []

    if not KNOWLEDGE_DIR.is_dir():
        return documents

    for file_path in KNOWLEDGE_DIR.glob("*.txt"):

        content = file_path.read_text(
            encoding="utf-8"
        )

        document = Document(
            page_content=content,
            metadata={
                "source": str(file_path)
            }
        )

        documents.append(document)

    return documents

def chunk_documents(
documents: list[Document]
) -> list[Document]:
    chunks = []
    if not documents:
        return chunks

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=300,
        chunk_overlap=50,
        length_function=len,
        add_start_index=True
    )

    chunks = text_splitter.split_documents(documents)

    return chunks


def get_vector_store() -> Chroma:

    global _vector_store

    with _vector_store_lock:

        if _vector_store is None:

            embedding_model = OpenAIEmbeddings(
                model=EMBEDDING_MODEL
            )

            _vector_store = Chroma(
                collection_name=COLLECTION_NAME,
                embedding_function=embedding_model,
                persist_directory=str(VECTOR_STORE_DIR)
            )

        return _vector_store

def index_documents() -> int:

    documents = load_documents()

    if not documents:
        return 0

    chunks = chunk_documents(documents)

    if not chunks:
        return 0

    vector_store = get_vector_store()

    chunk_ids = []

    for chunk in chunks:

        source = chunk.metadata["source"]

        start_index = chunk.metadata["start_index"]

        chunk_id = f"{source}:{start_index}"

        chunk_ids.append(chunk_id)

    vector_store.add_documents(
        documents=chunks,
        ids=chunk_ids
    )

    return len(chunks)

def retrieve_knowledge(
    query: str,
    top_k: int = 3,
    threshold: float = 1.2
) -> list:

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(
        query,
        k=top_k
    )

    relevant_documents = []

    for document, score in results:

        if score <= threshold:
            relevant_documents.append(document)

    safe_documents = filter_safe_documents(
        relevant_documents
    )

    return safe_documents


def format_knowledge(
    documents: list[Document]
) -> str:

    if not documents:
        return ""

    formatted_knowledge = []

    for document in documents:

        source = document.metadata["source"]

        start_index = document.metadata["start_index"]

        content = document.page_content

        formatted_text = (
            f"Source: {source}\n"
            f"Start Index: {start_index}\n"
            f"Content:\n{content}"
        )

        formatted_knowledge.append(formatted_text)

    return "\n\n---\n\n".join(formatted_knowledge)


    