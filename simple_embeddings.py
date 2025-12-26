import numpy as np
import json
import pickle
import os
from typing import List, Dict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

class SimpleEmbeddings:
    """Simple TF-IDF based embeddings as fallback for sentence-transformers"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2),
            lowercase=True
        )
        self.is_fitted = False
        
    def fit_transform(self, texts: List[str]) -> np.ndarray:
        """Fit the vectorizer and transform texts"""
        # Clean texts
        cleaned_texts = [self._clean_text(text) for text in texts]
        
        # Fit and transform
        embeddings = self.vectorizer.fit_transform(cleaned_texts)
        self.is_fitted = True
        
        return embeddings.toarray().astype('float32')
    
    def transform(self, texts: List[str]) -> np.ndarray:
        """Transform texts using fitted vectorizer"""
        if not self.is_fitted:
            raise ValueError("Vectorizer not fitted. Call fit_transform first.")
        
        cleaned_texts = [self._clean_text(text) for text in texts]
        embeddings = self.vectorizer.transform(cleaned_texts)
        return embeddings.toarray().astype('float32')
    
    def _clean_text(self, text: str) -> str:
        """Clean text for better TF-IDF performance"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\-]', '', text)
        return text.strip().lower()
    
    def save(self, path: str):
        """Save the fitted vectorizer"""
        if not self.is_fitted:
            raise ValueError("Cannot save unfitted vectorizer")
        
        with open(path, 'wb') as f:
            pickle.dump(self.vectorizer, f)
    
    def load(self, path: str):
        """Load a fitted vectorizer"""
        with open(path, 'rb') as f:
            self.vectorizer = pickle.load(f)
        self.is_fitted = True

class SimpleFAISS:
    """Simple FAISS-like interface using sklearn"""
    
    def __init__(self, dimension: int):
        self.dimension = dimension
        self.embeddings = None
        self.ntotal = 0
    
    def add(self, embeddings: np.ndarray):
        """Add embeddings to the index"""
        if self.embeddings is None:
            self.embeddings = embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, embeddings])
        
        self.ntotal = len(self.embeddings)
    
    def search(self, query_embedding: np.ndarray, k: int):
        """Search for similar embeddings"""
        if self.embeddings is None:
            return np.array([[]]), np.array([[]])
        
        # Calculate cosine similarity
        similarities = cosine_similarity(query_embedding, self.embeddings)[0]
        
        # Get top k indices
        top_indices = np.argsort(similarities)[::-1][:k]
        top_scores = similarities[top_indices]
        
        return top_scores.reshape(1, -1), top_indices.reshape(1, -1)

def test_simple_embeddings():
    """Test the simple embeddings system"""
    texts = [
        "Meezan Bank offers Islamic banking services",
        "Digital Asaan Account is a savings account",
        "Car financing is available for customers",
        "Home financing follows Islamic principles"
    ]
    
    # Create embeddings
    embedder = SimpleEmbeddings()
    embeddings = embedder.fit_transform(texts)
    
    print(f"Created embeddings with shape: {embeddings.shape}")
    
    # Create simple index
    index = SimpleFAISS(embeddings.shape[1])
    index.add(embeddings)
    
    # Test search
    query = "What banking services are available?"
    query_embedding = embedder.transform([query])
    
    scores, indices = index.search(query_embedding, k=2)
    
    print(f"Query: {query}")
    print("Results:")
    for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
        print(f"  {i+1}. {texts[idx]} (score: {score:.3f})")

if __name__ == "__main__":
    test_simple_embeddings()