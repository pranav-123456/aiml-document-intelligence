"""
File storage service for secure handling of uploaded documents.

This service handles:
- Secure file storage with UUID-based filenames (never trust user input!)
- File validation (size, extension, content type)
- Safe deletion

SECURITY NOTE: User-supplied filenames are NEVER used as filesystem paths.
All files are stored with UUID-based names to prevent path traversal attacks.
"""

import os
import uuid
from pathlib import Path
from typing import Tuple
import magic  # python-magic-bin for content type detection

from config import settings


class FileStorageService:
    """Service for secure file storage and management."""
    
    def __init__(self):
        """Initialize storage service and ensure upload directory exists."""
        self.upload_dir = Path(settings.upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.max_size_bytes = settings.max_file_size_mb * 1024 * 1024
        self.allowed_extensions = settings.allowed_extensions_list
    
    def validate_file(self, filename: str, file_size: int, file_content: bytes) -> Tuple[bool, str]:
        """
        Validate uploaded file for security and correctness.
        
        Args:
            filename: Original filename from user
            file_size: File size in bytes
            file_content: First bytes of file for content type detection
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check file size
        if file_size == 0:
            return False, "File is empty"
        
        if file_size > self.max_size_bytes:
            max_mb = settings.max_file_size_mb
            return False, f"File size exceeds maximum allowed size of {max_mb}MB"
        
        # Check file extension
        file_ext = Path(filename).suffix.lower().lstrip('.')
        if file_ext not in self.allowed_extensions:
            allowed = ", ".join(self.allowed_extensions)
            return False, f"File type '.{file_ext}' not allowed. Allowed types: {allowed}"
        
        # Verify content type matches extension
        # This prevents renamed files (e.g., malicious.exe renamed to doc.pdf)
        try:
            mime_type = magic.from_buffer(file_content, mime=True)
            
            expected_mimes = {
                'pdf': ['application/pdf'],
                'txt': ['text/plain', 'text/x-python', 'application/octet-stream'],
                'md': ['text/plain', 'text/markdown', 'text/x-markdown']
            }
            
            if file_ext in expected_mimes:
                if mime_type not in expected_mimes[file_ext]:
                    return False, f"File content type '{mime_type}' doesn't match extension '.{file_ext}'"
        except Exception as e:
            # If content type detection fails, log but allow (better UX than rejecting)
            print(f"Warning: Could not detect content type: {e}")
        
        return True, ""
    
    def save_file(self, file_content: bytes, original_filename: str) -> Tuple[str, str]:
        """
        Save uploaded file with secure UUID-based filename.
        
        Args:
            file_content: Full file content as bytes
            original_filename: Original filename (for extension only)
            
        Returns:
            Tuple of (storage_filename, file_extension)
            
        SECURITY: Never use user-supplied filename as storage path!
        """
        # Extract extension (validated already)
        file_ext = Path(original_filename).suffix.lower().lstrip('.')
        
        # Generate secure filename: UUID + extension
        storage_filename = f"{uuid.uuid4()}.{file_ext}"
        file_path = self.upload_dir / storage_filename
        
        # Write file
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        return storage_filename, file_ext
    
    def get_file_path(self, filename: str) -> Path:
        """
        Get full path to stored file.
        
        Args:
            filename: UUID-based storage filename
            
        Returns:
            Path object to file
        """
        return self.upload_dir / filename
    
    def delete_file(self, filename: str) -> bool:
        """
        Delete stored file safely.
        
        Args:
            filename: UUID-based storage filename
            
        Returns:
            True if deleted, False if file doesn't exist
        """
        file_path = self.get_file_path(filename)
        
        if file_path.exists():
            file_path.unlink()
            return True
        return False
    
    def file_exists(self, filename: str) -> bool:
        """Check if stored file exists."""
        return self.get_file_path(filename).exists()


# Global instance
file_storage = FileStorageService()
