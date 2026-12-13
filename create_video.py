
import os
import json
import urllib.request

API_KEY = os.environ["RAOMUSIC_API_KEY"]
URL = "https://www.raomusic.com/api/mcp"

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
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode(), r.headers.get("MCP-Session-Id")

def parse(body):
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

def get_tool(name):
    body, _ = request({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": name,
            "arguments": {}
        }
    }, session)
    return parse(body)

os.makedirs("output", exist_ok=True)

for name in ["check_account", "list_models", "list_song_tools"]:
    print("Checking:", name)
    result = get_tool(name)

    with open(f"output/{name}.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

print("SUCCESS: Account, models and song tools saved.")
