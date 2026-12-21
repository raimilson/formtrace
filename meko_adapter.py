"""Small, loopback-only client for the open-source Meko MCP server."""

import json
from http.client import HTTPConnection, HTTPException
from itertools import count
from urllib.parse import quote, urlsplit


class MekoError(RuntimeError):
    """A local Meko transport, protocol or tool failure."""


class MekoAdapter:
    def __init__(self, endpoint, *, token=None, datapack_id=None, timeout=10):
        url = urlsplit(endpoint)
        if (
            url.scheme != "http"
            or url.hostname != "127.0.0.1"
            or url.port is None
            or url.path != "/mcp"
            or url.username is not None
            or url.query
            or url.fragment
        ):
            raise ValueError("Meko endpoint must be http://127.0.0.1:<port>/mcp")
        self.port = url.port
        self.token = token
        self.datapack_id = datapack_id
        self.timeout = timeout
        self.protocol_version = None
        self.server_info = None
        self._ids = count(1)

    def _http(self, method, path, payload=None):
        headers = {"Accept": "application/json, text/event-stream"}
        if payload is not None:
            headers["Content-Type"] = "application/json"
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if self.protocol_version:
            headers["MCP-Protocol-Version"] = self.protocol_version
        connection = HTTPConnection("127.0.0.1", self.port, timeout=self.timeout)
        try:
            connection.request(method, path, body=payload, headers=headers)
            response = connection.getresponse()
            if response.status not in (200, 202):
                raise MekoError(f"Meko returned HTTP {response.status} for {method} {path}")
            if response.status == 202:
                return None
            if response.headers.get_content_type() != "application/json":
                raise MekoError("Expected JSON from the pinned local Meko release")
            raw = response.read(8 * 1024 * 1024 + 1)
            if len(raw) > 8 * 1024 * 1024:
                raise MekoError("Meko response exceeds 8 MiB")
            return json.loads(raw)
        except (OSError, HTTPException, ValueError) as exc:
            raise MekoError(f"Meko transport or JSON failure for {method} {path}") from exc
        finally:
            connection.close()

    def _rpc(self, method, params, *, notification=False):
        payload = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notification:
            payload["id"] = next(self._ids)
        reply = self._http("POST", "/mcp", json.dumps(payload).encode())
        if notification:
            return None
        if not isinstance(reply, dict) or reply.get("id") != payload["id"]:
            raise MekoError(f"Invalid Meko JSON-RPC response for {method}")
        if "error" in reply:
            raise MekoError(f"Meko JSON-RPC error for {method}: {reply['error'].get('code')}")
        if "result" not in reply:
            raise MekoError(f"Missing Meko result for {method}")
        return reply["result"]

    def initialize(self):
        if not self.server_info:
            result = self._rpc(
                "initialize",
                {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "contextcon-audit", "version": "0.1.0"},
                },
            )
            if result.get("serverInfo", {}).get("name") != "Meko":
                raise MekoError("Unexpected MCP server identity")
            self.protocol_version = result["protocolVersion"]
            self._rpc("notifications/initialized", {}, notification=True)
            self.server_info = result["serverInfo"]
        return self.server_info

    def call(self, tool, arguments):
        """Return the decoded Meko MCP payload, including bare arrays for list tools."""
        self.initialize()
        fields = dict(arguments)
        if self.datapack_id and tool not in ("datapack_list", "datapack_create"):
            fields.setdefault("datapack_id", self.datapack_id)
        result = self._rpc("tools/call", {"name": tool, "arguments": fields})
        if result.get("isError"):
            raise MekoError(f"Meko rejected tool call {tool}")
        data = result.get("structuredContent") or {}
        if "result" in data:
            data = data["result"]
        elif not data:
            text_parts = [part["text"] for part in result.get("content", []) if part.get("type") == "text"]
            data = "\n".join(text_parts)
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except ValueError as exc:
                raise MekoError(f"Meko returned a non-JSON tool result for {tool}") from exc
        if isinstance(data, dict) and "error" in data:
            raise MekoError(f"Meko {tool} returned {data['error']}")
        return data

    def add_memory(self, text, *, agent_id, metadata=None, run_id=None, conversation_id=""):
        fields = {"text": text, "agent_id": agent_id, "conversation_id": conversation_id}
        if metadata is not None:
            fields["metadata"] = json.dumps(metadata, sort_keys=True)
        if run_id is not None:
            fields["run_id"] = run_id
        rows = self.call("memory_add", fields).get("results", [])
        if len(rows) != 1:
            raise MekoError("Meko did not acknowledge exactly one saved memory")
        return self._memory_row(rows[0])

    def search_memory(self, query, *, agent_id, limit=5, run_id=None, conversation_id="", filters=None):
        fields = {
            "query": query,
            "agent_id": agent_id,
            "limit": limit,
            "conversation_id": conversation_id,
        }
        if run_id is not None:
            fields["run_id"] = run_id
        if filters is not None:
            fields["filters"] = json.dumps(filters, sort_keys=True)
        return [self._memory_row(row) for row in self.call("memory_search", fields)["results"]]

    @staticmethod
    def _memory_row(row):
        memory_id = row.get("id") or row.get("memory_id")
        text = row.get("memory", row.get("text"))
        if not isinstance(memory_id, str) or not isinstance(text, str):
            raise MekoError("Meko memory is missing a stable ID or text")
        return {**row, "id": memory_id, "memory_id": memory_id, "text": text}

    def decision_trace(self, conversation_id, *, datapack_id=None):
        """Read Meko's native trace from the local conversation REST endpoint."""
        pack = datapack_id or self.datapack_id
        if not pack:
            raise ValueError("A datapack ID is required for Meko native traces")
        path = (
            f"/api/v1/datapacks/{quote(pack, safe='')}/conversations/"
            f"{quote(conversation_id, safe='')}"
        )
        return self._http("GET", path)
