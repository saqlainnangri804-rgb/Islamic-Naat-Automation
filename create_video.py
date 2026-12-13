
import os
import json
import urllib.request

API_KEY = os.environ["RAOMUSIC_API_KEY"]
URL = "https://www.raomusic.com/api/mcp"
os.makedirs("output", exist_ok=True)

def request(payload, session=None):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream"
    }
    if session:
        headers["MCP-Session-Id"] = session

    req = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode(),
        headers=headers,
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read().decode(), response.headers.get("MCP-Session-Id")

def parse_response(body):
    for line in body.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:].strip())
    return json.loads(body)

body, session = request({
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-03-26",
        "capabilities": {},
        "clientInfo": {
            "name": "Islamic-Naat-Automation",
            "version": "1.0"
        }
    }
})

request({
    "jsonrpc": "2.0",
    "method": "notifications/initialized"
}, session)

def call_tool(name, arguments=None):
    body, _ = request({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": name,
            "arguments": arguments or {}
        }
    }, session)
    return parse_response(body)

for tool in ["check_account", "list_models", "estimate_credits"]:
    print("Checking:", tool)
    result = call_tool(tool)

    with open(f"output/{tool}.json", "w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)

print("SUCCESS: RaoMusic connection ready.")
print("No music generation or credits used.")
