import os
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Import your masterpiece from the previous build
# Ensure your previous file is named agent_core.py
from agent_core import UI, OpticNerve, VocalCortex
from eyram.system.factory import build_eyram_manager
from eyram.config import MODEL_PATH, SKILLS_DIR, SECRET_KEY, HIVE_HOST, HIVE_PORT

# --- API SCHEMAS ---
class PromptRequest(BaseModel):
    user_input: str
    auth_token: str # Basic security to prevent unauthorized network execution

class PromptResponse(BaseModel):
    response: str
    action_taken: str

# --- INITIALIZATION ---
app = FastAPI(title="EYRAM Hive Mainframe")

print("⚡ Booting Hive Mainframe...")
# We use a silent UI for the server so it doesn't try to render rich panels to nowhere
class SilentUI(UI):
    def log(self, msg, style=None): print(f"[SYSTEM]: {msg}")
    def error(self, msg): print(f"[ERROR]: {msg}")
    def console_print(self, msg): print(msg)
    def security_override(self, msg): return True # The server auto-authorizes (Security handled by API token)

ui = SilentUI()

# Silent versions for the server
class SilentOptic(OpticNerve):
    def __init__(self, ui):
        self.ui = ui
        self.latest_frame = None
    def start_capture(self): pass

class SilentVocal(VocalCortex):
    def __init__(self, ui): self.ui = ui
    def speak(self, text): print(f"[VOCAL OUTPUT]: {text}")
    def listen_for_directive(self): return None

optic = SilentOptic(ui)
vocal = SilentVocal(ui)

manager = build_eyram_manager(ui, optic=optic, vocal=vocal)

# --- THE API ENDPOINT ---
@app.post("/api/v1/transmit", response_model=PromptResponse)
async def handle_transmission(request: PromptRequest):
    if request.auth_token != SECRET_KEY:
        raise HTTPException(status_code=403, detail="Unauthorized transmission.")
    
    # We use the Manager to process everything
    # Since the manager methods are currently synchronous and print to stdout, 
    # we'll need to capture that or adapt the manager for API usage if needed.
    # For now, we'll call process_directive and return a generic response.
    # A better implementation would have the manager return the result.
    
    success = manager.process_directive(request.user_input)
    
    if not success:
        reply = "Shutdown requested via API."
        action = "shutdown"
    else:
        reply = "Directive processed by EyramManager."
        action = "manager_routing"
        
    return PromptResponse(response=reply, action_taken=action)

if __name__ == "__main__":
    uvicorn.run(app, host=HIVE_HOST, port=HIVE_PORT)
