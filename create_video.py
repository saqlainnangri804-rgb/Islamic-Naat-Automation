
import os
import json
import urllib.request
import urllib.error

API_KEY = os.environ.get("RAOMUSIC_API_KEY")
URL = "https://www.raomusic.com/api/mcp"

if not API_KEY:
    raise RuntimeError("RAOMUSIC_API_KEY secret missing")

def call_mcp(payload, session_id=None):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream"
    }

    if session_id:
        headers["MCP-Session-Id"] = session_id

    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read().decode("utf-8")
        return body, response.headers.get("MCP-Session-Id")

def parse_response(body):
    if body.strip().startswith("data:"):
        for line in body.splitlines():
            if line.startswith("data:"):
                return json.loads(line[5:].strip())
    return json.loads(body)

print("Connecting to RaoMusic...")

init_payload = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-03-26",
        "capabilities": {},
        "clientInfo": {
            "name": "Islamic-Naat-Automation",
            "version": "1.0.0"
        }
    }
}

body, session_id = call_mcp(init_payload)
init_result = parse_response(body)

if "error" in init_result:
    raise RuntimeError(str(init_result["error"]))

call_mcp({
    "jsonrpc": "2.0",
    "method": "notifications/initialized"
}, session_id)

body, _ = call_mcp({
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
}, session_id)

tools_result = parse_response(body)

if "error" in tools_result:
    raise RuntimeError(str(tools_result["error"]))

os.makedirs("output", exist_ok=True)

with open("output/raomusic_tools.json", "w", encoding="utf-8") as f:
    json.dump(tools_result, f, ensure_ascii=False, indent=2)

print("SUCCESS: RaoMusic connected.")
print("Available tools saved in output/raomusic_tools.json")
