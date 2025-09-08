#!/usr/bin/env bun
/**
 * WebUnlocker Simple Example - A minimal TypeScript script demonstrating WebUnlocker API usage (Bun compatible)
 * 
 * WebUnlocker is a powerful web scraping service that handles:
 * - JavaScript rendering
 * - Anti-bot protection bypass
 * - Proxy rotation
 * - CAPTCHA solving
 * - Browser fingerprinting
 * 
 * This example shows the most basic usage pattern:
 * 1. Create a scraping task
 * 2. Wait for it to complete
 * 3. Get the results
 * 
 * Requirements:
 * - Bun (https://bun.sh) OR Node.js 14+
 * - No external dependencies (uses only built-in modules)
 * 
 * To run with Bun (recommended - works with TypeScript directly):
 * bun run simple_webunlocker_example.ts
 * 
 * To run with Node.js:
 * 1. Install TypeScript: npm install -g typescript
 * 2. Compile: tsc simple_webunlocker_example.ts
 * 3. Run: node simple_webunlocker_example.js
 * 
 * Or with ts-node:
 * 1. Install ts-node: npm install -g ts-node
 * 2. Run: ts-node simple_webunlocker_example.ts
 */

import * as https from 'https';
import * as fs from 'fs';
import { URL } from 'url';

// ============================================================================
// CONFIGURATION - Update these values with your credentials
// ============================================================================

// Your WebUnlocker API endpoint
// This is the base URL for all API requests
const API_BASE_URL = 'https://api.webunlocker....';

// Your API key for authentication
const API_KEY = 'YOUR_API_KEY';

// The URL you want to scrape
// This can be any website - WebUnlocker handles complex sites automatically
const TARGET_URL = 'https://example.com/';

// Basic Authentication credentials (required)
// WebUnlocker requires Basic Authentication
const BASIC_AUTH_USERNAME = 'YOUR_USERNAME'; // Your Basic Auth username
const BASIC_AUTH_PASSWORD = 'YOUR_PASSWORD'; // Your Basic Auth password

// ============================================================================
// TYPE DEFINITIONS
// ============================================================================

interface TaskResponse {
    task_id: string;
    status: string;
}

interface StatusResponse {
    status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
    error?: string;
}

interface ResultResponse {
    task_id: string;
    status: string;
    error?: string;
    result?: {
        title?: string;
        html?: string;
        screenshot?: string;
        archive?: string;
    };
}

// ============================================================================
// MAIN WEBUNLOCKER CLIENT
// ============================================================================

class SimpleWebUnlocker {
    private baseUrl: string;
    private apiKey: string;
    private basicAuthUsername: string;
    private basicAuthPassword: string;
    private basicAuthHeader: string;

    /**
     * Initialize the WebUnlocker client
     * 
     * @param baseUrl - The API base URL (e.g., https://api...)
     * @param apiKey - Your API authentication key
     * @param basicAuthUsername - Username for Basic Authentication (required)
     * @param basicAuthPassword - Password for Basic Authentication (required)
     */
    constructor(
        baseUrl: string,
        apiKey: string,
        basicAuthUsername: string,
        basicAuthPassword: string
    ) {
        // Remove trailing slash from base URL to avoid double slashes
        this.baseUrl = baseUrl.replace(/\/$/, '');
        this.apiKey = apiKey;
        this.basicAuthUsername = basicAuthUsername;
        this.basicAuthPassword = basicAuthPassword;
        
        // Create Basic Auth header
        const authString = `${basicAuthUsername}:${basicAuthPassword}`;
        this.basicAuthHeader = 'Basic ' + Buffer.from(authString).toString('base64');
        
        console.log('✅ WebUnlocker client initialized');
        console.log(`   API endpoint: ${this.baseUrl}`);
        console.log(`   API key: ${apiKey.length > 10 ? apiKey.substring(0, 10) + '...' : apiKey}`);
        console.log(`   Basic Auth: Enabled for user '${basicAuthUsername}'`);
    }

    /**
     * Make an HTTP request to the API
     * 
     * This helper method handles all HTTP communication with the API
     * 
     * @param method - HTTP method (GET, POST, etc.)
     * @param path - API endpoint path
     * @param data - Optional data to send in request body
     * @returns Promise with the response data
     */
    private makeRequest<T>(method: string, path: string, data?: any): Promise<T> {
        return new Promise((resolve, reject) => {
            const url = new URL(path, this.baseUrl);
            
            const options = {
                hostname: url.hostname,
                port: url.port || 443,
                path: url.pathname + url.search,
                method: method,
                headers: {
                    'Authorization': this.basicAuthHeader,
                    'X-API-Key': this.apiKey,
                    'Content-Type': 'application/json'
                }
            };

            const req = https.request(options, (res) => {
                let responseData = '';
                
                res.on('data', (chunk) => {
                    responseData += chunk;
                });
                
                res.on('end', () => {
                    if (res.statusCode && res.statusCode >= 200 && res.statusCode < 300) {
                        try {
                            const parsed = JSON.parse(responseData);
                            resolve(parsed);
                        } catch (e) {
                            reject(new Error(`Failed to parse response: ${responseData}`));
                        }
                    } else {
                        reject(new Error(`HTTP ${res.statusCode}: ${responseData}`));
                    }
                });
            });
            
            req.on('error', (e) => {
                reject(e);
            });
            
            if (data) {
                req.write(JSON.stringify(data));
            }
            
            req.end();
        });
    }

    /**
     * Make an HTTP request that returns binary data
     * 
     * @param path - API endpoint path
     * @returns Promise with the binary response data
     */
    private makeRequestBinary(path: string): Promise<Buffer> {
        return new Promise((resolve, reject) => {
            const url = new URL(path, this.baseUrl);
            
            const options = {
                hostname: url.hostname,
                port: url.port || 443,
                path: url.pathname + url.search,
                method: 'GET',
                headers: {
                    'Authorization': this.basicAuthHeader,
                    'X-API-Key': this.apiKey
                }
            };

            const req = https.request(options, (res) => {
                const chunks: Buffer[] = [];
                
                res.on('data', (chunk) => {
                    chunks.push(chunk);
                });
                
                res.on('end', () => {
                    if (res.statusCode && res.statusCode >= 200 && res.statusCode < 300) {
                        const buffer = Buffer.concat(chunks);
                        resolve(buffer);
                    } else {
                        const errorText = Buffer.concat(chunks).toString();
                        reject(new Error(`HTTP ${res.statusCode}: ${errorText}`));
                    }
                });
            });
            
            req.on('error', (e) => {
                reject(e);
            });
            
            req.end();
        });
    }

    /**
     * Create a new web scraping task
     * 
     * This sends a request to WebUnlocker to start scraping the specified URL.
     * WebUnlocker will:
     * 1. Launch a real browser
     * 2. Navigate to the URL
     * 3. Wait for the page to fully load
     * 4. Handle any anti-bot challenges
     * 5. Extract the content
     * 
     * @param url - The URL to scrape
     * @returns A unique identifier for tracking this task
     */
    async createTask(url: string): Promise<string> {
        console.log(`\n📝 Creating scraping task for: ${url}`);
        
        // Prepare the request data
        const requestData = {
            url: url
        };
        
        try {
            // Send the request
            const response = await this.makeRequest<TaskResponse>('POST', '/tasks/', requestData);
            
            console.log('✅ Task created successfully!');
            console.log(`   Task ID: ${response.task_id}`);
            console.log(`   Initial status: ${response.status}`);
            
            return response.task_id;
        } catch (error) {
            console.error(`❌ Failed to create task: ${error}`);
            throw error;
        }
    }

    /**
     * Check the status of a scraping task
     * 
     * Tasks go through several states:
     * - pending: Task is queued, waiting for resources
     * - processing: Browser is loading the page
     * - completed: Successfully scraped the content
     * - failed: Something went wrong
     * 
     * @param taskId - The unique task identifier
     * @returns Status information
     */
    async getTaskStatus(taskId: string): Promise<StatusResponse> {
        return this.makeRequest<StatusResponse>('GET', `/tasks/${taskId}/status`);
    }

    /**
     * Wait for a task to complete
     * 
     * This polls the API periodically to check if the task is done.
     * Most tasks are completed within 10-30 seconds, but complex sites may take longer.
     * 
     * @param taskId - The unique task identifier
     * @param timeout - Maximum time to wait in seconds (default: 60)
     * @returns True if completed successfully, false if failed
     */
    async waitForCompletion(taskId: string, timeout: number = 60): Promise<boolean> {
        console.log(`\n⏳ Waiting for task to complete (timeout: ${timeout}s)...`);
        
        const startTime = Date.now();
        const checkInterval = 5000; // Check every 5 seconds
        
        while (true) {
            // Check if we've exceeded the timeout
            const elapsed = (Date.now() - startTime) / 1000;
            if (elapsed > timeout) {
                console.log(`⏱️  Timeout reached after ${timeout} seconds`);
                return false;
            }
            
            // Get current status
            const status = await this.getTaskStatus(taskId);
            console.log(`   Status: ${status.status} (elapsed: ${elapsed.toFixed(1)}s)`);
            
            // Check if task is complete
            if (status.status === 'completed') {
                console.log('✅ Task completed successfully!');
                return true;
            } else if (status.status === 'failed') {
                console.log(`❌ Task failed: ${status.error || 'Unknown error'}`);
                return false;
            } else if (status.status === 'cancelled') {
                console.log('⚠️  Task was cancelled');
                return false;
            }
            
            // Wait before checking again
            await new Promise(resolve => setTimeout(resolve, checkInterval));
        }
    }

    /**
     * Retrieve the scraping results
     * 
     * Once a task is completed, this gets the metadata about the scraped content.
     * The result includes paths to:
     * - HTML content endpoint
     * - Screenshot endpoint
     * - Archive endpoint
     * - Page title
     * 
     * @param taskId - The unique task identifier
     * @returns Task metadata and result paths
     */
    async getResult(taskId: string): Promise<ResultResponse> {
        console.log(`\n📊 Retrieving results for task ${taskId}...`);
        
        try {
            const result = await this.makeRequest<ResultResponse>('GET', `/results/${taskId}`);
            
            console.log('✅ Results retrieved successfully!');
            
            // Show a summary of what we got
            if (result.result) {
                if (result.result.title) {
                    console.log(`   Page title: ${result.result.title}`);
                }
                if (result.result.html) {
                    console.log(`   HTML endpoint: ${this.baseUrl}${result.result.html}`);
                }
                if (result.result.screenshot) {
                    console.log(`   Screenshot endpoint: ${this.baseUrl}${result.result.screenshot}`);
                }
                if (result.result.archive) {
                    console.log(`   Archive endpoint: ${this.baseUrl}${result.result.archive}`);
                }
            }
            
            return result;
        } catch (error) {
            console.error(`❌ Failed to get results: ${error}`);
            throw error;
        }
    }

    /**
     * Retrieve the HTML content of a completed task
     * 
     * @param taskId - The unique task identifier
     * @returns The scraped HTML content as a string
     */
    async getHtml(taskId: string): Promise<string> {
        console.log(`\n🌐 Retrieving HTML for task ${taskId}...`);
        
        try {
            const buffer = await this.makeRequestBinary(`/results/${taskId}/html`);
            const html = buffer.toString('utf-8');
            console.log(`✅ HTML retrieved: ${html.length.toLocaleString()} characters`);
            return html;
        } catch (error) {
            console.error(`❌ Failed to get HTML: ${error}`);
            throw error;
        }
    }

    /**
     * Retrieve the screenshot of a completed task
     * 
     * @param taskId - The unique task identifier
     * @returns The screenshot as binary data (PNG format)
     */
    async getScreenshot(taskId: string): Promise<Buffer> {
        console.log(`\n📸 Retrieving screenshot for task ${taskId}...`);
        
        try {
            const buffer = await this.makeRequestBinary(`/results/${taskId}/screenshot`);
            console.log(`✅ Screenshot retrieved: ${buffer.length.toLocaleString()} bytes`);
            return buffer;
        } catch (error) {
            console.error(`❌ Failed to get screenshot: ${error}`);
            throw error;
        }
    }

    /**
     * Retrieve the archive (ZIP file) of a completed task
     * 
     * @param taskId - The unique task identifier
     * @returns The ZIP archive as binary data
     */
    async getArchive(taskId: string): Promise<Buffer> {
        console.log(`\n📦 Retrieving archive for task ${taskId}...`);
        
        try {
            const buffer = await this.makeRequestBinary(`/results/${taskId}/archive`);
            console.log(`✅ Archive retrieved: ${buffer.length.toLocaleString()} bytes`);
            return buffer;
        } catch (error) {
            console.error(`❌ Failed to get archive: ${error}`);
            throw error;
        }
    }
}

// ============================================================================
// MAIN EXECUTION
// ============================================================================

/**
 * Main function demonstrating WebUnlocker usage
 * 
 * This shows the complete workflow:
 * 1. Initialize the client
 * 2. Create a scraping task
 * 3. Wait for it to complete
 * 4. Get and display the results
 */
async function main() {
    console.log('='.repeat(60));
    console.log('WebUnlocker Simple Example');
    console.log('='.repeat(60));
    
    // Step 1: Create the WebUnlocker client
    // This handles all communication with the API
    // Basic Auth credentials are required for authentication
    const client = new SimpleWebUnlocker(
        API_BASE_URL,
        API_KEY,
        BASIC_AUTH_USERNAME,
        BASIC_AUTH_PASSWORD
    );
    
    try {
        // Step 2: Create a scraping task
        // This tells WebUnlocker to start scraping your target URL
        const taskId = await client.createTask(TARGET_URL);
        
        // Step 3: Wait for the task to complete
        // WebUnlocker is now loading the page in a real browser
        const success = await client.waitForCompletion(taskId, 60);
        
        if (success) {
            // Step 4: Get the results
            // This retrieves all the scraped content
            const result = await client.getResult(taskId);
            
            // Step 5: Process the results
            // Here we just print a preview, but you could:
            // - Save to a file
            // - Parse with cheerio or jsdom
            // - Extract specific data
            // - Store in a database
            
            console.log('\n' + '='.repeat(60));
            console.log('SCRAPED CONTENT PREVIEW');
            console.log('='.repeat(60));
            
            // Show page title if available
            if (result.result?.title) {
                console.log(`\n📄 Page Title: ${result.result.title}`);
            }
            
            // Save metadata to a JSON file
            const metadataFile = `webunlocker_metadata_${taskId}.json`;
            fs.writeFileSync(metadataFile, JSON.stringify(result, null, 2));
            console.log(`\n💾 Metadata saved to: ${metadataFile}`);
            
            // Save HTML content to a file
            try {
                const htmlContent = await client.getHtml(taskId);
                if (htmlContent) {
                    // Show the first 500 characters of HTML
                    const htmlPreview = htmlContent.substring(0, 500);
                    console.log(`\n🌐 HTML Preview:\n${htmlPreview}...`);
                    
                    const htmlFile = `webunlocker_page_${taskId}.html`;
                    fs.writeFileSync(htmlFile, htmlContent);
                    console.log(`💾 HTML saved to: ${htmlFile}`);
                }
            } catch (error) {
                console.log(`\n⚠️  Could not retrieve HTML: ${error}`);
            }
            
            // Save a screenshot to a file
            try {
                const screenshotData = await client.getScreenshot(taskId);
                if (screenshotData) {
                    const screenshotFile = `webunlocker_screenshot_${taskId}.png`;
                    fs.writeFileSync(screenshotFile, screenshotData);
                    console.log(`💾 Screenshot saved to: ${screenshotFile}`);
                }
            } catch (error) {
                console.log(`⚠️  Could not save screenshot: ${error}`);
            }
            
            // Save archive (ZIP file) from API
            try {
                const archiveData = await client.getArchive(taskId);
                if (archiveData) {
                    const archiveFile = `webunlocker_archive_${taskId}.zip`;
                    fs.writeFileSync(archiveFile, archiveData);
                    console.log(`💾 Archive (ZIP) saved to: ${archiveFile}`);
                }
            } catch (error) {
                console.log(`⚠️  Could not save archive: ${error}`);
            }
            
        } else {
            console.log('\n⚠️  Task did not complete successfully');
            console.log('   Possible reasons:');
            console.log('   - The website blocked the request');
            console.log('   - Network timeout');
            console.log('   - Invalid URL');
            console.log('   - API quota exceeded');
        }
        
    } catch (error) {
        console.error(`\n❌ Error occurred: ${error}`);
        console.log('\n🔍 Troubleshooting tips:');
        console.log('   1. Check your API_KEY is correct');
        console.log('   2. Verify the API_BASE_URL is accessible');
        console.log('   3. Ensure TARGET_URL is a valid website');
        console.log('   4. Check your API quota/limits');
        console.log('   5. Review any error messages above');
    }
}

// ============================================================================
// RUN THE EXAMPLE
// ============================================================================

// Run the main function
main().catch(console.error);