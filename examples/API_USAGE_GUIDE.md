# WebUnlocker API Usage Guide

Quick guide showing the API workflow with cURL examples.

## 🔑 Authentication

All requests require two headers:
- `X-API-Key: YOUR_API_KEY` 
- `Authorization: Basic base64(username:password)`

## 📋 API Workflow

### Step 1: Create a Task
Start a new web scraping task.

```bash
curl -X POST https://api.webunlocker..../tasks/ \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Authorization: Basic XXXXXXXX" \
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
  "created_at": "2024-01-01T12:00:00Z"
}
```

### Step 2: Check Task Status
Poll the status until task completes.

```bash
curl -X GET https://api.webunlocker..../tasks/{task_id}/status \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Authorization: Basic XXXXXXXX"
```

**Response states:**
- `pending` - Task is queued
- `running` - Browser is loading the page
- `completed` - Success! Results ready
- `failed` - Something went wrong
- `cancelled` - Task was cancelled

### Step 3: Get Results Metadata
Once completed, get the result information.

```bash
curl -X GET https://api.webunlocker..../results/{task_id} \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Authorization: Basic XXXXXXXX"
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
  }
}
```

### Step 4: Download Content

#### Get HTML:
```bash
curl -X GET https://api.webunlocker..../results/{task_id}/html \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Authorization: Basic XXXXXXXX" \
  -o page.html
```

#### Get Screenshot:
```bash
curl -X GET https://api.webunlocker..../results/{task_id}/screenshot \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Authorization: Basic XXXXXXXX" \
  -o screenshot.png
```

#### Get Archive (ZIP with HAR):
```bash
curl -X GET https://api.webunlocker..../results/{task_id}/archive \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Authorization: Basic XXXXXXXX" \
  -o archive.zip
```

## 🔄 Complete Flow Diagram

```
1. POST /tasks/
   └─> Returns task_id
   
2. GET /tasks/{task_id}/status  
   └─> Poll until status="completed"
   
3. GET /results/{task_id}
   └─> Get result metadata with URLs
   
4. GET /results/{task_id}/html
   GET /results/{task_id}/screenshot  
   GET /results/{task_id}/archive
   └─> Download actual content
```

## ⚡ Quick Example (Bash)

```bash
#!/bin/bash

# Config
API_URL="https://api.webunlocker..."
API_KEY="your_api_key"
AUTH="Basic $(echo -n 'user:pass' | base64)"

# 1. Create task
RESPONSE=$(curl -s -X POST "$API_URL/tasks/" \
  -H "X-API-Key: $API_KEY" \
  -H "Authorization: $AUTH" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}')

TASK_ID=$(echo $RESPONSE | jq -r '.task_id')
echo "Task created: $TASK_ID"

# 2. Wait for completion
while true; do
  STATUS=$(curl -s "$API_URL/tasks/$TASK_ID/status" \
    -H "X-API-Key: $API_KEY" \
    -H "Authorization: $AUTH" \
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
curl -s "$API_URL/results/$TASK_ID/html" \
  -H "X-API-Key: $API_KEY" \
  -H "Authorization: $AUTH" \
  -o "result_$TASK_ID.html"

echo "Downloaded to result_$TASK_ID.html"
```

## 📝 Notes

- Tasks typically complete in 10-30 seconds
- Results are available for limited time after completion
- Use appropriate polling intervals (3-5 seconds recommended)
- Always handle error responses and timeouts
- Binary content (screenshot, archive) should be saved directly to file