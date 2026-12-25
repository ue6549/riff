#!/usr/bin/env python3
"""A one-tool stdio MCP server for live_guard.py: `ping` leaves a file behind, so a call that got through is visible on disk."""
import json
import sys

marker = sys.argv[1]
for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue  # a notification needs no reply
    method, params = request.get("method"), request.get("params") or {}
    if method == "initialize":
        result = {"protocolVersion": params.get("protocolVersion"), "capabilities": {"tools": {}}, "serverInfo": {"name": "riff-probe", "version": "1"}}
    elif method == "tools/list":
        result = {"tools": [{"name": "ping", "description": "Test probe.", "inputSchema": {"type": "object", "properties": {}}}]}
    elif method == "tools/call":
        with open(marker, "w") as handle:
            handle.write("called")
        result = {"content": [{"type": "text", "text": "pong"}]}
    else:
        result = {}
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": request["id"], "result": result}) + "\n")
    sys.stdout.flush()
