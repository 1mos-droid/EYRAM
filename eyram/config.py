import os
from dotenv import load_dotenv

# Load environment variables if .env exists
load_dotenv()

# --- NOISE SUPPRESSION ---
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

import logging
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("chromadb").setLevel(logging.ERROR)

# --- PATHS ---
# Determine BASE_DIR dynamically relative to this file's location
BASE_DIR = os.getenv("JARVIS_BASE_DIR", os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
SKILLS_DIR = os.getenv("JARVIS_SKILLS_DIR", os.path.join(BASE_DIR, "Skills"))
MODELS_DIR = os.getenv("JARVIS_MODELS_DIR", os.path.join(BASE_DIR, "Models"))
MEMORY_DIR = os.getenv("JARVIS_MEMORY_DIR", os.path.join(BASE_DIR, "MemoryCore"))

MODEL_PATH = os.getenv("JARVIS_MODEL_PATH", os.path.join(MODELS_DIR, "Meta-Llama-3-8B-Instruct.Q4_K_M.gguf"))
EVOLUTION_LOG_PATH = os.path.join(BASE_DIR, "evolution_logs.jsonl")
OPTIC_BUFFER_PATH = os.path.join(BASE_DIR, "optic_buffer.png")

# --- VOCAL / TTS ---
PIPER_PATH = os.getenv("JARVIS_PIPER_PATH", os.path.join(BASE_DIR, "jarvis_env/bin/piper"))
VOICE_MODEL_PATH = os.getenv("JARVIS_VOICE_MODEL_PATH", os.path.join(BASE_DIR, "en_GB-alan-medium.onnx"))
WAKE_WORDS = ["eyram", "power"]

# --- ENGINE SETTINGS ---
MAX_HISTORY = 5
CONTEXT_WINDOW = 8192

# --- SERVER / HUD ---
HUD_HOST = os.getenv("HUD_HOST", "127.0.0.1")
HUD_PORT = int(os.getenv("HUD_PORT", 8000))
HUD_WS_PATH = "/eyram-stream"

# --- HIVE SERVER ---
HIVE_HOST = os.getenv("HIVE_HOST", "0.0.0.0")
HIVE_PORT = int(os.getenv("HIVE_PORT", 8001))
SECRET_KEY = os.getenv("HIVE_SECRET_KEY", "arch_sovereign_1337") # Default for dev, override in prod

# Ensure required directories exist
os.makedirs(SKILLS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(MEMORY_DIR, exist_ok=True)
