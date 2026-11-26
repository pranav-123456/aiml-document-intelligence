"""
Document processing service for text extraction from various file formats.

This service handles extraction of text content from:
- PDF files (using PyMuPDF/fitz for page-aware extraction)
- Plain text files
- Markdown files

LEARNING NOTE: Text extraction is the first step in the RAG pipeline.
The quality of extraction directly affects all downstream tasks (chunking,
embedding, retrieval). We preserve structural information (pages, sections)
to enable precise citations later.
"""

import re
from pathlib import Path
from typing import Dict, List, Tuple
import fitz  # PyMuPDF


class DocumentProcessor:
    """Service for extracting text from documents with structural metadata."""
    
    def extract_text(self, file_path: Path, file_type: str) -> Tuple[str, Dict]:
        """
        Extract text from a document file.
        
        Args:
            file_path: Path to the document file
            file_type: File extension (pdf, txt, md)
            
        Returns:
            Tuple of (extracted_text, metadata_dict)
            
        Raises:
            ValueError: If file type is unsupported or extraction fails
        """
        if file_type == 'pdf':
            return self._extract_from_pdf(file_path)
        elif file_type == 'txt':
            return self._extract_from_txt(file_path)
        elif file_type == 'md':
            return self._extract_from_markdown(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def _extract_from_pdf(self, file_path: Path) -> Tuple[str, Dict]:
        """
        Extract text from PDF using PyMuPDF.
        
        PyMuPDF provides excellent page-level extraction and handles most PDFs well.
        
        LIMITATION: Scanned PDFs (images of text) are NOT supported. These require
        OCR (Optical Character Recognition) which is beyond this learning project's scope.
        
        Returns:
            Tuple of (text, metadata) where metadata includes page_count, char_count, etc.
        """
        try:
            doc = fitz.open(file_path)
            
            # Extract text page by page, preserving page boundaries
            pages_text = []
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                
                # Add page marker for downstream chunking
                # This helps preserve citation information
                page_marker = f"\n[PAGE {page_num + 1}]\n"
                pages_text.append(page_marker + text)
            
            full_text = "\n".join(pages_text)
            
            # Clean up extraction artifacts
            full_text = self._clean_text(full_text)
            
            metadata = {
                "page_count": len(doc),
                "char_count": len(full_text),
                "extraction_method": "pymupdf",
                "has_images": any(page.get_images() for page in doc)
            }
            
            doc.close()
            return full_text, metadata
            
        except Exception as e:
            raise ValueError(f"Failed to extract text from PDF: {str(e)}")
    
    def _extract_from_txt(self, file_path: Path) -> Tuple[str, Dict]:
        """
        Extract text from plain text file.
        
        Handles common encodings (UTF-8, Latin-1) and preserves existing structure.
        Our sample documents already have PAGE and SECTION markers, which we preserve.
        """
        try:
            # Try UTF-8 first, fall back to Latin-1 if that fails
            encodings = ['utf-8', 'latin-1', 'cp1252']
            text = None
            used_encoding = None
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        text = f.read()
                    used_encoding = encoding
                    break
                except UnicodeDecodeError:
                    continue
            
            if text is None:
                raise ValueError("Could not decode file with any supported encoding")
            
            # Light cleaning (remove excessive blank lines but preserve structure)
            text = self._clean_text(text)
            
            metadata = {
                "char_count": len(text),
                "encoding": used_encoding,
                "extraction_method": "direct"
            }
            
            return text, metadata
            
        except Exception as e:
            raise ValueError(f"Failed to extract text from TXT file: {str(e)}")
    
    def _extract_from_markdown(self, file_path: Path) -> Tuple[str, Dict]:
        """
        Extract text from Markdown file.
        
        For this learning project, we treat Markdown as plain text but preserve
        heading markers (# Header) which help with section identification.
        
        A production system might parse Markdown to HTML or extract structure differently.
        """
        # For now, treat Markdown like plain text (it's human-readable as-is)
        # We preserve heading markers like "# Title" and "## Section"
        return self._extract_from_txt(file_path)
    
    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text without removing meaningful content.
        
        Common extraction artifacts:
        - Excessive whitespace
        - Multiple consecutive blank lines
        - Form feed characters (\f)
        - Unusual Unicode characters
        
        IMPORTANT: We're conservative here. Better to have extra whitespace
        than to accidentally delete meaningful content.
        """
        # Remove form feed characters (page breaks)
        text = text.replace('\f', '\n')
        
        # Normalize line endings
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove trailing/leading whitespace from each line
        lines = [line.rstrip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        # Collapse multiple blank lines to max 2
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Remove leading/trailing whitespace from document
        text = text.strip()
        
        return text
    
    def extract_structure_markers(self, text: str) -> List[Dict]:
        """
        Extract structural markers (pages, sections) from text.
        
        This helps with:
        1. Chunk metadata: Know which page/section each chunk came from
        2. Citations: Show users exactly where information originated
        3. Debugging: Understand how document structure affects retrieval
        
        Our sample documents have clear markers:
        - PAGE markers: "PAGE 1", "PAGE 2", etc.
        - SECTION markers: "SECTION 1:", "SECTION 2:", etc.
        
        Returns:
            List of dicts with {type, value, position}
        """
        markers = []
        
        # Find page markers: "PAGE X" or "[PAGE X]"
        for match in re.finditer(r'\[?PAGE\s+(\d+)\]?', text, re.IGNORECASE):
            markers.append({
                "type": "page",
                "value": match.group(1),
                "position": match.start()
            })
        
        # Find section markers: "SECTION X:" (with optional number)
        for match in re.finditer(r'SECTION\s+(\d+[:\.].*?)(?:\n|$)', text, re.IGNORECASE):
            markers.append({
                "type": "section",
                "value": match.group(1).strip(),
                "position": match.start()
            })
        
        return markers


# Global instance
document_processor = DocumentProcessor()
