#!/usr/bin/env python3
"""
YouTube Transcript Extractor

A simple Python script to extract transcripts from YouTube videos as clean paragraphs.
Supports language preferences and handles various YouTube URL formats.
"""

import argparse
import re
import sys
from typing import List, Optional
from urllib.parse import urlparse, parse_qs

try:
    from youtube_transcript_api import YouTubeTranscriptApi
except ImportError:
    print("Error: youtube-transcript-api not found.")
    print("Please install it using: pip install youtube-transcript-api")
    sys.exit(1)


def extract_video_id(url: str) -> Optional[str]:
    """
    Extract video ID from various YouTube URL formats.
    
    Args:
        url: YouTube URL or video ID
        
    Returns:
        Video ID string or None if not found
    """
    if not url:
        return None
    
    # If it's already just a video ID (11 characters, alphanumeric and dashes/underscores)
    if re.match(r'^[a-zA-Z0-9_-]{11}$', url):
        return url
    
    # Parse various YouTube URL formats
    patterns = [
        r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
        r'(?:embed\/)([0-9A-Za-z_-]{11})',
        r'(?:youtu\.be\/)([0-9A-Za-z_-]{11})',
        r'(?:watch\?v=)([0-9A-Za-z_-]{11})'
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


def get_transcript(video_id: str, languages: List[str] = None, preserve_formatting: bool = False) -> dict:
    """
    Fetch transcript for a YouTube video.
    
    Args:
        video_id: YouTube video ID
        languages: List of preferred language codes (defaults to ['en'])
        preserve_formatting: Whether to preserve HTML formatting
        
    Returns:
        Dictionary with transcript data and metadata
    """
    if languages is None:
        languages = ['en']
    
    try:
        api = YouTubeTranscriptApi()
        
        # Fetch transcript
        transcript = api.fetch(video_id, languages=languages, preserve_formatting=preserve_formatting)
        
        return {
            'success': True,
            'video_id': video_id,
            'language': transcript.language,
            'language_code': transcript.language_code,
            'is_generated': transcript.is_generated,
            'transcript': transcript,  # Keep the original object
            'transcript_list': list(transcript),  # Also provide as list
            'total_snippets': len(transcript)
        }
        
    except Exception as e:
        return {
            'success': False,
            'video_id': video_id,
            'error': str(e)
        }


def format_transcript(transcript_data: dict) -> str:
    """
    Format transcript data into a clean paragraph format.
    
    Args:
        transcript_data: Dictionary with transcript data
        
    Returns:
        Formatted transcript as a paragraph
    """
    if not transcript_data['success']:
        return f"Error: {transcript_data['error']}"
    
    transcript_list = transcript_data['transcript_list']
    
    # Join all text segments into a single paragraph
    full_text = ' '.join([
        entry['text'] if isinstance(entry, dict) else entry.text 
        for entry in transcript_list
    ])
    
    return full_text


def main():
    parser = argparse.ArgumentParser(
        description='Extract transcript from YouTube video as a clean paragraph',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  %(prog)s dQw4w9WgXcQ --languages en es
  %(prog)s "https://youtu.be/dQw4w9WgXcQ" --verbose
        """
    )
    
    parser.add_argument(
        'url',
        help='YouTube URL or video ID'
    )
    
    parser.add_argument(
        '--languages', '-l',
        nargs='+',
        default=['en'],
        help='Preferred language codes (default: en)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Show additional information'
    )
    
    args = parser.parse_args()
    
    # Extract video ID from URL
    video_id = extract_video_id(args.url)
    
    if not video_id:
        print(f"Error: Could not extract video ID from: {args.url}")
        sys.exit(1)
    
    if args.verbose:
        print(f"Extracting transcript for video ID: {video_id}")
        print(f"Preferred languages: {args.languages}")
        print()
    
    # Get transcript
    transcript_data = get_transcript(video_id, languages=args.languages)
    
    if not transcript_data['success']:
        print(f"Error: {transcript_data['error']}")
        sys.exit(1)
    
    if args.verbose:
        print(f"Successfully fetched transcript:")
        print(f"  Language: {transcript_data['language']} ({transcript_data['language_code']})")
        print(f"  Generated: {'Yes' if transcript_data['is_generated'] else 'No'}")
        print(f"  Segments: {transcript_data['total_snippets']}")
        print()
    
    # Format and output transcript
    formatted_transcript = format_transcript(transcript_data)
    print(formatted_transcript)


if __name__ == '__main__':
    main()