#!/usr/bin/env python3
"""
YouTube Content Extractor

Extracts transcripts from YouTube videos as clean paragraphs.
Supports language preferences and handles various YouTube URL formats.
"""

import re
import sys
from typing import List, Optional, Dict, Any
from urllib.parse import urlparse, parse_qs

try:
    from youtube_transcript_api import YouTubeTranscriptApi
except ImportError:
    YouTubeTranscriptApi = None

from .base import ContentExtractor


class YouTubeExtractor(ContentExtractor):
    """Extractor for YouTube video transcripts."""
    
    def __init__(self):
        super().__init__()
        if YouTubeTranscriptApi is None:
            print("Warning: youtube-transcript-api not found.")
            print("Install it using: pip install youtube-transcript-api")
    
    def can_handle(self, url: str) -> bool:
        """Check if URL is a YouTube video."""
        domain = self.get_domain(url)
        return domain and ('youtube.com' in domain or 'youtu.be' in domain)
    
    def extract(self, url: str, languages: List[str] = None, preserve_formatting: bool = False, **kwargs) -> Dict[str, Any]:
        """
        Extract transcript from YouTube video.
        
        Args:
            url: YouTube URL or video ID
            languages: List of preferred language codes (defaults to ['en'])
            preserve_formatting: Whether to preserve HTML formatting
            
        Returns:
            Dictionary with transcript data and metadata
        """
        if YouTubeTranscriptApi is None:
            return {
                'success': False,
                'source_type': self.source_type,
                'url': url,
                'error': 'youtube-transcript-api not installed'
            }
        
        video_id = self._extract_video_id(url)
        if not video_id:
            return {
                'success': False,
                'source_type': self.source_type,
                'url': url,
                'error': f'Could not extract video ID from URL: {url}'
            }
        
        if languages is None:
            languages = ['en']
        
        try:
            api = YouTubeTranscriptApi()
            transcript = api.fetch(video_id, languages=languages, preserve_formatting=preserve_formatting)
            
            # Format transcript into clean paragraph
            content = self._format_transcript(list(transcript))
            
            return {
                'success': True,
                'source_type': self.source_type,
                'url': url,
                'title': f'YouTube Video {video_id}',
                'content': content,
                'author': 'YouTube',
                'published_date': None,
                'metadata': {
                    'video_id': video_id,
                    'language': transcript.language,
                    'language_code': transcript.language_code,
                    'is_generated': transcript.is_generated,
                    'total_snippets': len(transcript)
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'source_type': self.source_type,
                'url': url,
                'error': str(e)
            }
    
    def _extract_video_id(self, url: str) -> Optional[str]:
        """Extract video ID from various YouTube URL formats."""
        if not url:
            return None
        
        # If it's already just a video ID (11 characters, alphanumeric and dashes/underscores)
        if re.match(r'^[a-zA-Z0-9_-]{11}$', url):
            return url
        
        # Parse various YouTube URL formats
        patterns = [
            r'(?:v=|\\/)([0-9A-Za-z_-]{11}).*',
            r'(?:embed\\/)([0-9A-Za-z_-]{11})',
            r'(?:youtu\\.be\\/)([0-9A-Za-z_-]{11})',
            r'(?:watch\\?v=)([0-9A-Za-z_-]{11})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        # Try parsing as URL
        try:
            parsed_url = urlparse(url)
            if 'youtube.com' in parsed_url.netloc or 'youtu.be' in parsed_url.netloc:
                if 'youtu.be' in parsed_url.netloc:
                    return parsed_url.path[1:]  # Remove leading slash
                else:
                    query_params = parse_qs(parsed_url.query)
                    return query_params.get('v', [None])[0]
        except Exception:
            pass
        
        return None
    
    def _format_transcript(self, transcript_list: List[Dict[str, Any]]) -> str:
        """Format transcript data into a clean paragraph format."""
        # Join all text segments into a single paragraph
        full_text = ' '.join([
            entry['text'] if isinstance(entry, dict) else entry.text 
            for entry in transcript_list
        ])
        
        return full_text