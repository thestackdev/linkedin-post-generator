#!/usr/bin/env python3
"""
Medium Content Extractor

Extracts content from Medium articles.
Uses web scraping to extract article text and metadata.
"""

import requests
from typing import Dict, Any, Optional
from bs4 import BeautifulSoup
import re

from .base import ContentExtractor


class MediumExtractor(ContentExtractor):
    """Extractor for Medium articles."""
    
    def __init__(self):
        super().__init__()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def can_handle(self, url: str) -> bool:
        """Check if URL is a Medium article."""
        domain = self.get_domain(url)
        return domain and (
            'medium.com' in domain or 
            'towardsdatascience.com' in domain or
            'hackernoon.com' in domain or
            # Many medium publications use custom domains
            '/m/' in url or
            '@' in url  # Medium profile URLs often contain @
        )
    
    def extract(self, url: str, **kwargs) -> Dict[str, Any]:
        """
        Extract content from Medium article.
        
        Args:
            url: Medium article URL
            
        Returns:
            Dictionary with extracted content and metadata
        """
        try:
            url = self.normalize_url(url)
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title = self._extract_title(soup)
            
            # Extract author
            author = self._extract_author(soup)
            
            # Extract article content
            content = self._extract_content(soup)
            
            # Extract publish date
            published_date = self._extract_publish_date(soup)
            
            # Extract reading time if available
            reading_time = self._extract_reading_time(soup)
            
            return {
                'success': True,
                'source_type': self.source_type,
                'url': url,
                'title': title or "Medium Article",
                'content': content or "Could not extract article content",
                'author': author,
                'published_date': published_date,
                'metadata': {
                    'reading_time': reading_time,
                    'content_length': len(content),
                    'word_count': len(content.split()) if content else 0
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
        """Extract article title."""
        title_selectors = [
            'h1[data-testid="storyTitle"]',
            'h1.graf--title',
            'article h1',
            'h1',
            'meta[property="og:title"]',
            'meta[name="twitter:title"]',
            'title'
        ]
        
        for selector in title_selectors:
            if selector.startswith('meta') or selector == 'title':
                elem = soup.select_one(selector)
                if elem:
                    content = elem.get('content') if selector.startswith('meta') else elem.get_text()
                    if content and content.strip():
                        return content.strip()
            else:
                elem = soup.select_one(selector)
                if elem:
                    title = elem.get_text(strip=True)
                    if title and len(title) > 5:
                        return title
        
        return ""
    
    def _extract_author(self, soup: BeautifulSoup) -> str:
        """Extract article author."""
        author_selectors = [
            'a[rel="author"]',
            '[data-testid="authorName"]',
            '.author-name',
            'meta[name="author"]',
            'meta[property="article:author"]'
        ]
        
        for selector in author_selectors:
            if selector.startswith('meta'):
                elem = soup.select_one(selector)
                if elem and elem.get('content'):
                    return elem.get('content').strip()
            else:
                elem = soup.select_one(selector)
                if elem:
                    author = elem.get_text(strip=True)
                    if author:
                        return author
        
        return ""
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main article content."""
        # Remove unwanted elements
        for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
            element.decompose()
        
        content_selectors = [
            'article section',
            '[data-testid="storyContent"]',
            '.section-content',
            '.postArticle-content',
            'article div.section-inner',
            'article .graf',
            'main article'
        ]
        
        for selector in content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                # Extract paragraphs and text elements
                paragraphs = []
                
                # Look for specific Medium paragraph classes
                graf_elements = content_elem.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
                
                for elem in graf_elements:
                    text = elem.get_text(strip=True)
                    if text and len(text) > 10:  # Filter out very short elements
                        paragraphs.append(text)
                
                if paragraphs:
                    return '\n\n'.join(paragraphs)
        
        # Fallback: extract all paragraphs from article
        article = soup.find('article')
        if article:
            paragraphs = article.find_all('p')
            content_parts = []
            for p in paragraphs:
                text = p.get_text(strip=True)
                if text and len(text) > 20:  # Only meaningful paragraphs
                    content_parts.append(text)
            
            if content_parts:
                return '\n\n'.join(content_parts)
        
        return ""
    
    def _extract_publish_date(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article publish date."""
        date_selectors = [
            'meta[property="article:published_time"]',
            'meta[name="publish-date"]',
            'time[datetime]',
            '[data-testid="storyPublishDate"]'
        ]
        
        for selector in date_selectors:
            elem = soup.select_one(selector)
            if elem:
                if selector.startswith('meta'):
                    date = elem.get('content')
                elif selector == 'time[datetime]':
                    date = elem.get('datetime')
                else:
                    date = elem.get_text(strip=True)
                
                if date:
                    return date.strip()
        
        return None
    
    def _extract_reading_time(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract estimated reading time."""
        # Look for reading time indicators
        reading_time_patterns = [
            r'(\d+)\s*min\s*read',
            r'(\d+)\s*minute\s*read',
            r'Reading\s*time:\s*(\d+)'
        ]
        
        # Search in various elements
        for elem in soup.find_all(['span', 'div', 'p'], string=re.compile(r'\d+\s*min')):
            text = elem.get_text()
            for pattern in reading_time_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    return f"{match.group(1)} min read"
        
        return None