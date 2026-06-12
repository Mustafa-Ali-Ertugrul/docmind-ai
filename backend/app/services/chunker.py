from typing import List, Dict
import re

class TextChunker:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def _overlap_sentences(self, sentences: List[str]) -> List[str]:
        if self.chunk_overlap <= 0:
            return []

        overlap = []
        overlap_size = 0

        for sentence in reversed(sentences):
            separator_size = 1 if overlap else 0
            next_size = overlap_size + separator_size + len(sentence)
            if next_size > self.chunk_overlap and overlap:
                break

            overlap.insert(0, sentence)
            overlap_size = next_size

            if overlap_size >= self.chunk_overlap:
                break

        return overlap
    
    def split_text(self, text: str) -> List[Dict]:
        if not text.strip():
            return []

        sentences = [sentence for sentence in re.split(r'(?<=[.!?])\s+', text.strip()) if sentence]
        
        chunks = []
        current_chunk = []
        current_size = 0
        chunk_index = 0
        
        for sentence in sentences:
            sentence_size = len(sentence)
            
            if current_size + sentence_size > self.chunk_size and current_chunk:
                chunk_text = " ".join(current_chunk)
                chunks.append({
                    'index': chunk_index,
                    'content': chunk_text,
                    'char_count': len(chunk_text)
                })
                chunk_index += 1
                
                overlap = self._overlap_sentences(current_chunk)
                current_chunk = overlap + [sentence]
                current_size = len(" ".join(current_chunk))
            else:
                current_chunk.append(sentence)
                current_size = len(" ".join(current_chunk))
        
        if current_chunk:
            chunk_text = " ".join(current_chunk)
            chunks.append({
                'index': chunk_index,
                'content': chunk_text,
                'char_count': len(chunk_text)
            })
        
        return chunks
