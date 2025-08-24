#!/usr/bin/env python3
"""
Generic Web Content Extractor

Extracts content from any web page using web scraping.
Falls back to this extractor when no specialized extractor is available.
"""

import re
import requests
from typing import Dict, Any, Optional, List
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin

from .base import ContentExtractor


class GenericWebExtractor(ContentExtractor):
    """Generic extractor for any web page content."""
    
    def __init__(self):
        super().__init__()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def can_handle(self, url: str) -> bool:
        """
        This extractor can handle any HTTP/HTTPS URL as a fallback.
        It should be registered last in the extractor list.
        """
        try:
            parsed = urlparse(url)
            return parsed.scheme in ('http', 'https') and bool(parsed.netloc)
        except:
            return False
    
    def extract(self, url: str, **kwargs) -> Dict[str, Any]:
        """
        Extract content from any web page.
        
        Args:
            url: Web page URL
            **kwargs: Additional options
            
        Returns:
            Dictionary with extracted content and metadata
        """
        try:
            url = self.normalize_url(url)
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            # Check content type
            content_type = response.headers.get('content-type', '').lower()
            if 'text/html' not in content_type:
                return {
                    'success': False,
                    'source_type': self.source_type,
                    'url': url,
                    'error': f'Unsupported content type: {content_type}'
                }
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "aside"]):
                script.decompose()
            
            # Extract title
            title = self._extract_title(soup)
            
            # Extract main content
            content = self._extract_content(soup)
            
            # Extract author if available
            author = self._extract_author(soup)
            
            # Extract publication date if available
            published_date = self._extract_date(soup)
            
            # Get domain for source identification
            domain = self.get_domain(url)
            
            return {
                'success': True,
                'source_type': 'web',
                'url': url,
                'title': title,
                'content': content,
                'author': author,
                'published_date': published_date,
                'metadata': {
                    'domain': domain,
                    'content_length': len(content),
                    'extraction_method': 'generic_web_scraping'
                }
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'source_type': self.source_type,
                'url': url,
                'error': f'Network error: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'source_type': self.source_type,
                'url': url,
                'error': f'Extraction error: {str(e)}'
            }
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title from various sources."""
        # Try different title sources in order of preference
        title_selectors = [
            'meta[property="og:title"]',
            'meta[name="twitter:title"]',
            'h1',
            'title',
            '.post-title',
            '.article-title',
            '.entry-title'
        ]
        
        for selector in title_selectors:
            elements = soup.select(selector)
            for elem in elements:
                if selector.startswith('meta'):
                    title = elem.get('content', '').strip()
                else:
                    title = elem.get_text(strip=True)
                
                if title and len(title) > 3:
                    return title
        
        return "Web Page"
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from the page."""
        # Try common content containers first
        content_selectors = [
            'article',
            '.post-content',
            '.entry-content',
            '.article-content',
            '.content',
            '.post-body',
            'main',
            '.main-content',
            '#content'
        ]
        
        content_parts = []
        
        # Try structured content first
        for selector in content_selectors:
            elements = soup.select(selector)
            for elem in elements:
                text = self._extract_text_from_element(elem)
                if len(text) > 100:  # Only consider substantial content
                    content_parts.append(text)
                    break
            if content_parts:
                break
        
        # If no structured content found, try paragraph extraction
        if not content_parts:
            paragraphs = soup.find_all(['p', 'div'], string=re.compile(r'.{50,}'))
            for p in paragraphs[:20]:  # Limit to first 20 substantial paragraphs
                text = p.get_text(strip=True)
                if len(text) > 50:
                    content_parts.append(text)
        
        # If still no content, get all text
        if not content_parts:
            body = soup.find('body')
            if body:
                content_parts.append(self._extract_text_from_element(body))
        
        content = '\n\n'.join(content_parts).strip()
        return content if content else "Could not extract content from this page"
    
    def _extract_text_from_element(self, element) -> str:
        """Extract clean text from a BeautifulSoup element."""
        # Get text with some structure preserved
        texts = []
        for elem in element.find_all(['p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li']):
            text = elem.get_text(strip=True)
            if text and len(text) > 10:  # Filter out short/empty elements
                texts.append(text)
        
        if texts:
            return '\n\n'.join(texts)
        else:
            return element.get_text(separator='\n', strip=True)
    
    def _extract_author(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract author information if available."""
        author_selectors = [
            'meta[name="author"]',
            'meta[property="article:author"]',
            '.author',
            '.byline',
            '.post-author',
            '.article-author',
            '[rel="author"]'
        ]
        
        for selector in author_selectors:
            elements = soup.select(selector)
            for elem in elements:
                if selector.startswith('meta'):
                    author = elem.get('content', '').strip()
                else:
                    author = elem.get_text(strip=True)
                
                if author and len(author) < 100:  # Reasonable author name length
                    return author
        
        return None
    
    def _extract_date(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract publication date if available."""
        date_selectors = [
            'meta[property="article:published_time"]',
            'meta[name="dc.date"]',
            'meta[name="date"]',
            'time[datetime]',
            '.published',
            '.post-date',
            '.article-date',
            '.date'
        ]
        
        for selector in date_selectors:
            elements = soup.select(selector)
            for elem in elements:
                if selector.startswith('meta'):
                    date = elem.get('content', '').strip()
                elif elem.name == 'time':
                    date = elem.get('datetime', '') or elem.get_text(strip=True)
                else:
                    date = elem.get_text(strip=True)
                
                if date and len(date) > 4:  # Basic date validation
                    return date
        
        return None
