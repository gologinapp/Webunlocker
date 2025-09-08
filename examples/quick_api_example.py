#!/usr/bin/env python3
"""
Quick WebUnlocker API Example - Minimal example using raw HTTP requests

This shows the simplest way to use WebUnlocker API with just Python's built-in libraries.
No external dependencies required!
"""

import json
import time
import base64
from urllib.request import Request, urlopen
from urllib.error import HTTPError

# === CONFIGURATION ===
API_URL = "https://api.webunlocker....."
API_KEY = "YOUR_API_KEY"
BASIC_AUTH = "YOUR_USERNAME:YOUR_PASSWORD"  # username:password


# === HELPER FUNCTION ===
def make_request(method, path, data=None):
    """Make an API request with authentication"""
    # Create auth header
    auth_header = "Basic " + base64.b64encode(BASIC_AUTH.encode()).decode()
    
    # Setup request
    req = Request(f"{API_URL}{path}", method=method)
    req.add_header("Authorization", auth_header)
    req.add_header("X-API-Key", API_KEY)
    
    if data:
        req.add_header("Content-Type", "application/json")
        req.data = json.dumps(data).encode()
    
    # Send request
    try:
        with urlopen(req) as response:
            data = response.read()
            return json.loads(data) if data else {}
    except HTTPError as e:
        print(f"Error: {e.code} - {e.read().decode()}")
        raise


# === MAIN WORKFLOW ===
def main():
    # 1. CREATE TASK - Start scraping a website
    print("1️⃣  Creating task...")
    task_data = {
        "url": "https://example.com"  # Website to scrape
    }
    result = make_request("POST", "/tasks/", task_data)
    task_id = result["task_id"]
    print(f"   ✅ Task created: {task_id}")
    
    # 2. CHECK STATUS - Wait until a task completes
    print("\n2️⃣  Waiting for completion...")
    while True:
        status = make_request("GET", f"/tasks/{task_id}/status")
        print(f"   Status: {status['status']}")
        
        if status["status"] == "completed":
            print("   ✅ Task completed!")
            break
        elif status["status"] in ["failed", "cancelled"]:
            print(f"   ❌ Task {status['status']}")
            return
        
        time.sleep(3)  # Wait 3 seconds before the next check
    
    # 3. GET RESULTS - Retrieve the scraped data
    print("\n3️⃣  Getting results...")
    result = make_request("GET", f"/results/{task_id}")
    
    if result.get("result"):
        print(f"   Title: {result['result'].get('title', 'N/A')}")
        print(f"   HTML: {API_URL}{result['result'].get('html', '')}")
        print(f"   Screenshot: {API_URL}{result['result'].get('screenshot', '')}")
        print(f"   Archive: {API_URL}{result['result'].get('archive', '')}")
    
    # 4. DOWNLOAD HTML (optional) - Get the actual HTML content
    print("\n4️⃣  Downloading HTML...")
    req = Request(f"{API_URL}/results/{task_id}/html")
    req.add_header("Authorization", "Basic " + base64.b64encode(BASIC_AUTH.encode()).decode())
    req.add_header("X-API-Key", API_KEY)
    
    with urlopen(req) as response:
        html = response.read().decode()
        print(f"   ✅ Downloaded {len(html)} characters")
        
        # Save to file
        with open(f"result_{task_id}.html", "w", encoding="utf-8") as f:
            f.write(html)
        print(f"   💾 Saved to result_{task_id}.html")


if __name__ == "__main__":
    main()
