import chromadb
from chromadb.errors import NotFoundError
from .chunker import Chunk
from .embedder import embed_texts

_COLLECTION_PREFIX = "guideline_"


def get_client(persist_dir: str = "data/chromadb") -> chromadb.PersistentClient:
    return chromadb.PersistentClient(path=persist_dir)


def index_chunks(chunks: list[Chunk], client: chromadb.PersistentClient) -> None:
    if not chunks:
        return

    source = chunks[0].source
    collection_name = f"{_COLLECTION_PREFIX}{source}"

    # drop & rebuild
    try:
        client.delete_collection(collection_name)
    except NotFoundError:
        pass

    collection = client.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )

    texts = [c.text for c in chunks]
    embeddings = embed_texts(texts)

    ids = [f"{source}_{i}" for i in range(len(chunks))]
    metadatas = [
        {
            "source": c.source,
            "section": c.section,
            "page_start": c.page_start,
            "page_end": c.page_end,
            "chunk_type": c.chunk_type,
            "table_caption": c.table_caption or "",
            "table_row_idx": str(c.table_row_idx) if c.table_row_idx is not None else "",
        }
        for c in chunks
    ]

    collection.add(ids=ids, documents=texts, embeddings=embeddings, metadatas=metadatas)


def list_indexed_sources(client: chromadb.PersistentClient) -> list[str]:
    collections = client.list_collections()
    sources = []
    for c in collections:
        if c.name.startswith(_COLLECTION_PREFIX):
            sources.append(c.name[len(_COLLECTION_PREFIX):])
    return sources


def get_collection(source: str, client: chromadb.PersistentClient):
    return client.get_collection(f"{_COLLECTION_PREFIX}{source}")


def delete_source(source: str, client: chromadb.PersistentClient) -> None:
    try:
        client.delete_collection(f"{_COLLECTION_PREFIX}{source}")
    except NotFoundError:
        pass
