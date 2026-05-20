import asyncio
import json
from typing import List
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from uvicorn import Config, Server
from eyram.config import HUD_HOST, HUD_PORT, HUD_WS_PATH

class TelemetryServer:
    def __init__(self):
        self.app = FastAPI()
        self.active_connections: List[WebSocket] = []
        
        @self.app.websocket(HUD_WS_PATH)
        async def websocket_endpoint(websocket: WebSocket):
            await websocket.accept()
            self.active_connections.append(websocket)
            try:
                while True:
                    # Keep connection alive, though we mainly push data
                    await websocket.receive_text()
            except WebSocketDisconnect:
                self.active_connections.remove(websocket)

    async def broadcast(self, message_type: str, payload: str):
        """Broadcasts a telemetry packet to all connected HUDs."""
        if not self.active_connections:
            return
            
        message = json.dumps({
            "type": message_type,
            "payload": payload
        })
        
        # We use asyncio.gather to broadcast to all clients concurrently
        tasks = [connection.send_text(message) for connection in self.active_connections]
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    def start_background(self):
        """Starts the uvicorn server in a separate thread/task."""
        config = Config(app=self.app, host=HUD_HOST, port=HUD_PORT, log_level="warning")
        server = Server(config)
        
        # Note: In our architecture, we likely want to run this in a thread 
        # or as part of the main asyncio loop if we refactor main to be async.
        # For now, we'll provide a way to run it.
        return server.serve()

# Global instance for easy access across modules
telemetry = TelemetryServer()
