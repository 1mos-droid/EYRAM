import re
import threading
import json
from rich.live import Live
from rich.markdown import Markdown
from eyram.config import MAX_HISTORY
from eyram.system.executor import AutonomousExecutor
from eyram.system.nervous import nervous_system

class EyramManager:
    def __init__(self, ui, engine, forge, agent, senses, swarm, memory, vocal):
        self.ui = ui
        self.engine = engine
        self.forge = forge
        self.agent = agent
        self.senses = senses
        self.swarm = swarm
        self.memory = memory
        self.vocal = vocal
        self.executive_lock = threading.Lock()
        self.stop_requested = False

    def perform_autonomous_task(self, task):
        """Wrapper for one-shot autonomous tasks using the robust ReAct loop."""
        self.ui.log(f"Executing One-Shot Autonomous Task: {task[:50]}...", style="bold magenta")
        return self.process_directive(task, chat_context=self.engine.chat_history)

    def process_directive(self, user_input, chat_context=None):
        print(f"\n[MANAGER]: Received directive: {user_input}")
        
        # 0. Hard Shutdown Override (CHECK BEFORE LOCK)
        cmd_lower = user_input.lower().strip()
        if cmd_lower in ['exit', 'quit', 'stop']:
            self.ui.log("CEO has requested shutdown. Terminating operations...", style="bold red")
            # Signal the main process to exit gracefully
            import sys
            sys.exit(0) 

        # Logic Audit Fix: Reset stop flag BEFORE acquiring lock to prevent race condition
        self.stop_requested = False

        with self.executive_lock:
            # --- THE DIRECT OVERRIDE ---
            if user_input.startswith(" @"):
                parts = user_input.split(" ", 1)
                target = parts[0][2:].upper() # Extracts 'RED' from ' @RED'
                payload = parts[1] if len(parts) > 1 else ""
                
                self.ui.log(f"Direct connection requested to: {target}", style="bold magenta")
                
                if target == "RED":
                    self.swarm._deploy_red_agent(payload)
                elif target == "ARCHITECT":
                    self.swarm._deploy_dev_team(payload)
                elif target == "PROXY":
                    self.vocal.speak(payload, speaker="PROXY")
                return True # Exit the function so the general router doesn't run

            self.ui.eyram_header()
            self.ui.log("Initiating Autonomous ReAct Loop...", style="bold cyan")
            
            # 1. Initialize the internal scratchpad with bridged context
            task_history = ""
            if chat_context:
                task_history += "Prior Conversation Context:\n"
                for msg in chat_context[-4:]: # Use last 4 turns for context efficiency
                    task_history += f"{msg['role'].upper()}: {msg['content']}\n"
                task_history += "---\n"
            
            task_history += f"User Directive: {user_input}\n"
            
            # 2. The ReAct Neural Anchor
            react_sys = (
                "You are EYRAM, a sovereign autonomous agent running on Arch Linux. "
                "You operate on a strict Reason + Act (ReAct) loop. "
                "You have access to the following tools:\n"
                "- bash_execute: Run a silent background Linux command. Payload: {\"command\": \"...\"}\n"
                "- terminal_execute: Open a visible XFCE terminal. MUST be used for 'sudo', 'pacman', or interactive tasks. Payload: {\"command\": \"...\"}\n"
                "- memory_search: Search your vector database for past context. Payload: {\"query\": \"...\"}\n"
                "- final_answer: Speak directly to the user and end the task. Payload: {\"text\": \"...\"}\n\n"
                "You MUST respond ONLY with a valid JSON object in this exact format:\n"
                "{\n"
                '  "thought": "Step-by-step reasoning",\n'
                '  "tool": "tool_name",\n'
                '  "payload": {"relevant_key": "value"}\n'
                "}"
            )

            max_steps = 5
            current_step = 0
            executor = AutonomousExecutor(self.ui)
            
            # 3. The Autonomous Execution Loop
            error_streak = 0
            interrupted = False
            while current_step < max_steps:
                if getattr(self, 'stop_requested', False):
                    self.ui.log("Task interrupt signal received. Aborting loop.", style="bold yellow")
                    interrupted = True
                    break

                current_step += 1
                self.ui.log(f"Cognitive Iteration [{current_step}/{max_steps}]...", style="dim")
                
                # Query the 8B Brain
                response = self.engine.raw_query(react_sys, task_history, max_tokens=300)
                json_str = response['choices'][0]['text'].strip()
                
                # Clean up potential markdown formatting hallucinated by Llama 3
                json_match = re.search(r'\{.*?\}', json_str, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                    
                try:
                    action_data = json.loads(json_str)
                    thought = action_data.get("thought", "Analyzing system state...")
                    tool = action_data.get("tool")
                    payload = action_data.get("payload", {})
                    
                    # Print EYRAM's internal monologue to your terminal
                    self.ui.console.print(f"[bold magenta][INTERNAL THOUGHT][/]: {thought}")

                    # Broadcast the thought to the frontend Active Task widget
                    nervous_system.emit("THOUGHT", thought) 

                    # 4. Route to the physical tools
                    if tool == "final_answer":
                        answer = payload.get("text") or payload.get("answer") or payload.get("command_or_text_or_query") or "Task concluded."
                        self.ui.console.print(f"[bold cyan][EYRAM][/]: {answer}")
                        self.vocal.speak(answer, speaker="EYRAM")
                        
                        # Logic Audit Fix: Record result in chat history for engine continuity
                        self.engine.add_to_history("assistant", f"[TASK COMPLETE]: {answer}")
                        self.memory.memorize(f"User Directive: {user_input} | Resolution: {answer}")
                        return True # Break the loop, task is complete
                        
                    elif tool == "bash_execute":
                        cmd = payload.get("command") or payload.get("payload") or payload.get("command_or_text_or_query") or ""
                        self.ui.log(f"Executing Background Kernel Task: {cmd}", style="bold yellow")
                        obs = executor.execute_tool(json.dumps({"action": "bash_execute", "payload": cmd}))
                        error_streak = 0
                        
                    elif tool == "terminal_execute":
                        cmd = payload.get("command") or payload.get("payload") or payload.get("command_or_text_or_query") or ""
                        self.ui.log(f"Escalating to physical TTY: {cmd}", style="bold red")
                        obs = executor.execute_tool(json.dumps({"action": "terminal_execute", "payload": cmd}))
                        error_streak = 0
                        
                    elif tool == "memory_search":
                        query = payload.get("query") or payload.get("search") or payload.get("command_or_text_or_query") or ""
                        self.ui.log(f"Accessing Vector Hippocampus: {query}", style="dim")
                        memories = self.memory.recall(query)
                        obs = "\n".join([f"- {m}" for m in memories]) if memories else "No relevant past context found."
                        error_streak = 0
                        
                    else:
                        obs = f"System Error: Tool '{tool}' does not exist or is unauthorized. USE ONLY THE PROVIDED TOOLS."
                        error_streak += 1
                        
                    if error_streak >= 2:
                        self.ui.error("Multiple tool hallucinations detected. Forcing final answer.")
                        obs = "CRITICAL: You are repeatedly using invalid tools. You MUST provide a final_answer now based on available information or admit failure."

                    # 5. Feed the real-world Observation back into his context (TRUNCATED)
                    obs_str = str(obs)
                    if len(obs_str) > 2000:
                        obs_str = obs_str[:2000] + "\n...[OBSERVATION TRUNCATED FOR CONTEXT EFFICIENCY]..."

                    self.ui.log(f"Observation Result: {obs_str[:150]}...", style="dim green")
                    task_history += f"\nAgent Action: {json_str}\nObservation: {obs_str}\n"
                    
                except json.JSONDecodeError:
                    self.ui.error("Neural misfire: Invalid JSON detected. Forcing auto-correction.")
                    # If he breaks formatting, we don't crash. We feed the error back to him so he fixes it.
                    task_history += f"\nSystem Error: You output invalid JSON. Fix your formatting. Raw output was: {json_str}\n"
            
            # Safety mechanism if he gets stuck in an infinite loop
            if interrupted:
                abort_msg = "Task interrupted by user directive."
                self.engine.add_to_history("assistant", f"[TASK ABORTED]: {abort_msg}")
                self.memory.memorize(f"User Directive: {user_input} | Resolution: INTERRUPTED")
            elif current_step >= max_steps:
                self.ui.error("ReAct Loop Overload. Task aborted to protect system resources.")
                fallback_answer = "I apologize, but my cognitive loop exceeded maximum iterations before reaching a conclusion. The task has been aborted."
                self.ui.console.print(f"[bold cyan][EYRAM][/]: {fallback_answer}")
                self.vocal.speak(fallback_answer, speaker="EYRAM")
                self.engine.add_to_history("assistant", f"[TASK ABORTED]: {fallback_answer}")
                self.memory.memorize(f"User Directive: {user_input} | Resolution: ABORTED (Loop Overload)")
            
            nervous_system.emit("IDLE", "")
            return True

    def handle_chat(self, user_input):
        self.ui.eyram_header()
        stream = self.engine.generate(user_input)
        full_reply = ""
        
        with Live("", console=self.ui.console, refresh_per_second=10) as live:
            for chunk in stream:
                text = chunk['choices'][0]['text']
                full_reply += text
                live.update(Markdown(full_reply))
        
        self.engine.add_to_history("assistant", full_reply.strip())
        self.vocal.speak(full_reply.strip())
        nervous_system.emit("IDLE", "")

    def _deploy_boardroom(self, task):
        self.ui.log("Waking Boardroom AI Subsystem...", style="bold gold1")
        
        boardroom_sys = (
            "You are simulating a live meeting between a sovereign AI team. "
            "The team consists of:\n"
            "- EYRAM: The Manager. British, professional, highly capable.\n"
            "- RED: The Offensive Security Agent. American, gritty, aggressive, hacker mentality.\n"
            "- PROXY: The PR & Comms Agent. British, polite, high-end concierge.\n"
            "- ARCHITECT: The Lead Developer. American, extremely logical, obsessed with optimization.\n\n"
            "Read the CEO's prompt and write the dialogue script. "
            "You MUST format your output exactly like this, using their names in all caps followed by a colon:\n"
            "EYRAM: [text]\n"
            "RED: [text]\n"
        )
        
        response = self.engine.raw_query(boardroom_sys, task, max_tokens=600)
        script = response['choices'][0]['text'].strip()
        
        # The Script Parser
        for line in script.split('\n'):
            if ':' in line:
                try:
                    speaker, dialogue = line.split(':', 1)
                    speaker = speaker.strip().upper()
                    dialogue = dialogue.strip()
                    
                    if dialogue:
                        self.ui.console.print(f"[bold cyan][{speaker}][/bold cyan]: {dialogue}")
                        # Route the line to the specific neural voice
                        self.vocal.speak(dialogue, speaker=speaker)
                except ValueError:
                    continue
                    
        self.engine.add_to_history("assistant", "The team meeting concluded successfully.")
