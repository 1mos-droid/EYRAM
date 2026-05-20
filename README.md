# JARVIS / EYRAM 🤖

**Enhanced Yielding Reactive Assistant Mind**

EYRAM is a locally-hosted, uncensored, and sovereign AI agent ecosystem designed for Arch Linux. It provides a bridge between a powerful local LLM "brain" and the host system, allowing for voice-controlled execution, visual feedback via a dedicated HUD, and autonomous task management.

## 🚀 Key Features
- **Sovereign Execution**: Runs entirely on your hardware. No cloud dependencies.
- **Voice Interface**: Local Whisper-based STT and Piper-based TTS.
- **Tauri HUD**: A modern, lightweight React-based Head-Up Display.
- **Autonomous Swarm**: A registry of specialized agent personas using ReAct loops.
- **Extensible Skills**: Easily add new capabilities via the `Skills/` directory.

## 📂 Project Structure
- `eyram/`: Core application logic (engine, swarm, senses, system).
- `agent_core.py`: The main CLI and voice loop entry point.
- `hive_server.py`: REST API server for external triggers.
- `eyram-hud/`: The Tauri-based visual interface.
- `boot_sequence.sh`: Orchestration script to start all components.

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.10+
- Node.js & npm (for the HUD)
- Rust (for Tauri)
- NVIDIA GPU (Recommended for LLM/Whisper performance)

### Quick Start
1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/JARVIS.git
   cd JARVIS
   ```

2. **Setup Virtual Environment**:
   ```bash
   python -m venv jarvis_env
   source jarvis_env/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure Environment**:
   ```bash
   cp .env.example .env
   # Edit .env to set your paths and keys
   ```

4. **Launch**:
   ```bash
   chmod +x boot_sequence.sh
   ./boot_sequence.sh
   ```

## 🧠 Brain & Senses
- **LLM**: Supports GGUF models via `llama-cpp-python`.
- **STT**: OpenAI Whisper (Local).
- **TTS**: Piper TTS for low-latency, high-quality voice.

## 📜 License
This project is open-source. See the LICENSE file for details (if applicable).

---
*Built for those who value privacy, autonomy, and the power of local AI.*