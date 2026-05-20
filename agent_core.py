import sys
import asyncio
import websockets
import json
import threading
import subprocess
import re
import tempfile
import time
import os
import traceback
from rich.panel import Panel
from eyram.config import MODEL_PATH, SKILLS_DIR, WAKE_WORDS
from eyram.system.nervous import nervous_system
from eyram.ui.interface import UI
from eyram.system.factory import build_eyram_manager

def voice_loop(vocal, manager, ui):
    """Background thread for passive wake-word detection."""
    while True:
        try:
            raw_audio = vocal.listen_for_directive()
            if not raw_audio:
                time.sleep(0.5) # Prevent CPU spin on silent/busy mic
                continue

            user_input = raw_audio.lower().strip()
            wake_words = WAKE_WORDS
            detected_wake = next((w for w in wake_words if user_input.startswith(w)), None)

            if not detected_wake:
                continue

            # Wake word detected: Visually acknowledge on the HUD
            from eyram.system.nervous import nervous_system
            nervous_system.emit("STATUS", "EYRAM WAKING...")
            
            # if detected_wake == "power":
            #    vocal.speak("System ready. Direct me.") # DISABLED FOR SILENCE

            command_payload = user_input[len(detected_wake):].strip()
            if not command_payload:
                continue

            # Logic Audit Fix: Check for interrupt/cancel via voice
            if command_payload.lower() in ["stop", "cancel", "abort"]:
                ui.log("Voice interrupt received. Signalling manager...", style="bold yellow")
                manager.stop_requested = True
                continue

            ui.console.print(f"\n[bold white][YOU (Voice)][/bold white]: {command_payload}")
            
            # Logic Audit Fix: Queue the command instead of direct call to ensure sequencing
            nervous_system.command_queue.put(command_payload)

        except Exception as e:
            ui.error(f"Voice thread fault: {e}")
            traceback.print_exc()
            time.sleep(1)

def main():
    ui = UI()
    ui.boot_message()
    
    manager = build_eyram_manager(ui)
    vocal = manager.vocal
    
    nervous_system.manager = manager 
    
    ui.ready_message()
    # vocal.speak("Mainframe online. Awaiting directives.") # DISABLED FOR SILENCE

    # Start the Voice Ear in the background
    threading.Thread(target=voice_loop, args=(vocal, manager, ui), daemon=True).start()

    # Main thread stays alive to handle HUD/System events
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        ui.log("Force stop detected. Exiting.", style="bold red")

if __name__ == "__main__":
    main()
