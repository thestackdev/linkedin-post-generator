#!/usr/bin/env python3
"""
Substack Content Extractor

Extracts content from Substack newsletter posts.
Uses web scraping to extract article text and metadata.
"""

import re
import requests
from typing import Dict, Any, Optional
from bs4 import BeautifulSoup
from datetime import datetime

from .base import ContentExtractor


class SubstackExtractor(ContentExtractor):
    """Extractor for Substack newsletter posts."""
    
    def __init__(self):
        super().__init__()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def can_handle(self, url: str) -> bool:
        """Check if URL is a Substack post."""
        domain = self.get_domain(url)
        
        # Check for explicit Substack domains
        if domain and 'substack.com' in domain:
            return True
            
        # Check for common Substack URL patterns (custom domains)
        if '/p/' in url:  # Common Substack post pattern
            return True
            
        # Check for year-based URLs common in many Substack custom domains
        if re.search(r'/20\d{2}/', url):  # URLs with years like /2024/
            return True
            
        return self._is_likely_substack(url)
    
    def _is_likely_substack(self, url: str) -> bool:
        """Check if URL is likely a Substack custom domain."""
        # Common patterns for Substack custom domains
        patterns = [
            r'/archive',       # Archive page
            r'/subscribe',     # Subscribe page
            r'/about',         # About page typical of Substack
        ]
        return any(re.search(pattern, url.lower()) for pattern in patterns)
    
    def extract(self, url: str, **kwargs) -> Dict[str, Any]:
        """
        Extract content from Substack post.
        
        Args:
            url: Substack post URL
            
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
            
            # Extract subtitle if available
            subtitle = self._extract_subtitle(soup)
            
            # Extract publication name
            publication = self._extract_publication(soup)
            
            # Build metadata
            metadata = {
                'content_length': len(content),
                'word_count': len(content.split()) if content else 0
            }
            
            if subtitle:
                metadata['subtitle'] = subtitle
            if publication:
                metadata['publication'] = publication
            
            return {
                'success': True,
                'source_type': self.source_type,
                'url': url,
                'title': title or "Substack Post",
                'content': content or "Could not extract post content",
                'author': author,
                'published_date': published_date,
                'metadata': metadata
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
        """Extract post title."""
        title_selectors = [
            'h1.post-title',
            'h1[class*="title"]',
            '.available-content h1',
            'article h1',
            'h1',
            'meta[property="og:title"]',
            'meta[name="twitter:title"]'
        ]
        
        for selector in title_selectors:
            if selector.startswith('meta'):
                elem = soup.select_one(selector)
                if elem and elem.get('content'):
                    title = elem.get('content').strip()
                    # Remove publication name if it's appended
                    if ' - ' in title:
                        title = title.split(' - ')[0]
                    return title
            else:
                elem = soup.select_one(selector)
                if elem:
                    title = elem.get_text(strip=True)
                    if title and len(title) > 5:
                        return title
        
        return ""
    
    def _extract_subtitle(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract post subtitle."""
        subtitle_selectors = [
            '.subtitle',
            'h2.post-subtitle',
            'h3.post-subtitle',
            '.post-subtitle',
            'meta[name="description"]'
        ]
        
        for selector in subtitle_selectors:
            if selector.startswith('meta'):
                elem = soup.select_one(selector)
                if elem and elem.get('content'):
                    return elem.get('content').strip()
            else:
                elem = soup.select_one(selector)
                if elem:
                    subtitle = elem.get_text(strip=True)
                    if subtitle:
                        return subtitle
        
        return None
    
    def _extract_author(self, soup: BeautifulSoup) -> str:
        """Extract post author."""
        author_selectors = [
            '.author-name',
            'a[class*="author"]',
            '.byline a',
            'meta[name="author"]',
            '.pencraft a[href*="/profile"]',
            'div[class*="byline"] a'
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
                    if author and not author.startswith('By'):
                        return author
                    elif author.startswith('By '):
                        return author[3:]
        
        return ""
    
    def _extract_publication(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract publication name."""
        pub_selectors = [
            'meta[property="og:site_name"]',
            '.publication-name',
            'a[href="/"][class*="logo"]'
        ]
        
        for selector in pub_selectors:
            if selector.startswith('meta'):
                elem = soup.select_one(selector)
                if elem and elem.get('content'):
                    return elem.get('content').strip()
            else:
                elem = soup.select_one(selector)
                if elem:
                    pub = elem.get_text(strip=True)
                    if pub:
                        return pub
        
        return None
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main post content."""
        # Remove unwanted elements
        for element in soup(['script', 'style', 'nav', 'header', 'footer', 'button']):
            element.decompose()
        
        content_selectors = [
            '.available-content',
            '.post-content',
            'div[class*="body markup"]',
            '.markup',
            'article .available-content',
            'article div[class*="markup"]',
            'div.body',
            'main article'
        ]
        
        for selector in content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                # Remove subscription prompts and buttons
                for unwanted in content_elem.find_all(['button', 'form']):
                    unwanted.decompose()
                
                # Extract paragraphs and headings
                paragraphs = []
                elements = content_elem.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'blockquote', 'ul', 'ol'])
                
                for elem in elements:
                    # Handle lists specially
                    if elem.name in ['ul', 'ol']:
                        list_items = elem.find_all('li')
                        for li in list_items:
                            text = li.get_text(strip=True)
                            if text:
                                paragraphs.append(f"• {text}" if elem.name == 'ul' else f"- {text}")
                    else:
                        text = elem.get_text(strip=True)
                        if text and len(text) > 10:  # Filter out very short elements
                            # Skip common Substack UI elements
                            skip_phrases = ['Subscribe', 'Sign in', 'Share', 'Comment', 'Like']
                            if not any(phrase in text[:20] for phrase in skip_phrases):
                                paragraphs.append(text)
                
                if paragraphs:
                    return '\n\n'.join(paragraphs)
        
        # Fallback: try to get all paragraphs
        all_paragraphs = soup.find_all('p')
        content_parts = []
        for p in all_paragraphs:
            text = p.get_text(strip=True)
            if text and len(text) > 20:  # Only meaningful paragraphs
                content_parts.append(text)
        
        if content_parts:
            return '\n\n'.join(content_parts)
        
        return ""
    
    def _extract_publish_date(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract post publish date."""
        date_selectors = [
            'time[datetime]',
            'meta[property="article:published_time"]',
            '.post-date',
            'div[class*="date"]',
            '.pencraft time'
        ]
        
        for selector in date_selectors:
            elem = soup.select_one(selector)
            if elem:
                if selector == 'time[datetime]' or elem.name == 'time':
                    date = elem.get('datetime')
                    if date:
                        return date
                elif selector.startswith('meta'):
                    date = elem.get('content')
                    if date:
                        return date
                else:
                    date = elem.get_text(strip=True)
                    if date:
                        return date
        
        return None