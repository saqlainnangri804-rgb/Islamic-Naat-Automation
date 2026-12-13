
import os
import json
import time
import urllib.request
import subprocess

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
        raise RuntimeError(result["error"])

    return result

with open("output/naat_content.txt", encoding="utf-8") as f:
    lyrics = f.read()

print("Checking RaoMusic account...")
account = call_tool("check_account")

with open("output/check_account.json", "w") as f:
    json.dump(account, f, indent=2)

print("Checking exact generation price...")
estimate = call_tool("estimate_credits", {
    "model": "suno",
    "version": "RAO_V1",
    "type": "song",
    "mode": "custom",
    "params": {
        "title": "Original Urdu Naat",
        "lyrics": lyrics,
        "style": "Urdu devotional naat, female lead singing, gentle melodic vocals, respectful spiritual atmosphere",
        "instrumental": False,
        "vocalGender": "female"
    }
})

with open("output/estimate_credits.json", "w") as f:
    json.dump(estimate, f, ensure_ascii=False, indent=2)

print("Price estimate saved.")
print("No paid generation was started.")
print("Generation requires sufficient credits and explicit approval.")
