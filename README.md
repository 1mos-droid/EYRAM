# JARVIS / EYRAM

An Enhanced Yielding Reactive Assistant Mind. This project is a locally-hosted, uncensored, sovereign AI agent built for Arch Linux.

## Project Structure
- `eyram/`: Core application logic (engine, swarm, senses, system).
- `agent_core.py`: The CLI application and voice loop entry point.
- `hive_server.py`: The REST API server for external invocation.
- `eyram-hud/`: The Tauri-based React HUD for visual interaction.

## Setup & Running
1. Install requirements: `pip install -r requirements.txt`
2. Create a `.env` file from `.env.example`.
3. Start the system: `./boot_sequence.sh`

## Components
- **Brain**: LLaMA-based local LLMs.
- **Senses**: Local Whisper model for voice, Piper for TTS.
- **Nervous System**: WebSocket server communicating with the Tauri HUD.
- **Swarm**: Registry of different AI agent personas.
- **Manager**: ReAct loop capable of independent shell command execution.