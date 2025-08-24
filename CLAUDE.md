# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a modular Python system for extracting content from various sources (YouTube, LinkedIn, Substack, Medium, generic web pages) to help create engaging LinkedIn posts. The system uses a plugin-based architecture where each content source has its own dedicated extractor class.

## Development Commands

### Running the Application
```bash
# Extract from any supported URL
python content_extractor.py "https://www.youtube.com/watch?v=example"

# With JSON output
python content_extractor.py "https://example.com/content" --format json

# With verbose output for debugging
python content_extractor.py "https://example.com/content" --verbose

# YouTube-specific language options
python content_extractor.py "https://youtube.com/watch?v=example" --languages en es fr
```

### Installation and Setup
```bash
# Install dependencies
pip install -r requirements.txt

# No build or compilation step needed - pure Python
```

### Testing
Currently no formal test suite exists. Test manually using the CLI with various URLs.

## Architecture

### Core Components
- `content_extractor.py` - Main CLI interface and UniversalContentExtractor class
- `extractors/base.py` - Abstract base class defining the ContentExtractor interface
- `extractors/` - Individual extractor modules for each content source

### Plugin System
The system uses a modular extractor pattern where:

1. Each content source has its own extractor class inheriting from `ContentExtractor`
2. Extractors implement `can_handle(url)` to identify supported URLs
3. Extractors implement `extract(url, **kwargs)` to process content
4. The `UniversalContentExtractor` routes URLs to appropriate extractors
5. `GenericWebExtractor` serves as fallback for unsupported sources

### Adding New Extractors
1. Create new class in `extractors/` inheriting from `ContentExtractor`
2. Implement `can_handle()` and `extract()` methods
3. Import and register in `extractors/__init__.py`
4. Add to `UniversalContentExtractor.extractors` list in `content_extractor.py`

### Standard Return Format
All extractors return a consistent dictionary structure:
```python
{
    'success': bool,
    'source_type': str,  # Auto-generated from class name
    'url': str,
    'title': str,
    'content': str,
    'author': str,
    'published_date': str,  # Optional
    'metadata': dict,  # Platform-specific data
    'error': str  # Only present if success=False
}
```

## Key Dependencies
- `youtube-transcript-api` - YouTube transcript extraction
- `requests` - HTTP requests
- `beautifulsoup4` - HTML parsing
- `lxml` - XML/HTML parsing backend

## Development Guidelines
- Keep extractors focused on single content sources
- Follow the established return format for consistency
- Handle errors gracefully with meaningful error messages
- Use the base class helper methods like `get_domain()` and `normalize_url()`
- GenericWebExtractor should remain last in the extractor list as fallback