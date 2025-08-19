#!/usr/bin/env python3
"""
Base Content Extractor

Defines the common interface for all content extractors.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from urllib.parse import urlparse


class ContentExtractor(ABC):
    """Base class for all content extractors."""
    
    def __init__(self):
        self.source_type = self.__class__.__name__.replace('Extractor', '').lower()
    
    @abstractmethod
    def can_handle(self, url: str) -> bool:
        """
        Check if this extractor can handle the given URL.
        
        Args:
            url: The URL to check
            
        Returns:
            True if this extractor can handle the URL, False otherwise
        """
        pass
    
    @abstractmethod
    def extract(self, url: str, **kwargs) -> Dict[str, Any]:
        """
        Extract content from the given URL.
        
        Args:
            url: The URL to extract content from
            **kwargs: Additional options specific to the extractor
            
        Returns:
            Dictionary containing extracted content and metadata
            Standard format:
            {
                'success': bool,
                'source_type': str,
                'url': str,
                'title': str,
                'content': str,
                'author': str,
                'published_date': str,
                'metadata': dict,
                'error': str (if success=False)
            }
        """
        pass
    
    def get_domain(self, url: str) -> Optional[str]:
        """Extract domain from URL."""
        try:
            parsed = urlparse(url)
            return parsed.netloc.lower()
        except Exception:
            return None
    
    def normalize_url(self, url: str) -> str:
        """Normalize URL format."""
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url