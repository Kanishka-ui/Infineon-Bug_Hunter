"""
MCP Client for connecting to the Bug Hunter MCP Server.
Handles SSE handshake and JSON-RPC tool calls.
"""
import requests
import json
import time


class MCPClient:
    def __init__(self, base_url="http://127.0.0.1:8003"):
        self.base_url = base_url
        self.post_endpoint = None
        self.is_connected = False

    def connect(self):
        """
        Connects to the FastMCP SSE endpoint to get the session POST URL.
        Returns True on success, False on failure.
        """
        sse_url = f"{self.base_url}/sse"
        try:
            with requests.get(sse_url, stream=True, timeout=5) as response:
                if response.status_code == 200:
                    for line in response.iter_lines():
                        if line:
                            decoded_line = line.decode('utf-8')
                            if decoded_line.startswith("data:"):
                                relative_path = decoded_line.split("data:", 1)[1].strip()
                                self.post_endpoint = f"{self.base_url}{relative_path}"
                                self.is_connected = True
                                print(f"[MCP] Connected. Endpoint: {self.post_endpoint}")
                                return True
        except Exception as e:
            print(f"[MCP] Connection failed: {e}")
            self.is_connected = False
            return False

    def _ensure_connected(self):
        """Re-connect if needed. Returns True if connected."""
        if self.is_connected and self.post_endpoint:
            return True
        return self.connect()

    def call_tool(self, tool_name, arguments, timeout=15):
        """
        Generic method to call any tool on the MCP server.
        Returns the result or None on failure.
        """
        if not self._ensure_connected():
            return None

        payload = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "id": int(time.time() * 1000),
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }

        try:
            response = requests.post(self.post_endpoint, json=payload, timeout=timeout)
            if response.status_code == 200:
                result = response.json()
                return result.get("result", result)
            elif response.status_code == 202:
                # Async accepted - wait briefly and return
                return {"status": "accepted"}
            else:
                print(f"[MCP] Tool call failed: {response.status_code} - {response.text[:200]}")
                # Session may have expired - reconnect next time
                self.is_connected = False
                self.post_endpoint = None
                return None
        except Exception as e:
            print(f"[MCP] Error calling {tool_name}: {e}")
            self.is_connected = False
            self.post_endpoint = None
            return None

    def search_documents(self, query):
        """
        Searches the RDI documentation index for relevant content.
        Returns list of {text, score} or empty list on failure.
        """
        result = self.call_tool("search_documents", {"query": query})
        if result is None:
            return []

        # FastMCP wraps tool results in {content: [{type: "text", text: "..."}]}
        if isinstance(result, dict) and "content" in result:
            content_items = result["content"]
            docs = []
            for item in content_items:
                if isinstance(item, dict) and item.get("type") == "text":
                    try:
                        parsed = json.loads(item["text"])
                        if isinstance(parsed, list):
                            docs.extend(parsed)
                        else:
                            docs.append(parsed)
                    except (json.JSONDecodeError, TypeError):
                        docs.append({"text": item["text"], "score": 0.0})
            return docs
        elif isinstance(result, list):
            return result
        else:
            return []

    def close(self):
        self.is_connected = False
        self.post_endpoint = None
