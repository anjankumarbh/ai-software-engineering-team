import json
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
import math

load_dotenv()

embedding_model = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

MEMORY_FILE = Path("agent_memory.json")


def load_memory():

    if not MEMORY_FILE.exists():
        return {
            "preferences": []
        }

    try:

        memory = json.loads(
            MEMORY_FILE.read_text()
        )

    except (json.JSONDecodeError, OSError):

        return {
            "preferences": []
        }

    if not isinstance(memory, dict):

        return {
            "preferences": []
        }

    preferences = memory.get(
        "preferences",
        []
    )

    if not isinstance(preferences, list):

        preferences = []

    return {
        "preferences": preferences
    }


def save_memory(memory: dict):

    MEMORY_FILE.write_text(
        json.dumps(
            memory,
            indent=2
        )
    )


def remember_preference(
    preference: str
):

    preference = preference.strip()

    if not preference:
        return

    memory = load_memory()

    existing_texts = [
        item["text"]
        for item in memory["preferences"]
    ]

    if preference in existing_texts:
        return

    embedding = embed_text(
        preference
    )

    memory["preferences"].append(
        {
            "text": preference,
            "embedding": embedding
        }
    )

    save_memory(memory)


def get_relevant_memory(
    user_request: str,
    top_k: int = 3,
    threshold: float = 0.35
):

    memory = load_memory()

    preferences = memory["preferences"]

    if not preferences:
        return ""

    request_embedding = embed_text(
        user_request
    )

    scored_memories = []

    for item in preferences:

        similarity = cosine_similarity(
            request_embedding,
            item["embedding"]
        )

        if similarity >= threshold:

            scored_memories.append(
                {
                    "text": item["text"],
                    "score": similarity
                }
            )

    scored_memories.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    top_memories = scored_memories[:top_k]

    memory_text = "\n".join(
        f"- {item['text']}"
        for item in top_memories
    )

    return memory_text



def embed_text(text: str):

    return embedding_model.embed_query(
        text
    )

def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float]
):

    dot_product = sum(
        a * b
        for a, b in zip(
            vector_a,
            vector_b
        )
    )

    magnitude_a = math.sqrt(
        sum(
            a * a
            for a in vector_a
        )
    )

    magnitude_b = math.sqrt(
        sum(
            b * b
            for b in vector_b
        )
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return (
        dot_product
        / (magnitude_a * magnitude_b)
    )


