import json
import numpy as np
import faiss
import pickle
from typing import List, Dict, Tuple
from sentence_transformers import SentenceTransformer
from config import Config
import os

class VectorDatabase:
    def __init__(self):
        self.model = SentenceTransformer(Config.EMBEDDING_MODEL)
        self.index = None
        self.chunks = []
        self.dimension = 384  # Dimension for all-MiniLM-L6-v2
        
    def create_embeddings(self, texts: List[str]) -> np.ndarray:
        """Create embeddings for a list of texts"""
        print(f"Creating embeddings for {len(texts)} texts...")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings.astype('float32')
    
    def build_index(self, chunks: List[Dict]):
        """Build FAISS index from processed chunks"""
        self.chunks = chunks
        texts = [chunk['text'] for chunk in chunks]
        
        # Create embeddings
        embeddings = self.create_embeddings(texts)
        
        # Build FAISS index
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Add embeddings to index
        self.index.add(embeddings)
        
        print(f"Built FAISS index with {self.index.ntotal} vectors")
    
    def save_index(self, path: str = None):
        """Save FAISS index and chunks to disk"""
        if path is None:
            path = Config.VECTOR_DB_PATH
        
        os.makedirs(path, exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(self.index, os.path.join(path, "faiss_index.bin"))
        
        # Save chunks metadata
        with open(os.path.join(path, "chunks.pkl"), 'wb') as f:
            pickle.dump(self.chunks, f)
        
        print(f"Saved vector database to {path}")
    
    def load_index(self, path: str = None):
        """Load FAISS index and chunks from disk"""
        if path is None:
            path = Config.VECTOR_DB_PATH
        
        # Load FAISS index
        index_path = os.path.join(path, "faiss_index.bin")
        if os.path.exists(index_path):
            self.index = faiss.read_index(index_path)
        
        # Load chunks metadata
        chunks_path = os.path.join(path, "chunks.pkl")
        if os.path.exists(chunks_path):
            with open(chunks_path, 'rb') as f:
                self.chunks = pickle.load(f)
        
        print(f"Loaded vector database from {path}")
        print(f"Index contains {self.index.ntotal if self.index else 0} vectors")
    
    def search(self, query: str, k: int = None) -> List[Dict]:
        """Search for similar chunks given a query"""
        if self.index is None:
            raise ValueError("Index not loaded. Call load_index() first.")
        
        k = k or Config.TOP_K_RESULTS
        
        # Create query embedding
        query_embedding = self.model.encode([query]).astype('float32')
        faiss.normalize_L2(query_embedding)
        
        # Search in index
        scores, indices = self.index.search(query_embedding, k)
        
        # Return results with metadata
        results = []
        for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
            if idx < len(self.chunks):
                result = self.chunks[idx].copy()
                result['similarity_score'] = float(score)
                result['rank'] = i + 1
                results.append(result)
        
        return results
    
    def get_context(self, query: str, max_length: int = None) -> str:
        """Get context string for RAG pipeline"""
        max_length = max_length or Config.MAX_CONTEXT_LENGTH
        
        results = self.search(query)
        context_parts = []
        current_length = 0
        
        for result in results:
            text = result['text']
            if current_length + len(text) <= max_length:
                context_parts.append(f"Source: {result['title']}\n{text}")
                current_length += len(text)
            else:
                # Add partial text if it fits
                remaining = max_length - current_length
                if remaining > 100:  # Only add if meaningful amount remains
                    context_parts.append(f"Source: {result['title']}\n{text[:remaining]}...")
                break
        
        return "\n\n".join(context_parts)

def build_vector_database():
    """Build vector database from processed chunks"""
    # Load processed chunks
    with open("processed_chunks.json", 'r', encoding='utf-8') as f:
        chunks = json.load(f)
    
    # Create and build vector database
    vector_db = VectorDatabase()
    vector_db.build_index(chunks)
    vector_db.save_index()
    
    return vector_db

if __name__ == "__main__":
    # Build the vector database
    db = build_vector_database()
    
    # Test search
    test_query = "What is Meezan Asaan Account?"
    results = db.search(test_query, k=3)
    
    print(f"\nTest search for: '{test_query}'")
    for result in results:
        print(f"Score: {result['similarity_score']:.3f}")
        print(f"Source: {result['title']}")
        print(f"Text: {result['text'][:200]}...")
        print("-" * 50)