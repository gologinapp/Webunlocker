# WebUnlocker API Usage Guide

Quick guide showing the API workflow with cURL examples.

## 🔑 Authentication

All requests require a single API key header:
```
X-API-Key: YOUR_API_KEY
```

Get your API key by contacting: `webunlocker@gologin.com`

## ⚙️ Execution Modes

WebUnlocker supports two execution modes controlled by the `async` query parameter:

### Synchronous Mode (default)
- Task is processed immediately and waits until completion
- Returns complete results in single response (HTML & screenshot as data)
- No polling or additional API calls needed
- May timeout on complex websites (>30 seconds)
- Best for simple scripts and quick tasks
- **Usage:** No parameter needed, or use `?async=false`

### Asynchronous Mode (`?async=true`)
- Task is queued and processed in background
- Returns immediately with status `running`
- Requires polling to check completion status
- Get results via separate API calls
- Recommended for complex websites or batch processing

## 📋 Request Parameters

### Required Parameters

When creating a task, only one parameter is required:

**`url`** (string, required)
- The target website URL to parse
- Must be a valid HTTP or HTTPS URL
- Maximum length: 2,048 characters

**Example:**
```json
{
  "url": "https://example.com"
}
```

### Query Parameters

**`async`** (boolean, optional, default: `false`)
- Controls execution mode
- `false` or omitted: Synchronous mode (waits for completion)
- `true`: Asynchronous mode (immediate return, requires polling)

**Example:**
```bash
# Sync mode (default)
POST /api/parsing/v1/tasks

# Async mode
POST /api/parsing/v1/tasks?async=true
```

### Future Parameters

Additional parameters may be supported in future versions for advanced use cases. Current version focuses on simplicity with just the URL parameter.

---

## 📋 API Workflow

### Synchronous Mode Workflow (Default)

#### Step 1: Create a Task
Create task and get results immediately.

```bash
curl -X POST https://api.webunlocker.gologin.com/api/parsing/v1/tasks \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com"
  }'
```

Or explicitly:
```bash
curl -X POST https://api.webunlocker.gologin.com/api/parsing/v1/tasks?async=false \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com"
  }'
```

**Response (task completed immediately):**
```json
{
  "task_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "completed",
  "result": {
    "html": "<html><head><title>Example Domain</title>...</html>",
    "screenshot": "data:image/png;base64,iVBORw0KGgoAAAANSUh...",
    "title": "Example Domain"
  },
  "presigned_urls": null,
  "error": null,
  "execution_time": 5.81,
  "created_at": "2024-01-01T12:00:00Z",
  "completed_at": "2024-01-01T12:00:05Z"
}
```

**Note:** In synchronous mode, the response contains actual data:
- `result.html` - Full HTML content as string
- `result.screenshot` - Base64-encoded PNG image (data URI format)
- No additional API calls needed

---

### Asynchronous Mode Workflow

#### Step 1: Create a Task
Start a new web scraping task in background.

```bash
curl -X POST https://api.webunlocker.gologin.com/api/parsing/v1/tasks?async=true \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com"
  }'
```

**Response:**
```json
{
  "task_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "running",
  "created_at": "2024-01-01T12:00:00Z",
  "status_url": "/api/tasks/123e4567.../status"
}
```

#### Step 2: Check Task Status
Poll the status until task completes.

```bash
curl -X GET https://api.webunlocker.gologin.com/api/parsing/v1/tasks/{task_id}/status \
  -H "X-API-Key: YOUR_API_KEY"
```

**Response states:**
- `pending` - Task is queued
- `running` - Browser is loading the page
- `completed` - Success! Results ready
- `failed` - Something went wrong
- `cancelled` - Task was cancelled

#### Step 3: Get Results Metadata
Once completed, get the result information.

```bash
curl -X GET https://api.webunlocker.gologin.com/api/parsing/v1/results/{task_id} \
  -H "X-API-Key: YOUR_API_KEY"
```

**Response:**
```json
{
  "task_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "completed",
  "result": {
    "title": "Example Domain",
    "html": "/results/123e4567.../html",
    "screenshot": "/results/123e4567.../screenshot",
    "archive": "/results/123e4567.../archive"
  },
  "error": null
}
```

#### Step 4: Download Content

**Get HTML:**
```bash
curl -X GET https://api.webunlocker.gologin.com/api/parsing/v1/results/{task_id}/html \
  -H "X-API-Key: YOUR_API_KEY" \
  -o page.html
```

**Get Screenshot:**
```bash
curl -X GET https://api.webunlocker.gologin.com/api/parsing/v1/results/{task_id}/screenshot \
  -H "X-API-Key: YOUR_API_KEY" \
  -o screenshot.png
```

**Get Archive (ZIP with HAR):**
```bash
curl -X GET https://api.webunlocker.gologin.com/api/parsing/v1/results/{task_id}/archive \
  -H "X-API-Key: YOUR_API_KEY" \
  -o archive.zip
```

---

## 🔄 Complete Flow Diagrams

### Synchronous Mode (Default):
```
1. POST /api/parsing/v1/tasks
   (or POST /api/parsing/v1/tasks?async=false)
   └─> Waits and returns completed task with full data

2. Parse response.result.html and response.result.screenshot
   └─> Data is already in the response, no additional calls needed
```

### Asynchronous Mode:
```
1. POST /api/parsing/v1/tasks?async=true
   └─> Returns task_id with status="running"

2. GET /api/parsing/v1/tasks/{task_id}/status
   └─> Poll until status="completed"

3. GET /api/parsing/v1/results/{task_id}
   └─> Get result metadata with endpoint paths

4. GET /api/parsing/v1/results/{task_id}/html
   GET /api/parsing/v1/results/{task_id}/screenshot
   GET /api/parsing/v1/results/{task_id}/archive
   └─> Download actual content files
```

---

## ⚡ Quick Examples

### Synchronous Mode (Bash) - Default

Simplest approach - get results immediately:

```bash
#!/bin/bash

# Config
API_URL="https://api.webunlocker.gologin.com"
API_KEY="your_api_key"

# Create task in sync mode (default, returns when complete)
RESPONSE=$(curl -s -X POST "$API_URL/api/parsing/v1/tasks" \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}')

TASK_ID=$(echo $RESPONSE | jq -r '.task_id')
STATUS=$(echo $RESPONSE | jq -r '.status')

if [ "$STATUS" = "completed" ]; then
  echo "Task completed: $TASK_ID"

  # Extract HTML from response
  echo $RESPONSE | jq -r '.result.html' > "result_$TASK_ID.html"

  # Extract screenshot (base64) and decode
  echo $RESPONSE | jq -r '.result.screenshot' | sed 's/data:image\/png;base64,//' | base64 -d > "screenshot_$TASK_ID.png"

  echo "Saved HTML and screenshot"
else
  echo "Task failed: $STATUS"
  echo $RESPONSE | jq -r '.error'
fi
```

### Asynchronous Mode (Bash)

For long-running tasks or batch processing:

```bash
#!/bin/bash

# Config
API_URL="https://api.webunlocker.gologin.com"
API_KEY="your_api_key"

# 1. Create task in async mode
RESPONSE=$(curl -s -X POST "$API_URL/api/parsing/v1/tasks?async=true" \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}')

TASK_ID=$(echo $RESPONSE | jq -r '.task_id')
echo "Task created: $TASK_ID"

# 2. Wait for completion
while true; do
  STATUS=$(curl -s "$API_URL/api/parsing/v1/tasks/$TASK_ID/status" \
    -H "X-API-Key: $API_KEY" \
    | jq -r '.status')

  echo "Status: $STATUS"

  if [ "$STATUS" = "completed" ]; then
    break
  elif [ "$STATUS" = "failed" ]; then
    echo "Task failed!"
    exit 1
  fi

  sleep 3
done

# 3. Download HTML
curl -s "$API_URL/api/parsing/v1/results/$TASK_ID/html" \
  -H "X-API-Key: $API_KEY" \
  -o "result_$TASK_ID.html"

echo "Downloaded to result_$TASK_ID.html"
```

### Synchronous Mode (Python)

Simple and straightforward approach:

```python
import requests
import base64
import json

# Config
API_URL = "https://api.webunlocker.gologin.com"
API_KEY = "your_api_key"

# Create task in sync mode (default, returns when complete)
response = requests.post(
    f"{API_URL}/api/parsing/v1/tasks",
    headers={
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    },
    json={"url": "https://example.com"}
)

data = response.json()
task_id = data["task_id"]
status = data["status"]

if status == "completed":
    print(f"Task completed: {task_id}")

    # Extract HTML from response
    html_content = data["result"]["html"]
    with open(f"result_{task_id}.html", "w", encoding="utf-8") as f:
        f.write(html_content)

    # Extract screenshot (base64) and decode
    screenshot_data = data["result"]["screenshot"]
    # Remove data URI prefix if present
    if screenshot_data.startswith("data:image/png;base64,"):
        screenshot_data = screenshot_data.replace("data:image/png;base64,", "")

    screenshot_bytes = base64.b64decode(screenshot_data)
    with open(f"screenshot_{task_id}.png", "wb") as f:
        f.write(screenshot_bytes)

    print("Saved HTML and screenshot")
elif status == "failed":
    print(f"Task failed: {status}")
    print(data.get("error"))
elif status == "timeout":
    print(f"Task timeout: {data.get('error')}")
    print(f"Use GET /tasks/{task_id}/status to check progress")
```

### Asynchronous Mode (Python)

For long-running tasks or batch processing:

```python
import requests
import time

# Config
API_URL = "https://api.webunlocker.gologin.com"
API_KEY = "your_api_key"

# 1. Create task in async mode
response = requests.post(
    f"{API_URL}/api/parsing/v1/tasks?async=true",
    headers={
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    },
    json={"url": "https://example.com"}
)

data = response.json()
task_id = data["task_id"]
print(f"Task created: {task_id}")

# 2. Wait for completion
while True:
    status_response = requests.get(
        f"{API_URL}/api/parsing/v1/tasks/{task_id}/status",
        headers={"X-API-Key": API_KEY}
    )

    status_data = status_response.json()
    status = status_data["status"]
    print(f"Status: {status}")

    if status == "completed":
        break
    elif status == "failed":
        print("Task failed!")
        print(status_data.get("error"))
        exit(1)

    time.sleep(3)

# 3. Download HTML
html_response = requests.get(
    f"{API_URL}/api/parsing/v1/results/{task_id}/html",
    headers={"X-API-Key": API_KEY}
)

with open(f"result_{task_id}.html", "wb") as f:
    f.write(html_response.content)

print(f"Downloaded to result_{task_id}.html")
```

### Synchronous Mode (JavaScript/Node.js)

Using built-in `fetch` API (Node.js 18+):

```javascript
// Config
const API_URL = "https://api.webunlocker.gologin.com";
const API_KEY = "your_api_key";

// Create task in sync mode (default, returns when complete)
const response = await fetch(`${API_URL}/api/parsing/v1/tasks`, {
  method: "POST",
  headers: {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
  },
  body: JSON.stringify({ url: "https://example.com" })
});

const data = await response.json();
const { task_id, status } = data;

if (status === "completed") {
  console.log(`Task completed: ${task_id}`);

  // Extract HTML from response
  const htmlContent = data.result.html;
  await fs.writeFile(`result_${task_id}.html`, htmlContent, "utf-8");

  // Extract screenshot (base64) and decode
  let screenshotData = data.result.screenshot;
  // Remove data URI prefix if present
  if (screenshotData.startsWith("data:image/png;base64,")) {
    screenshotData = screenshotData.replace("data:image/png;base64,", "");
  }

  const screenshotBuffer = Buffer.from(screenshotData, "base64");
  await fs.writeFile(`screenshot_${task_id}.png`, screenshotBuffer);

  console.log("Saved HTML and screenshot");
} else if (status === "failed") {
  console.log(`Task failed: ${status}`);
  console.log(data.error);
} else if (status === "timeout") {
  console.log(`Task timeout: ${data.error}`);
  console.log(`Use GET /tasks/${task_id}/status to check progress`);
}
```

### Asynchronous Mode (JavaScript/Node.js)

For long-running tasks or batch processing:

```javascript
import fs from "fs/promises";

// Config
const API_URL = "https://api.webunlocker.gologin.com";
const API_KEY = "your_api_key";

// Helper function to sleep
const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));

// 1. Create task in async mode
const createResponse = await fetch(`${API_URL}/api/parsing/v1/tasks?async=true`, {
  method: "POST",
  headers: {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
  },
  body: JSON.stringify({ url: "https://example.com" })
});

const createData = await createResponse.json();
const task_id = createData.task_id;
console.log(`Task created: ${task_id}`);

// 2. Wait for completion
while (true) {
  const statusResponse = await fetch(
    `${API_URL}/api/parsing/v1/tasks/${task_id}/status`,
    { headers: { "X-API-Key": API_KEY } }
  );

  const statusData = await statusResponse.json();
  const status = statusData.status;
  console.log(`Status: ${status}`);

  if (status === "completed") {
    break;
  } else if (status === "failed") {
    console.log("Task failed!");
    console.log(statusData.error);
    process.exit(1);
  }

  await sleep(3000);
}

// 3. Download HTML
const htmlResponse = await fetch(
  `${API_URL}/api/parsing/v1/results/${task_id}/html`,
  { headers: { "X-API-Key": API_KEY } }
);

const htmlContent = await htmlResponse.text();
await fs.writeFile(`result_${task_id}.html`, htmlContent, "utf-8");

console.log(`Downloaded to result_${task_id}.html`);
```

---

## 📊 Rate Limits & Quotas

### Rate Limiting

WebUnlocker enforces rate limits to ensure fair usage and system stability. Rate limits are tracked per API key.

**Rate Limit Headers:**

Every API response includes rate limit information in headers:

```bash
X-RateLimit-Limit-Hour: 5000
X-RateLimit-Remaining-Hour: 4999
X-RateLimit-Reset-Hour: 1696755600

X-RateLimit-Limit-Day: 100000
X-RateLimit-Remaining-Day: 99999
X-RateLimit-Reset-Day: 1696809600
```

**When Rate Limit Exceeded:**

If you exceed your rate limit, you'll receive a `429 Too Many Requests` response:

```json
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "You have exceeded the hourly rate limit. Please try again later.",
    "details": {
      "window": "hour",
      "limit": 5000,
      "reset_at": "2025-10-17T11:00:00Z"
    }
  }
}
```

**Best Practices:**
- Monitor `X-RateLimit-Remaining-*` headers to track usage
- Implement exponential backoff when approaching limits
- Use `Retry-After` header value (in seconds) when rate limited
- Contact `webunlocker@gologin.com` for custom enterprise limits

### Timeouts

Different timeouts apply depending on execution mode:

#### Synchronous Mode
- Task execution has a timeout to ensure response stability
- If timeout is exceeded, returns `status: "timeout"` with task_id for polling

```json
{
  "task_id": "550e8400-...",
  "status": "timeout",
  "error": "Task is still running after timeout. Use GET /tasks/{task_id}/status to check progress"
}
```

**Recommendation:** Use sync mode for simple pages with expected quick load times.

#### Asynchronous Mode
- Tasks run until completion or failure without strict time limits
- Poll `/tasks/{task_id}/status` to check progress
- Better suited for complex websites with heavy protection

**Recommendations:**
- Use **sync mode** for simple, fast-loading pages
- Use **async mode** for complex websites or batch processing
- If sync mode times out, fallback to polling with the returned task_id

### Content Limits

**Request Payload:**
- Maximum URL length: 2,048 characters
- Request body size: Up to 1 MB

**Response Content:**
- HTML content: No hard limit (typically handles pages up to 50 MB)
- Screenshot: PNG format, typically 100-500 KB
- Archive (HAR): Contains full logs and resources

**Note:** Large pages may take longer to process. Consider using async mode for pages with extensive JavaScript or many resources.

### Concurrent Requests

**Limits:**
- Maximum concurrent requests per API key depends on your plan
- Limits ensure system stability and fair resource allocation

**Best Practices:**
- Implement queue management for batch processing
- Use connection pooling to reuse HTTP connections
- Monitor `X-RateLimit-*` headers to avoid throttling

### Resource Retention

**Async Mode Results:**
- Results are retained for **24 hours** after task completion
- After 24 hours, results are automatically deleted
- Download important results promptly

**Sync Mode:**
- Results are returned inline in the response
- No server-side storage (no retention limits)

### Custom Quotas

Need higher limits or custom configuration?

Contact: `webunlocker@gologin.com` for enterprise options including:
- Custom rate limits
- Dedicated resources
- Extended retention periods
- SLA guarantees

---

## 📝 Notes

- **Mode Selection:**
  - **Synchronous (default)** - Use for simple scripts, quick tasks
  - **Asynchronous (`?async=true`)** - Use for complex websites, batch processing, or when you need to process multiple tasks in parallel

- **Sync Mode:**
  - Returns complete data in single response
  - HTML is returned as string in `result.html`
  - Screenshot is returned as base64 data URI in `result.screenshot`
  - No need for additional API calls to get content
  - May timeout on complex websites (>30 seconds)

- **Async Mode:**
  - Tasks typically complete in 10-30 seconds
  - Results are available for limited time after completion
  - Use appropriate polling intervals (3-5 seconds recommended)
  - Always handle error responses and timeouts
  - Binary content (screenshot, archive) should be saved directly to file

- **General:**
  - All endpoints require `X-API-Key` header for authentication
  - Handle error responses appropriately

---

## ❌ Error Handling

### Standard Error Format

All errors from API Gateway follow a consistent format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "timestamp": "2025-10-17T10:00:00Z",
    "request_id": "550e8400-e29b-41d4-a716-446655440000",
    "path": "/api/parsing/v1/tasks"
  }
}
```

API Parsing Service errors (validation, not found):

```json
{
  "detail": "Error description"
}
```

### HTTP Status Codes

| Status | Code | Description |
|--------|------|-------------|
| **401** | `MISSING_API_KEY` | X-API-Key header not provided |
| **401** | `INVALID_API_KEY` | API key is invalid or revoked |
| **404** | - | Task ID not found |
| **422** | - | Request validation error (invalid URL, missing fields) |
| **429** | `RATE_LIMIT_EXCEEDED` | Rate limit exceeded (see details below) |
| **500** | `INTERNAL_ERROR` | Internal server error |
| **503** | `SERVICE_UNAVAILABLE` | Service temporarily unavailable |

### Common Error Examples

**Missing API Key (401):**
```json
{
  "error": {
    "code": "MISSING_API_KEY",
    "message": "X-API-Key header is required",
    "timestamp": "2025-10-17T10:00:00Z",
    "request_id": "550e8400-...",
    "path": "/api/parsing/v1/tasks"
  }
}
```

**Invalid API Key (401):**
```json
{
  "error": {
    "code": "INVALID_API_KEY",
    "message": "Invalid API key",
    "timestamp": "2025-10-17T10:00:00Z",
    "request_id": "550e8400-...",
    "path": "/api/parsing/v1/tasks"
  }
}
```

**Task Not Found (404):**
```json
{
  "detail": "Task with ID 123e4567-e89b-12d3-a456-426614174000 not found"
}
```

**Validation Error (422):**
```json
{
  "detail": "Validation error: Field 'body.url': field required"
}
```

**Rate Limit Exceeded (429):**
```bash
HTTP/1.1 429 Too Many Requests
Retry-After: 3600
X-RateLimit-Limit-Hour: 5000
X-RateLimit-Remaining-Hour: 0
X-RateLimit-Reset-Hour: 1696755600
```

```json
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "You have exceeded the hourly rate limit. Please try again later.",
    "details": {
      "window": "hour",
      "limit": 5000,
      "reset_at": "2025-10-17T11:00:00Z"
    },
    "timestamp": "2025-10-17T10:30:00Z",
    "request_id": "550e8400-...",
    "path": "/api/parsing/v1/tasks"
  }
}
```

**Internal Server Error (500):**
```json
{
  "detail": "Failed to create parsing task. Please try again later."
}
```

**Service Unavailable (503):**
```json
{
  "error": {
    "code": "SERVICE_UNAVAILABLE",
    "message": "Service temporarily unavailable. Please try again in a few moments.",
    "timestamp": "2025-10-17T10:00:00Z",
    "request_id": "550e8400-...",
    "path": "/api/parsing/v1/tasks"
  }
}
```

### Sync Mode Task Failures

In synchronous mode, task failures return **HTTP 200** with `status: "failed"`:

```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "failed",
  "result": null,
  "error": "Failed to bypass Cloudflare protection: Timeout waiting for challenge completion",
  "execution_time": 120.5,
  "created_at": "2025-10-17T12:00:00Z",
  "completed_at": "2025-10-17T12:02:00Z"
}
```

**Common failure reasons:**
- Cloudflare/anti-bot protection couldn't be bypassed
- Target website timeout
- Invalid URL or unreachable host
- JavaScript challenge timeout

### Sync Mode Timeout

When a task takes longer than 295 seconds in sync mode:

```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "timeout",
  "result": null,
  "error": "Task is still running after 295s. Use GET /tasks/{task_id}/status to check progress",
  "execution_time": 295.0,
  "created_at": "2025-10-17T12:00:00Z",
  "completed_at": null
}
```

**Recommended action:** Poll `GET /tasks/{task_id}/status` to check completion.

### Error Handling Best Practices

**1. Always check HTTP status code first:**
```python
if response.status_code == 200:
    # Check task status in sync mode
    data = response.json()
    if data["status"] == "completed":
        # Success
        html = data["result"]["html"]
    elif data["status"] == "failed":
        # Task failed
        error = data["error"]
    elif data["status"] == "timeout":
        # Fallback to polling
        task_id = data["task_id"]
elif response.status_code == 401:
    # Check your API key
    error = response.json()["error"]
elif response.status_code == 429:
    # Rate limited - wait and retry
    retry_after = response.headers.get("Retry-After")
```

**2. Implement retry logic for 503 and 500:**
```python
import time

def make_request_with_retry(url, max_retries=3):
    for attempt in range(max_retries):
        response = requests.post(url, ...)

        if response.status_code in [500, 503]:
            wait_time = 2 ** attempt  # Exponential backoff
            time.sleep(wait_time)
            continue

        return response

    raise Exception("Max retries exceeded")
```

**3. Monitor rate limit headers:**
```python
remaining = int(response.headers.get("X-RateLimit-Remaining-Hour", 0))
if remaining < 100:
    print(f"Warning: Only {remaining} requests remaining this hour")
```

**4. Log request_id for debugging:**
```python
if response.status_code >= 400:
    error_data = response.json()
    request_id = error_data.get("error", {}).get("request_id")
    print(f"Error occurred. Request ID: {request_id}")
    # Share this ID with support for faster debugging
```

---

## 🔧 Troubleshooting

### Common Issues and Solutions

#### 1. Authentication Errors

**Problem:** Receiving 401 MISSING_API_KEY or INVALID_API_KEY

**Solutions:**
- Verify API key is included in `X-API-Key` header (not in query params or body)
- Check for typos in the API key
- Ensure no extra spaces or line breaks in the header value
- Confirm API key hasn't been revoked or expired
- Contact `webunlocker@gologin.com` if key appears valid but still fails

```python
# ✅ Correct
headers = {"X-API-Key": "your_api_key_here"}

# ❌ Incorrect
headers = {"Authorization": "Bearer your_api_key"}  # Wrong header name
params = {"api_key": "your_api_key"}  # Wrong location
```

#### 2. Task Timeout Issues

**Problem:** Tasks timing out in sync mode

**Solutions:**
- Switch to async mode for complex websites:
  ```python
  response = requests.post(
      f"{API_URL}/api/parsing/v1/tasks?async=true",  # Add ?async=true
      ...
  )
  ```
- If you receive `status: "timeout"` in sync mode, fallback to polling:
  ```python
  if data["status"] == "timeout":
      task_id = data["task_id"]
      # Start polling with GET /tasks/{task_id}/status
  ```
- Reduce target website complexity (fewer resources, simpler pages)

#### 3. Rate Limit Exceeded

**Problem:** Receiving 429 Too Many Requests

**Solutions:**
- Check `X-RateLimit-Remaining-*` headers to monitor usage
- Implement exponential backoff:
  ```python
  retry_after = int(response.headers.get("Retry-After", 3600))
  time.sleep(retry_after)
  ```
- Batch requests to stay within limits
- Upgrade to higher tier plan for increased limits
- Use concurrent processing within your limit instead of sequential

#### 4. Task Fails with "Failed to bypass protection"

**Problem:** Task completes with `status: "failed"` and protection-related error

**Possible Causes:**
- Website has advanced anti-bot protection
- Website requires specific headers or cookies
- Website uses CAPTCHA that cannot be automatically solved
- Website blocks datacenter IPs (consider using residential proxies)

**Solutions:**
- Retry the request (protection may be temporary)
- Use async mode to allow more time for bypass attempts
- Check if the website requires additional parameters (cookies, headers)
- Contact support if specific website consistently fails

#### 5. Empty or Incomplete HTML Content

**Problem:** Result HTML is empty or missing expected content

**Possible Causes:**
- JavaScript-heavy website requires time to render
- Content loaded via AJAX after initial page load
- Anti-bot protection blocking access

**Solutions:**
- Use async mode to allow full page rendering
- Verify the URL loads correctly in a regular browser
- Check if website requires authentication or specific headers
- Look for content in log file (available in archive download)

#### 6. Screenshot Not Matching Expected Content

**Problem:** Screenshot doesn't show expected content

**Possible Causes:**
- Page uses lazy loading for images/content
- Modal or popup blocking view
- Responsive design showing mobile view

**Solutions:**
- Check HTML to verify content exists
- Use async mode for better rendering
- Consider that screenshot captures viewport as-is

#### 7. JSON Parsing Errors

**Problem:** Cannot parse API response as JSON

**Possible Causes:**
- Network error returned HTML error page
- Incorrect endpoint URL
- Gateway timeout (504) returned HTML

**Solutions:**
- Always check HTTP status code before parsing:
  ```python
  if response.status_code == 200:
      data = response.json()
  else:
      print(f"Error: HTTP {response.status_code}")
      print(response.text[:500])  # Print first 500 chars
  ```
- Verify endpoint URL is correct
- Check for network/proxy issues

#### 8. Task Status Stuck in "running"

**Problem:** Async task shows `status: "running"` for extended period

**Expected Behavior:**
- Most tasks complete in 10-60 seconds
- Complex sites may take up to several minutes

**Solutions:**
- Continue polling - task may still be processing
- Check if website is accessible (not down)
- If stuck for >10 minutes, task may have failed (contact support with task_id)

#### 9. "Task Not Found" Error

**Problem:** Getting 404 when checking task status or results

**Possible Causes:**
- Task ID is incorrect (typo)
- Task results expired (5 minutes)
- Task was never created successfully

**Solutions:**
- Verify task_id from original create response
- Check task was created less than 5 minutes ago
- Confirm successful task creation (HTTP 200/201)

#### 10. Base64 Screenshot Decoding Issues

**Problem:** Cannot decode screenshot from sync mode response

**Solutions:**
- Remove data URI prefix before decoding:
  ```python
  screenshot_data = data["result"]["screenshot"]
  if screenshot_data.startswith("data:image/png;base64,"):
      screenshot_data = screenshot_data.replace("data:image/png;base64,", "")

  screenshot_bytes = base64.b64decode(screenshot_data)
  ```
- Verify screenshot field exists in response
- Check for `status: "completed"` before accessing result

### Getting Help

If you've tried the solutions above and still experiencing issues:

**1. Gather Information:**
- Request ID from error response
- Task ID (if applicable)
- HTTP status code
- Full error message
- Example URL you're trying to parse
- Code snippet showing your request

**2. Contact Support:**
- Email: `webunlocker@gologin.com`
- Include all information from step 1
- Describe expected vs actual behavior
- Include timestamps for debugging

**3. Check Service Status:**
- Monitor `X-RateLimit-*` headers for quota issues
- Look for 503 SERVICE_UNAVAILABLE (temporary outage)
- Check if issue is specific to certain websites or all requests

### Best Practices to Avoid Issues

1. **Always implement error handling** for all HTTP status codes
2. **Monitor rate limit headers** proactively
3. **Use async mode** for complex websites or batch processing
4. **Implement exponential backoff** for retries
5. **Log request_id** from errors for support inquiries
6. **Test with simple websites** before scaling to complex targets
7. **Keep API keys secure** (never commit to version control)
8. **Handle both sync and async mode** timeouts gracefully
