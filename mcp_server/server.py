import asyncio
import os
from datetime import datetime, timezone

import mcp.types as types
from mcp.server import Server
from mcp.server.sse import SseServerTransport

from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.routing import Route, Mount


mcp_app = Server("example-mcp-server")


@mcp_app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="echo",
            description="Echo back the provided text.",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to echo back"}
                },
                "required": ["text"],
            },
        ),
        types.Tool(
            name="now",
            description="Return the current UTC datetime in ISO-8601 format.",
            inputSchema={
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        ),
    ]


@mcp_app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name == "echo":
        text = str(arguments.get("text", ""))
        return [types.TextContent(type="text", text=text)]

    if name == "now":
        now_iso = datetime.now(timezone.utc).isoformat()
        return [types.TextContent(type="text", text=now_iso)]

    raise ValueError(f"Unknown tool: {name}")


# SSE transport and Starlette integration
_messages_path = "/messages/"
sse_transport = SseServerTransport(_messages_path)


async def sse_endpoint(scope, receive, send):
    token = os.getenv("MCP_SERVER_TOKEN")
    if token:
        headers = dict(scope.get("headers", []))
        auth_header = headers.get(b"authorization", b"").decode()
        if auth_header != f"Bearer {token}":
            from starlette.responses import PlainTextResponse

            response = PlainTextResponse("Unauthorized", status_code=401)
            await response(scope, receive, send)
            return

    async with sse_transport.connect_sse(scope, receive, send) as (read_stream, write_stream):
        await mcp_app.run(
            read_stream, write_stream, mcp_app.create_initialization_options()
        )


starlette_app = Starlette(
    routes=[
        Route("/sse", endpoint=sse_endpoint),
        Mount(_messages_path, app=sse_transport.handle_post_message),
    ]
)

# Open CORS for remote access; customize via env vars if desired
starlette_app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("MCP_CORS_ALLOW_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def main() -> None:
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(starlette_app, host=host, port=port)


if __name__ == "__main__":
    main()