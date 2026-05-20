import uuid
import chromadb
import os
import logging
from sentence_transformers import CrossEncoder
from eyram.config import MEMORY_DIR

class Hippocampus:
    def __init__(self, ui):
        self.ui = ui
        self.ui.log("Initializing Persistent Vector Core (Hippocampus)...", style="dim")
        # 1. Initialize the Vector Database (Storage)
        self.client = chromadb.PersistentClient(path=MEMORY_DIR)
        self.collection = self.client.get_or_create_collection(name="eyram_neural_archive")

        # 2. Initialize the Cross-Encoder (Reranker)
        # Using a highly optimized MiniLM model. It is tiny (~80MB) and runs instantly on CPU.
        self.ui.log("Loading Neural Cross-Encoder...", style="dim")
        self.reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2', show_progress_bar=False)

    def memorize(self, data, source="user_input"):
        """Embeds text into the vector space permanently."""
        vector_id = str(uuid.uuid4())
        self.collection.add(
            documents=[data],
            metadatas=[{"source": source}],
            ids=[vector_id]
        )
        self.ui.log(f"Neural imprint stored permanently. [ID: {vector_id[:8]}]", style="dim")

    def recall(self, query, n_results=3):
        """The Two-Stage Retrieval Pipeline."""
        
        # STAGE 1: The Broad Net (Get top 15 fast vector matches)
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=15
            )
        except Exception as e:
            self.ui.error(f"Vector Retrieval Fault: {str(e)}")
            return []

        documents = results.get('documents', [[]])[0]
        
        if not documents:
            return []

        # STAGE 2: The Neural Reranker (Score and sort)
        # Create pairs of [User Query, Retrieved Document]
        pairs = [[query, doc] for doc in documents]
        
        # The Cross-Encoder scores how relevant the document actually is to the query
        scores = self.reranker.predict(pairs)
        
        # Zip the documents and scores together, then sort them by score (highest first)
        scored_docs = list(zip(scores, documents))
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        
        # Extract the top n_results documents with the highest relevance scores
        best_memories = [doc for score, doc in scored_docs[:n_results]]
        
        return best_memories

