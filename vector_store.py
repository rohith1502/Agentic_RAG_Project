"""
ChromaDB Vector Store Module with Temporal Context Pruning
Part of "Agentic RAG with Temporal Knowledge Graph Memory for Dynamic Enterprise Environments"

Integrates ChromaDB with local sentence-transformers (all-MiniLM-L6-v2) on CPU.
Supports entity-synchronized metadata invalidation (`superseded: True`) to prune
outdated context chunks and avoid temporal hallucination.
"""

from typing import Any, Dict, List, Optional
import chromadb
from sentence_transformers import SentenceTransformer


class ChromaMemory:
    """
    Local Vector Store backed by ChromaDB and SentenceTransformers.
    Stores unstructured text passages alongside temporal metadata, enabling
    both standard semantic search and temporally pruned active-state search.
    """

    def __init__(
        self,
        collection_name: str = "enterprise_temporal_memory",
        persist_directory: Optional[str] = None,
        model_name: str = "all-MiniLM-L6-v2",
    ):
        self.model_name = model_name
        self.embedding_model = SentenceTransformer(model_name)
        
        if persist_directory:
            self.client = chromadb.PersistentClient(path=persist_directory)
        else:
            self.client = chromadb.Client()

        # Reset or create collection
        try:
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        except Exception:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"},
            )

    def _embed(self, texts: List[str]) -> List[List[float]]:
        """Compute CPU embeddings using all-MiniLM-L6-v2."""
        embeddings = self.embedding_model.encode(
            texts,
            show_progress_bar=False,
            convert_to_numpy=True,
        )
        return embeddings.tolist()

    def add_chunk(
        self,
        doc_id: str,
        text: str,
        timestamp: str,
        metadata: Optional[Dict[str, Any]] = None,
        subject: Optional[str] = None,
        predicate: Optional[str] = None,
        obj: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Compute MiniLM embedding and store text chunk with temporal metadata.
        Defaults `superseded` to False.
        """
        doc_id = str(doc_id).strip()
        text = str(text).strip()
        timestamp = str(timestamp).strip()

        meta: Dict[str, Any] = {
            "timestamp": timestamp,
            "superseded": False,
            "subject": str(subject or ""),
            "predicate": str(predicate or ""),
            "object": str(obj or ""),
        }
        if metadata:
            for k, v in metadata.items():
                if isinstance(v, (str, int, float, bool)):
                    meta[k] = v
                else:
                    meta[k] = str(v)

        embeddings = self._embed([text])

        # Upsert into ChromaDB
        self.collection.upsert(
            ids=[doc_id],
            embeddings=embeddings,
            documents=[text],
            metadatas=[meta],
        )

        return {
            "doc_id": doc_id,
            "text": text,
            "timestamp": timestamp,
            "metadata": meta,
        }

    def mark_chunk_superseded(self, doc_id: str) -> bool:
        """
        Updates metadata of a chunk to `{"superseded": True}` for context pruning.
        """
        try:
            res = self.collection.get(ids=[doc_id], include=["metadatas", "documents"])
            if not res or not res.get("ids"):
                return False

            existing_meta = res["metadatas"][0] if res.get("metadatas") else {}
            existing_meta["superseded"] = True

            self.collection.update(
                ids=[doc_id],
                metadatas=[existing_meta],
            )
            return True
        except Exception:
            return False

    def mark_chunks_by_predicate(self, subject: str, predicate: str) -> List[str]:
        """
        Helper method: Find and mark all active chunks matching subject + predicate as superseded.
        Called automatically when a conflicting temporal fact is ingested.
        """
        superseded_ids = []
        try:
            subject_norm = str(subject).strip().lower()
            predicate_norm = str(predicate).strip().upper().replace(" ", "_")

            all_docs = self.collection.get(include=["metadatas"])
            if not all_docs or not all_docs.get("ids"):
                return []

            for doc_id, meta in zip(all_docs["ids"], all_docs["metadatas"]):
                if not meta:
                    continue
                meta_subj = str(meta.get("subject", "")).strip().lower()
                meta_pred = str(meta.get("predicate", "")).strip().upper().replace(" ", "_")
                
                # Check match
                if meta_subj == subject_norm and meta_pred == predicate_norm and not meta.get("superseded", False):
                    self.mark_chunk_superseded(doc_id)
                    superseded_ids.append(doc_id)

        except Exception:
            pass
        return superseded_ids

    def search(
        self,
        query: str,
        top_k: int = 3,
        include_superseded: bool = False,
    ) -> List[Dict[str, Any]]:
        """
        Retrieves top_k context chunks.
        If `include_superseded` is False (default for Current state queries),
        filters out chunks where `superseded == True` (Context Pruning).
        """
        if self.collection.count() == 0:
            return []

        query_emb = self._embed([query])
        
        # Fetch more candidates to ensure top_k after pruning
        fetch_limit = min(top_k * 4, max(self.collection.count(), 1))
        
        results = self.collection.query(
            query_embeddings=query_emb,
            n_results=fetch_limit,
            include=["documents", "metadatas", "distances"],
        )

        formatted_results = []
        if not results or not results.get("ids") or not results["ids"][0]:
            return []

        for doc_id, doc_text, meta, dist in zip(
            results["ids"][0],
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            is_superseded = bool(meta.get("superseded", False))
            
            # Prune superseded chunks if requested
            if not include_superseded and is_superseded:
                continue

            formatted_results.append(
                {
                    "doc_id": doc_id,
                    "text": doc_text,
                    "metadata": meta,
                    "distance": float(dist),
                    "similarity": round(1.0 - float(dist), 4),
                    "is_superseded": is_superseded,
                    "timestamp": meta.get("timestamp", ""),
                }
            )
            if len(formatted_results) >= top_k:
                break

        return formatted_results

    def search_all_for_comparison(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Baseline retrieval: Returns raw top_k chunks without temporal context pruning.
        Used for evaluation comparison and dashboard side-by-side inspection.
        """
        return self.search(query=query, top_k=top_k, include_superseded=True)

    def get_all_chunks(self) -> List[Dict[str, Any]]:
        """Retrieve all documents in vector store for inspection."""
        if self.collection.count() == 0:
            return []
        res = self.collection.get(include=["documents", "metadatas"])
        chunks = []
        for doc_id, doc, meta in zip(res["ids"], res["documents"], res["metadatas"]):
            chunks.append(
                {
                    "doc_id": doc_id,
                    "text": doc,
                    "metadata": meta or {},
                    "superseded": bool((meta or {}).get("superseded", False)),
                    "timestamp": (meta or {}).get("timestamp", ""),
                }
            )
        return chunks

    def clear(self):
        """Clear all records from Chroma collection."""
        try:
            all_ids = self.collection.get()["ids"]
            if all_ids:
                self.collection.delete(ids=all_ids)
        except Exception:
            pass
