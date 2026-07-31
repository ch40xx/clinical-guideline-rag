from sentence_transformers import SentenceTransformer
from functools import lru_cache


_MODEL_NAME = "BAAI/bge-large-en-v1.5"


@lru_cache(maxsize=1)
def _get_model():
    return SentenceTransformer(_MODEL_NAME)


def embed_texts(texts: list[str]) -> list[list[float]]:
    model = _get_model()
    embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)
    return embeddings.tolist()


def embed_query(text: str) -> list[float]:
    model = _get_model()
    embedding = model.encode(text, normalize_embeddings=True)
    return embedding.tolist()
