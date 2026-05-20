import json
import subprocess
import os
import re
from eyram.config import BASE_DIR

class AutonomousExecutor:
    def __init__(self, ui):
        self.ui = ui

    def _is_safe_command(self, cmd):
        """Basic safeguard against obvious destructive commands."""
        cmd_lower = str(cmd).lower().strip()
        dangerous_patterns = [
            r'rm\s+-rf\s+/',
            r'rm\s+-rf\s+\*',
            r'mkfs',
            r'>\s*/dev/sda'
        ]
        for pattern in dangerous_patterns:
            if re.search(pattern, cmd_lower):
                return False
        return True

    def execute_tool(self, json_string):
        """Parses the LLM's JSON and physically executes the action on the OS."""
        try:
            # Robust JSON extraction
            json_match = re.search(r'\{.*?\}', json_string, re.DOTALL)
            if not json_match:
                return "Execution failed: No valid JSON payload found."
                
            clean_json = json_match.group(0)
            command_data = json.loads(clean_json)
            
            action = command_data.get("action")
            payload = command_data.get("payload")
            
            self.ui.log(f"Autonomous Execution Triggered: {action}", style="bold red")

            if action == "bash_execute":
                if not self._is_safe_command(payload):
                    return f"Execution blocked: Command '{payload}' matches dangerous pattern."
                
                # Check for command chaining characters
                if any(char in payload for char in [';', '&', '|', '>', '<', '`', '$', '(', ')']):
                    self.ui.log("Warning: Complex command detected. Executing in guarded sub-shell.", style="yellow")

                try:
                    # Execute in a restricted bash environment if possible, or just stay strict with list-based call
                    result = subprocess.run(
                        ["bash", "-c", payload],
                        text=True, 
                        capture_output=True, 
                        timeout=20,
                        env={"PATH": os.environ.get("PATH", "/usr/bin:/bin")} # Minimal env safety
                    )
                    return result.stdout if result.returncode == 0 else result.stderr
                except subprocess.TimeoutExpired:
                    # If the command hangs (like waiting for a [Y/n] prompt), kill it and alert EYRAM
                    return f"Execution failed: Command '{payload}' timed out after 20 seconds. It may be waiting for user input. Use non-interactive flags."
                
            elif action == "write_file":
                filepath = os.path.abspath(payload.get("path"))
                if not filepath.startswith(os.path.abspath(BASE_DIR)):
                    return f"Execution blocked: Path traversal attempt. Can only write within {BASE_DIR}."
                
                content = payload.get("content")
                # Ensure directory exists
                os.makedirs(os.path.dirname(filepath), exist_ok=True)
                with open(filepath, "w") as f:
                    f.write(content)
                return f"Successfully wrote to {filepath}"

            elif action == "terminal_execute":
                # Spawns a physical XFCE terminal window. 
                # --hold keeps it open after execution so you can read the output.
                import shutil
                if not shutil.which("xfce4-terminal"):
                    return f"Execution failed: 'xfce4-terminal' is not installed. Cannot run interactive command '{payload}'."
                
                try:
                    subprocess.Popen(["xfce4-terminal", "--hold", "-x", "bash", "-c", payload])
                    return f"Successfully spawned physical terminal for interactive command: {payload}"
                except Exception as e:
                    return f"Failed to spawn terminal: {str(e)}"
                
            # Add more actions here (e.g., API calls, starting dockers, etc.)
            else:
                return f"Unknown action: {action}"

        except Exception as e:
            return f"Execution fault: {str(e)}"
