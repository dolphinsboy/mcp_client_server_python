# Python MCP (streamhttp/SSE) Server & Client

This project provides a minimal Model Context Protocol (MCP) server and client implemented in Python using the streaming HTTP transport (SSE). It supports remote access (binds to 0.0.0.0 and enables permissive CORS by default).

## Setup

```bash
pip install -r requirements.txt
```

## Run the server

```bash
python mcp_server/server.py
```

Environment variables:
- `HOST` (default `0.0.0.0`)
- `PORT` (default `8000`)
- `MCP_CORS_ALLOW_ORIGINS` (comma-separated list, default `*`)
- `MCP_SERVER_TOKEN` (optional; if set, client must send `Authorization: Bearer <token>`)

Server exposes:
- SSE endpoint: `/sse`
- Message inbox: `/messages/`

## Run the client

By default it connects to `http://127.0.0.1:8000/sse`.

```bash
python mcp_client/client.py
```

Environment variables:
- `MCP_SERVER_URL` (default `http://127.0.0.1:8000/sse`)
- `MCP_SERVER_TOKEN` (optional; must match server if set)

## Notes
- The server implements two demo tools: `echo` and `now`.
- For production, configure proper auth and restrict CORS. 
