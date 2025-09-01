#!/usr/bin/env python3

import os
import json
import subprocess
import logging
import re
from urllib.parse import urlparse
from flask import Flask, render_template, request, jsonify, flash
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "default_secret_key_for_development")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

def is_valid_url(url):
    """Validate URL format"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def run_creepy_crawler(url):
    """Execute creepyCrawler and return JSON results"""
    try:
        # Prepare the command
        cmd = [
            'python3', 'creepyCrawler.py',
            '--url', url,
            '--json',
            '--suppress_progress',
            '--limit', '100',  # Reasonable limit for web interface
            '--threads', '5'   # Conservative thread count
        ]
        
        app.logger.info(f"Running command: {' '.join(cmd)}")
        
        # Execute creepyCrawler
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5 minute timeout
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
        
        app.logger.info(f"Return code: {result.returncode}")
        app.logger.info(f"Stderr: {result.stderr}")
        
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr.strip() else "Unknown error occurred"
            return {"error": f"CreepyCrawler execution failed: {error_msg}"}
        
        # Try to parse JSON output
        try:
            if result.stdout.strip():
                stdout_text = result.stdout.strip()
                app.logger.info(f"Raw stdout: {stdout_text[:200]}...")
                
                # Try to find JSON in the output - look for { at start of line
                json_lines = []
                for line in stdout_text.split('\n'):
                    line = line.strip()
                    if line.startswith('{') or line.startswith('['):
                        json_lines.append(line)
                
                # If we found potential JSON lines, try to parse them
                if json_lines:
                    for line in reversed(json_lines):
                        try:
                            parsed = json.loads(line)
                            app.logger.info(f"Successfully parsed JSON with keys: {list(parsed.keys()) if isinstance(parsed, dict) else 'array'}")
                            return parsed
                        except json.JSONDecodeError as e:
                            app.logger.warning(f"Failed to parse JSON line: {e}")
                            continue
                
                # Try to parse the entire output as JSON
                try:
                    parsed = json.loads(stdout_text)
                    return parsed
                except json.JSONDecodeError:
                    pass
                
                # Look for JSON block in the output
                json_match = re.search(r'(\{.*\})', stdout_text, re.DOTALL)
                if json_match:
                    try:
                        parsed = json.loads(json_match.group(1))
                        return parsed
                    except json.JSONDecodeError:
                        pass
                
                # If no valid JSON found, return raw output for debugging
                return {"error": "No valid JSON output received", "raw_output": stdout_text}
            else:
                return {"error": "No output received from creepyCrawler"}
                
        except Exception as e:
            app.logger.error(f"JSON parsing error: {str(e)}")
            return {"error": f"Failed to parse results: {str(e)}", "raw_output": result.stdout}
            
    except subprocess.TimeoutExpired:
        return {"error": "Request timeout - the scan took too long to complete (max 5 minutes)"}
    except FileNotFoundError:
        return {"error": "creepyCrawler.py not found. Please ensure the file exists in the application directory."}
    except Exception as e:
        app.logger.error(f"Subprocess error: {str(e)}")
        return {"error": f"Execution error: {str(e)}"}

def format_results(data):
    """Format creepyCrawler results for display"""
    if "error" in data:
        return data
    
    # Initialize result structure
    formatted = {
        "social_links": [],
        "subdomains": [],
        "emails": [],
        "files": [],
        "login_pages": [],
        "interesting": [],
        "cloud_storage": [],
        "js_sources": []
    }
    
    # Map creepyCrawler output to our format
    # Based on the creepyCrawler.py source, these are the main data fields
    field_mapping = {
        "social_links": "social_links",
        "sub_domains": "subdomains", 
        "emails": "emails",
        "files": "files",
        "login_pages": "login_pages",
        "interesting": "interesting",
        "cloud_storage_list": "cloud_storage",
        "js_list": "js_sources"
    }
    
    for crawler_key, display_key in field_mapping.items():
        if crawler_key in data and isinstance(data[crawler_key], list):
            # Remove duplicates and sort
            unique_items = list(set(data[crawler_key]))
            formatted[display_key] = sorted(unique_items)
    
    return formatted

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan():
    """Handle scan request"""
    try:
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({"error": "URL is required"}), 400
        
        url = data['url'].strip()
        
        # Validate URL
        if not url:
            return jsonify({"error": "URL cannot be empty"}), 400
            
        if not is_valid_url(url):
            return jsonify({"error": "Please enter a valid URL (include http:// or https://)"}), 400
        
        # Run creepyCrawler
        app.logger.info(f"Starting scan for URL: {url}")
        results = run_creepy_crawler(url)
        
        if "error" in results:
            return jsonify(results), 500
        
        # Format results for display
        formatted_results = format_results(results)
        
        app.logger.info("Scan completed successfully")
        return jsonify(formatted_results)
        
    except Exception as e:
        app.logger.error(f"Scan error: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.errorhandler(404)
def not_found(error):
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    # Check if creepyCrawler.py exists
    if not os.path.exists('creepyCrawler.py'):
        print("WARNING: creepyCrawler.py not found in current directory.")
        print("Please ensure the creepyCrawler.py file is present for the application to work correctly.")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
