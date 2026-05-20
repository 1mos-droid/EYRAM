import os
import re
import subprocess
from rich.panel import Panel

class SkillForge:
    def __init__(self, engine, ui, skills_dir):
        self.engine = engine
        self.ui = ui
        self.skills_dir = skills_dir

    def assimilate(self, task):
        skill_name = "_".join(task.split()[:3]).lower()
        skill_name = re.sub(r"[^a-z0-9_]", "", skill_name) or "new_skill"
        file_path = os.path.join(self.skills_dir, f"{skill_name}.py")

        self.ui.log(f"Forging skill '{skill_name}'...")
        
        system = "You are an elite Python architect. Output ONLY raw, strictly executable Python code. NO markdown. NO explanations. NO backticks."
        response = self.engine.raw_query(system, f"Write a Python script to: {task}")
        raw_code = response['choices'][0]['text'].strip()

        # Clean code
        clean_code = re.sub(r"^```[a-zA-Z]*\n", "", raw_code, flags=re.MULTILINE)
        clean_code = re.sub(r"```$", "", clean_code, flags=re.MULTILINE).strip()

        # Security check: Ensure we don't write outside SKILLS_DIR
        abs_path = os.path.abspath(file_path)
        if not abs_path.startswith(os.path.abspath(self.skills_dir)):
            self.ui.error("Sanitization Block: Attempted to write outside Skills directory.")
            return

        with open(file_path, "w") as f:
            f.write(clean_code)
        
        self.ui.log(f"✅ Skill successfully saved to {file_path}", style="green")
        self.ui.display_code(clean_code)

    def execute(self, skill_name):
        if not skill_name.endswith(".py"): skill_name += ".py"
        # Sanitize skill name to prevent directory traversal
        skill_name = os.path.basename(skill_name)
        file_path = os.path.join(self.skills_dir, skill_name)

        if not os.path.exists(file_path):
            self.ui.error(f"Skill '{skill_name}' not found.")
            return

        if self.ui.security_override(f"Authorize execution of '{skill_name}'?"):
            self.ui.log(f"Executing: {skill_name}...", style="bold magenta")
            try:
                process = subprocess.run(["python3", file_path], capture_output=True, text=True, timeout=60)
                if process.stdout:
                    self.ui.console.print(Panel(process.stdout.strip(), title="Output"))
                if process.stderr:
                    self.ui.console.print(Panel(process.stderr.strip(), title="Errors/Warnings", border_style="red"))
            except subprocess.TimeoutExpired:
                self.ui.error("Execution timed out after 60 seconds.")
            except Exception as e:
                self.ui.error(f"Execution failed: {str(e)}")
