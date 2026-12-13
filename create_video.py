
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

def call_tool(name, args=None):
    body, _ = request({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": name,
            "arguments": args or {}
        }
    }, session)
    result = parse(body)

    if "error" in result:
        raise RuntimeError(f"{name}: {result['error']}")

    if result.get("result", {}).get("isError"):
        raise RuntimeError(f"{name}: {result['result']}")

    return result

checks = {
    "check_account": {},
    "list_models": {},
    "estimate_credits": {
        "model": "suno",
        "version": "RAO_V1",
        "type": "song",
        "mode": "custom",
        "params": {
            "title": "Original Urdu Naat",
            "lyrics": "[Verse]\nYa Nabi salam alaika\nDil se durood bhejte hain",
            "style": "Urdu naat, gentle female lead singing, soft devotional melody",
            "instrumental": False,
            "vocalGender": "female"
        }
    }
}

for name, args in checks.items():
    print("Running:", name)
    result = call_tool(name, args)

    with open(f"output/{name}.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

print("SUCCESS: Account and female-vocal cost estimate completed.")
print("No music was generated.")
