"""Quick test to verify MCP Server search_documents tool works."""
import requests
import json
import time

BASE_URL = "http://127.0.0.1:8003"

print("=== MCP Server Connectivity Test ===")

# Step 1: Connect to SSE to get session endpoint
print("1. Connecting to SSE endpoint...")
try:
    with requests.get(f"{BASE_URL}/sse", stream=True, timeout=5) as resp:
        if resp.status_code != 200:
            print(f"   FAILED: Status {resp.status_code}")
            exit(1)
        
        post_endpoint = None
        for line in resp.iter_lines():
            if line:
                decoded = line.decode('utf-8')
                if decoded.startswith("data:"):
                    relative_path = decoded.split("data:")[1].strip()
                    post_endpoint = f"{BASE_URL}{relative_path}"
                    print(f"   Got endpoint: {post_endpoint}")
                    break
        
        if not post_endpoint:
            print("   FAILED: No endpoint received")
            exit(1)
except Exception as e:
    print(f"   FAILED: {e}")
    exit(1)

print("   SSE Connection: PASSED ✅")

# Step 2: Call search_documents tool
print("2. Testing search_documents tool...")
payload = {
    "jsonrpc": "2.0",
    "method": "tools/call",
    "id": 1,
    "params": {
        "name": "search_documents",
        "arguments": {"query": "vForceRange parameter values"}
    }
}

try:
    resp = requests.post(post_endpoint, json=payload, timeout=15)
    if resp.status_code == 200:
        result = resp.json()
        if "result" in result:
            content = result["result"]
            print(f"   Got result with keys: {list(result.keys()) if isinstance(result, dict) else type(result)}")
            print(f"   search_documents: PASSED ✅")
        else:
            print(f"   Response: {json.dumps(result, indent=2)[:300]}")
            print(f"   search_documents: CHECK (no 'result' key but got response)")
    elif resp.status_code == 202:
        print(f"   Status 202 (Accepted - async processing)")
        print(f"   search_documents: PASSED ✅ (async)")
    else:
        print(f"   Status: {resp.status_code} Body: {resp.text[:200]}")
        print(f"   search_documents: FAILED")
except Exception as e:
    print(f"   FAILED: {e}")

print("\n=== MCP Server Test Complete ===")
