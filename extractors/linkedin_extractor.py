#!/usr/bin/env python3
"""
LinkedIn Content Extractor

Extracts content from LinkedIn posts and articles.
Uses web scraping to extract post text and metadata.
"""

import re
import requests
from typing import Dict, Any, Optional
from bs4 import BeautifulSoup

from .base import ContentExtractor


class LinkedInExtractor(ContentExtractor):
    """Extractor for LinkedIn posts and articles."""
    
    def __init__(self):
        super().__init__()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def can_handle(self, url: str) -> bool:
        """Check if URL is a LinkedIn post or article."""
        domain = self.get_domain(url)
        return domain and 'linkedin.com' in domain
    
    def extract(self, url: str, **kwargs) -> Dict[str, Any]:
        """
        Extract content from LinkedIn post or article.
        
        Args:
            url: LinkedIn URL
            
        Returns:
            Dictionary with extracted content and metadata
        """
        try:
            url = self.normalize_url(url)
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Determine if it's a post or article
            if '/posts/' in url or '/feed/update/' in url:
                return self._extract_post(url, soup)
            elif '/pulse/' in url or '/article/' in url:
                return self._extract_article(url, soup)
            else:
                # Try to detect based on content
                if soup.find('article') or soup.find('[data-article-id]'):
                    return self._extract_article(url, soup)
                else:
                    return self._extract_post(url, soup)
                    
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
    
    def _extract_post(self, url: str, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract content from LinkedIn post."""
        try:
            # Look for post content in various selectors
            post_selectors = [
                '.feed-shared-text__text-view',
                '.feed-shared-update-v2__commentary',
                '.share-update-card__update-text',
                '[data-test-id="main-feed-activity-card__commentary"]',
                '.activity-content-text'
            ]
            
            content = ""
            for selector in post_selectors:
                elements = soup.select(selector)
                if elements:
                    content = ' '.join([elem.get_text(strip=True) for elem in elements])
                    break
            
            if not content:
                # Fallback: try to find any text content
                content_divs = soup.find_all('div', string=re.compile(r'.{50,}'))
                if content_divs:
                    content = content_divs[0].get_text(strip=True)
            
            # Extract author
            author_selectors = [
                '.feed-shared-actor__name',
                '.update-components-actor__name',
                '.actor-name'
            ]
            
            author = ""
            for selector in author_selectors:
                author_elem = soup.select_one(selector)
                if author_elem:
                    author = author_elem.get_text(strip=True)
                    break
            
            # Extract title (usually first line or author name)
            title = author or "LinkedIn Post"
            if content:
                first_line = content.split('\n')[0][:100]
                if len(first_line) > 20:
                    title = first_line
            
            return {
                'success': True,
                'source_type': self.source_type,
                'url': url,
                'title': title,
                'content': content or "Could not extract post content",
                'author': author,
                'published_date': None,
                'metadata': {
                    'post_type': 'linkedin_post',
                    'content_length': len(content)
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'source_type': self.source_type,
                'url': url,
                'error': f'Post extraction error: {str(e)}'
            }
    
    def _extract_article(self, url: str, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract content from LinkedIn article."""
        try:
            # Extract title
            title_selectors = [
                'h1.reader-article-header__title',
                '.article-header__title',
                'h1'
            ]
            
            title = ""
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    break
            
            # Extract content
            content_selectors = [
                '.reader-article-content',
                '.article-content',
                '[data-article-id] .reader-content',
                '.pulse-article-content'
            ]
            
            content = ""
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    paragraphs = content_elem.find_all(['p', 'div'], string=True)
                    content = '\n\n'.join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
                    break
            
            # Extract author
            author_selectors = [
                '.reader-author-info__author-name',
                '.article-author__name',
                '.author-name'
            ]
            
            author = ""
            for selector in author_selectors:
                author_elem = soup.select_one(selector)
                if author_elem:
                    author = author_elem.get_text(strip=True)
                    break
            
            return {
                'success': True,
                'source_type': self.source_type,
                'url': url,
                'title': title or "LinkedIn Article",
                'content': content or "Could not extract article content",
                'author': author,
                'published_date': None,
                'metadata': {
                    'post_type': 'linkedin_article',
                    'content_length': len(content)
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'source_type': self.source_type,
                'url': url,
                'error': f'Article extraction error: {str(e)}'
            }