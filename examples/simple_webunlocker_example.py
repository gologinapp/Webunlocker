#!/usr/bin/env python3
"""
WebUnlocker Simple Example - A minimal Python script demonstrating WebUnlocker API usage

WebUnlocker is a powerful web scraping service that handles:
- JavaScript rendering
- Anti-bot protection bypass
- Proxy rotation
- CAPTCHA solving
- Browser fingerprinting

This example shows the most basic usage pattern:
1. Create a scraping task
2. Wait for it to complete
3. Get the results

Requirements:
- Python 3.6+
- No external dependencies (uses only a standard library)
"""

import json
import time
import base64
import urllib.request
import urllib.parse
import urllib.error
from typing import Dict, Any


# ============================================================================
# CONFIGURATION - Update these values with your credentials
# ============================================================================

# Your WebUnlocker API endpoint
# This is the base URL for all API requests
API_BASE_URL = "https://api.webunlocker..."

# Your API key for authentication
API_KEY = "YOUR_API_KEY"

# The URL you want to scrape
# This can be any website - WebUnlocker handles complex sites automatically
TARGET_URL = "https://example.com"

# Basic Authentication credentials (required)
# WebUnlocker requires Basic Authentication
BASIC_AUTH_USERNAME = "YOUR_BASIC_AUTH_USERNAME"  # Your Basic Auth username
BASIC_AUTH_PASSWORD = "YOUR_BASIC_AUTH_PASSWORD"  # Your Basic Auth password


# ============================================================================
# MAIN WEBUNLOCKER CLIENT
# ============================================================================

class SimpleWebUnlocker:
    """
    A simple client for WebUnlocker API
    
    This class provides the minimal functionality needed to:
    - Create web scraping tasks
    - Check task status
    - Retrieve results
    """
    
    def __init__(self, base_url: str, api_key: str, basic_auth_username: str, basic_auth_password: str):
        """
        Initialize the WebUnlocker client
        
        Args:
            base_url: The API base URL (e.g., https://api...)
            api_key: Your API authentication key
            basic_auth_username: Username for Basic Authentication (required)
            basic_auth_password: Password for Basic Authentication (required)
        """
        # Remove trailing slash from base URL to avoid double slashes
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.basic_auth_username = basic_auth_username
        self.basic_auth_password = basic_auth_password
        
        print(f"✅ WebUnlocker client initialized")
        print(f"   API endpoint: {self.base_url}")
        print(f"   API key: {api_key[:10]}..." if len(api_key) > 10 else f"   API key: {api_key}")
        print(f"   Basic Auth: Enabled for user '{basic_auth_username}'")
    
    def _add_auth_headers(self, request):
        """
        Add authentication headers to a request
        
        This helper method adds both API key and Basic Auth headers
        to any HTTP request object.
        
        Args:
            request: urllib.request.Request object to add headers to
        """
        # Create Basic Auth header
        auth_string = f"{self.basic_auth_username}:{self.basic_auth_password}"
        auth_bytes = auth_string.encode('utf-8')
        auth_header = base64.b64encode(auth_bytes).decode('ascii')
        
        # Add authentication headers
        request.add_header('Authorization', f'Basic {auth_header}')  # Basic Auth
        request.add_header('X-API-Key', self.api_key)  # API Key authentication
    
    def create_task(self, url: str) -> str:
        """
        Create a new web scraping task
        
        This sends a request to WebUnlocker to start scraping the specified URL.
        WebUnlocker will:
        1. Launch a real browser
        2. Navigate to the URL
        3. Wait for the page to fully load
        4. Handle any anti-bot challenges
        5. Extract the content
        
        Args:
            url: The URL to scrape
            
        Returns:
            task_id: A unique identifier for tracking this task
        """
        print(f"\n📝 Creating scraping task for: {url}")
        
        # Prepare the request data
        request_data = {
            "url": url
        }
        
        # Convert the data to JSON
        json_data = json.dumps(request_data).encode('utf-8')
        
        # Create the HTTP request
        request = urllib.request.Request(
            url=f"{self.base_url}/tasks/",
            data=json_data,
            method='POST'
        )
        
        # Add authentication headers
        self._add_auth_headers(request)
        request.add_header('Content-Type', 'application/json')  # Data format
        
        try:
            # Send the request and get the response
            with urllib.request.urlopen(request) as response:
                # Parse the JSON response
                response_data = json.loads(response.read().decode('utf-8'))
                
                # Extract the task ID
                task_id = response_data['task_id']
                status = response_data['status']
                
                print(f"✅ Task created successfully!")
                print(f"   Task ID: {task_id}")
                print(f"   Initial status: {status}")
                
                return task_id
                
        except urllib.error.HTTPError as e:
            # Handle HTTP errors (4xx, 5xx status codes)
            error_body = e.read().decode('utf-8')
            print(f"❌ Failed to create task: HTTP {e.code}")
            print(f"   Error details: {error_body}")
            raise
        except Exception as e:
            # Handle other errors (network issues, etc.)
            print(f"❌ Unexpected error: {e}")
            raise
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """
        Check the status of a scraping task
        
        Tasks go through several states:
        - pending: Task is queued, waiting for resources
        - processing: Browser is loading the page
        - completed: Successfully scraped the content
        - failed: Something went wrong
        
        Args:
            task_id: The unique task identifier
            
        Returns:
            status_info: Dictionary containing status and other details
        """
        # Create the status check request
        request = urllib.request.Request(
            url=f"{self.base_url}/tasks/{task_id}/status",
            method='GET'
        )
        
        # Add authentication headers
        self._add_auth_headers(request)
        
        try:
            # Send the request
            with urllib.request.urlopen(request) as response:
                # Parse and return the status
                return json.loads(response.read().decode('utf-8'))
                
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            print(f"❌ Failed to get status: HTTP {e.code}")
            print(f"   Error details: {error_body}")
            raise
    
    def wait_for_completion(self, task_id: str, timeout: int = 60) -> bool:
        """
        Wait for a task to complete
        
        This polls the API periodically to check if the task is done.
        Most tasks are completed within 10-30 seconds, but complex sites may take longer.
        
        Args:
            task_id: The unique task identifier
            timeout: Maximum time to wait in seconds (default: 60)
            
        Returns:
            success: True if completed successfully, False if failed
        """
        print(f"\n⏳ Waiting for task to complete (timeout: {timeout}s)...")
        
        start_time = time.time()
        check_interval = 5  # Check every 5 seconds
        
        while True:
            # Check if we've exceeded the timeout
            elapsed = time.time() - start_time
            if elapsed > timeout:
                print(f"⏱️  Timeout reached after {timeout} seconds")
                return False
            
            # Get current status
            status_info = self.get_task_status(task_id)
            current_status = status_info['status']
            
            # Show progress
            print(f"   Status: {current_status} (elapsed: {elapsed:.1f}s)")
            
            # Check if a task is complete
            if current_status == 'completed':
                print(f"✅ Task completed successfully!")
                return True
            elif current_status == 'failed':
                error_msg = status_info.get('error', 'Unknown error')
                print(f"❌ Task failed: {error_msg}")
                return False
            elif current_status == 'cancelled':
                print(f"⚠️  Task was cancelled")
                return False
            
            # Wait before checking again
            time.sleep(check_interval)
    
    def get_result(self, task_id: str) -> Dict[str, Any]:
        """
        Retrieve the scraping results
        
        Once a task is completed, this gets the metadata about the scraped content.
        The result includes paths to:
        - HTML content endpoint
        - Screenshot endpoint
        - Archive endpoint
        - Page title
        
        Args:
            task_id: The unique task identifier
            
        Returns:
            result: Dictionary containing task metadata and result paths
        """
        print(f"\n📊 Retrieving results for task {task_id}...")
        
        # Create the result request
        request = urllib.request.Request(
            url=f"{self.base_url}/results/{task_id}",
            method='GET'
        )
        
        # Add authentication headers
        self._add_auth_headers(request)
        
        try:
            # Send the request
            with urllib.request.urlopen(request) as response:
                # Parse the result
                result = json.loads(response.read().decode('utf-8'))
                
                print(f"✅ Results retrieved successfully!")
                
                # Show a summary of what we got
                if 'result' in result and result['result']:
                    res_data = result['result']
                    if 'title' in res_data:
                        print(f"   Page title: {res_data['title']}")
                    if 'html' in res_data:
                        print(f"   HTML endpoint: {self.base_url}{res_data['html']}")
                    if 'screenshot' in res_data:
                        print(f"   Screenshot endpoint: {self.base_url}{res_data['screenshot']}")
                    if 'archive' in res_data:
                        print(f"   Archive endpoint: {self.base_url}{res_data['archive']}")
                
                return result
                
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            print(f"❌ Failed to get results: HTTP {e.code}")
            print(f"   Error details: {error_body}")
            raise
    
    def get_html(self, task_id: str) -> str:
        """
        Retrieve the HTML content of a completed task
        
        Args:
            task_id: The unique task identifier
            
        Returns:
            html: The scraped HTML content as a string
        """
        print(f"\n🌐 Retrieving HTML for task {task_id}...")
        
        # Create the HTML request
        request = urllib.request.Request(
            url=f"{self.base_url}/results/{task_id}/html",
            method='GET'
        )
        
        # Add authentication headers
        self._add_auth_headers(request)
        
        try:
            # Send the request
            with urllib.request.urlopen(request) as response:
                # Read the HTML content
                html_content = response.read().decode('utf-8')
                print(f"✅ HTML retrieved: {len(html_content):,} characters")
                return html_content
                
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            print(f"❌ Failed to get HTML: HTTP {e.code}")
            print(f"   Error details: {error_body}")
            raise
    
    def get_screenshot(self, task_id: str) -> bytes:
        """
        Retrieve the screenshot of a completed task
        
        Args:
            task_id: The unique task identifier
            
        Returns:
            screenshot: The screenshot as binary data (PNG format)
        """
        print(f"\n📸 Retrieving screenshot for task {task_id}...")
        
        # Create the screenshot request
        request = urllib.request.Request(
            url=f"{self.base_url}/results/{task_id}/screenshot",
            method='GET'
        )
        
        # Add authentication headers
        self._add_auth_headers(request)
        
        try:
            # Send the request
            with urllib.request.urlopen(request) as response:
                # Read the screenshot data
                screenshot_data = response.read()
                print(f"✅ Screenshot retrieved: {len(screenshot_data):,} bytes")
                return screenshot_data
                
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            print(f"❌ Failed to get screenshot: HTTP {e.code}")
            print(f"   Error details: {error_body}")
            raise
    
    def get_archive(self, task_id: str) -> bytes:
        """
        Retrieve the archive (ZIP file) of a completed task
        
        Args:
            task_id: The unique task identifier
            
        Returns:
            archive: The ZIP archive as binary data
        """
        print(f"\n📦 Retrieving archive for task {task_id}...")
        
        # Create the archive request
        request = urllib.request.Request(
            url=f"{self.base_url}/results/{task_id}/archive",
            method='GET'
        )
        
        # Add authentication headers
        self._add_auth_headers(request)
        
        try:
            # Send the request
            with urllib.request.urlopen(request) as response:
                # Read the archive data
                archive_data = response.read()
                print(f"✅ Archive retrieved: {len(archive_data):,} bytes")
                return archive_data
                
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            print(f"❌ Failed to get archive: HTTP {e.code}")
            print(f"   Error details: {error_body}")
            raise


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """
    Main function demonstrating WebUnlocker usage
    
    This shows the complete workflow:
    1. Initialize the client
    2. Create a scraping task
    3. Wait for it to complete
    4. Get and display the results
    """
    
    print("=" * 60)
    print("WebUnlocker Simple Example")
    print("=" * 60)
    
    # Step 1: Create the WebUnlocker client
    # This handles all communication with the API
    # Basic Auth credentials are required for authentication
    client = SimpleWebUnlocker(
        API_BASE_URL, 
        API_KEY,
        BASIC_AUTH_USERNAME,
        BASIC_AUTH_PASSWORD
    )
    
    try:
        # Step 2: Create a scraping task
        # This tells WebUnlocker to start scraping your target URL
        task_id = client.create_task(TARGET_URL)
        
        # Step 3: Wait for the task to complete
        # WebUnlocker is now loading the page in a real browser
        success = client.wait_for_completion(task_id, timeout=60)
        
        if success:
            # Step 4: Get the results
            # This retrieves all the scraped content
            result = client.get_result(task_id)
            
            # Step 5: Process the results
            # Here we just print a preview, but you could:
            # - Save to a file
            # - Parse with BeautifulSoup
            # - Extract specific data
            # - Store in a database
            
            print("\n" + "=" * 60)
            print("SCRAPED CONTENT PREVIEW")
            print("=" * 60)
            
            # Show page title if available
            if 'result' in result and result['result']:
                title = result['result'].get('title', 'No title')
                print(f"\n📄 Page Title: {title}")

            # Save metadata to a JSON file
            metadata_file = f"webunlocker_metadata_{task_id}.json"
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"\n💾 Metadata saved to: {metadata_file}")
            
            # Save HTML content to a file
            try:
                html_content = client.get_html(task_id)
                if html_content:
                    # Show the first 500 characters of HTML
                    html_preview = html_content[:500]
                    print(f"\n🌐 HTML Preview:\n{html_preview}...")
                    html_file = f"webunlocker_page_{task_id}.html"
                    with open(html_file, 'w', encoding='utf-8') as f:
                        f.write(html_content)
                    print(f"💾 HTML saved to: {html_file}")
            except Exception as e:
                print(f"\n⚠️  Could not retrieve HTML: {e}")
            
            # Save a screenshot to a file
            try:
                screenshot_data = client.get_screenshot(task_id)
                if screenshot_data:
                    screenshot_file = f"webunlocker_screenshot_{task_id}.png"
                    with open(screenshot_file, 'wb') as f:
                        f.write(screenshot_data)
                    print(f"💾 Screenshot saved to: {screenshot_file}")
            except Exception as e:
                print(f"⚠️  Could not save screenshot: {e}")
            
            # Save an archive (a ZIP file) from API
            try:
                archive_data = client.get_archive(task_id)
                if archive_data:
                    archive_file = f"webunlocker_archive_{task_id}.zip"
                    with open(archive_file, 'wb') as f:
                        f.write(archive_data)
                    print(f"💾 Archive (ZIP) saved to: {archive_file}")
            except Exception as e:
                print(f"⚠️  Could not save archive: {e}")
            
        else:
            print("\n⚠️  Task did not complete successfully")
            print("   Possible reasons:")
            print("   - The website blocked the request")
            print("   - Network timeout")
            print("   - Invalid URL")
            print("   - API quota exceeded")
            
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        print("\n🔍 Troubleshooting tips:")
        print("   1. Check your API_KEY is correct")
        print("   2. Verify the API_BASE_URL is accessible")
        print("   3. Ensure TARGET_URL is a valid website")
        print("   4. Check your API quota/limits")
        print("   5. Review any error messages above")


# ============================================================================
# ADDITIONAL EXAMPLES (Uncomment to use)
# ============================================================================

def example_batch_scraping():
    """
    Example of scraping multiple URLs
    
    For production use, you might want to:
    - Process URLs in batches
    - Handle rate limits
    - Implement retry logic
    - Use concurrent requests
    """
    
    urls_to_scrape = [
        "https://example.com",
        "https://example.com",
        "https://example.com"
    ]
    
    client = SimpleWebUnlocker(API_BASE_URL, API_KEY, BASIC_AUTH_USERNAME, BASIC_AUTH_PASSWORD)
    results = []
    
    for url in urls_to_scrape:
        try:
            # Create a task
            task_id = client.create_task(url)
            
            # Wait for completion
            if client.wait_for_completion(task_id):
                # Get results
                result = client.get_result(task_id)
                results.append({
                    "url": url,
                    "success": True,
                    "data": result
                })
            else:
                results.append({
                    "url": url,
                    "success": False,
                    "data": None
                })
                
            # Be nice to the API - add a small delay between requests
            time.sleep(1)
            
        except Exception as e:
            print(f"Failed to scrape {url}: {e}")
            results.append({
                "url": url,
                "success": False,
                "error": str(e)
            })
    
    return results


# ============================================================================
# RUN THE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    # Run the main example
    main()
    
    # Uncomment to run additional examples:
    # example_batch_scraping()
