# Overview

CreepyCrawler is an OSINT (Open Source Intelligence) web reconnaissance tool designed to extract valuable information from target websites. The application provides both a command-line interface and a web-based interface for conducting automated reconnaissance, extracting social media links, subdomains, email addresses, files, and other intelligence data from websites.

# User Preferences

Preferred communication style: Simple, everyday language.
Autonomy requirement: Application must work completely offline/locally without Replit dependency.

# System Architecture

## Frontend Architecture
The application uses a traditional server-rendered architecture with Bootstrap 5 and vanilla JavaScript for the user interface. The frontend consists of:

- **HTML Templates**: Jinja2-based templates for server-side rendering
- **CSS Styling**: Custom CSS with Bootstrap framework for responsive design and modern UI components
- **JavaScript**: Vanilla JavaScript class-based architecture for handling user interactions and API calls
- **Progressive Enhancement**: Form submissions work without JavaScript as a fallback

## Backend Architecture
The backend follows a Flask-based microservice pattern:

- **Flask Web Framework**: Lightweight Python web framework for handling HTTP requests
- **Subprocess Integration**: Direct integration with the core CreepyCrawler Python module via subprocess calls
- **JSON API Endpoints**: RESTful API design for scan operations
- **Error Handling**: Comprehensive error handling with proper HTTP status codes
- **Security**: WSGI proxy fix for proper header handling behind reverse proxies

## Core Reconnaissance Engine
The CreepyCrawler engine implements a multi-threaded web scraping architecture:

- **Thread Pool Pattern**: Configurable thread pool for concurrent web requests
- **Queue-based Processing**: Thread-safe queue system for managing crawl targets
- **BeautifulSoup Parser**: HTML parsing for content extraction
- **Rate Limiting**: Built-in delays and limits to avoid overwhelming target servers
- **Modular Extraction**: Separate modules for different data types (emails, IPs, social links, etc.)

## Data Processing Pipeline
The application uses a pipeline architecture for data extraction:

- **URL Validation**: Input sanitization and URL format validation
- **Content Fetching**: HTTP requests with custom headers, cookies, and proxy support
- **HTML Parsing**: BeautifulSoup-based parsing for structured data extraction
- **Pattern Matching**: Regex-based extraction for emails, IPs, and other patterns
- **JSON Serialization**: Structured output formatting for web interface consumption

## Security and Rate Limiting
- **Request Timeouts**: 2-minute timeout for scan operations to prevent hanging requests
- **Thread Limits**: Conservative default of 5 threads to avoid overwhelming targets
- **URL Limits**: Default 100 URL limit for web interface scans
- **Input Validation**: URL format validation before processing
- **SSL Verification**: Disabled SSL warnings for reconnaissance purposes (intentional)

# External Dependencies

## Python Libraries
- **Flask**: Web framework for HTTP handling and template rendering
- **BeautifulSoup4**: HTML/XML parsing and content extraction
- **Requests**: HTTP client library for web requests and session management
- **urllib3**: Low-level HTTP library with SSL verification controls

## Frontend Dependencies
- **Bootstrap 5.3.0**: CSS framework for responsive design and UI components
- **Font Awesome 6.4.0**: Icon library for user interface elements
- **CDN Delivery**: External CDN hosting for frontend dependencies

## Optional Integrations
- **FireProx**: Optional AWS API Gateway proxy service for request rotation
- **Custom Headers/Cookies**: Support for authentication and session management
- **Proxy Support**: HTTP/HTTPS proxy integration for request routing

## System Dependencies
- **Python 3**: Core runtime environment
- **Subprocess**: System-level process execution for CLI integration
- **Threading**: Multi-threading support for concurrent operations
- **JSON**: Data serialization for API responses

The architecture emphasizes modularity, allowing the web interface to leverage the existing command-line tool while providing a user-friendly interface for reconnaissance operations.