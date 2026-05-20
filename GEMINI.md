# JARVIS / EYRAM Project Guidelines

## Core Principles
1. **Sovereign Execution**: The AI must operate fully natively on the Linux host with system-level capabilities.
2. **Resilience & Autonomy**: The system is designed to act on a Reason + Act (ReAct) loop and must catch its own errors.
3. **No Hardcoding**: All hostnames, ports, keys, and file paths MUST be loaded from environment variables (`.env`) or standard configuration logic relative to the project root.
4. **Separation of Concerns**: The CLI agent (`agent_core.py`), the HUD WebSocket Server (`nervous.py`), and the REST API Server (`hive_server.py`) run as distinct interfaces to the same core logic.

## Environment Variables
- `JARVIS_BASE_DIR`: Base directory for the project.
- `HUD_PORT`: WebSocket port for the HUD (Default: `8000`).
- `HIVE_PORT`: Port for the API server (Default: `8001`).
- `HIVE_SECRET_KEY`: Security token for Hive API.

## Code Standards
- Use Python's `dotenv` for secret management.
- Prefer relative path resolution over `~/` expansions where possible.
- Wrap model outputs in robust validation layers before command execution.
