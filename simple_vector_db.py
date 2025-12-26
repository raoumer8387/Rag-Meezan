import json
import numpy as np
import pickle
from typing import List, Dict, Tuple
from config import Config
import os

# Try to import sentence-transformers, fallback to simple embeddings
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("⚠️  sentence-transformers not available, using simple TF-IDF embeddings")

# Try to import FAISS, fallback to simple similarity
try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    print("⚠️  FAISS not available, using simple cosine similarity")

if not SENTENCE_TRANSFORMERS_AVAILABLE:
    from simple_embeddings import SimpleEmbeddings, SimpleFAISS

class VectorDatabase:
    def __init__(self):
        self.chunks = []
        self.dimension = 384 if SENTENCE_TRANSFORMERS_AVAILABLE else 1000
        
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self.model = SentenceTransformer(Config.EMBEDDING_MODEL)
                self.embedding_type = "sentence_transformers"
            except Exception as e:
                print(f"⚠️  Error loading sentence-transformers: {e}")
                print("Falling back to simple embeddings...")
                self.model = SimpleEmbeddings()
                self.embedding_type = "simple"
                self.dimension = 1000
        else:
            self.model = SimpleEmbeddings()
            self.embedding_type = "simple"
            self.dimension = 1000
        
        self.index = None
        
    def create_embeddings(self, texts: List[str]) -> np.ndarray:
        """Create embeddings for a list of texts"""
        print(f"Creating embeddings for {len(texts)} texts using {self.embedding_type}...")
        
        if self.embedding_type == "sentence_transformers":
            embeddings = self.model.encode(texts, show_progress_bar=True)
            return embeddings.astype('float32')
        else:
            # Use simple TF-IDF embeddings
            embeddings = self.model.fit_transform(texts)
            return embeddings
    
    def build_index(self, chunks: List[Dict]):
        """Build index from processed chunks"""
        self.chunks = chunks
        texts = [chunk['text'] for chunk in chunks]
        
        # Create embeddings
        embeddings = self.create_embeddings(texts)
        
        # Build index
        if FAISS_AVAILABLE and self.embedding_type == "sentence_transformers":
            self.index = faiss.IndexFlatIP(self.dimension)
            faiss.normalize_L2(embeddings)
            self.index.add(embeddings)
        else:
            # Use simple similarity index
            self.index = SimpleFAISS(self.dimension)
            self.index.add(embeddings)
        
        print(f"Built index with {self.index.ntotal} vectors using {self.embedding_type}")
    
    def save_index(self, path: str = None):
        """Save index and chunks to disk"""
        if path is None:
            path = Config.VECTOR_DB_PATH
        
        os.makedirs(path, exist_ok=True)
        
        # Save index
        if FAISS_AVAILABLE and self.embedding_type == "sentence_transformers":
            faiss.write_index(self.index, os.path.join(path, "faiss_index.bin"))
        else:
            # Save simple index
            with open(os.path.join(path, "simple_index.pkl"), 'wb') as f:
                pickle.dump(self.index, f)
        
        # Save model if simple embeddings
        if self.embedding_type == "simple":
            self.model.save(os.path.join(path, "simple_model.pkl"))
        
        # Save chunks metadata
        with open(os.path.join(path, "chunks.pkl"), 'wb') as f:
            pickle.dump(self.chunks, f)
        
        # Save metadata
        metadata = {
            "embedding_type": self.embedding_type,
            "dimension": self.dimension,
            "num_chunks": len(self.chunks)
        }
        with open(os.path.join(path, "metadata.json"), 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"Saved vector database to {path}")
    
    def load_index(self, path: str = None):
        """Load index and chunks from disk"""
        if path is None:
            path = Config.VECTOR_DB_PATH
        
        if not os.path.exists(path):
            print(f"⚠️  Vector database not found at {path}. Run the pipeline first.")
            return
        
        # Load metadata
        metadata_path = os.path.join(path, "metadata.json")
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
            self.embedding_type = metadata.get("embedding_type", "simple")
            self.dimension = metadata.get("dimension", 1000)
        
        # Load index
        if self.embedding_type == "sentence_transformers" and FAISS_AVAILABLE:
            index_path = os.path.join(path, "faiss_index.bin")
            if os.path.exists(index_path):
                self.index = faiss.read_index(index_path)
        else:
            # Load simple index
            index_path = os.path.join(path, "simple_index.pkl")
            if os.path.exists(index_path):
                with open(index_path, 'rb') as f:
                    self.index = pickle.load(f)
            
            # Load simple model
            model_path = os.path.join(path, "simple_model.pkl")
            if os.path.exists(model_path):
                self.model = SimpleEmbeddings()
                self.model.load(model_path)
        
        # Load chunks metadata
        chunks_path = os.path.join(path, "chunks.pkl")
        if os.path.exists(chunks_path):
            with open(chunks_path, 'rb') as f:
                self.chunks = pickle.load(f)
        
        print(f"Loaded vector database from {path}")
        print(f"Index contains {self.index.ntotal if self.index else 0} vectors using {self.embedding_type}")
    
    def search(self, query: str, k: int = None) -> List[Dict]:
        """Search for similar chunks given a query"""
        if self.index is None:
            raise ValueError("Index not loaded. Call load_index() first.")
        
        k = k or Config.TOP_K_RESULTS
        
        # Create query embedding
        if self.embedding_type == "sentence_transformers":
            query_embedding = self.model.encode([query]).astype('float32')
            if FAISS_AVAILABLE:
                faiss.normalize_L2(query_embedding)
        else:
            query_embedding = self.model.transform([query])
        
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
    if not os.path.exists("processed_chunks.json"):
        print("❌ processed_chunks.json not found. Run text processing first.")
        return None
    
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
    
    if db:
        # Test search
        test_query = "What is Meezan Asaan Account?"
        results = db.search(test_query, k=3)
        
        print(f"\nTest search for: '{test_query}'")
        for result in results:
            print(f"Score: {result['similarity_score']:.3f}")
            print(f"Source: {result['title']}")
            print(f"Text: {result['text'][:200]}...")
            print("-" * 50)