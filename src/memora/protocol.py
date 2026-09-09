import time

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent


def envelope(result):
    if isinstance(result, CallToolResult):
        return result
    if isinstance(result, tuple):
        content, structured = result
        return CallToolResult(content=list(content), structuredContent=structured)
    if isinstance(result, dict):
        return CallToolResult(content=[], structuredContent=result)
    return CallToolResult(content=list(result))


class TracedMCP(FastMCP):
    def __init__(self, service, actor, source, **kwargs):
        self.memory_service = service
        self.actor = actor
        self.source = source
        super().__init__("Memora", **kwargs)

    async def call_tool(self, name, arguments):
        user = self.actor()
        started = time.perf_counter()
        try:
            result = await super().call_tool(name, arguments)
        except Exception as exc:
            if name not in ("activity", "evaluation_runs"):
                error = CallToolResult(
                    isError=True, content=[TextContent(type="text", text=str(exc))]
                )
                self.memory_service.record_tool(
                    user,
                    name,
                    arguments,
                    error.model_dump(mode="json", exclude_none=True),
                    (time.perf_counter() - started) * 1000,
                    self.source,
                )
            raise
        if name not in ("activity", "evaluation_runs"):
            self.memory_service.record_tool(
                user,
                name,
                arguments,
                envelope(result).model_dump(mode="json", exclude_none=True),
                (time.perf_counter() - started) * 1000,
                self.source,
            )
        return result
