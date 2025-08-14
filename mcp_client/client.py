import os
import asyncio

from mcp import ClientSession
from mcp.client.sse import sse_client


async def main() -> None:
    server_url = os.getenv("MCP_SERVER_URL", "http://127.0.0.1:8000/sse")
    token = os.getenv("MCP_SERVER_TOKEN")

    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    async with sse_client(server_url, headers=headers) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            tools_result = await session.list_tools()
            tool_names = [t.name for t in tools_result.tools]
            print(f"Tools: {tool_names}")

            if "echo" in tool_names:
                result = await session.call_tool("echo", {"text": "Hello, MCP!"})
                texts = [c.text for c in result.content if getattr(c, "type", None) == "text"]
                print(f"echo -> {texts}")

            if "now" in tool_names:
                result = await session.call_tool("now", {})
                texts = [c.text for c in result.content if getattr(c, "type", None) == "text"]
                print(f"now -> {texts}")


if __name__ == "__main__":
    asyncio.run(main())