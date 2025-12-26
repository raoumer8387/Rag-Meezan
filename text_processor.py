import json
import re
from typing import List, Dict
from config import Config

class TextProcessor:
    def __init__(self):
        # Simple token estimation (approximately 4 characters per token)
        self.chars_per_token = 4
        
    def count_tokens(self, text: str) -> int:
        """Estimate tokens in text (simple approximation)"""
        return len(text) // self.chars_per_token
    
    def chunk_text(self, text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
        """Split text into overlapping chunks based on estimated token count"""
        if not text.strip():
            return []
            
        chunk_size = chunk_size or Config.CHUNK_SIZE
        overlap = overlap or Config.CHUNK_OVERLAP
        
        # Convert token counts to character counts
        chunk_chars = chunk_size * self.chars_per_token
        overlap_chars = overlap * self.chars_per_token
        
        # Split text into sentences for better chunking
        sentences = re.split(r'[.!?]+', text)
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # Add sentence to current chunk
            test_chunk = current_chunk + ". " + sentence if current_chunk else sentence
            
            # Check if adding this sentence exceeds chunk size
            if len(test_chunk) > chunk_chars and current_chunk:
                # Save current chunk and start new one with overlap
                chunks.append(current_chunk.strip())
                
                # Create overlap by taking last part of current chunk
                overlap_text = self._get_overlap_text(current_chunk, overlap_chars)
                current_chunk = overlap_text + ". " + sentence if overlap_text else sentence
            else:
                current_chunk = test_chunk
        
        # Add the last chunk if it has content
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _get_overlap_text(self, text: str, max_overlap_chars: int) -> str:
        """Get overlap text from the end of current chunk"""
        if len(text) <= max_overlap_chars:
            return text
        
        # Take the last part of the text for overlap
        overlap_text = text[-max_overlap_chars:]
        
        # Try to start from a sentence boundary
        sentence_start = overlap_text.find('. ')
        if sentence_start > 0:
            overlap_text = overlap_text[sentence_start + 2:]
            
        return overlap_text.strip()
    
    def remove_duplicates(self, chunks: List[str], similarity_threshold: float = 0.8) -> List[str]:
        """Remove duplicate or very similar chunks"""
        unique_chunks = []
        
        for chunk in chunks:
            is_duplicate = False
            chunk_words = set(chunk.lower().split())
            
            for existing_chunk in unique_chunks:
                existing_words = set(existing_chunk.lower().split())
                
                # Calculate Jaccard similarity
                intersection = len(chunk_words.intersection(existing_words))
                union = len(chunk_words.union(existing_words))
                
                if union > 0:
                    similarity = intersection / union
                    if similarity > similarity_threshold:
                        is_duplicate = True
                        break
            
            if not is_duplicate and len(chunk.strip()) > 50:  # Minimum chunk length
                unique_chunks.append(chunk)
        
        return unique_chunks
    
    def process_scraped_data(self, input_file: str = "scraped_data.json") -> List[Dict]:
        """Process scraped data into chunks"""
        with open(input_file, 'r', encoding='utf-8') as f:
            scraped_data = json.load(f)
        
        processed_chunks = []
        
        for page_data in scraped_data:
            if not page_data.get('content'):
                continue
                
            # Combine title and content
            full_text = f"{page_data['title']} {page_data['content']}"
            
            # Create chunks
            chunks = self.chunk_text(full_text)
            
            # Add metadata to each chunk
            for i, chunk in enumerate(chunks):
                processed_chunks.append({
                    'text': chunk,
                    'source_url': page_data['url'],
                    'title': page_data['title'],
                    'chunk_id': f"{page_data['url']}_{i}",
                    'token_count': self.count_tokens(chunk)
                })
        
        # Remove duplicates across all chunks
        all_chunk_texts = [chunk['text'] for chunk in processed_chunks]
        unique_texts = self.remove_duplicates(all_chunk_texts)
        
        # Filter processed chunks to keep only unique ones
        unique_chunks = []
        for chunk in processed_chunks:
            if chunk['text'] in unique_texts:
                unique_chunks.append(chunk)
                unique_texts.remove(chunk['text'])  # Remove to avoid duplicates
        
        return unique_chunks
    
    def save_processed_data(self, chunks: List[Dict], filename: str = "processed_chunks.json"):
        """Save processed chunks to file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(chunks, f, indent=2, ensure_ascii=False)
        
        total_tokens = sum(chunk['token_count'] for chunk in chunks)
        print(f"Saved {len(chunks)} chunks with {total_tokens} total tokens to {filename}")

if __name__ == "__main__":
    processor = TextProcessor()
    chunks = processor.process_scraped_data()
    processor.save_processed_data(chunks)
    
    # Print statistics
    avg_tokens = sum(chunk['token_count'] for chunk in chunks) / len(chunks)
    print(f"Average tokens per chunk: {avg_tokens:.1f}")
    print(f"Chunk size range: {min(chunk['token_count'] for chunk in chunks)} - {max(chunk['token_count'] for chunk in chunks)}")