#!/usr/bin/env python3
# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Minimal XR Operator MCP client (Streamable HTTP, stdlib only).

  xr_operator_mcp.py list
  xr_operator_mcp.py call openxr_get_head_pose '{"base_space":"stage"}'
  xr_operator_mcp.py call openxr_capture_composited_image '{}' --save frame.jpg

Prints the tool result JSON (text content parsed when it is JSON). Exit code 1 on
transport errors or when the tool reports isError.
"""

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request

PROTOCOL_VERSION = "2025-06-18"


def sse_response(raw: str, want_id: object) -> dict:
    """The JSON-RPC response to want_id in an SSE body. The stream may also carry server
    notifications and requests, and one event's data may span several data: lines."""
    data: list[str] = []
    for line in raw.replace("\r\n", "\n").replace("\r", "\n").split("\n") + [""]:
        if line.startswith("data:"):
            data.append(line[6:] if line.startswith("data: ") else line[5:])
        elif not line and data:
            payload = "\n".join(data)
            data = []
            try:
                msg = json.loads(payload)
            except json.JSONDecodeError:
                # Not a JSON-RPC message, e.g. an empty event that primes reconnection.
                continue
            if (
                isinstance(msg, dict)
                and msg.get("id") == want_id
                and ("result" in msg or "error" in msg)
            ):
                return msg
    if want_id is None:
        return {}
    raise ValueError(f"no JSON-RPC response with id {want_id} in the event stream")


class McpClient:
    def __init__(self, url: str, timeout: float) -> None:
        self.url = url.rstrip("/") + "/mcp"
        self.timeout = timeout
        self.session_id = ""
        self.next_id = 1

    def _post(self, body: dict) -> dict:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": PROTOCOL_VERSION,
        }
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        req = urllib.request.Request(
            self.url, data=json.dumps(body).encode(), headers=headers, method="POST"
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            sid = resp.headers.get("Mcp-Session-Id")
            if sid:
                self.session_id = sid
            raw = resp.read().decode("utf-8", "replace")
            if resp.status == 202 or not raw.strip():
                return {}
            if "text/event-stream" in resp.headers.get("Content-Type", ""):
                return sse_response(raw, body.get("id"))
            return json.loads(raw)

    def request(self, method: str, params: dict) -> dict:
        body = {
            "jsonrpc": "2.0",
            "id": self.next_id,
            "method": method,
            "params": params,
        }
        self.next_id += 1
        reply = self._post(body)
        if "error" in reply:
            raise RuntimeError(f"{method}: {json.dumps(reply['error'])}")
        return reply.get("result", {})

    def initialize(self) -> dict:
        result = self.request(
            "initialize",
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "xr_operator_mcp.py", "version": "1"},
            },
        )
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return result


def decode_content(result: dict, save: str) -> object:
    out = []
    for item in result.get("content", []):
        if item.get("type") == "text":
            try:
                out.append(json.loads(item["text"]))
            except (ValueError, TypeError):
                out.append(item["text"])
        elif item.get("type") == "image":
            data = base64.b64decode(item.get("data", ""))
            if save:
                with open(save, "wb") as f:
                    f.write(data)
            out.append(
                {
                    "image": item.get("mimeType"),
                    "bytes": len(data),
                    "saved": save or None,
                }
            )
        else:
            out.append(item)
    return out[0] if len(out) == 1 else out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument(
        "--url",
        default=os.environ.get(
            "XR_OPERATOR_MCP_URL",
            f"http://127.0.0.1:{os.environ.get('AGENTICXR_MCP_PORT', '8720')}",
        ),
    )
    ap.add_argument("--timeout", type=float, default=30.0)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list tool names")
    call = sub.add_parser("call", help="call one tool")
    call.add_argument("tool")
    call.add_argument("arguments", nargs="?", default="{}")
    call.add_argument("--save", default="", help="write an image result to this file")
    args = ap.parse_args()

    client = McpClient(args.url, args.timeout)
    try:
        client.initialize()
        if args.cmd == "list":
            for tool in client.request("tools/list", {}).get("tools", []):
                print(tool["name"])
            return 0
        result = client.request(
            "tools/call", {"name": args.tool, "arguments": json.loads(args.arguments)}
        )
    except (urllib.error.URLError, OSError, RuntimeError, ValueError) as e:
        print(f"xr_operator_mcp: {e}", file=sys.stderr)
        return 1
    print(json.dumps(decode_content(result, args.save)))
    return 1 if result.get("isError") else 0


if __name__ == "__main__":
    sys.exit(main())
