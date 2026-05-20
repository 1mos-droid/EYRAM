import threading
import os
import sys
from llama_cpp import Llama
from eyram.config import CONTEXT_WINDOW, MAX_HISTORY

class EyramEngine:
    def __init__(self, model_path, system_prompt):
        self.neural_lock = threading.Lock()
        self.system_prompt = system_prompt
        self.chat_history = []
        self.max_history = MAX_HISTORY

        # Booting upgraded brain
        try:
            self.brain = Llama(
                model_path=model_path,
                n_ctx=8192,           # Quadrupled context window for RAG and ReAct memory
                n_batch=512,          # Processes more tokens at once for faster reading
                n_gpu_layers=0,       # Set to -1 if CUDA/ROCm is available
                n_threads=os.cpu_count(), # Maximize CPU thread utilization
                verbose=False
            )
        except Exception as e:
            # We use print here as self.ui might not be fully initialized or passed differently
            print(f"Neural Engine Boot Failure: {str(e)}")
            sys.exit(1)

    def generate(self, user_input, stream=True):
        self.chat_history.append({"role": "user", "content": user_input})
        if len(self.chat_history) > self.max_history * 2:
            self.chat_history = self.chat_history[-self.max_history * 2:]

        prompt_str = f"<|im_start|>system\n{self.system_prompt}<|im_end|>\n"
        for msg in self.chat_history:
            prompt_str += f"<|im_start|>{msg['role']}\n{msg['content']}<|im_end|>\n"
        prompt_str += "<|im_start|>assistant\n"

        if stream:
            # We must hold the lock while iterating through the generator,
            # not just when creating it.
            def locked_generator():
                with self.neural_lock:
                    for chunk in self.brain(prompt_str, max_tokens=1000, stop=["<|im_end|>"], stream=True):
                        yield chunk
            return locked_generator()
        else:
            with self.neural_lock:
                return self.brain(prompt_str, max_tokens=1000, stop=["<|im_end|>"])

    def add_to_history(self, role, content):
        self.chat_history.append({"role": role, "content": content})

    def raw_query(self, system, user, max_tokens=800, stop=["<|im_end|>"], assistant_prefix=None):
        prompt = (
            f"<|im_start|>system\n{system}<|im_end|>\n"
            f"<|im_start|>user\n{user}<|im_end|>\n"
            f"<|im_start|>assistant\n"
        )
        if assistant_prefix:
            prompt += assistant_prefix

        with self.neural_lock:
            return self.brain(
                prompt, 
                max_tokens=max_tokens, 
                stop=stop,
                temperature=0.2,        # LOWER temperature stops wild hallucinations
                repeat_penalty=1.18,    # STRICT penalty stops infinite looping
                echo=False
            )
