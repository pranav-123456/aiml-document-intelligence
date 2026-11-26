"""
Text chunking service for splitting documents into manageable segments.

WHY CHUNKING?
1. Embedding models have input length limits (typically 512-8192 tokens)
2. Smaller chunks enable more precise retrieval
3. Chunks with overlap preserve context across boundaries

CHUNKING STRATEGIES:
This implementation uses character-based chunking with overlap:
- Simple and transparent (good for learning)
- Configurable size and overlap
- Preserves word boundaries where possible

Future enhancements could add:
- Sentence-based chunking
- Semantic chunking (group related sentences)
- Hierarchical chunking (summaries + details)
"""

from typing import List, Dict, Optional, Tuple
from config import settings


class ChunkMetadata:
    """Metadata for a single chunk."""
    
    def __init__(
        self,
        chunk_index: int,
        char_count: int,
        source_page: Optional[str] = None,
        source_section: Optional[str] = None,
        start_char: Optional[int] = None,
        end_char: Optional[int] = None
    ):
        self.chunk_index = chunk_index
        self.char_count = char_count
        self.source_page = source_page
        self.source_section = source_section
        self.start_char = start_char
        self.end_char = end_char
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for storage."""
        return {
            "chunk_index": self.chunk_index,
            "char_count": self.char_count,
            "source_page": self.source_page,
            "source_section": self.source_section,
            "start_char": self.start_char,
            "end_char": self.end_char
        }


class Chunker:
    """Service for splitting text into chunks with configurable size and overlap."""
    
    def __init__(
        self,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None
    ):
        """
        Initialize chunker with size and overlap settings.
        
        Args:
            chunk_size: Characters per chunk (defaults to config)
            chunk_overlap: Characters of overlap between chunks (defaults to config)
        """
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap
        
        # Validate settings
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("Overlap must be less than chunk size")
    
    def chunk_text(
        self,
        text: str,
        structure_markers: Optional[List[Dict]] = None
    ) -> List[Tuple[str, ChunkMetadata]]:
        """
        Split text into overlapping chunks with metadata.
        
        Args:
            text: Full document text
            structure_markers: Optional list of page/section markers with positions
            
        Returns:
            List of (chunk_text, metadata) tuples
            
        ALGORITHM:
        1. Split text into chunks of chunk_size characters
        2. Add overlap by backing up chunk_overlap characters for next chunk
        3. Preserve word boundaries (don't split mid-word)
        4. Track which page/section each chunk came from
        """
        if not text or not text.strip():
            return []
        
        chunks = []
        chunk_index = 0
        start_pos = 0
        text_length = len(text)
        
        while start_pos < text_length:
            # Determine end position for this chunk
            end_pos = min(start_pos + self.chunk_size, text_length)
            
            # Extract chunk
            chunk_text = text[start_pos:end_pos]
            
            # If not at document end, try to end at word boundary
            if end_pos < text_length:
                chunk_text = self._adjust_to_word_boundary(chunk_text)
                end_pos = start_pos + len(chunk_text)
            
            # Skip if chunk is too small (might happen at document end)
            if len(chunk_text.strip()) < 10:
                break
            
            # Determine source page and section for this chunk
            source_page, source_section = self._find_source_location(
                start_pos, end_pos, structure_markers
            )
            
            # Create metadata
            metadata = ChunkMetadata(
                chunk_index=chunk_index,
                char_count=len(chunk_text),
                source_page=source_page,
                source_section=source_section,
                start_char=start_pos,
                end_char=end_pos
            )
            
            chunks.append((chunk_text, metadata))
            
            # Move to next chunk position with overlap
            # If we're at the end, break
            if end_pos >= text_length:
                break
            
            start_pos = end_pos - self.chunk_overlap
            chunk_index += 1
        
        return chunks
    
    def _adjust_to_word_boundary(self, text: str) -> str:
        """
        Adjust chunk to end at a word boundary.
        
        Instead of cutting mid-word, we back up to the last space.
        This makes chunks more readable and semantically coherent.
        """
        # If already ends with whitespace, we're good
        if text[-1].isspace():
            return text.rstrip()
        
        # Find last space
        last_space = text.rfind(' ')
        
        # If no space found (single long word), keep original
        if last_space == -1 or last_space < len(text) * 0.5:
            return text
        
        # Cut at last space
        return text[:last_space].rstrip()
    
    def _find_source_location(
        self,
        start_pos: int,
        end_pos: int,
        structure_markers: Optional[List[Dict]]
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Determine which page and section a chunk came from.
        
        Args:
            start_pos: Chunk start position in document
            end_pos: Chunk end position in document
            structure_markers: List of markers with {type, value, position}
            
        Returns:
            Tuple of (page, section)
            
        STRATEGY:
        - Find the most recent page marker before chunk start
        - Find the most recent section marker before chunk start
        """
        if not structure_markers:
            return None, None
        
        # Sort markers by position
        sorted_markers = sorted(structure_markers, key=lambda m: m["position"])
        
        current_page = None
        current_section = None
        
        for marker in sorted_markers:
            marker_pos = marker["position"]
            
            # Only consider markers that come before or at chunk start
            if marker_pos > start_pos:
                break
            
            if marker["type"] == "page":
                current_page = marker["value"]
            elif marker["type"] == "section":
                current_section = marker["value"]
        
        return current_page, current_section
    
    def get_chunk_stats(self, chunks: List[Tuple[str, ChunkMetadata]]) -> Dict:
        """
        Calculate statistics about chunks.
        
        Useful for:
        - Understanding how document was split
        - Debugging chunking behavior
        - Educational inspection of the chunking process
        """
        if not chunks:
            return {
                "total_chunks": 0,
                "total_chars": 0,
                "avg_chunk_size": 0,
                "min_chunk_size": 0,
                "max_chunk_size": 0
            }
        
        chunk_sizes = [len(chunk_text) for chunk_text, _ in chunks]
        
        return {
            "total_chunks": len(chunks),
            "total_chars": sum(chunk_sizes),
            "avg_chunk_size": sum(chunk_sizes) / len(chunk_sizes),
            "min_chunk_size": min(chunk_sizes),
            "max_chunk_size": max(chunk_sizes),
            "chunk_size_setting": self.chunk_size,
            "overlap_setting": self.chunk_overlap
        }


# Global instance with default settings
chunker = Chunker()
