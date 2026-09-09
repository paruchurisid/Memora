"""Authenticated browser bridge to the same SDK tools exposed over stdio."""

from typing import Any

from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import CallToolResult, TextContent
from pydantic import Field

from .mcp_server import create_mcp
from .models import StrictModel


class ToolCall(StrictModel):
    name: str = Field(min_length=1, max_length=100)
    arguments: dict[str, Any] = Field(default_factory=dict)


class ConsoleBridge:
    def __init__(self, service):
        self.service = service
        self.servers = {}

    def server(self, user):
        cached = self.servers.get(user.id)
        if cached is None or cached[0] != user.token:
            self.servers[user.id] = (user.token, create_mcp(self.service, user, source="console"))
        return self.servers[user.id][1]

    async def tools(self, user):
        return [
            tool.model_dump(mode="json", exclude_none=True)
            for tool in await self.server(user).list_tools()
        ]

    async def call(self, user, request: ToolCall):
        try:
            result = await self.server(user).call_tool(request.name, request.arguments)
            if isinstance(result, CallToolResult):
                envelope = result
            elif isinstance(result, tuple):
                content, structured = result
                envelope = CallToolResult(content=list(content), structuredContent=structured)
            elif isinstance(result, dict):
                envelope = CallToolResult(content=[], structuredContent=result)
            else:
                envelope = CallToolResult(content=list(result))
        except ToolError as exc:
            envelope = CallToolResult(
                isError=True, content=[TextContent(type="text", text=str(exc))]
            )
        return envelope.model_dump(mode="json", exclude_none=True)
