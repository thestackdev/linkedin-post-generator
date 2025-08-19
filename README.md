# LinkedIn Post Writer - Universal Content Extractor

A modular Python system that extracts content from various sources to help create engaging LinkedIn posts. Supports YouTube videos, LinkedIn posts/articles, Substack newsletters, Medium articles, and more.

## Features

- **Multi-Source Support**: Extract content from YouTube, LinkedIn, Substack, Medium
- **Modular Architecture**: Easy to extend with new content sources
- **Clean Text Output**: Formatted content ready for LinkedIn post creation
- **Command-Line Interface**: Simple CLI for quick content extraction
- **Metadata Extraction**: Author, title, publish date, and platform-specific data

## Supported Sources

| Platform | Content Types | Features |
|----------|---------------|----------|
| **YouTube** | Video transcripts | Multiple languages, auto-generated detection |
| **LinkedIn** | Posts, Articles | Author extraction, content type detection |
| **Substack** | Newsletter posts | Publication info, subtitle, custom domains |
| **Medium** | Articles | Reading time, word count, publish date |

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Command Line

Extract content from any supported URL:

```bash
# YouTube video
python content_extractor.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# LinkedIn post
python content_extractor.py "https://www.linkedin.com/posts/username_post-id"

# Substack newsletter
python content_extractor.py "https://example.substack.com/p/article-title"

# Medium article
python content_extractor.py "https://medium.com/@author/article-title-123"

# With verbose output
python content_extractor.py "https://example.com/content" --verbose

# JSON output format
python content_extractor.py "https://example.com/content" --format json
```

### Python API

Use the system programmatically:

```python
from content_extractor import UniversalContentExtractor

extractor = UniversalContentExtractor()

# Extract content from any URL
result = extractor.extract_content("https://www.youtube.com/watch?v=example")

if result['success']:
    print(f"Title: {result['title']}")
    print(f"Author: {result['author']}")
    print(f"Content: {result['content']}")
    print(f"Metadata: {result['metadata']}")
else:
    print(f"Error: {result['error']}")
```

### Output Format

All extractors return a consistent format:

```python
{
    'success': True,                    # Whether extraction succeeded
    'source_type': 'youtube',           # Source platform
    'url': 'https://...',               # Original URL
    'title': 'Video/Article Title',    # Content title
    'content': 'Main content text...',  # Extracted content
    'author': 'Author Name',            # Content creator
    'published_date': '2024-01-01',     # Publication date (if available)
    'metadata': {                       # Platform-specific metadata
        'video_id': 'abc123',
        'language': 'English',
        'duration': '10:30'
    }
}
```

## Extending the System

### Adding a New Extractor

1. Create a new extractor class inheriting from `ContentExtractor`:

```python
from extractors.base import ContentExtractor

class MyCustomExtractor(ContentExtractor):
    def can_handle(self, url: str) -> bool:
        # Return True if this extractor can handle the URL
        return 'myplatform.com' in url
    
    def extract(self, url: str, **kwargs) -> Dict[str, Any]:
        # Extract content and return in standard format
        return {
            'success': True,
            'source_type': self.source_type,
            'url': url,
            'title': '...',
            'content': '...',
            'author': '...',
            'published_date': None,
            'metadata': {}
        }
```

2. Add it to the universal extractor:

```python
from content_extractor import UniversalContentExtractor
from my_custom_extractor import MyCustomExtractor

extractor = UniversalContentExtractor()
extractor.add_extractor(MyCustomExtractor())
```

## Project Structure

```
linkedin-post-writer/
├── content_extractor.py           # Main CLI and universal extractor
├── extractors/                    # Extractor modules
│   ├── __init__.py
│   ├── base.py                   # Base extractor class
│   ├── youtube_extractor.py      # YouTube transcript extraction
│   ├── linkedin_extractor.py     # LinkedIn posts/articles
│   ├── substack_extractor.py     # Substack newsletters
│   └── medium_extractor.py       # Medium articles
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## LinkedIn Post Templates

The extracted content can be used with the LinkedIn post templates defined in `CLAUDE.md`:

- **Quantifier/Statistic Hook**: Use data from articles
- **Social Proof Hook**: Reference success stories
- **Contrarian Opinion**: Challenge points from extracted content
- **And many more...**

## Limitations

- **Rate Limits**: Be mindful of API rate limits and web scraping policies
- **Dynamic Content**: Some platforms use JavaScript rendering that may not be captured
- **Authentication**: Private content requires additional authentication setup
- **Terms of Service**: Ensure compliance with platform ToS when scraping

## Dependencies

- `youtube-transcript-api`: For YouTube transcript extraction
- `requests`: For HTTP requests
- `beautifulsoup4`: For HTML parsing
- `lxml`: For improved parsing performance

## Contributing

To add support for new platforms:

1. Create a new extractor in `extractors/`
2. Implement the `can_handle()` and `extract()` methods
3. Add appropriate tests
4. Update the README documentation

## License

This project is provided as-is for educational and personal use.