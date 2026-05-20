import asyncio
import json
import threading
import queue
import websockets
from eyram.config import HUD_HOST, HUD_PORT

# --- THE NERVOUS SYSTEM (Websocket Bridge) ---
class NervousSystem:
    def __init__(self):
        self.connected_clients = set()
        self.ws_loop = None
        self.manager = None
        self.command_queue = queue.Queue()
        
        # Start the WebSocket server in a background thread so it doesn't block the microphone
        threading.Thread(target=self._start_ws_server, daemon=True).start()
        # Start the dedicated worker thread for processing commands sequentially
        threading.Thread(target=self._worker_loop, daemon=True).start()

    def _worker_loop(self):
        while True:
            try:
                payload = self.command_queue.get()
                if self.manager:
                    # Check for interrupt/stop commands first
                    cmd_clean = payload.lower().strip()
                    if cmd_clean in ["stop", "cancel", "abort"]:
                        print("[SYSTEM]: Interrupt signal received. Signalling manager...")
                        self.manager.stop_requested = True
                    else:
                        self.manager.process_directive(payload, chat_context=self.manager.engine.chat_history)
                self.command_queue.task_done()
            except Exception as e:
                print(f"[ERROR]: Worker loop fault: {e}")

    async def _ws_handler(self, websocket):
        print("[SYSTEM]: HUD client connected.")
        self.connected_clients.add(websocket)
        try:
            async for message in websocket:
                data = json.loads(message)
                if data.get("type") == "TEXT_COMMAND":
                    if self.manager:
                        print(f"[SYSTEM]: Queuing TEXT_COMMAND: {data['payload']}")
                        # Queue the command instead of spawning a new thread
                        self.command_queue.put(data["payload"])
                    else:
                        print("[SYSTEM]: TEXT_COMMAND received but manager is not initialized.")
        except websockets.exceptions.ConnectionClosed:
            print("[SYSTEM]: HUD client disconnected.")
        finally:
            self.connected_clients.remove(websocket)

    def _start_ws_server(self):
        self.ws_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.ws_loop)
        
        async def main():
            try:
                async with websockets.serve(self._ws_handler, HUD_HOST, HUD_PORT):
                    await asyncio.Future()  # run forever
            except Exception as e:
                print(f"[CRITICAL]: WebSocket Server failed: {e}")

        try:
            self.ws_loop.run_until_complete(main())
        except Exception:
            pass

    def emit(self, msg_type, payload):
        """Pushes data from Python directly to the React HUD."""
        if not self.ws_loop or not self.ws_loop.is_running():
            return
            
        message = json.dumps({"type": msg_type, "payload": payload})
        
        async def _send():
            if self.connected_clients:
                websockets.broadcast(self.connected_clients, message)
            
        asyncio.run_coroutine_threadsafe(_send(), self.ws_loop)

# Global Instance
nervous_system = NervousSystem()
