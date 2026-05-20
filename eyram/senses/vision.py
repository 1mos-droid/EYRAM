import threading
import time
import os
import mss
from PIL import Image
from eyram.config import OPTIC_BUFFER_PATH

class OpticNerve:
    def __init__(self, ui):
        self.ui = ui
        self.ui.log("Initializing Optic Nerve (Live Screen Buffer)...", style="dim")
        self.sct = mss.mss()
        self.latest_frame_img = None
        self.running = False
        self.lock = threading.Lock()

    @property
    def latest_frame(self):
        """Saves the in-memory frame to disk and returns the path when requested."""
        with self.lock:
            if self.latest_frame_img:
                self.latest_frame_img.save(OPTIC_BUFFER_PATH)
                return OPTIC_BUFFER_PATH
        return None

    def start_capture(self):
        if self.running: return
        self.running = True
        self.ui.log("Optic Nerve active. Buffering desktop state to memory every 2 seconds.", style="cyan")
        def capture_loop():
            while self.running:
                try:
                    # Capture the primary monitor
                    screenshot = self.sct.grab(self.sct.monitors[1])
                    img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
                    
                    with self.lock:
                        # Hold in memory instead of writing to disk constantly
                        self.latest_frame_img = img
                except Exception as e:
                    self.ui.error(f"Optic Nerve glitch: {str(e)}")
                time.sleep(2)
        
        threading.Thread(target=capture_loop, daemon=True).start()

    def stop_capture(self):
        self.running = False
