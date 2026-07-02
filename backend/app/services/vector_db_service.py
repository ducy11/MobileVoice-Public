"""
MobileVoice Backend - Vector Database Service
"""
import threading
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.core.logging import logger


class VectorDBService:
    """Manages Milvus vector store + embedding model with lazy initialization."""

    def __init__(self):
        self._client: Optional[Any] = None 
        self._embedder: Optional[Any] = None 
        self._collection_name: str = settings.MILVUS_COLLECTION_NAME
        self._dimension: int = settings.MILVUS_DIMENSION
        self._initialized: bool = False
        self._enabled: bool = settings.VECTOR_SEARCH_ENABLED
        self._lock = threading.Lock()

    @property
    def is_enabled(self) -> bool:
        return self._enabled

    @property
    def is_initialized(self) -> bool:
        return self._initialized


    def _ensure_initialized(self) -> bool:
        """Initialize Milvus client + embedding model on first use (thread-safe)."""
        if self._initialized:
            return True
        if not self._enabled:
            return False

        with self._lock:
            if self._initialized:
                return True
            try:
                self._init_embedder()
                self._init_milvus()
                self._initialized = True
                logger.info(
                    f"VectorDBService initialized (Milvus={settings.MILVUS_HOST}:{settings.MILVUS_PORT}, "
                    f"collection={self._collection_name}, dim={self._dimension})"
                )
                return True
            except Exception as e:
                logger.warning(
                    f"VectorDBService initialization failed, vector search disabled: {e}"
                )
                self._enabled = False
                return False

    def _init_embedder(self):
        """Load the sentence-transformers embedding model."""
        from sentence_transformers import SentenceTransformer

        kwargs = {"device": settings.EMBEDDING_DEVICE}
        if settings.HF_TOKEN:
            kwargs["token"] = settings.HF_TOKEN

        self._embedder = SentenceTransformer(
            settings.EMBEDDING_MODEL_NAME,
            **kwargs,
        )
        logger.info(
            f"Embedding model loaded: {settings.EMBEDDING_MODEL_NAME} "
            f"(device={settings.EMBEDDING_DEVICE})"
        )

    def _init_milvus(self):
        """Connect to Milvus and ensure the collection exists."""
        from pymilvus import MilvusClient, DataType

        uri = f"http://{settings.MILVUS_HOST}:{settings.MILVUS_PORT}"
        self._client = MilvusClient(uri=uri, db_name="default")

        if self._client.has_collection(self._collection_name):
            logger.info(f"Connected to existing Milvus collection: {self._collection_name}")
            return

        # Create collection schema using the v2.6 high-level API
        schema = self._client.create_schema(auto_id=True, enable_dynamic_field=False)
        schema.add_field("id", DataType.INT64, is_primary=True, auto_id=True)
        schema.add_field("text", DataType.VARCHAR, max_length=2048)
        schema.add_field("entity_id", DataType.VARCHAR, max_length=128)
        schema.add_field("entity_type", DataType.VARCHAR, max_length=64)
        schema.add_field("embedding", DataType.FLOAT_VECTOR, dim=self._dimension)

        index_params = self._client.prepare_index_params()
        index_params.add_index(
            field_name="embedding",
            index_type="AUTOINDEX",
            metric_type="COSINE",
        )

        self._client.create_collection(
            collection_name=self._collection_name,
            schema=schema,
            index_params=index_params,
        )
        logger.info(f"Created new Milvus collection: {self._collection_name}")

    def embed_text(self, text: str) -> Optional[List[float]]:
        """Generate an embedding vector for a single text."""
        if not self._ensure_initialized():
            return None
        try:
            vec = self._embedder.encode(
                text,
                normalize_embeddings=True,
                convert_to_numpy=True,
            )
            return vec.tolist()
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            return None

    def embed_batch(self, texts: List[str]) -> Optional[List[List[float]]]:
        """Generate embeddings for a batch of texts."""
        if not self._ensure_initialized():
            return None
        try:
            vecs = self._embedder.encode(
                texts,
                normalize_embeddings=True,
                convert_to_numpy=True,
                batch_size=32,
            )
            return [v.tolist() for v in vecs]
        except Exception as e:
            logger.error(f"Batch embedding generation failed: {e}")
            return None

    def insert_texts(self, records: List[Dict[str, Any]]) -> bool:
        """
        Insert a batch of records into the vector store.

        Each record must contain: text, entity_id, entity_type.
        Embeddings are generated automatically.
        """
        if not self._ensure_initialized():
            return False
        if not records:
            return True

        texts = [r["text"] for r in records]
        embeddings = self.embed_batch(texts)
        if embeddings is None:
            return False

        data = []
        for rec, emb in zip(records, embeddings):
            data.append(
                {
                    "text": rec["text"][:2048],
                    "entity_id": rec.get("entity_id", "")[:128],
                    "entity_type": rec.get("entity_type", "")[:64],
                    "embedding": emb,
                }
            )

        try:
            self._client.insert(collection_name=self._collection_name, data=data)
            logger.info(f"Inserted {len(data)} records into Milvus collection '{self._collection_name}'")
            return True
        except Exception as e:
            logger.error(f"Milvus insert failed: {e}")
            return False

    def search(
        self,
        query_text: str,
        top_k: int = None,
        filter_expr: str = "",
    ) -> List[Dict[str, Any]]:
        """
        Semantic search: embed the query and retrieve the top-k matching records.

        Returns a list of dicts: {text, entity_id, entity_type, distance}
        """
        if not self._ensure_initialized():
            return []

        top_k = top_k or settings.VECTOR_SEARCH_TOP_K
        query_emb = self.embed_text(query_text)
        if query_emb is None:
            return []

        try:
            results = self._client.search(
                collection_name=self._collection_name,
                data=[query_emb],
                anns_field="embedding",
                limit=top_k,
                filter=filter_expr,
                output_fields=["text", "entity_id", "entity_type"],
                search_params={"metric_type": "COSINE"},
            )

            hits = []
            if results and len(results) > 0:
                for hit in results[0]:
                    entity = hit.get("entity", {})
                    hits.append(
                        {
                            "text": entity.get("text", ""),
                            "entity_id": entity.get("entity_id", ""),
                            "entity_type": entity.get("entity_type", ""),
                            "distance": hit.get("distance", 0.0),
                        }
                    )
            return hits
        except Exception as e:
            logger.error(f"Milvus search failed: {e}")
            return []

    def flush(self):
        """Flush inserted data so it becomes searchable."""
        if self._ensure_initialized():
            try:
                self._client.flush(self._collection_name)
            except Exception as e:
                logger.warning(f"Milvus flush failed: {e}")

    def get_stats(self) -> Dict[str, Any]:
        """Return basic stats about the vector store."""
        if not self._ensure_initialized():
            return {"enabled": False, "collection": self._collection_name}

        try:
            stats = self._client.get_collection_stats(self._collection_name)
            return {
                "enabled": True,
                "collection": self._collection_name,
                "dimension": self._dimension,
                "stats": stats,
            }
        except Exception as e:
            logger.warning(f"Failed to get Milvus stats: {e}")
            return {"enabled": True, "collection": self._collection_name, "error": str(e)}

vector_db_service = VectorDBService()