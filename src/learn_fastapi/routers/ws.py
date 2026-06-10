"""WebSocket echo endpoint."""

from __future__ import annotations

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/echo")
async def websocket_echo(websocket: WebSocket) -> None:
    """WebSocket echo server: sends back whatever it receives.

    WebSocket is a separate protocol from HTTP:
    - Full-duplex communication (both sides can send anytime)
    - Persistent connection (no request/response cycle)
    - Use cases: chat, real-time notifications, live updates
    """
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Echo: {data}")
    except WebSocketDisconnect:
        pass
