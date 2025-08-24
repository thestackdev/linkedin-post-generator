#!/usr/bin/env python3
"""
Universal Content Extractor

Main interface for extracting content from various sources including:
- YouTube videos
- LinkedIn posts/articles
- Twitter/X posts
- Medium articles
- And more...
"""

from typing import Dict, Any, List, Optional
from extractors import (
    ContentExtractor,
    YouTubeExtractor,
    LinkedInExtractor,
    SubstackExtractor,
    MediumExtractor,
    GenericWebExtractor
)


class UniversalContentExtractor:
    """Universal content extractor that routes to appropriate source-specific extractors."""
    
    def __init__(self):
        self.extractors: List[ContentExtractor] = [
            YouTubeExtractor(),
            LinkedInExtractor(),
            SubstackExtractor(),
            MediumExtractor(),
            GenericWebExtractor()  # Must be last as it's the fallback
        ]
    
    def extract_content(self, url: str, **kwargs) -> Dict[str, Any]:
        """
        Extract content from any supported URL.
        
        Args:
            url: The URL to extract content from
            **kwargs: Additional options passed to the specific extractor
            
        Returns:
            Dictionary containing extracted content and metadata
        """
        # Find the appropriate extractor
        extractor = self._find_extractor(url)
        
        if not extractor:
            return {
                'success': False,
                'source_type': 'unknown',
                'url': url,
                'error': f'No extractor found for URL: {url}. Supported sources: YouTube, LinkedIn, Substack, Medium, Generic Web Pages'
            }
        
        # Extract content using the appropriate extractor
        return extractor.extract(url, **kwargs)
    
    def _find_extractor(self, url: str) -> Optional[ContentExtractor]:
        """Find the appropriate extractor for the given URL."""
        for extractor in self.extractors:
            if extractor.can_handle(url):
                return extractor
        return None
    
    def get_supported_sources(self) -> List[str]:
        """Get list of supported content sources."""
        return [extractor.source_type for extractor in self.extractors]
    
    def add_extractor(self, extractor: ContentExtractor):
        """Add a custom extractor to the system."""
        self.extractors.append(extractor)


def main():
    """Command-line interface for content extraction."""
    import argparse
    import json
    import sys
    
    parser = argparse.ArgumentParser(
        description='Extract content from various sources (YouTube, LinkedIn, Substack, Medium, Generic Web)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  %(prog)s "https://www.linkedin.com/posts/username_post-id"
  %(prog)s "https://example.substack.com/p/article-title"
  %(prog)s "https://medium.com/@author/article-title-123"
  %(prog)s "https://newsletter.example.com/p/post-title" --format json
  %(prog)s "https://example.com/blog/post-title"
        """
    )
    
    parser.add_argument(
        'url',
        help='URL to extract content from'
    )
    
    parser.add_argument(
        '--format', '-f',
        choices=['text', 'json'],
        default='text',
        help='Output format (default: text)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Show additional information'
    )
    
    # YouTube-specific options
    parser.add_argument(
        '--languages', '-l',
        nargs='+',
        default=['en'],
        help='Preferred language codes for YouTube transcripts (default: en)'
    )
    
    args = parser.parse_args()
    
    # Create extractor and extract content
    extractor = UniversalContentExtractor()
    
    if args.verbose:
        print(f"Extracting content from: {args.url}")
        print(f"Supported sources: {', '.join(extractor.get_supported_sources())}")
        print()
    
    # Extract content with YouTube-specific options if needed
    result = extractor.extract_content(args.url, languages=args.languages)
    
    if args.format == 'json':
        print(json.dumps(result, indent=2))
    else:
        if result['success']:
            if args.verbose:
                print(f"Source: {result['source_type']}")
                print(f"Title: {result['title']}")
                if result['author']:
                    print(f"Author: {result['author']}")
                if result.get('published_date'):
                    print(f"Published: {result['published_date']}")
                print(f"Content length: {len(result['content'])} characters")
                print("-" * 50)
            
            print(result['content'])
        else:
            print(f"Error: {result['error']}", file=sys.stderr)
            sys.exit(1)


if __name__ == '__main__':
    main()