import os
import sys
import subprocess
import re
import tempfile
import threading
import whisper
import numpy as np
import speech_recognition as sr
import ctypes
from contextlib import contextmanager
from eyram.config import PIPER_PATH, BASE_DIR
from eyram.system.nervous import nervous_system

# --- ALSA ERROR SUPPRESSION ---
ERROR_HANDLER_FUNC = ctypes.CFUNCTYPE(None, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p)
def py_error_handler(filename, line, function, err, fmt):
    pass
c_error_handler = ERROR_HANDLER_FUNC(py_error_handler)

@contextmanager
def no_alsa_error():
    try:
        asound = ctypes.cdll.LoadLibrary('libasound.so.2')
        asound.snd_lib_error_set_handler(c_error_handler)
        yield
        asound.snd_lib_error_set_handler(None)
    except:
        yield

# --- THE VOCAL CORTEX ---
class VocalCortex:
    def __init__(self, ui):
        self.ui = ui
        self.ui.log("Initializing Neural Vocal Core (Whisper + Piper)...", style="bold cyan")
        
        self.speech_lock = threading.Lock()
        self.is_speaking = False # Feedback loop protection
        
        # 1. Initialize Neural Ears (Whisper)
        try:
            self.ui.log("Loading Whisper Neural Engine (Tiny)...", style="dim")
            self.whisper_model = whisper.load_model("tiny")
        except Exception as e:
            self.ui.error(f"Failed to load Whisper: {e}")
            self.whisper_model = None

        # 2. Voice Matrix Configuration
        self.voices = {
            "EYRAM": os.path.join(BASE_DIR, "en_GB-alan-medium.onnx"),
            "RED": os.path.join(BASE_DIR, "en_US-danny-low.onnx"),
            "PROXY": os.path.join(BASE_DIR, "en_GB-jenny_dioco-medium.onnx"),
            "ARCHITECT": os.path.join(BASE_DIR, "en_US-ryan-medium.onnx")
        }
        
        # 3. Microphone Initialization
        with no_alsa_error():
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 1500  # High threshold to ignore room echo
            self.recognizer.dynamic_energy_threshold = False # Stay strict
            
            # Dynamically find the best microphone index (Pulse/PipeWire) for Arch Linux
            mics = sr.Microphone.list_microphone_names()
            target_index = None
            for i, name in enumerate(mics):
                if "pulse" in name.lower() or "pipewire" in name.lower():
                    target_index = i
                    break
            
            self.ui.log(f"Microphone routing: Using index {target_index if target_index is not None else 'DEFAULT'}", style="dim")
            self.microphone = sr.Microphone(device_index=target_index)
            
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
                
        self.ui.log("Vocal Core Synchronized. feedback loop protection active.", style="green")

    def speak(self, text, speaker="EYRAM"):
        """Chunked neural voice output. Bulletproofed against NameErrors and silent failures."""
        if not text or not text.strip():
            return

        with self.speech_lock:
            self.is_speaking = True # MUTE MIC
            try:
                # 1. Strip raw code blocks
                clean_text = re.sub(r'```.*?```', ' I have generated the requested code block. ', text, flags=re.DOTALL)
                clean_text = clean_text.replace("*", "").replace("#", "").replace('"', '').replace("'", "").strip()
                
                if not clean_text: 
                    return
                    
                self.ui.log(f"EYRAM Speaking ({speaker}): {clean_text[:100]}...", style="bold cyan")
                nervous_system.emit("STATUS", f"{speaker} TRANSMITTING")
                nervous_system.emit("SUBTITLE", {"speaker": speaker, "text": clean_text[:150] + "..."})
                voice_model = self.voices.get(speaker.upper(), self.voices["EYRAM"])
                
                # Generate and stream audio directly
                import shutil
                piper_cmd = PIPER_PATH if os.path.exists(PIPER_PATH) else 'piper'
                
                if shutil.which('aplay') and shutil.which(piper_cmd):
                    try:
                        piper_proc = subprocess.Popen(
                            [piper_cmd, '--model', voice_model, '--output_file', '-'],
                            stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL
                        )
                        aplay_proc = subprocess.Popen(
                            ['aplay', '-q'],
                            stdin=piper_proc.stdout,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL
                        )
                        piper_proc.stdout.close() # Allow piper to receive SIGPIPE if aplay dies
                        piper_proc.communicate(input=clean_text.encode('utf-8'), timeout=120)
                        aplay_proc.wait(timeout=120)
                    except Exception as e:
                        self.ui.error(f"TTS Streaming Crash: {str(e)}")
                else:
                    self.ui.log("TTS binaries missing ('piper' or 'aplay'). Skipping playback.", style="dim yellow")
                
                nervous_system.emit("IDLE", "")
                nervous_system.emit("STATUS", "AWAITING DIRECTIVE")
            finally:
                import time
                time.sleep(0.5)
                self.is_speaking = False # UNMUTE MIC

    def listen_for_directive(self):
        """Neural listening with feedback protection."""
        if self.is_speaking:
            return None # Ignore everything while I am talking

        with no_alsa_error():
            with self.microphone as source:
                try:
                    # Short burst listening
                    audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=10)

                    # Logic Audit Fix: Double-check speaking state AFTER recording finishes 
                    # but BEFORE neural transcription starts.
                    if self.is_speaking or self._is_silence(audio):
                        return None

                    # Local Neural Transcription
                    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                        f.write(audio.get_wav_data())
                        tmp_path = f.name

                    # Logic Audit Fix: Final check before hitting the CPU-heavy Whisper model
                    if self.is_speaking:
                        if os.path.exists(tmp_path): os.remove(tmp_path)
                        return None

                    # Transcribe
                    result = self.whisper_model.transcribe(tmp_path, language="en", fp16=False)
                    text = result.get("text", "").strip()

                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)

                    # Logic Audit Fix: Final speaking guard before returning text
                    if self.is_speaking:
                        return None

                    # Aggressive Hallucination Filter
                    bad_outputs = ["thank you", "you", "thanks for watching", "subtitles", "bye", "hey", "hi", "he", "hue"]
                    clean_test = re.sub(r'[^a-zA-Z]', '', text.lower())
                    if clean_test in bad_outputs or len(text) < 3:
                        return None
                        
                    return text

                except Exception:
                    return None

    def _is_silence(self, audio_data):
        """RMS energy check with overflow protection."""
        try:
            # Use float64 to avoid overflow during squaring
            samples = np.frombuffer(audio_data.get_raw_data(), dtype=np.int16).astype(np.float64)
            if len(samples) == 0: return True
            energy = np.sqrt(np.mean(samples**2))
            return energy < 400 # Slightly higher threshold for ambient noise
        except Exception:
            return True
