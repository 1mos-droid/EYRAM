import os
import subprocess
import time
import threading
from rich.panel import Panel
from eyram.config import PIPER_PATH

class KernelArchitect:
    def __init__(self, engine, ui, forge):
        self.engine = engine
        self.ui = ui
        self.forge = forge
        self.daemon_active = False

    def system_command(self, task):
        self.ui.log(f"Kernel Architect analyzing sequence for: '{task}'...", style="bold blue")
        
        # --- PHASE 1: THE ARCHITECT (DevOps Sequence) ---
        architect_sys = (
            "You are an elite Arch Linux DevOps Engineer. Read the user's directive. "
            "Design a robust, multi-step bash sequence to solve it. "
            "Use pacman, systemctl, and restricted sudo where necessary. "
            "Output ONLY the step-by-step logic in plain text. No code yet."
        )
        response = self.engine.raw_query(architect_sys, task, max_tokens=300)
        sequence_logic = response['choices'][0]['text'].strip()
        self.ui.console.print(Panel(sequence_logic, title="DevOps Logic", border_style="cyan"))

        # --- PHASE 2: THE ENGINEER (Bash Generation) ---
        self.ui.log("Generating kernel instructions...", style="dim")
        engineer_sys = (
            "You are a master of the Arch Linux kernel. Translate the provided DevOps logic "
            "into a single, executable bash script. Ensure it handles errors at each step. "
            "Output ONLY raw bash inside a markdown block. No explanations."
        )
        prefix = "```bash\n"
        response = self.engine.raw_query(engineer_sys, sequence_logic, max_tokens=600, assistant_prefix=prefix)
        bash_script = response['choices'][0]['text'].strip().split('```')[0].strip()
        
        self.ui.console.print(Panel(bash_script, title="Generated Kernel Script", border_style="yellow"))

        # --- PHASE 3: EXECUTION & VERIFICATION ---
        if self.ui.security_override("Authorize Kernel Architect to execute this DevOps sequence?"):
            # Check for sudo requirement
            if "sudo" in bash_script:
                self.ui.log("Checking sudo authorization...", style="dim")
                check_sudo = subprocess.run(["sudo", "-n", "true"], capture_output=True)
                if check_sudo.returncode != 0:
                    self.ui.error("CRITICAL: Sudo privileges are required but not cached.")
                    self.ui.log("Please run 'sudo -v' in your physical terminal to cache credentials, then try again.", style="bold yellow")
                    return

            self.ui.log("Engaging kernel interface...", style="bold red")
            try:
                # Save to a temporary script for execution
                temp_script = "/tmp/eyram_kernel_op.sh"
                with open(temp_script, "w") as f:
                    f.write(bash_script)
                
                # Make executable and run
                os.chmod(temp_script, 0o755)
                process = subprocess.run(["bash", temp_script], capture_output=True, text=True, timeout=120)
                
                output = process.stdout.strip() or process.stderr.strip() or "[Sequence Successful - No Output]"
                self.ui.console.print(Panel(output, title="Terminal Response"))
                
                self.engine.add_to_history("user", f"I executed your kernel sequence: \n{bash_script}\nOutput:\n{output}")
                self.engine.add_to_history("assistant", "Kernel operations complete. System state has been updated.")
                
            except subprocess.TimeoutExpired:
                self.ui.error("Kernel sequence timed out after 120 seconds.")
            except Exception as e:
                self.ui.error(f"Kernel Fault: {str(e)}")
            finally:
                if os.path.exists(temp_script): os.remove(temp_script)

    def deploy_daemon(self):
        if self.daemon_active:
            self.ui.error("Daemon is already active and monitoring.")
            return

        self.ui.log("Initializing autonomous background watchdog...")
        def watchdog():
            self.daemon_active = True
            while True:
                time.sleep(60)
                try:
                    process = subprocess.run("free -m", shell=True, capture_output=True, text=True)
                    sys_data = process.stdout.strip()
                    system = "You are a background OS monitor. Read the following `free -m` output. If available memory drops below 500MB, output 'ALERT: Memory Critical'. Otherwise, output exactly 'SAFE'. Do not explain."
                    response = self.engine.raw_query(system, sys_data, max_tokens=20)
                    analysis = response['choices'][0]['text'].strip()
                    if "ALERT" in analysis:
                        self.ui.console.print(f"\n[bold red]🚨 [DAEMON ALERT]:[/bold red] {analysis}")
                        # Re-print the prompt for UX consistency
                        self.ui.console.print("\n[bold white][YOU][/bold white]: ", end="")
                except Exception:
                    pass
        
        thread = threading.Thread(target=watchdog, daemon=True)
        thread.start()
        self.ui.log("✅ Watchdog deployed and monitoring system state.", style="green")
